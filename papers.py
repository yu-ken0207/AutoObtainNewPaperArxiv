"""Fetch the newest papers for a query through the official arXiv API."""
from dataclasses import dataclass
from datetime import date

import arxiv

SORTS = {
    "submitted": arxiv.SortCriterion.SubmittedDate,
    "updated": arxiv.SortCriterion.LastUpdatedDate,
    "relevance": arxiv.SortCriterion.Relevance,
}


@dataclass
class Paper:
    title: str
    url: str
    authors: list[str]
    published: date
    updated: date
    abstract: str


def _one_line(text):
    return " ".join(text.split())


def from_result(result):
    return Paper(
        title=_one_line(result.title),
        url=result.entry_id.replace("http://", "https://", 1),
        authors=[a.name for a in result.authors],
        published=result.published.date(),
        updated=result.updated.date(),
        abstract=_one_line(result.summary),
    )


def fetch(query, max_results, sort="submitted"):
    search = arxiv.Search(query=query, max_results=max_results, sort_by=SORTS[sort])
    return [from_result(r) for r in arxiv.Client().results(search)]
