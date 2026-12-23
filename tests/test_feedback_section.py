"""The application-writing skills share one feedback section; keep the copies identical."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("academic-cv", "cover-letter", "motivation-letter", "recommendation-letter", "sop-writer")
HEADING = "## After the work: offer to improve this skill"


class FeedbackSectionTest(unittest.TestCase):
    def test_sections_match(self):
        sections = set()
        for name in NAMES:
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(text.count(HEADING), 1, name)
            sections.add(text.split(HEADING)[1].replace(f"skills/{name}/", "skills/NAME/"))
        self.assertEqual(len(sections), 1)


if __name__ == "__main__":
    unittest.main()
