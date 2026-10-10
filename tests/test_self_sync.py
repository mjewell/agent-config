import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
# The folders agent-config's own packs read from: its shared rules and its project docs.
PACKS = [Path('context'), Path('docs/agents/project')]


class SelfSyncTests(unittest.TestCase):
    def test_agent_config_holds_a_current_sync_of_its_own_packs(self):
        temp = tempfile.TemporaryDirectory(prefix='agent-config-self-')
        self.addCleanup(temp.cleanup)
        # A copy of just what the sync reads and writes, so a stale repo isn't changed by the test.
        copy = Path(temp.name)
        (copy / '.git').mkdir()
        shutil.copy(REPO / 'AGENTS.md', copy / 'AGENTS.md')
        os.symlink('AGENTS.md', copy / 'CLAUDE.md')
        for folder in PACKS:
            shutil.copytree(REPO / folder, copy / folder)

        result = subprocess.run([str(REPO / 'context-packs'), '--dir', str(copy)],
                                text=True, capture_output=True, timeout=60)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((copy / 'AGENTS.md').read_text(), (REPO / 'AGENTS.md').read_text(),
                         "agent-config's AGENTS.md is out of date with its own packs: "
                         'run ./context-packs and commit the result')
        self.assertFalse((REPO / 'docs' / 'agents' / 'packs').exists(),
                         'agent-config installs only packs from this repo, which sync in place')


if __name__ == '__main__':
    unittest.main()
