#!/usr/bin/env python3
"""Sync the shared agent rules, the required context doc sets, and the ones a repository chose, into that repository
or into the workspace folder above the repositories."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys

SOURCE = Path(__file__).resolve().parent
CONTEXT = SOURCE / 'context'
RULES = CONTEXT / 'agents.md'
SYNCED = Path('docs/agents/synced')
START = '<!-- agent-config:start (synced from context/ in mjewell/agent-config; edit it there, not here) -->\n'
BLOCK = re.compile(r'^<!-- agent-config:start[^\n]*\n(.*?)^<!-- agent-config:end sha256:([0-9a-f]{12}) -->\n?',
                   re.MULTILINE | re.DOTALL)
FRONT = re.compile(r'---\n(.*?)\n---\n', re.DOTALL)
TIERS = ('optional', 'required')


def digest(body, docs=b''):
    return hashlib.sha256(body.encode() + docs).hexdigest()[:12]


def block(body, docs=b''):
    return f'{START}{body}<!-- agent-config:end sha256:{digest(body, docs)} -->\n'


def snapshot(folder):
    """The synced docs' paths and contents, which the block's hash covers so edits to them are caught too."""
    if not folder.is_dir():
        return b''
    return b''.join(f'{p.relative_to(folder).as_posix()}\0'.encode() + p.read_bytes() + b'\0'
                    for p in sorted(folder.rglob('*')) if p.is_file())


def available():
    return sorted(p.name for p in CONTEXT.iterdir() if p.is_dir()) if CONTEXT.is_dir() else []


def installed(repo):
    folder = repo / SYNCED
    if not folder.is_dir():
        return []
    for entry in folder.iterdir():
        if not (entry / 'index.md').is_file():
            sys.exit(f'sync: {(SYNCED / entry.name).as_posix()} is not a doc set, since it has no index.md. '
                     'Remove it, then sync again.')
    return sorted(p.name for p in folder.iterdir())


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
    return f'\n## Synced context\n\n| When | Read |\n|---|---|\n{rows(names)}'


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
        current = installed(repo)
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

    current = installed(repo)
    picked = {n for n in args.docs.split(',') if n} if args.docs is not None else set(current)
    unknown = sorted(n for n in picked if n not in available())
    if unknown:
        sys.exit(f'sync: agent-config has no doc set named {", ".join(unknown)}. '
                 f'Available: {", ".join(available()) or "none"}. Choose from those with --docs.')
    chosen = sorted(picked | set(required()))

    rules = RULES.read_text(encoding='utf-8')
    # The end marker has to start its own line, or the next sync can't find the block.
    body = rules + ('' if rules.endswith('\n') else '\n') + table(chosen)

    agents_md = repo / 'AGENTS.md'
    if agents_md.is_symlink():
        sys.exit(f'sync: {agents_md} is a symlink, and the sync would write through it. '
                 'Delete it, then sync again to get a real file.')
    # Bytes, so Python doesn't quietly turn the repo's CRLF line endings into LF.
    text = agents_md.read_bytes().decode('utf-8') if agents_md.exists() else block('')
    if '\r' in text:
        sys.exit(f'sync: {agents_md} has CRLF line endings. Convert it to LF, then sync again.')
    matches = list(BLOCK.finditer(text))
    if not matches:
        sys.exit(f'sync: {agents_md} has no agent-config block. '
                 f'Add these two lines where the shared rules should go, then sync again:\n\n{block("")}')
    if len(matches) > 1:
        sys.exit(f'sync: {agents_md} has more than one agent-config block. Delete all but one, then sync again.')
    match = matches[0]
    if digest(match.group(1), snapshot(repo / SYNCED)) != match.group(2):
        sys.exit(f'sync: {agents_md}: the agent-config block or a doc in {SYNCED} was edited since the last sync. '
                 'Move the change into agent-config or outside them, revert it, then sync again.')

    if (repo / SYNCED).exists():
        shutil.rmtree(repo / SYNCED)
    for name in chosen:
        shutil.copytree(CONTEXT / name, repo / SYNCED / name)
    text = text[:match.start()] + block(body, snapshot(repo / SYNCED)) + text[match.end():]
    agents_md.write_bytes(text.encode('utf-8'))
    if not args.workspace and not linked:
        claude_md.symlink_to('AGENTS.md')


if __name__ == '__main__':
    main()
