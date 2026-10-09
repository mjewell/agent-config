#!/usr/bin/env python3
"""Sync the shared agent instructions and general docs, and the context doc sets a repository chose, into that repository."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys

SOURCE = Path(__file__).resolve().parent
SHARED = SOURCE / 'shared'
CONTEXT = SOURCE / 'context'
GENERAL = SHARED / 'docs'
SYNCED = Path('docs/agents/synced')
CORE = SYNCED / 'core'
START = '<!-- agent-config:start (synced from shared/ in mjewell/agent-config; edit it there, not here) -->\n'
BLOCK = re.compile(r'^<!-- agent-config:start[^\n]*\n(.*?)^<!-- agent-config:end sha256:([0-9a-f]{12}) -->\n?',
                   re.MULTILINE | re.DOTALL)
WHEN = re.compile(r'---\nwhen: (.+)\n---\n')
# The shared rules list the general docs in their own table, so the workspace's link to them works too.
ROW = re.compile(rf'`{CORE.as_posix()}/([^`]+)`')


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


def general(rules):
    files = sorted(p.name for p in GENERAL.iterdir()) if GENERAL.is_dir() else []
    rows = sorted(set(ROW.findall(rules)))
    unlisted = [f for f in files if f not in rows]
    missing = [r for r in rows if r not in files]
    if unlisted or missing:
        sys.exit('sync: shared/instructions.md must list exactly the files in shared/docs. '
                 f'Unlisted: {", ".join(unlisted) or "none"}. Listed but missing: {", ".join(missing) or "none"}.')
    return files


def available():
    return sorted(p.name for p in CONTEXT.iterdir() if p.is_dir()) if CONTEXT.is_dir() else []


def installed(repo):
    folder = repo / SYNCED
    if not folder.is_dir():
        return []
    sets = [p for p in folder.iterdir() if p.name != CORE.name]
    for entry in sets:
        if not (entry / 'index.md').is_file():
            sys.exit(f'sync: {(SYNCED / entry.name).as_posix()} is not a doc set, since it has no index.md. '
                     'Remove it, then sync again.')
    return sorted(p.name for p in sets)


def when(name):
    entry = CONTEXT / name / 'index.md'
    match = WHEN.match(entry.read_text(encoding='utf-8'))
    if not match:
        sys.exit(f'sync: {entry.relative_to(SOURCE)} must start with front matter saying when to read it:\n\n'
                 '---\nwhen: Editing `**/*.ts`\n---')
    return match.group(1)


def table(names):
    if not names:
        return ''
    rows = ''.join(f'| {when(n)} | `{(SYNCED / n / "index.md").as_posix()}` |\n' for n in names)
    return f'\n## Synced context\n\n| When | Read |\n|---|---|\n{rows}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--docs', help='comma-separated doc sets to install, replacing the installed ones; '
                                       'leave it out to keep them')
    action.add_argument('--list', action='store_true', help='list the doc sets, marking the installed ones')
    args = parser.parse_args()
    repo = args.repo
    if not repo.is_dir():
        sys.exit(f'sync: {repo} is not a folder')
    if not (repo / '.git').exists():
        sys.exit(f'sync: {repo} is not the root of a git repo. Pass the root of the repo to sync.')

    if args.list:
        chosen = installed(repo)
        for name in available():
            print(f'[{"x" if name in chosen else " "}] {name}: {when(name)}')
        return

    claude_md = repo / 'CLAUDE.md'
    linked = claude_md.is_symlink() and os.readlink(claude_md) == 'AGENTS.md'
    if not linked and os.path.lexists(claude_md):
        sys.exit(f'sync: {claude_md} must be a symlink to AGENTS.md, so every agent reads the same rules. '
                 'Move its contents into AGENTS.md, delete it, then sync again.')

    current = installed(repo)
    chosen = sorted({n for n in args.docs.split(',') if n}) if args.docs is not None else current
    unknown = [n for n in chosen if n not in available()]
    if unknown:
        sys.exit(f'sync: agent-config has no doc set named {", ".join(unknown)}. '
                 f'Available: {", ".join(available()) or "none"}. Choose from those with --docs.')
    rules = (SHARED / 'instructions.md').read_text(encoding='utf-8')
    docs = general(rules)
    # The end marker has to start its own line, or the next sync can't find the block.
    body = rules + ('' if rules.endswith('\n') else '\n') + table(chosen)

    agents_md = repo / 'AGENTS.md'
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
    if docs:
        shutil.copytree(GENERAL, repo / CORE)
    for name in chosen:
        shutil.copytree(CONTEXT / name, repo / SYNCED / name)
    text = text[:match.start()] + block(body, snapshot(repo / SYNCED)) + text[match.end():]
    agents_md.write_bytes(text.encode('utf-8'))
    if not linked:
        claude_md.symlink_to('AGENTS.md')


if __name__ == '__main__':
    main()
