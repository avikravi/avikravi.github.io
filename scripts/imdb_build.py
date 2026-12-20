"""Build imdb/data.json for the /imdb page from Avi's IMDb ratings export.

Reads imdb/ratings.csv (IMDb's "Export ratings" CSV, replace it with a fresh export to
update the page) and writes imdb/data.json with one entry per rated title.

Posters come from IMDb's public title-suggestion endpoint (no key needed). Posters already
in data.json are reused, so a run only fetches titles that are new or still missing one.
Run with --offline to rebuild without any network calls (missing posters stay null and
the page shows a typographic placeholder instead).

Run by .github/workflows/imdb.yml whenever imdb/ratings.csv changes.
Local: python3 scripts/imdb_build.py [--offline]
"""

import csv
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "imdb", "ratings.csv")
DATA_PATH = os.path.join(ROOT, "imdb", "data.json")
SUGGEST_URL = "https://v2.sg.media-imdb.com/suggestion/t/{tid}.json"
POSTER_WIDTH = 400

TYPE_GROUPS = {
    "Movie": "Movie",
    "TV Movie": "Movie",
    "Short": "Movie",
    "TV Series": "Series",
    "TV Mini Series": "Series",
    "TV Episode": "Series",
    "TV Special": "Special",
}


def sized_poster(url):
    """Ask Amazon's image CDN for a ~400px-wide copy instead of the full-size original."""
    if not url or "._V1_" not in url:
        return url
    head = url.split("._V1_")[0]
    return "{}._V1_QL75_UX{}_.jpg".format(head, POSTER_WIDTH)


def fetch_poster(tid):
    req = urllib.request.Request(SUGGEST_URL.format(tid=tid), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    for item in payload.get("d", []):
        if item.get("id") == tid and item.get("i", {}).get("imageUrl"):
            return sized_poster(item["i"]["imageUrl"])
    return None


def to_int(text):
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def to_float(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def load_existing():
    if not os.path.exists(DATA_PATH):
        return {}
    with open(DATA_PATH, encoding="utf-8") as handle:
        old = json.load(handle)
    return {row["id"]: row.get("poster") for row in old.get("titles", [])}


def build(offline):
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    cached = load_existing()
    titles = []
    fetched = missing = 0
    for row in rows:
        tid = row["Const"].strip()
        poster = cached.get(tid)
        if not poster and not offline:
            try:
                poster = fetch_poster(tid)
                fetched += 1
                time.sleep(0.15)
            except Exception as err:  # keep going; the page has a placeholder
                print("poster lookup failed for {}: {}".format(tid, type(err).__name__))
        if not poster:
            missing += 1
        kind = row["Title Type"].strip()
        titles.append({
            "id": tid,
            "title": row["Title"].strip(),
            "rating": to_int(row["Your Rating"]),
            "date": row["Date Rated"].strip(),
            "type": kind,
            "group": TYPE_GROUPS.get(kind, "Movie"),
            "imdb": to_float(row["IMDb Rating"]),
            "votes": to_int(row["Num Votes"]),
            "runtime": to_int(row["Runtime (mins)"]),
            "year": to_int(row["Year"]),
            "genres": [genre.strip() for genre in row["Genres"].split(",") if genre.strip()],
            "directors": [name.strip() for name in row["Directors"].split(",") if name.strip()],
            "poster": poster,
        })
    titles.sort(key=lambda item: (item["date"], item["id"]), reverse=True)
    data = {"count": len(titles), "updated": max(item["date"] for item in titles), "titles": titles}
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    with open(DATA_PATH, "w", encoding="utf-8") as handle:
        handle.write(text)
    print("wrote {} titles: {} poster lookups, {} without a poster".format(len(titles), fetched, missing))


if __name__ == "__main__":
    build(offline="--offline" in sys.argv[1:])
