"""
Usage:
    python scripts/batch_index.py path/to/folder/*.txt
Adds all .txt files as items (source_type=text).
"""
import sys, glob, os, pathlib
from utils.storage import add_item

def main(pattern):
    for p in glob.glob(pattern):
        text = pathlib.Path(p).read_text(encoding="utf-8", errors="ignore")
        title = os.path.basename(p)
        add_item({
            "title": title,
            "text": text,
            "lang": "unknown",
            "source_type": "text",
            "file_path": p,
            "rights": "All rights reserved",
            "contributor": "",
            "restricted": 0
        })
        print("Indexed:", p)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
