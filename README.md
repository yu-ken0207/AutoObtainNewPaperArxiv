# ArXiv Paper Fetcher

**English** | [繁體中文](README.zh-TW.md)

[![Tests](https://github.com/yu-ken0207/AutoObtainNewPaperArxiv/actions/workflows/test.yml/badge.svg)](https://github.com/yu-ken0207/AutoObtainNewPaperArxiv/actions/workflows/test.yml)

Fetches the newest arXiv papers on a topic through the official arXiv API and translates each abstract with a model running in your own [Ollama](https://ollama.com), so a day of new research can be skimmed in your own language. The result is a Markdown digest: title, first author, dates, link, and the translated abstract.

The abstracts are sent only to your own Ollama. No API key is needed.

![Fetching the two newest robotics papers and translating their abstracts into Traditional Chinese](docs/demo.gif)

<sub>Fetching the two newest robotics papers and translating them with gemma4:e4b. The wait for the model is shortened.</sub>

## Install

Python 3.11 or later, and Ollama with a model that can translate:

```bash
pip install -r requirements.txt
ollama pull gemma4:e4b
```

## Usage

```bash
python main.py "cat:cs.RO"                      # the 10 newest robotics papers, printed
python main.py "RAG" -n 20 -o rag.md            # 20 papers into a Markdown file
python main.py "cat:cs.CL" --to Japanese        # another language
python main.py "cat:cs.CV" --no-translate       # English only; Ollama is not needed
```

The query uses the [arXiv API search syntax](https://info.arxiv.org/help/api/user-manual.html#query_details): `cat:cs.RO` is a whole category, `ti:diffusion` searches titles, `au:Hinton` authors, and `AND` / `OR` combine them.

Sample output (`python main.py "cat:cs.RO" -n 3`, run on 2026-12-04, abstracts shortened):

```markdown
# arXiv: cat:cs.RO

3 papers, fetched 2026-12-04

## 1. LoopDrive: Compact End-to-End Autonomous Driving with Selectively Looped Transformers

Haodi Weng et al. · published 2026-12-03 · https://arxiv.org/abs/2612.06316v1

端到端的自動駕駛越來越依賴 Transformer 架構，但其不斷增長的參數數量和推論成本仍然是實時部署的主要障礙。…

## 2. Introspective Features for Failure Prediction in Vision-Language-Action Models

Ziyao Shangguan et al. · published 2026-12-03 · https://arxiv.org/abs/2612.06308v1

現有的視覺-語言-動作模型（VLAs）的失敗預測方法，依賴於從策略輸入、輸出和潛在表徵中獲取的資訊。…
```

With gemma4:e4b on a GPU, those three abstracts took about 17 seconds in all. A larger model translates better and more slowly.

## Options

| Option | Default | |
|---|---|---|
| `query` | (required) | arXiv search query |
| `-n`, `--max` | `10` | number of papers |
| `--sort` | `submitted` | `submitted` (newest first), `updated` (newest update first), or `relevance` |
| `--to` | `Traditional Chinese (Taiwan)` | language to translate into, written the way you would ask a person |
| `--model` | `gemma4:e4b` | Ollama model that translates |
| `--ollama` | `http://localhost:11434` | Ollama address, for Ollama on another computer |
| `--no-translate` | | keep the abstracts in English |
| `-o`, `--out` | | write the digest to a file instead of printing it |

If one abstract cannot be translated (for example the model times out), it stays in English and the rest go on. If Ollama is not running or the model is not pulled, the program stops before searching and says what to do.

## Files

- `main.py`: command line
- `papers.py`: arXiv search
- `translate.py`: translation through Ollama
- `digest.py`: the Markdown digest
- `tests/`: unit tests, `PYTHONPATH=. python -m unittest discover -s tests`

## License

Apache-2.0, see [LICENSE](LICENSE).
