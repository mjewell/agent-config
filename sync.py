#!/usr/bin/env python3
"""Sync context packs into a repository, or into the workspace folder above the repositories: each pack's rules as a
block in AGENTS.md, after a header block explaining context packs, and each pack's required doc sets and the ones the
repository chose in docs/agents/packs/<pack>/."""
import argparse
import contextlib
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from typing import Dict, List, NamedTuple, Optional

import origins

SOURCE = Path(__file__).resolve().parent
# Until packs can be added by name, a repo with no pack gets the one in this checkout, named after its folder.
PACK = SOURCE.name
PACK_PATH = 'context'
PACKS = Path('docs/agents/packs')
HEADER = 'header'
HEADER_START = '<!-- context-packs:start header -->\n'
HEADER_RULES = (
    '## Context Packs\n\n'
    'Context packs bring shared rules and docs in from elsewhere. Each pack has a block in this file holding its rules '
    "and a table of its context docs. Before starting work that a row in a pack's table matches, read its doc. "
    f"A pack's block and its folder under `{PACKS.as_posix()}/` are copied from the `from` and `path` in the block's "
    'start marker: change them there, never here.\n')
BLOCK = re.compile(r'^<!-- context-packs:start (\S+)((?: \S+)*) -->\n(.*?)'
                   r'^<!-- context-packs:end sha256:([0-9a-f]{12}) -->\n?', re.MULTILINE | re.DOTALL)
# A pack whose origin is the synced repo itself, read from its working tree.
LOCAL = '.'
# Before context packs, a repo held one agent-config block, and its doc sets in docs/agents/synced/. Delete this and
# the migrations that read it once every repo and the workspace has synced since.
OLD_BLOCK = re.compile(r'^<!-- agent-config:start[^\n]*\n(.*?)^<!-- agent-config:end sha256:([0-9a-f]{12}) -->\n?',
                       re.MULTILINE | re.DOTALL)
OLD_SYNCED = Path('docs/agents/synced')
FRONT = re.compile(r'---\n(.*?)\n---\n', re.DOTALL)
TIERS = ('optional', 'required')


class Pack(NamedTuple):
    """Where a pack comes from: a folder in a git repo pinned to a commit, or a folder in the synced repo itself."""
    name: str
    origin: str
    path: str
    ref: Optional[str]

    def start(self):
        fields = [f'from={self.origin}'] + [f'path={self.path}'] * bool(self.path) + [f'ref={self.ref}'] * bool(self.ref)
        if any(re.search(r'\s', field) for field in fields):
            sys.exit(f'sync: the {self.name} pack\'s {" ".join(fields)} has whitespace, which its marker can\'t hold.')
        return f'<!-- context-packs:start {" ".join([self.name, *fields])} -->\n'

    @property
    def synced(self):
        return PACKS / self.name


class Source(NamedTuple):
    """A pack's content, fetched into a folder holding its agents.md and doc sets."""
    pack: Pack
    folder: Path

    def available(self):
        return sorted(p.name for p in self.folder.iterdir() if p.is_dir())

    def front(self, name):
        """A doc set's front matter: when to read it, and whether every repo gets it."""
        entry = self.folder / name / 'index.md'
        match = FRONT.match(entry.read_text(encoding='utf-8'))
        pairs = [line.split(': ', 1) for line in match.group(1).split('\n')] if match else []
        fields = dict(p for p in pairs if len(p) == 2)
        if len(fields) != len(pairs) or 'when' not in fields or fields.get('tier', 'optional') not in TIERS:
            where = (Path(self.pack.path) / name / 'index.md').as_posix()
            sys.exit(f'sync: {where} in {self.pack.origin} must start with front matter saying when to read it, '
                     'plus `tier: required` if every repo gets it:\n\n---\nwhen: Editing `**/*.ts`\n---')
        return fields

    def required(self):
        return [n for n in self.available() if self.front(n).get('tier') == 'required']

    def body(self, names):
        rules = (self.folder / 'agents.md').read_text(encoding='utf-8')
        # The end marker has to start its own line, or the next sync can't find the block.
        body = rules + ('' if rules.endswith('\n') else '\n')
        if not names:
            return body
        rows = ''.join(f'| {self.front(n)["when"]} | `{(self.pack.synced / n / "index.md").as_posix()}` |\n'
                       for n in names)
        return f'{body}\n## {self.pack.name} context\n\n| When | Read |\n|---|---|\n{rows}'


class Region(NamedTuple):
    """Where AGENTS.md's context-packs blocks sit, the packs they hold, and the doc sets each installed."""
    text: str
    start: int
    end: int
    packs: List[Pack]
    installed: Dict[str, List[str]]
    # The folder an old agent-config block's doc sets sit in, which the migration removes.
    stale: Optional[Path] = None


def digest(body, docs=b''):
    return hashlib.sha256(body.encode() + docs).hexdigest()[:12]


def block(start, body, docs=b''):
    return f'{start}{body}<!-- context-packs:end sha256:{digest(body, docs)} -->\n'


def snapshot(folder):
    """The synced docs' paths and contents, which the block's hash covers so edits to them are caught too."""
    if not folder.is_dir():
        return b''
    return b''.join(f'{p.relative_to(folder).as_posix()}\0'.encode() + p.read_bytes() + b'\0'
                    for p in sorted(folder.rglob('*')) if p.is_file())


def installed(repo, folder):
    if not (repo / folder).is_dir():
        return []
    for entry in (repo / folder).iterdir():
        if not (entry / 'index.md').is_file():
            sys.exit(f'sync: {(folder / entry.name).as_posix()} is not a doc set, since it has no index.md. '
                     'Remove it, then sync again.')
    return sorted(p.name for p in (repo / folder).iterdir())


def own_pack(repo):
    """This checkout's pack: read from the working tree when syncing the checkout itself, else pinned to its HEAD."""
    if repo.resolve() == SOURCE:
        return Pack(PACK, LOCAL, PACK_PATH, None)
    return Pack(PACK, origins.git('-C', str(SOURCE), 'remote', 'get-url', 'origin'), PACK_PATH,
                origins.git('-C', str(SOURCE), 'rev-parse', 'HEAD'))


def pack(repo, agents_md, name, marker):
    if not marker and name == PACK:
        # A block from before packs had origins.
        return own_pack(repo)
    pairs = [field.split('=', 1) for field in marker.split()]
    fields = dict(p for p in pairs if len(p) == 2)
    origin = fields.get('from')
    if (len(fields) != len(pairs) or set(fields) - {'from', 'path', 'ref'} or not origin
            or (origin == LOCAL) == ('ref' in fields)):
        sys.exit(f'sync: {agents_md}: the {name} block\'s start marker needs from=<git URL> and ref=<commit>, or '
                 'from=. for a pack in this repo, plus path=<folder> unless the pack is the whole repo. '
                 'Fix the marker, then sync again.')
    return Pack(name, origin, fields.get('path', ''), fields.get('ref'))


def region(repo):
    """AGENTS.md's context-packs blocks, after checking that nothing in them was edited since the last sync."""
    agents_md = repo / 'AGENTS.md'
    if agents_md.is_symlink():
        sys.exit(f'sync: {agents_md} is a symlink, and the sync would write through it. '
                 'Delete it, then sync again to get a real file.')
    # Bytes, so Python doesn't quietly turn the repo's CRLF line endings into LF.
    text = agents_md.read_bytes().decode('utf-8') if agents_md.exists() else block(HEADER_START, '')
    if '\r' in text:
        sys.exit(f'sync: {agents_md} has CRLF line endings. Convert it to LF, then sync again.')
    blocks = list(BLOCK.finditer(text))
    old = list(OLD_BLOCK.finditer(text))
    if old and blocks:
        sys.exit(f'sync: {agents_md} has an old agent-config block as well as context-packs blocks. '
                 'Delete the one you added by hand, then sync again.')
    if old:
        return Region(text, old[0].start(), old[0].end(), [own_pack(repo)],
                      {PACK: old_installed(repo, agents_md, old)}, OLD_SYNCED)
    if not blocks:
        sys.exit(f'sync: {agents_md} has no context-packs blocks. '
                 f'Add these two lines where the shared rules should go, then sync again:\n\n{block(HEADER_START, "")}')
    names = [match.group(1) for match in blocks]
    if names[0] != HEADER:
        sys.exit(f'sync: {agents_md}: the context-packs blocks must start with the header block. '
                 f'Add these two lines before them, then sync again:\n\n{block(HEADER_START, "")}')
    for name in sorted({n for n in names if names.count(n) > 1}):
        sys.exit(f'sync: {agents_md} has more than one {name} block. Delete all but one, then sync again.')
    for before, after in zip(blocks, blocks[1:]):
        if text[before.end():after.start()] != '\n':
            sys.exit(f'sync: {agents_md} has text between the context-packs blocks, which must sit together '
                     'separated by blank lines. Move it outside them, then sync again.')
    if (repo / PACKS).is_dir():
        for entry in sorted((repo / PACKS).iterdir()):
            if entry.name not in names[1:]:
                sys.exit(f'sync: {(PACKS / entry.name).as_posix()} has no block in {agents_md}. '
                         'Remove it, then sync again.')
    packs = [pack(repo, agents_md, m.group(1), m.group(2)) for m in blocks[1:]]
    current = {p.name: installed(repo, p.synced) for p in packs}
    for match in blocks:
        name, _, synced, sha = match.groups()
        if digest(synced, b'' if name == HEADER else snapshot(repo / PACKS / name)) != sha:
            sys.exit(f'sync: {agents_md}: the {name} block or a doc in {PACKS / name} was edited since the last sync. '
                     'Move the change into its context pack or outside them, revert it, then sync again.')
    return Region(text, blocks[0].start(), blocks[-1].end(), packs, current)


def old_installed(repo, agents_md, old):
    """The doc sets an old agent-config block installed, after checking it the way its sync did."""
    current = installed(repo, OLD_SYNCED)
    if len(old) > 1:
        sys.exit(f'sync: {agents_md} has more than one agent-config block. Delete all but one, then sync again.')
    if digest(old[0].group(1), snapshot(repo / OLD_SYNCED)) != old[0].group(2):
        sys.exit(f'sync: {agents_md}: the agent-config block or a doc in {OLD_SYNCED} was edited since the last sync. '
                 'Move the change into agent-config or outside them, revert it, then sync again.')
    return current


def fetch(repo, pack, stack):
    """The folder holding pack's content, fetched at its ref unless it's in the synced repo."""
    if pack.origin == LOCAL:
        folder = repo / pack.path
        if not folder.is_dir():
            sys.exit(f'sync: the {pack.name} pack\'s folder {pack.path} isn\'t in {repo}.')
        return folder
    into = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='context-packs-')))
    return origins.extract(pack.origin, pack.ref, pack.path, into)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--docs', help='comma-separated optional doc sets to install, replacing the installed ones; '
                                       'leave it out to keep them. Only for a repo with one pack')
    action.add_argument('--list', action='store_true',
                        help='list the doc sets, marking the installed ones. Only for a repo with one pack')
    parser.add_argument('--update', action='store_true',
                        help="move each pack pinned to a commit to its origin's latest commit")
    parser.add_argument('--workspace', action='store_true',
                        help='sync the folder above the repos, which gets no CLAUDE.md and needs no git repo')
    args = parser.parse_args()
    repo = args.repo
    if not repo.is_dir():
        sys.exit(f'sync: {repo} is not a folder')
    if args.workspace and (repo / '.git').exists():
        sys.exit(f'sync: {repo} is a git repo. Sync it without --workspace.')
    if not args.workspace and not (repo / '.git').exists():
        sys.exit(f'sync: {repo} is not the root of a git repo. Pass the root of the repo to sync, '
                 'or --workspace for the folder above the repos.')

    found = region(repo)
    packs = found.packs or [own_pack(repo)]
    if (args.list or args.docs is not None) and len(packs) > 1:
        sys.exit(f'sync: {repo} has more than one pack, so --docs and --list can\'t tell which one you mean.')
    if args.update:
        packs = [p._replace(ref=origins.latest(p.origin)) if p.ref else p for p in packs]

    with contextlib.ExitStack() as stack:
        sources = [Source(p, fetch(repo, p, stack)) for p in packs]

        if args.list:
            source, = sources
            current = found.installed.get(source.pack.name, [])
            for name in source.available():
                fields = source.front(name)
                if fields.get('tier') == 'required':
                    print(f'[x] {name} (required): {fields["when"]}')
                else:
                    print(f'[{"x" if name in current else " "}] {name}: {fields["when"]}')
            return

        claude_md = repo / 'CLAUDE.md'
        linked = claude_md.is_symlink() and os.readlink(claude_md) == 'AGENTS.md'
        if args.workspace and os.path.lexists(claude_md):
            sys.exit(f'sync: {claude_md} must not exist, or Claude Code would load the workspace\'s rules inside '
                     'every repo too. Delete it, then sync again.')
        if not args.workspace and not linked and os.path.lexists(claude_md):
            sys.exit(f'sync: {claude_md} must be a symlink to AGENTS.md, so every agent reads the same rules. '
                     'Move its contents into AGENTS.md, delete it, then sync again.')

        chosen = {}
        for source in sources:
            name = source.pack.name
            picked = ({n for n in args.docs.split(',') if n} if args.docs is not None
                      else set(found.installed.get(name, [])))
            unknown = sorted(n for n in picked if n not in source.available())
            if unknown:
                sys.exit(f'sync: {name} has no doc set named {", ".join(unknown)}. '
                         f'Available: {", ".join(source.available()) or "none"}. Choose from those with --docs.')
            chosen[name] = sorted(picked | set(source.required()))
        bodies = {s.pack.name: s.body(chosen[s.pack.name]) for s in sources}
        starts = {s.pack.name: s.pack.start() for s in sources}

        if found.stale and (repo / found.stale).exists():
            shutil.rmtree(repo / found.stale)
        blocks = [block(HEADER_START, HEADER_RULES)]
        for source in sources:
            synced = repo / source.pack.synced
            if synced.exists():
                shutil.rmtree(synced)
            for name in chosen[source.pack.name]:
                shutil.copytree(source.folder / name, synced / name)
            blocks.append(block(starts[source.pack.name], bodies[source.pack.name], snapshot(synced)))
        if (repo / PACKS).is_dir() and not any((repo / PACKS).iterdir()):
            (repo / PACKS).rmdir()
        text = found.text[:found.start] + '\n'.join(blocks) + found.text[found.end:]
        (repo / 'AGENTS.md').write_bytes(text.encode('utf-8'))
        if not args.workspace and not linked:
            claude_md.symlink_to('AGENTS.md')


if __name__ == '__main__':
    main()
