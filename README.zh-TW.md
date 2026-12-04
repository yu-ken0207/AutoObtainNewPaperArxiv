# ArXiv Paper Fetcher

[English](README.md) | **繁體中文**

[![Tests](https://github.com/yu-ken0207/AutoObtainNewPaperArxiv/actions/workflows/test.yml/badge.svg)](https://github.com/yu-ken0207/AutoObtainNewPaperArxiv/actions/workflows/test.yml)

用 arXiv 官方 API 抓某個主題最新的論文，再用你自己電腦上 [Ollama](https://ollama.com) 跑的模型翻譯摘要，一天的新研究可以用中文很快掃過。結果是一份 Markdown 摘要：標題、第一作者、日期、連結、翻好的摘要。

摘要只會送到你自己的 Ollama，也不需要申請 API 金鑰。

![抓最新兩篇機器人論文，把摘要翻成繁體中文](docs/demo.gif)

<sub>抓最新兩篇機器人論文，用 gemma4:e4b 翻譯；等模型的時間有縮短。</sub>

## 安裝

需要 Python 3.11 以上，以及裝了能翻譯的模型的 Ollama：

```bash
pip install -r requirements.txt
ollama pull gemma4:e4b
```

## 使用

```bash
python main.py "cat:cs.RO"                      # 最新 10 篇機器人論文，印在畫面上
python main.py "RAG" -n 20 -o rag.md            # 20 篇，存成 Markdown 檔
python main.py "cat:cs.CL" --to Japanese        # 翻成別的語言
python main.py "cat:cs.CV" --no-translate       # 只要英文，不需要 Ollama
```

查詢字串照 [arXiv API 的搜尋語法](https://info.arxiv.org/help/api/user-manual.html#query_details)：`cat:cs.RO` 是整個分類，`ti:diffusion` 搜標題，`au:Hinton` 搜作者，可以用 `AND`／`OR` 組合。

輸出範例（`python main.py "cat:cs.RO" -n 3`，2026-12-04 執行，摘要只留開頭）：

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

用 GPU 跑 gemma4:e4b，這三篇摘要總共約 17 秒。大一點的模型翻得比較好，但比較慢。

## 參數

| 參數 | 預設 | |
|---|---|---|
| `query` | （必填） | arXiv 查詢字串 |
| `-n`、`--max` | `10` | 篇數 |
| `--sort` | `submitted` | `submitted`（投稿日期新到舊）、`updated`（更新日期新到舊）或 `relevance`（最相關） |
| `--to` | `Traditional Chinese (Taiwan)` | 要翻成的語言，用跟人說話的方式寫就可以 |
| `--model` | `gemma4:e4b` | 負責翻譯的 Ollama 模型 |
| `--ollama` | `http://localhost:11434` | Ollama 的位址，Ollama 在別台電腦時用 |
| `--no-translate` | | 摘要維持英文 |
| `-o`、`--out` | | 存成檔案，不印在畫面上 |

有一篇翻不出來（例如模型逾時）時，那篇維持英文，其他照常翻。Ollama 沒開或模型還沒下載時，程式會在搜尋前就停下來，告訴你要怎麼做。

## 檔案

- `main.py`：命令列
- `papers.py`：arXiv 搜尋
- `translate.py`：透過 Ollama 翻譯
- `digest.py`：產生 Markdown 摘要
- `tests/`：單元測試，`PYTHONPATH=. python -m unittest discover -s tests`

## 授權

Apache-2.0，見 [LICENSE](LICENSE)。
