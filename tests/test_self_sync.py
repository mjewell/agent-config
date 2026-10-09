import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SYNCED = Path('docs/agents/packs')


def synced_files(root):
    files = {Path('AGENTS.md'): (root / 'AGENTS.md').read_bytes()}
    files.update({p.relative_to(root): p.read_bytes() for p in (root / SYNCED).rglob('*') if p.is_file()})
    return files


class SelfSyncTests(unittest.TestCase):
    def test_agent_config_holds_a_current_sync_of_its_own_rules(self):
        temp = tempfile.TemporaryDirectory(prefix='agent-config-self-')
        self.addCleanup(temp.cleanup)
        # A copy of just what the sync reads and writes, so a stale repo isn't changed by the test.
        copy = Path(temp.name)
        (copy / '.git').mkdir()
        shutil.copy(REPO / 'AGENTS.md', copy / 'AGENTS.md')
        os.symlink('AGENTS.md', copy / 'CLAUDE.md')
        shutil.copytree(REPO / SYNCED, copy / SYNCED)
        # agent-config's own pack is synced from its working tree.
        shutil.copytree(REPO / 'context', copy / 'context')

        result = subprocess.run([sys.executable, str(REPO / 'sync.py'), str(copy)],
                                text=True, capture_output=True, timeout=20)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(synced_files(copy), synced_files(REPO),
                         'agent-config is out of date with its own shared rules: run ./sync.py . and commit the result')


if __name__ == '__main__':
    unittest.main()
