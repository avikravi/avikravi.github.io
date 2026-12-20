"""Sort IMDb exports dropped in imdb/inbox/ into imdb/ratings.csv and imdb/watchlist.csv.

IMDb names its export files however it likes, so each file is identified by its header:
a watchlist export has a "Position" column, a ratings export has "Your Rating" without it.
Zip files are opened and every CSV inside is checked. Sorted files are removed from the inbox.
Prints one line per file. Exits 0 when there was nothing to do.
"""
import csv
import io
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
INBOX = ROOT / "imdb" / "inbox"
TARGETS = {"ratings": ROOT / "imdb" / "ratings.csv", "watchlist": ROOT / "imdb" / "watchlist.csv"}


def kind_of(text):
    header = next(csv.reader(io.StringIO(text)), [])
    if "Const" not in header:
        return None
    if "Position" in header:
        return "watchlist"
    if "Your Rating" in header:
        return "ratings"
    return None


def csv_texts(path):
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                if name.lower().endswith(".csv"):
                    yield name, archive.read(name).decode("utf-8-sig")
    elif path.suffix.lower() == ".csv":
        yield path.name, path.read_text(encoding="utf-8-sig")


def main():
    if not INBOX.is_dir():
        return 0
    found = {}
    for path in sorted(INBOX.iterdir()):
        if path.name == "README.md" or not path.is_file():
            continue
        for name, text in csv_texts(path):
            kind = kind_of(text)
            rows = max(len(text.splitlines()) - 1, 0)
            if kind is None:
                print("skipped {}: not an IMDb ratings or watchlist export".format(name))
                continue
            found[kind] = text
            print("{} -> imdb/{}.csv ({} rows)".format(name, kind, rows))
        path.unlink()
    for kind, text in found.items():
        TARGETS[kind].write_text(text, encoding="utf-8", newline="")
    if not found:
        print("inbox: nothing to sort")
    return 0


if __name__ == "__main__":
    sys.exit(main())
