#!/usr/bin/env python3
"""Sync a context pack into a repository, or into the workspace folder above the repositories: the pack's rules as a
block in AGENTS.md, after the header block explaining context packs, and the pack's required doc sets and the ones the
repository chose in docs/agents/packs/<pack>/."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys
from typing import List, NamedTuple

SOURCE = Path(__file__).resolve().parent
# The checkout's folder names its pack, until packs come from their origins.
PACK = SOURCE.name
CONTEXT = SOURCE / 'context'
RULES = CONTEXT / 'agents.md'
PACKS = Path('docs/agents/packs')
SYNCED = PACKS / PACK
HEADER = 'header'
HEADER_RULES = (
    '## Context Packs\n\n'
    'Context packs bring shared rules and docs in from elsewhere. Each pack has a block in this file holding its rules '
    "and a table of its context docs. Before starting work that a row in a pack's table matches, read its doc. "
    f"A pack's block and its folder under `{PACKS.as_posix()}/` come from that pack: change them there, never here.\n")
BLOCK = re.compile(r'^<!-- context-packs:start (\S+) -->\n(.*?)^<!-- context-packs:end sha256:([0-9a-f]{12}) -->\n?',
                   re.MULTILINE | re.DOTALL)
# Before context packs, a repo held one agent-config block, and its doc sets in docs/agents/synced/. Delete this and
# the migration that reads it once every repo and the workspace has synced since.
OLD_BLOCK = re.compile(r'^<!-- agent-config:start[^\n]*\n(.*?)^<!-- agent-config:end sha256:([0-9a-f]{12}) -->\n?',
                       re.MULTILINE | re.DOTALL)
OLD_SYNCED = Path('docs/agents/synced')
FRONT = re.compile(r'---\n(.*?)\n---\n', re.DOTALL)
TIERS = ('optional', 'required')


def digest(body, docs=b''):
    return hashlib.sha256(body.encode() + docs).hexdigest()[:12]


def block(name, body, docs=b''):
    return f'<!-- context-packs:start {name} -->\n{body}<!-- context-packs:end sha256:{digest(body, docs)} -->\n'


def snapshot(folder):
    """The synced docs' paths and contents, which the block's hash covers so edits to them are caught too."""
    if not folder.is_dir():
        return b''
    return b''.join(f'{p.relative_to(folder).as_posix()}\0'.encode() + p.read_bytes() + b'\0'
                    for p in sorted(folder.rglob('*')) if p.is_file())


def available():
    return sorted(p.name for p in CONTEXT.iterdir() if p.is_dir()) if CONTEXT.is_dir() else []


def installed(repo, folder):
    if not (repo / folder).is_dir():
        return []
    for entry in (repo / folder).iterdir():
        if not (entry / 'index.md').is_file():
            sys.exit(f'sync: {(folder / entry.name).as_posix()} is not a doc set, since it has no index.md. '
                     'Remove it, then sync again.')
    return sorted(p.name for p in (repo / folder).iterdir())


def front(name):
    """A doc set's front matter: when to read it, and whether every repo gets it."""
    entry = CONTEXT / name / 'index.md'
    match = FRONT.match(entry.read_text(encoding='utf-8'))
    pairs = [line.split(': ', 1) for line in match.group(1).split('\n')] if match else []
    fields = dict(p for p in pairs if len(p) == 2)
    if len(fields) != len(pairs) or 'when' not in fields or fields.get('tier', 'optional') not in TIERS:
        sys.exit(f'sync: {entry.relative_to(SOURCE)} must start with front matter saying when to read it, '
                 'plus `tier: required` if every repo gets it:\n\n---\nwhen: Editing `**/*.ts`\n---')
    return fields


def required():
    return [n for n in available() if front(n).get('tier') == 'required']


def rows(names):
    return ''.join(f'| {front(n)["when"]} | `{(SYNCED / n / "index.md").as_posix()}` |\n' for n in names)


def table(names):
    if not names:
        return ''
    return f'\n## {PACK} context\n\n| When | Read |\n|---|---|\n{rows(names)}'


class Region(NamedTuple):
    """Where AGENTS.md's context-packs blocks sit, and the doc sets they installed."""
    text: str
    start: int
    end: int
    folder: Path
    installed: List[str]


def region(repo):
    """AGENTS.md's context-packs blocks, after checking that nothing in them was edited since the last sync."""
    agents_md = repo / 'AGENTS.md'
    if agents_md.is_symlink():
        sys.exit(f'sync: {agents_md} is a symlink, and the sync would write through it. '
                 'Delete it, then sync again to get a real file.')
    # Bytes, so Python doesn't quietly turn the repo's CRLF line endings into LF.
    text = agents_md.read_bytes().decode('utf-8') if agents_md.exists() else block(HEADER, '')
    if '\r' in text:
        sys.exit(f'sync: {agents_md} has CRLF line endings. Convert it to LF, then sync again.')
    blocks = list(BLOCK.finditer(text))
    old = list(OLD_BLOCK.finditer(text))
    if old and blocks:
        sys.exit(f'sync: {agents_md} has an old agent-config block as well as context-packs blocks. '
                 'Delete the one you added by hand, then sync again.')
    if old:
        return Region(text, old[0].start(), old[0].end(), OLD_SYNCED, old_installed(repo, agents_md, old))
    if not blocks:
        sys.exit(f'sync: {agents_md} has no context-packs blocks. '
                 f'Add these two lines where the shared rules should go, then sync again:\n\n{block(HEADER, "")}')
    names = [match.group(1) for match in blocks]
    if names[0] != HEADER:
        sys.exit(f'sync: {agents_md}: the context-packs blocks must start with the header block. '
                 f'Add these two lines before them, then sync again:\n\n{block(HEADER, "")}')
    for name in sorted({n for n in names if names.count(n) > 1}):
        sys.exit(f'sync: {agents_md} has more than one {name} block. Delete all but one, then sync again.')
    for name in names[1:]:
        if name != PACK:
            sys.exit(f'sync: {agents_md} has a block for the context pack {name}, but this sync only has {PACK}. '
                     'Delete the block, then sync again.')
    for before, after in zip(blocks, blocks[1:]):
        if text[before.end():after.start()] != '\n':
            sys.exit(f'sync: {agents_md} has text between the context-packs blocks, which must sit together '
                     'separated by blank lines. Move it outside them, then sync again.')
    if (repo / PACKS).is_dir():
        for entry in sorted((repo / PACKS).iterdir()):
            if entry.name not in names[1:]:
                sys.exit(f'sync: {(PACKS / entry.name).as_posix()} has no block in {agents_md}. '
                         'Remove it, then sync again.')
    current = installed(repo, SYNCED)
    for match in blocks:
        name, synced, sha = match.groups()
        if digest(synced, b'' if name == HEADER else snapshot(repo / PACKS / name)) != sha:
            sys.exit(f'sync: {agents_md}: the {name} block or a doc in {PACKS / name} was edited since the last sync. '
                     'Move the change into its context pack or outside them, revert it, then sync again.')
    return Region(text, blocks[0].start(), blocks[-1].end(), SYNCED, current)


def old_installed(repo, agents_md, old):
    """The doc sets an old agent-config block installed, after checking it the way its sync did."""
    current = installed(repo, OLD_SYNCED)
    if len(old) > 1:
        sys.exit(f'sync: {agents_md} has more than one agent-config block. Delete all but one, then sync again.')
    if digest(old[0].group(1), snapshot(repo / OLD_SYNCED)) != old[0].group(2):
        sys.exit(f'sync: {agents_md}: the agent-config block or a doc in {OLD_SYNCED} was edited since the last sync. '
                 'Move the change into agent-config or outside them, revert it, then sync again.')
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--docs', help='comma-separated optional doc sets to install, replacing the installed ones; '
                                       'leave it out to keep them')
    action.add_argument('--list', action='store_true', help='list the doc sets, marking the installed ones')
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

    if args.list:
        current = region(repo).installed
        for name in available():
            fields = front(name)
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

    found = region(repo)
    picked = {n for n in args.docs.split(',') if n} if args.docs is not None else set(found.installed)
    unknown = sorted(n for n in picked if n not in available())
    if unknown:
        sys.exit(f'sync: {PACK} has no doc set named {", ".join(unknown)}. '
                 f'Available: {", ".join(available()) or "none"}. Choose from those with --docs.')
    chosen = sorted(picked | set(required()))

    rules = RULES.read_text(encoding='utf-8')
    # The end marker has to start its own line, or the next sync can't find the block.
    body = rules + ('' if rules.endswith('\n') else '\n') + table(chosen)

    for stale in {found.folder, SYNCED}:
        if (repo / stale).exists():
            shutil.rmtree(repo / stale)
    for name in chosen:
        shutil.copytree(CONTEXT / name, repo / SYNCED / name)
    if (repo / PACKS).is_dir() and not any((repo / PACKS).iterdir()):
        (repo / PACKS).rmdir()
    region_text = block(HEADER, HEADER_RULES) + '\n' + block(PACK, body, snapshot(repo / SYNCED))
    text = found.text[:found.start] + region_text + found.text[found.end:]
    (repo / 'AGENTS.md').write_bytes(text.encode('utf-8'))
    if not args.workspace and not linked:
        claude_md.symlink_to('AGENTS.md')


if __name__ == '__main__':
    main()
