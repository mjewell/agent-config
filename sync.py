#!/usr/bin/env python3
"""Sync context packs into a repository, or into the workspace folder above the repositories: each pack's rules as a
block in AGENTS.md, after a header block explaining context packs, and each pack's required doc sets and the ones the
repository chose in docs/agents/packs/<pack>/."""
import argparse
import contextlib
import os
from pathlib import Path
import shutil
import sys

import origins
from blocks import HEADER_RULES, HEADER_START, block, region, snapshot
from packs import PACKS, Source, fetch, own_pack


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
