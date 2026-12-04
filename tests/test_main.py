import contextlib
import io
import os
import tempfile
import unittest
from datetime import date
from unittest import mock

import requests

import main
import papers
import translate
from digest import to_markdown
from papers import Paper


def paper(title, authors=("He Tu",), published=date(2026, 10, 29), updated=None):
    return Paper(
        title=title,
        url="https://arxiv.org/abs/2610.40314v1",
        authors=list(authors),
        published=published,
        updated=updated or published,
        abstract=f"Abstract of {title}.",
    )


class FakeTranslator:
    def __init__(self, model, lang, host):
        pass

    def check(self):
        pass

    def translate(self, text):
        if "broken" in text:
            raise translate.TranslationError("timed out")
        return f"[譯] {text}"


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main.main(argv)
    return code, out.getvalue(), err.getvalue()


class DigestTest(unittest.TestCase):
    def test_markdown(self):
        found = [paper("First", authors=("He Tu", "A. Lee")), paper("Second", updated=date(2026, 11, 2))]
        text = to_markdown("RAG", found, ["中文摘要一", "中文摘要二"], date(2026, 12, 4))
        self.assertTrue(text.startswith("# arXiv: RAG\n\n2 papers, fetched 2026-12-04\n"))
        self.assertIn("## 1. First\n\nHe Tu et al. · published 2026-10-29 · https://arxiv.org/abs/2610.40314v1\n\n中文摘要一", text)
        self.assertIn("He Tu · published 2026-10-29, updated 2026-11-02 ·", text)


class MainTest(unittest.TestCase):
    def test_translates_and_prints(self):
        found = [paper("First"), paper("Second")]
        with mock.patch.object(papers, "fetch", return_value=found) as fetch, \
                mock.patch.object(translate, "Translator", FakeTranslator):
            code, out, err = run(["cat:cs.RO", "-n", "2"])
        self.assertEqual(code, 0)
        fetch.assert_called_once_with("cat:cs.RO", 2, "submitted")
        self.assertIn("[譯] Abstract of First.", out)
        self.assertIn("translating 2/2: Second", err)

    def test_keeps_english_when_one_translation_fails(self):
        found = [paper("broken one"), paper("Fine")]
        with mock.patch.object(papers, "fetch", return_value=found), \
                mock.patch.object(translate, "Translator", FakeTranslator):
            code, out, err = run(["RAG"])
        self.assertEqual(code, 0)
        self.assertIn("Abstract of broken one.", out)
        self.assertIn("[譯] Abstract of Fine.", out)
        self.assertIn("translation failed, keeping the English abstract (timed out)", err)

    def test_no_translate_writes_file_without_ollama(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "digest.md")
            with mock.patch.object(papers, "fetch", return_value=[paper("First")]), \
                    mock.patch.object(translate, "Translator", side_effect=AssertionError("Ollama used")):
                code, out, err = run(["RAG", "--no-translate", "-o", path])
            with open(path, encoding="utf-8") as f:
                text = f.read()
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertIn("Abstract of First.", text)
        self.assertIn(f"wrote 1 papers to {path}", err)

    def test_stops_before_searching_when_ollama_is_missing(self):
        class Down(FakeTranslator):
            def check(self):
                raise translate.TranslationError("cannot reach Ollama at http://localhost:11434")

        with mock.patch.object(papers, "fetch") as fetch, mock.patch.object(translate, "Translator", Down):
            code, out, err = run(["RAG"])
        self.assertEqual(code, 1)
        fetch.assert_not_called()
        self.assertIn("cannot reach Ollama", err)
        self.assertIn("--no-translate", err)

    def test_reports_arxiv_failure(self):
        with mock.patch.object(papers, "fetch", side_effect=requests.ConnectionError("offline")):
            code, out, err = run(["RAG", "--no-translate"])
        self.assertEqual(code, 1)
        self.assertIn("arXiv search failed (offline)", err)


if __name__ == "__main__":
    unittest.main()
