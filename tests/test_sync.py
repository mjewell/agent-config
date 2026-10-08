import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'sync.py'

START = '<!-- agent-config:start (synced from mjewell/agent-config; edit it there, not here) -->\n'


class SyncCase(unittest.TestCase):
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

    def doc_set(self, name, files):
        for path, text in files.items():
            file = self.source / 'context' / name / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text)

    def sync(self, *args):
        return subprocess.run([sys.executable, str(self.source / 'sync.py'), str(self.repo), *args],
                              text=True, capture_output=True, timeout=20)


class SyncTests(SyncCase):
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


class DocSetTests(SyncCase):
    def setUp(self):
        super().setUp()
        self.share('Prefer small PRs.\n')
        self.doc_set('typescript', {
            'README.md': '---\nwhen: Editing `**/*.ts`\n---\nSee react.md for components.\n',
            'react.md': 'Use function components.\n',
        })
        self.doc_set('skills', {'README.md': '---\nwhen: Editing `**/SKILL.md`\n---\nKeep skills short.\n'})
        self.synced = self.repo / 'docs' / 'agents' / 'synced'

    def test_chosen_doc_sets_are_copied_in_and_listed_in_the_block(self):
        result = self.sync('--docs', 'typescript,skills')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.synced / 'typescript' / 'react.md').read_text(), 'Use function components.\n')
        self.assertEqual((self.synced / 'skills' / 'README.md').read_text(),
                         '---\nwhen: Editing `**/SKILL.md`\n---\nKeep skills short.\n')
        self.assertIn('## Synced context\n\n| When | Read |\n|---|---|\n'
                      '| Editing `**/SKILL.md` | `docs/agents/synced/skills/README.md` |\n'
                      '| Editing `**/*.ts` | `docs/agents/synced/typescript/README.md` |\n',
                      (self.repo / 'AGENTS.md').read_text())

    def test_resync_keeps_the_installed_doc_sets_and_updates_them(self):
        self.sync('--docs', 'skills')
        self.doc_set('skills', {'README.md': '---\nwhen: Editing `**/SKILL.md`\n---\nKeep skills shorter.\n'})

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.synced.iterdir()), ['skills'])
        self.assertIn('Keep skills shorter.', (self.synced / 'skills' / 'README.md').read_text())

    def test_doc_sets_left_out_of_the_choice_are_removed(self):
        self.sync('--docs', 'typescript,skills')

        result = self.sync('--docs', 'skills')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.synced.iterdir()), ['skills'])
        self.assertNotIn('typescript', (self.repo / 'AGENTS.md').read_text())

    def test_choosing_no_doc_sets_removes_the_table_and_the_folder(self):
        self.sync('--docs', 'skills')

        result = self.sync('--docs', '')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.synced.exists())
        self.assertEqual((self.repo / 'AGENTS.md').read_text(),
                         START + 'Prefer small PRs.\n<!-- agent-config:end sha256:d3e10247057e -->\n')

    def test_synced_doc_edited_in_the_repo_stops_the_sync_untouched(self):
        self.sync('--docs', 'skills')
        doc = self.synced / 'skills' / 'README.md'
        doc.write_text('Edited here.\n')
        before = (self.repo / 'AGENTS.md').read_text()

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('docs/agents/synced', result.stderr)
        self.assertEqual(doc.read_text(), 'Edited here.\n')
        self.assertEqual((self.repo / 'AGENTS.md').read_text(), before)

    def test_unknown_doc_set_stops_the_sync_and_names_the_available_ones(self):
        result = self.sync('--docs', 'python')

        self.assertEqual(result.returncode, 1)
        self.assertIn('python', result.stderr)
        self.assertIn('skills, typescript', result.stderr)
        self.assertFalse((self.repo / 'AGENTS.md').exists())

    def test_installed_doc_set_gone_from_agent_config_stops_the_resync(self):
        self.sync('--docs', 'skills')
        shutil.rmtree(self.source / 'context' / 'skills')

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('skills', result.stderr)
        self.assertTrue((self.synced / 'skills' / 'README.md').exists())

    def test_doc_set_without_a_when_line_stops_the_sync(self):
        self.doc_set('python', {'README.md': 'Use uv.\n'})

        result = self.sync('--docs', 'python')

        self.assertEqual(result.returncode, 1)
        self.assertIn('context/python/README.md', result.stderr)

    def test_list_shows_every_doc_set_and_marks_the_installed_ones(self):
        self.sync('--docs', 'skills')
        before = (self.repo / 'AGENTS.md').read_text()

        result = self.sync('--list')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout,
                         '[x] skills: Editing `**/SKILL.md`\n'
                         '[ ] typescript: Editing `**/*.ts`\n')
        self.assertEqual((self.repo / 'AGENTS.md').read_text(), before)


if __name__ == '__main__':
    unittest.main()
