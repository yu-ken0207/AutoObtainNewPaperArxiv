"""Write the papers as a Markdown digest."""


def _authors(names):
    if not names:
        return "unknown authors"
    return names[0] + (" et al." if len(names) > 1 else "")


def to_markdown(query, papers, abstracts, today):
    lines = [f"# arXiv: {query}", "", f"{len(papers)} papers, fetched {today.isoformat()}", ""]
    for i, (paper, abstract) in enumerate(zip(papers, abstracts), 1):
        dates = f"published {paper.published}"
        if paper.updated != paper.published:
            dates += f", updated {paper.updated}"
        lines += [
            f"## {i}. {paper.title}",
            "",
            f"{_authors(paper.authors)} · {dates} · {paper.url}",
            "",
            abstract,
            "",
        ]
    return "\n".join(lines)
