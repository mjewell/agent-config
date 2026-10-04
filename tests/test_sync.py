import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'sync.py'

START = '<!-- agent-config:start (synced from mjewell/agent-config; edit it there, not here) -->\n'


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='agent-config-test-')
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        # A throwaway agent-config checkout, so tests control the shared content.
        self.source = root / 'agent-config'
        (self.source / 'shared').mkdir(parents=True)
        shutil.copy(SCRIPT, self.source / 'sync.py')
        self.repo = root / 'repo'
        self.repo.mkdir()

    def share(self, instructions):
        (self.source / 'shared' / 'instructions.md').write_text(instructions)

    def sync(self):
        return subprocess.run([sys.executable, str(self.source / 'sync.py'), str(self.repo)],
                              text=True, capture_output=True, timeout=20)

    def test_fresh_repo_gets_agents_md_holding_the_shared_rules(self):
        self.share('Prefer small PRs.\n')

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.repo / 'AGENTS.md').read_text(),
                         START + 'Prefer small PRs.\n<!-- agent-config:end sha256:d3e10247057e -->\n')

    def test_fresh_repo_gets_claude_md_linked_to_agents_md(self):
        self.share('Prefer small PRs.\n')

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(os.readlink(self.repo / 'CLAUDE.md'), 'AGENTS.md')

    def test_resync_updates_the_shared_rules_and_keeps_the_repos_own_text(self):
        self.share('Prefer small PRs.\n')
        self.sync()
        agents_md = self.repo / 'AGENTS.md'
        agents_md.write_text('# Repo\n\n' + agents_md.read_text() + '\nUse pnpm.\n')
        self.share('Prefer small PRs.\nWrite tests first.\n')

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(agents_md.read_text(),
                         '# Repo\n\n' + START + 'Prefer small PRs.\nWrite tests first.\n'
                         '<!-- agent-config:end sha256:e9cecd87d052 -->\n\nUse pnpm.\n')

    def test_block_edited_in_the_repo_stops_the_sync_untouched(self):
        self.share('Prefer small PRs.\n')
        self.sync()
        agents_md = self.repo / 'AGENTS.md'
        edited = agents_md.read_text().replace('small PRs', 'tiny PRs')
        agents_md.write_text(edited)
        self.share('Prefer small PRs.\nWrite tests first.\n')

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('AGENTS.md', result.stderr)
        self.assertEqual(agents_md.read_text(), edited)

    def test_agents_md_without_a_block_stops_and_shows_the_lines_to_add(self):
        self.share('Prefer small PRs.\n')
        agents_md = self.repo / 'AGENTS.md'
        agents_md.write_text('# Repo\n')

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn(START + '<!-- agent-config:end sha256:e3b0c44298fc -->\n', result.stderr)
        self.assertEqual(agents_md.read_text(), '# Repo\n')

    def test_claude_md_that_is_not_the_link_stops_the_sync_untouched(self):
        self.share('Prefer small PRs.\n')
        (self.repo / 'CLAUDE.md').write_text('Old rules.\n')

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('CLAUDE.md', result.stderr)
        self.assertEqual(sorted(p.name for p in self.repo.iterdir()), ['CLAUDE.md'])

    def test_missing_repo_folder_stops_the_sync(self):
        self.share('Prefer small PRs.\n')
        missing = self.repo / 'not-a-repo'

        result = subprocess.run([sys.executable, str(self.source / 'sync.py'), str(missing)],
                                text=True, capture_output=True, timeout=20)

        self.assertEqual(result.returncode, 1)
        self.assertIn(f'sync: {missing} is not a folder', result.stderr)

    def test_pasted_empty_block_gets_filled(self):
        self.share('Prefer small PRs.\n')
        agents_md = self.repo / 'AGENTS.md'
        agents_md.write_text('# Repo\n\n' + START + '<!-- agent-config:end sha256:e3b0c44298fc -->\n')

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(agents_md.read_text(),
                         '# Repo\n\n' + START + 'Prefer small PRs.\n<!-- agent-config:end sha256:d3e10247057e -->\n')


if __name__ == '__main__':
    unittest.main()
