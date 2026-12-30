from pathlib import Path
import subprocess
import unittest

REPO = Path(__file__).resolve().parents[1]


class SelfSyncTests(unittest.TestCase):
    def test_agent_config_holds_a_current_sync_of_its_own_packs(self):
        # check fails, naming what's stale, if a sync would change AGENTS.md or context-packs/gen/, and writes nothing.
        result = subprocess.run([str(REPO / 'scripts' / 'context-packs'), '--dir', str(REPO), 'check'],
                                text=True, capture_output=True, timeout=60)

        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
