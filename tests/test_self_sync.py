import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
# The folders the sync reads and writes: the shared packs, and context-packs/, holding agent-config's own docs, its
# import pack for packs/core, and the indexes the sync generates in context-packs/gen/.
PACKS = [Path('packs'), Path('context-packs')]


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
            if (REPO / folder).exists():
                shutil.copytree(REPO / folder, copy / folder)

        result = subprocess.run([str(REPO / 'bin' / 'context-packs'), '--dir', str(copy)],
                                text=True, capture_output=True, timeout=60)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((copy / 'AGENTS.md').read_text(), (REPO / 'AGENTS.md').read_text(),
                         "agent-config's AGENTS.md is out of date with its own packs: "
                         'run bin/context-packs and commit the result')
        generated = sorted(p.relative_to(copy).as_posix() for p in (copy / 'context-packs' / 'gen').rglob('*'))
        self.assertEqual(generated, sorted(p.relative_to(REPO).as_posix()
                                           for p in (REPO / 'context-packs' / 'gen').rglob('*')),
                         "agent-config's generated indexes are out of date: run bin/context-packs and commit the result")


if __name__ == '__main__':
    unittest.main()
