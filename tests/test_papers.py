import unittest
from datetime import date, datetime, timezone
from types import SimpleNamespace

from papers import from_result


def fake_result():
    return SimpleNamespace(
        title="Coverage-Aware Context\n  Construction for RAG",
        entry_id="http://arxiv.org/abs/2610.40314v1",
        authors=[SimpleNamespace(name="He Tu"), SimpleNamespace(name="A. Lee")],
        published=datetime(2026, 10, 29, 17, 0, tzinfo=timezone.utc),
        updated=datetime(2026, 10, 30, 9, 0, tzinfo=timezone.utc),
        summary="Long-form answers\nneed   wide context.",
    )


class FromResultTest(unittest.TestCase):
    def test_fields(self):
        paper = from_result(fake_result())
        self.assertEqual(paper.title, "Coverage-Aware Context Construction for RAG")
        self.assertEqual(paper.url, "https://arxiv.org/abs/2610.40314v1")
        self.assertEqual(paper.authors, ["He Tu", "A. Lee"])
        self.assertEqual(paper.published, date(2026, 10, 29))
        self.assertEqual(paper.updated, date(2026, 10, 30))
        self.assertEqual(paper.abstract, "Long-form answers need wide context.")


if __name__ == "__main__":
    unittest.main()
