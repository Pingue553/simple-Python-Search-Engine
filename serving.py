import json
from collections import defaultdict
from pathlib import Path

MAX_RESULTS = 10


def getInput():
    return input("Search Term: ").split()


def getJSON():
    base_dir = Path(__file__).resolve().parent
    with open(base_dir / "reverse_index.json", "r") as file:
        return json.load(file)


def showResults(data, search_terms, max_results=MAX_RESULTS):
    # Normalize terms so accidental caps/spaces do not hurt recall.
    terms = [t.strip().lower() for t in search_terms if t.strip()]

    if not terms:
        print("Enter at least one search term.")
        return

    scores = defaultdict(int)
    matched_terms = []

    for term in terms:
        postings = data.get(term, [])
        if postings:
            matched_terms.append(term)
        for url, qty in postings:
            scores[url] += qty

    if not scores:
        print("No websites found")
        return

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    print(f"\nResults for: {' '.join(terms)}")
    print(f"Matched terms: {', '.join(matched_terms) if matched_terms else 'none'}")
    print(f"Showing top {min(max_results, len(ranked))} of {len(ranked)}\n")

    for i, (url, score) in enumerate(ranked[:max_results], start=1):
        print(f"{i:>2}. score={score:<4} {url}")


def main():
    print("Shitty Google")
    data = getJSON()
    print("phase 2")
    search_terms = getInput()
    print("phase 3")
    showResults(data, search_terms)

    print("Done")

main()
