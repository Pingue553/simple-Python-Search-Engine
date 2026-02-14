import json
import tempfile
from pathlib import Path


def find_words(entry):
    words = []  # list of (word, quantity) pairs for this url

    for word, quantity in entry["words"].items():
        words.append((word, quantity))

    return words


def make_reverse_index(data):
    reverse_index = {}  # word: list of (url, quantity)
    
    for entry in data:
        words = find_words(entry)
        url = entry["url"]

        for word, quantity in words:
            print("Current Word: ", word)
            if word not in reverse_index:
                reverse_index[word] = []

            reverse_index[word].append((url, quantity))

    return reverse_index


def dump_json(reverse_index2, base_dir):
    target = base_dir / "reverse_index.json"

    # Atomic write: write complete JSON to a temp file, then replace target.
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=base_dir, delete=False
    ) as tmp:
        json.dump(reverse_index2, tmp, indent=4, ensure_ascii=False)
        temp_path = Path(tmp.name)

    temp_path.replace(target)
    print(f"Reverse index dumped to {target}")


def main():
    base_dir = Path(__file__).resolve().parent

    with open(base_dir / "index.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    reverse_index = make_reverse_index(data)
    dump_json(reverse_index, base_dir)

    print("Done")


main()
