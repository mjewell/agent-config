from pathlib import Path
import re
import unittest

REPO = Path(__file__).resolve().parents[1]


def unquoted_colons(skill_md):
    """The frontmatter lines whose value holds ": " outside quotes, which strict YAML parsers such as `npx skills` reject."""
    text = skill_md.read_text()
    match = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if not match:
        return ['no frontmatter']
    bad = []
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(': ')
        value = value.strip()
        if sep and ': ' in value and not (value[:1] in '"\'' and value[-1:] == value[:1]):
            bad.append(line)
    return bad


class SkillFrontmatterTests(unittest.TestCase):
    def test_every_skill_quotes_a_frontmatter_value_holding_a_colon(self):
        for skill_md in sorted(REPO.glob('skills/*/SKILL.md')):
            with self.subTest(skill=skill_md.parent.name):
                self.assertEqual(unquoted_colons(skill_md), [])


if __name__ == '__main__':
    unittest.main()
