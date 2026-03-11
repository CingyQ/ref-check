#!/usr/bin/env python3
"""
CrossRef API lookup for reference verification.

Usage:
    python crossref_lookup.py --title "Paper Title" --author "Last Name"
    python crossref_lookup.py --doi "10.xxxx/xxxxx"
    python crossref_lookup.py --batch "references.json" --output "results.json"

Queries the CrossRef API (api.crossref.org) to verify bibliographic references.
Returns structured JSON with match confidence and metadata.
"""

import argparse
import json
import sys
import time
import urllib.request
import urllib.parse
import urllib.error


CROSSREF_API = "https://api.crossref.org"
USER_AGENT = "RefChecker/1.0 (mailto:refchecker@example.com)"
POLITE_DELAY = 0.5  # seconds between requests


def query_by_doi(doi: str) -> dict:
    """Look up a specific DOI and return its metadata."""
    url = f"{CROSSREF_API}/works/{urllib.parse.quote(doi, safe='')}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return _parse_work(data["message"], source="doi_lookup")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"found": False, "error": f"DOI not found: {doi}"}
        return {"found": False, "error": f"HTTP {e.code}: {e.reason}"}
    except Exception as e:
        return {"found": False, "error": str(e)}


def query_by_title_author(title: str, author: str = "", rows: int = 3) -> dict:
    """Search CrossRef by title and optional author, return best match with score."""
    params = {}
    # Use bibliographic query for combined search
    query_parts = []
    if title:
        query_parts.append(title)
    if author:
        query_parts.append(author)
    params["query.bibliographic"] = " ".join(query_parts)
    params["rows"] = str(rows)
    params["select"] = "DOI,title,author,container-title,published-print,published-online,type,volume,issue,page,score"

    url = f"{CROSSREF_API}/works?{urllib.parse.urlencode(params)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        items = data.get("message", {}).get("items", [])
        if not items:
            return {"found": False, "candidates": []}

        results = []
        for item in items:
            parsed = _parse_work(item, source="title_search")
            # Calculate a simple similarity score based on title match
            parsed["match_score"] = _title_similarity(title, parsed.get("title", ""))
            results.append(parsed)

        # Sort by match score descending
        results.sort(key=lambda x: x["match_score"], reverse=True)
        best = results[0]
        best["found"] = best["match_score"] >= 60
        best["candidates"] = results[1:] if len(results) > 1 else []
        return best

    except Exception as e:
        return {"found": False, "error": str(e)}


def _parse_work(item: dict, source: str) -> dict:
    """Parse a CrossRef work item into a clean dict."""
    # Extract authors
    authors = []
    for a in item.get("author", []):
        name_parts = []
        if a.get("given"):
            name_parts.append(a["given"])
        if a.get("family"):
            name_parts.append(a["family"])
        authors.append(" ".join(name_parts))

    # Extract year from published-print or published-online
    year = None
    for date_field in ["published-print", "published-online", "created"]:
        date_parts = item.get(date_field, {}).get("date-parts", [[]])
        if date_parts and date_parts[0] and date_parts[0][0]:
            year = date_parts[0][0]
            break

    # Extract title
    titles = item.get("title", [])
    title = titles[0] if titles else ""

    # Extract container (journal name)
    containers = item.get("container-title", [])
    container = containers[0] if containers else ""

    return {
        "found": True,
        "source": source,
        "title": title,
        "authors": authors,
        "year": year,
        "journal": container,
        "doi": item.get("DOI", ""),
        "type": item.get("type", ""),
        "volume": item.get("volume", ""),
        "issue": item.get("issue", ""),
        "page": item.get("page", ""),
        "crossref_score": item.get("score", 0),
    }


def _title_similarity(query: str, result: str) -> int:
    """Simple word-overlap similarity score (0-100)."""
    if not query or not result:
        return 0
    q_words = set(query.lower().split())
    r_words = set(result.lower().split())
    if not q_words:
        return 0
    overlap = q_words & r_words
    # Weighted: how much of the query is covered
    precision = len(overlap) / len(q_words) * 100
    return int(precision)


def batch_lookup(references: list) -> list:
    """Process a list of references, each with 'title', 'author', and optional 'doi'."""
    results = []
    for i, ref in enumerate(references):
        if i > 0:
            time.sleep(POLITE_DELAY)

        doi = ref.get("doi", "")
        title = ref.get("title", "")
        author = ref.get("author", "")

        result = {"index": ref.get("index", i), "input": ref}

        # Try DOI first if available
        if doi:
            doi_result = query_by_doi(doi)
            result["doi_lookup"] = doi_result
            if doi_result.get("found"):
                result["verified"] = True
                result["metadata"] = doi_result
                results.append(result)
                continue

        # Fall back to title/author search
        if title:
            search_result = query_by_title_author(title, author)
            result["title_search"] = search_result
            result["verified"] = search_result.get("found", False)
            result["metadata"] = search_result
        else:
            result["verified"] = False
            result["metadata"] = {"error": "No title or DOI provided"}

        results.append(result)

    return results


def main():
    parser = argparse.ArgumentParser(description="CrossRef reference lookup")
    parser.add_argument("--title", help="Reference title to search")
    parser.add_argument("--author", help="Author last name", default="")
    parser.add_argument("--doi", help="DOI to look up directly")
    parser.add_argument("--batch", help="JSON file with list of references")
    parser.add_argument("--output", help="Output JSON file (default: stdout)")
    args = parser.parse_args()

    if args.doi:
        result = query_by_doi(args.doi)
    elif args.batch:
        with open(args.batch, "r", encoding="utf-8") as f:
            refs = json.load(f)
        result = batch_lookup(refs)
    elif args.title:
        result = query_by_title_author(args.title, args.author)
    else:
        parser.print_help()
        sys.exit(1)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Results saved to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
