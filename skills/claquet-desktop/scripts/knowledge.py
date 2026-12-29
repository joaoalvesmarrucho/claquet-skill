"""Search the bundled editor reference, or read one document by its exact ID."""
import argparse
import json
import sys
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1] / "references/editor.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("index")
    sub.add_parser("search").add_argument("words", nargs="+")
    sub.add_parser("read").add_argument("id")
    args = parser.parse_args()
    book = json.loads(BOOK.read_text(encoding="utf-8"))
    docs = book["entries"].copy()
    # These three guides ship beside the release snapshot. Never resolve a supplied ID as a path.
    for name in ("operating.md", "files.md", "pwst.md"):
        docs["references/" + name] = (BOOK.parent / name).read_text(encoding="utf-8")
    for topic in docs["references/editor-workflows.json"]["topics"]:
        docs["topics/" + topic["id"]] = topic
    if args.action == "index":
        print("Editor reference at", book["source_commit"])
        print("\n".join(docs))
    elif args.action == "read":
        if args.id not in docs:
            parser.error("Unknown reference. Use index or search to find its ID.")
        value = docs[args.id]
        print(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2))
    else:
        words = " ".join(args.words).casefold().split()
        matches = []
        for key, value in docs.items():
            if key.startswith("examples/") or key == "references/editor-workflows.json":
                continue
            raw = json.dumps(value, ensure_ascii=False).casefold()
            if all(word in key.casefold() or word in raw for word in words):
                score = sum(word in key.casefold() for word in words)
                matches.append((-score, key))
        print("\n".join(key for _, key in sorted(matches)) or "No matches. Try another term or use index.")


if __name__ == "__main__":
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
    main()
