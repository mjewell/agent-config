#!/usr/bin/env python3
"""Sync the shared agent instructions into a repository's AGENTS.md."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import sys

SHARED = Path(__file__).resolve().parent / 'shared'
START = '<!-- agent-config:start (synced from mjewell/agent-config; edit it there, not here) -->\n'
BLOCK = re.compile(r'^<!-- agent-config:start[^\n]*\n(.*?)^<!-- agent-config:end sha256:([0-9a-f]{12}) -->\n?',
                   re.MULTILINE | re.DOTALL)


def digest(body):
    return hashlib.sha256(body.encode()).hexdigest()[:12]


def block(body):
    return f'{START}{body}<!-- agent-config:end sha256:{digest(body)} -->\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    repo = parser.parse_args().repo
    if not repo.is_dir():
        sys.exit(f'sync: {repo} is not a folder')

    claude_md = repo / 'CLAUDE.md'
    linked = claude_md.is_symlink() and os.readlink(claude_md) == 'AGENTS.md'
    if not linked and os.path.lexists(claude_md):
        sys.exit(f'sync: {claude_md} must be a symlink to AGENTS.md, so every agent reads the same rules. '
                 'Move its contents into AGENTS.md, delete it, then sync again.')

    body = (SHARED / 'instructions.md').read_text()
    agents_md = repo / 'AGENTS.md'
    if agents_md.exists():
        text = agents_md.read_text()
        match = BLOCK.search(text)
        if not match:
            sys.exit(f'sync: {agents_md} has no agent-config block. '
                     f'Add these two lines where the shared rules should go, then sync again:\n\n{block("")}')
        if digest(match.group(1)) != match.group(2):
            sys.exit(f'sync: {agents_md}: the agent-config block was edited since the last sync. '
                     'Move the change into agent-config or outside the block, revert the block, then sync again.')
        agents_md.write_text(text[:match.start()] + block(body) + text[match.end():])
    else:
        agents_md.write_text(block(body))
    if not linked:
        claude_md.symlink_to('AGENTS.md')


if __name__ == '__main__':
    main()
