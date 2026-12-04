import unittest
from unittest import mock

import requests

import translate
from translate import TranslationError, Translator


class FakeResponse:
    def __init__(self, data, status=200):
        self.data = data
        self.status = status

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(f"{self.status} error")

    def json(self):
        return self.data


class TranslateTest(unittest.TestCase):
    def setUp(self):
        self.translator = Translator("gemma4:e4b", "Traditional Chinese (Taiwan)", "http://ollama:11434/")

    def test_sends_text_and_returns_translation(self):
        reply = FakeResponse({"message": {"content": " 檢索增強生成。\n"}})
        with mock.patch.object(translate.requests, "post", return_value=reply) as post:
            self.assertEqual(self.translator.translate("Retrieval-augmented generation."), "檢索增強生成。")
        url, body = post.call_args.args[0], post.call_args.kwargs["json"]
        self.assertEqual(url, "http://ollama:11434/api/chat")
        self.assertEqual(body["model"], "gemma4:e4b")
        self.assertIs(body["think"], False)
        self.assertIn("Traditional Chinese (Taiwan)", body["messages"][0]["content"])
        self.assertEqual(body["messages"][1]["content"], "Retrieval-augmented generation.")

    def test_drops_reasoning_written_before_the_answer(self):
        reply = FakeResponse({"message": {"content": "Okay, let me think...\n</think>\n\n檢索增強生成。"}})
        with mock.patch.object(translate.requests, "post", return_value=reply):
            self.assertEqual(self.translator.translate("x"), "檢索增強生成。")

    def test_http_error_becomes_translation_error(self):
        with mock.patch.object(translate.requests, "post", return_value=FakeResponse({}, status=500)):
            with self.assertRaises(TranslationError):
                self.translator.translate("x")

    def test_check_passes_when_model_is_pulled(self):
        tags = FakeResponse({"models": [{"name": "gemma4:e4b"}]})
        with mock.patch.object(translate.requests, "get", return_value=tags):
            self.translator.check()

    def test_check_accepts_latest_tag(self):
        tags = FakeResponse({"models": [{"name": "llama3:latest"}]})
        with mock.patch.object(translate.requests, "get", return_value=tags):
            Translator("llama3", "Japanese").check()

    def test_check_says_which_model_to_pull(self):
        tags = FakeResponse({"models": [{"name": "qwen3:4b"}]})
        with mock.patch.object(translate.requests, "get", return_value=tags):
            with self.assertRaisesRegex(TranslationError, "ollama pull gemma4:e4b"):
                self.translator.check()

    def test_check_says_when_ollama_is_not_running(self):
        down = requests.ConnectionError("connection refused")
        with mock.patch.object(translate.requests, "get", side_effect=down):
            with self.assertRaisesRegex(TranslationError, "cannot reach Ollama at http://ollama:11434"):
                self.translator.check()


if __name__ == "__main__":
    unittest.main()
