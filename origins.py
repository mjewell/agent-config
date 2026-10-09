"""Fetch context packs from their git origins, through a cache of bare clones that every sync shares."""
import io
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile


def git(*args):
    result = subprocess.run(['git', *args], capture_output=True)
    if result.returncode != 0:
        sys.exit(f'sync: git {" ".join(args)} failed:\n{result.stderr.decode().strip()}')
    return result.stdout.decode().strip()


def clone(url):
    """The cached bare clone of url, cloning it the first time."""
    cache = Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'context-packs'
    folder = cache / re.sub(r'[^A-Za-z0-9._-]+', '_', url)
    if not folder.exists():
        cache.mkdir(parents=True, exist_ok=True)
        git('clone', '--quiet', '--bare', url, str(folder))
    return folder


def has(folder, ref):
    return subprocess.run(['git', '--git-dir', str(folder), 'cat-file', '-e', f'{ref}^{{commit}}'],
                          capture_output=True).returncode == 0


def latest(url):
    """The commit at the tip of url's default branch."""
    tip = git('ls-remote', url, 'HEAD').split()
    if not tip:
        sys.exit(f'sync: {url} has no default branch to update to.')
    return tip[0]


def extract(url, ref, path, into):
    """Write the folder at path in url, as of commit ref, into the folder into, and return where it landed."""
    folder = clone(url)
    if not has(folder, ref):
        git('--git-dir', str(folder), 'fetch', '--quiet', 'origin', '+refs/heads/*:refs/heads/*',
            '+refs/tags/*:refs/tags/*')
    if not has(folder, ref):
        sys.exit(f'sync: {url} has no commit {ref}. Pin the pack to a commit on one of its branches, then sync again.')
    archive = subprocess.run(['git', '--git-dir', str(folder), 'archive', '--format=tar', ref, '--', path or '.'],
                             capture_output=True)
    if archive.returncode != 0:
        sys.exit(f'sync: {url} has no folder {path} at {ref}:\n{archive.stderr.decode().strip()}')
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(into)
    return into / path
