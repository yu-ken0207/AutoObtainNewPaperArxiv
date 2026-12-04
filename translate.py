"""Translate abstracts with a model running in your own Ollama."""
import requests

PROMPT = "Translate the user's text into {lang}. Reply with the translation only, without notes."


class TranslationError(Exception):
    pass


class Translator:
    def __init__(self, model, lang, host="http://localhost:11434", timeout=300):
        self.model = model
        self.lang = lang
        self.host = host.rstrip("/")
        self.timeout = timeout

    def check(self):
        """Fail early, with what to do, if Ollama is not running or the model is not pulled."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=10)
            response.raise_for_status()
        except requests.RequestException as e:
            raise TranslationError(f"cannot reach Ollama at {self.host}; start it, or give its address with --ollama") from e
        names = {m["name"] for m in response.json().get("models", [])}
        if self.model not in names and f"{self.model}:latest" not in names:
            raise TranslationError(f"model {self.model} is not in Ollama; run: ollama pull {self.model}")

    def translate(self, text):
        body = {
            "model": self.model,
            "stream": False,
            "think": False,
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": PROMPT.format(lang=self.lang)},
                {"role": "user", "content": text},
            ],
        }
        try:
            response = requests.post(f"{self.host}/api/chat", json=body, timeout=self.timeout)
            response.raise_for_status()
            content = response.json()["message"]["content"]
        except (requests.RequestException, KeyError, ValueError) as e:
            raise TranslationError(str(e)) from e
        # Some models still write their reasoning first even with thinking turned off.
        return content.rsplit("</think>", 1)[-1].strip()
