import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'sync.py'

START = '<!-- agent-config:start (synced from context/ in mjewell/agent-config; edit it there, not here) -->\n'


class SyncCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='agent-config-test-')
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        # A throwaway agent-config checkout, so tests control the shared content.
        self.source = root / 'agent-config'
        (self.source / 'context').mkdir(parents=True)
        shutil.copy(SCRIPT, self.source / 'sync.py')
        self.repo = root / 'repo'
        (self.repo / '.git').mkdir(parents=True)

    def share(self, instructions):
        (self.source / 'context' / 'agents.md').write_text(instructions)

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
        self.assertEqual(sorted(p.name for p in self.repo.iterdir()), ['.git', 'CLAUDE.md'])

    def test_missing_repo_folder_stops_the_sync(self):
        self.share('Prefer small PRs.\n')
        missing = self.repo / 'not-a-repo'

        result = subprocess.run([sys.executable, str(self.source / 'sync.py'), str(missing)],
                                text=True, capture_output=True, timeout=20)

        self.assertEqual(result.returncode, 1)
        self.assertIn(f'sync: {missing} is not a folder', result.stderr)

    def test_folder_that_is_not_a_repo_root_stops_the_sync_untouched(self):
        self.share('Prefer small PRs.\n')
        shutil.rmtree(self.repo / '.git')

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('not the root of a git repo', result.stderr)
        self.assertEqual(list(self.repo.iterdir()), [])

    def test_agents_md_with_two_blocks_stops_the_sync_untouched(self):
        self.share('Prefer small PRs.\n')
        self.sync()
        agents_md = self.repo / 'AGENTS.md'
        doubled = agents_md.read_text() * 2
        agents_md.write_text(doubled)

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('more than one agent-config block', result.stderr)
        self.assertEqual(agents_md.read_text(), doubled)

    def test_shared_rules_without_a_final_newline_still_resync(self):
        self.share('Prefer small PRs.')
        self.sync()

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.repo / 'AGENTS.md').read_text(),
                         START + 'Prefer small PRs.\n<!-- agent-config:end sha256:d3e10247057e -->\n')

    def test_agents_md_with_crlf_line_endings_stops_the_sync_untouched(self):
        self.share('Prefer small PRs.\n')
        agents_md = self.repo / 'AGENTS.md'
        crlf = ('# Repo\n\n' + START + '<!-- agent-config:end sha256:e3b0c44298fc -->\n').replace('\n', '\r\n')
        agents_md.write_bytes(crlf.encode())

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('CRLF', result.stderr)
        self.assertEqual(agents_md.read_bytes(), crlf.encode())

    def test_block_with_an_older_header_gets_the_current_one(self):
        self.share('Prefer small PRs.\n')
        agents_md = self.repo / 'AGENTS.md'
        agents_md.write_text('<!-- agent-config:start (an older header) -->\n'
                             '<!-- agent-config:end sha256:e3b0c44298fc -->\n')

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(agents_md.read_text(),
                         START + 'Prefer small PRs.\n<!-- agent-config:end sha256:d3e10247057e -->\n')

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
            'index.md': '---\nwhen: Editing `**/*.ts`\n---\nSee react.md for components.\n',
            'react.md': 'Use function components.\n',
        })
        self.doc_set('skills', {'index.md': '---\nwhen: Editing `**/SKILL.md`\n---\nKeep skills short.\n'})
        self.synced = self.repo / 'docs' / 'agents' / 'synced'

    def test_chosen_doc_sets_are_copied_in_and_listed_in_the_block(self):
        result = self.sync('--docs', 'typescript,skills')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.synced / 'typescript' / 'react.md').read_text(), 'Use function components.\n')
        self.assertEqual((self.synced / 'skills' / 'index.md').read_text(),
                         '---\nwhen: Editing `**/SKILL.md`\n---\nKeep skills short.\n')
        self.assertIn('## Synced context\n\n| When | Read |\n|---|---|\n'
                      '| Editing `**/SKILL.md` | `docs/agents/synced/skills/index.md` |\n'
                      '| Editing `**/*.ts` | `docs/agents/synced/typescript/index.md` |\n',
                      (self.repo / 'AGENTS.md').read_text())

    def test_resync_keeps_the_installed_doc_sets_and_updates_them(self):
        self.sync('--docs', 'skills')
        self.doc_set('skills', {'index.md': '---\nwhen: Editing `**/SKILL.md`\n---\nKeep skills shorter.\n'})

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.synced.iterdir()), ['skills'])
        self.assertIn('Keep skills shorter.', (self.synced / 'skills' / 'index.md').read_text())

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
        doc = self.synced / 'skills' / 'index.md'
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
        self.assertTrue((self.synced / 'skills' / 'index.md').exists())

    def test_doc_set_without_a_when_line_stops_the_sync(self):
        self.doc_set('python', {'index.md': 'Use uv.\n'})

        result = self.sync('--docs', 'python')

        self.assertEqual(result.returncode, 1)
        self.assertIn('context/python/index.md', result.stderr)

    def test_stray_file_in_the_synced_folder_stops_the_sync_and_names_it(self):
        self.sync('--docs', 'skills')
        (self.synced / '.DS_Store').write_text('')

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('docs/agents/synced/.DS_Store is not a doc set', result.stderr)
        self.assertTrue((self.synced / '.DS_Store').exists())

    def test_list_with_docs_is_rejected(self):
        result = self.sync('--list', '--docs', 'skills')

        self.assertEqual(result.returncode, 2)
        self.assertFalse((self.repo / 'AGENTS.md').exists())

    def test_list_shows_every_doc_set_and_marks_the_installed_ones(self):
        self.sync('--docs', 'skills')
        before = (self.repo / 'AGENTS.md').read_text()

        result = self.sync('--list')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout,
                         '[x] skills: Editing `**/SKILL.md`\n'
                         '[ ] typescript: Editing `**/*.ts`\n')
        self.assertEqual((self.repo / 'AGENTS.md').read_text(), before)



REQUIRED_START = "<!-- required-docs:start (generated by sync.py from each doc set's front matter) -->\n"
REQUIRED_END = '<!-- required-docs:end -->\n'
TESTING_ROW = '| Writing tests | `docs/agents/synced/testing/index.md` |\n'


class RequiredDocSetTests(SyncCase):
    def setUp(self):
        super().setUp()
        self.doc_set('testing', {'index.md': '---\nwhen: Writing tests\ntier: required\n---\nTest behavior.\n'})
        self.doc_set('typescript', {'index.md': '---\nwhen: Editing `**/*.ts`\n---\nUse unions.\n'})
        self.synced = self.repo / 'docs' / 'agents' / 'synced'

    def rules(self, rows):
        return 'Prefer small PRs.\n' + REQUIRED_START + '| When | Read |\n|---|---|\n' + rows + REQUIRED_END

    def test_required_sets_are_installed_without_being_chosen(self):
        self.share(self.rules(TESTING_ROW))

        result = self.sync()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.synced / 'testing' / 'index.md').read_text(),
                         '---\nwhen: Writing tests\ntier: required\n---\nTest behavior.\n')
        self.assertNotIn('## Synced context', (self.repo / 'AGENTS.md').read_text())

    def test_required_sets_stay_when_no_doc_sets_are_chosen(self):
        self.share(self.rules(TESTING_ROW))
        self.sync('--docs', 'typescript')

        result = self.sync('--docs', '')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.synced.iterdir()), ['testing'])

    def test_list_marks_the_required_sets(self):
        self.share(self.rules(TESTING_ROW))

        result = self.sync('--list')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout,
                         '[x] testing (required): Writing tests\n'
                         '[ ] typescript: Editing `**/*.ts`\n')

    def test_out_of_date_required_table_stops_the_sync(self):
        self.share(self.rules(''))

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('./sync.py .', result.stderr)
        self.assertFalse((self.repo / 'AGENTS.md').exists())

    def test_rules_with_no_place_for_the_required_table_stop_the_sync(self):
        self.share('Prefer small PRs.\n')

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('required-docs', result.stderr)
        self.assertFalse((self.repo / 'AGENTS.md').exists())

    def test_syncing_agent_config_itself_regenerates_the_required_table(self):
        self.share(self.rules(''))
        (self.source / '.git').mkdir()

        result = subprocess.run([sys.executable, str(self.source / 'sync.py'), str(self.source)],
                                text=True, capture_output=True, timeout=20)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.source / 'context' / 'agents.md').read_text(), self.rules(TESTING_ROW))
        self.assertIn(TESTING_ROW, (self.source / 'AGENTS.md').read_text())

    def test_unknown_tier_stops_the_sync(self):
        self.doc_set('python', {'index.md': '---\nwhen: Editing `**/*.py`\ntier: recommended\n---\n'})
        self.share(self.rules(TESTING_ROW))

        result = self.sync()

        self.assertEqual(result.returncode, 1)
        self.assertIn('context/python/index.md', result.stderr)
        self.assertFalse((self.repo / 'AGENTS.md').exists())


if __name__ == '__main__':
    unittest.main()
