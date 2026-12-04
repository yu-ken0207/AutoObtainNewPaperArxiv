"""Fetch the newest arXiv papers on a topic and translate their abstracts with a local model."""
import argparse
import sys
from datetime import date

import arxiv
import requests

import papers
import translate
from digest import to_markdown


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", help='arXiv search query, for example "RAG" or "cat:cs.RO"')
    p.add_argument("-n", "--max", type=int, default=10, help="number of papers (default: 10)")
    p.add_argument("--sort", choices=papers.SORTS, default="submitted",
                   help="newest submitted first (default), newest updated first, or most relevant first")
    p.add_argument("--to", default="Traditional Chinese (Taiwan)",
                   help='language to translate the abstracts into (default: "Traditional Chinese (Taiwan)")')
    p.add_argument("--model", default="gemma4:e4b", help="Ollama model that translates (default: gemma4:e4b)")
    p.add_argument("--ollama", default="http://localhost:11434", help="Ollama address (default: http://localhost:11434)")
    p.add_argument("--no-translate", action="store_true", help="keep the abstracts in English; Ollama is not needed")
    p.add_argument("-o", "--out", help="write the digest to this Markdown file instead of printing it")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    translator = None
    if not args.no_translate:
        translator = translate.Translator(args.model, args.to, args.ollama)
        try:
            translator.check()
        except translate.TranslationError as e:
            print(f"error: {e}\nTo skip translation, add --no-translate.", file=sys.stderr)
            return 1

    try:
        found = papers.fetch(args.query, args.max, args.sort)
    except (arxiv.ArxivError, requests.RequestException) as e:
        print(f"error: arXiv search failed ({e})", file=sys.stderr)
        return 1

    abstracts = []
    for i, paper in enumerate(found, 1):
        if translator is None:
            abstracts.append(paper.abstract)
            continue
        print(f"translating {i}/{len(found)}: {paper.title}", file=sys.stderr)
        try:
            abstracts.append(translator.translate(paper.abstract))
        except translate.TranslationError as e:
            print(f"  translation failed, keeping the English abstract ({e})", file=sys.stderr)
            abstracts.append(paper.abstract)

    text = to_markdown(args.query, found, abstracts, date.today())
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {len(found)} papers to {args.out}", file=sys.stderr)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
