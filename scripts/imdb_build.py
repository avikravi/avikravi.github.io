"""Build imdb/data.json for the /imdb page from Avi's IMDb ratings export.

Reads imdb/ratings.csv (IMDb's "Export ratings" CSV) and imdb/watchlist.csv (IMDb's
watchlist export). Replace either with a fresh export to update the page. Writes
imdb/data.json: "titles" (rated) and "want" (watchlist, minus anything already rated).

Posters come from IMDb's public title-suggestion endpoint (no key needed). Posters already
in data.json are reused, so a run only fetches titles that are new or still missing one.
Streaming availability (US) comes from JustWatch's public GraphQL endpoint, the same data
behind justwatch.com: for each title, which services carry it and how (subscription, free,
rent/buy). It is refetched on every run, so the weekly scheduled run keeps it current.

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
import imdb_model
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "imdb", "ratings.csv")
WATCHLIST_PATH = os.path.join(ROOT, "imdb", "watchlist.csv")
SKIP_TYPES = {"Video Game", "Music Video", "Podcast Series", "Podcast Episode"}
DATA_PATH = os.path.join(ROOT, "imdb", "data.json")
SUGGEST_URL = "https://v2.sg.media-imdb.com/suggestion/t/{tid}.json"
POSTER_WIDTH = 400
JUSTWATCH_URL = "https://apis.justwatch.com/graphql"
JUSTWATCH_IMG = "https://images.justwatch.com"
JUSTWATCH_QUERY = """
query Search($country: Country!, $language: Language!, $first: Int!, $filter: TitleFilter!, $offerFilter: OfferFilter!) {
  popularTitles(country: $country, filter: $filter, first: $first, sortBy: POPULAR, sortRandomSeed: 0) {
    edges {
      node {
        objectType
        content(country: $country, language: $language) {
          title
          fullPath
          originalReleaseYear
          externalIds { imdbId }
          posterUrl(profile: S332, format: JPG)
        }
        offers(country: $country, platform: WEB, filter: $offerFilter) {
          monetizationType
          standardWebURL
          package { clearName technicalName }
        }
      }
    }
  }
}
"""
# JustWatch monetization types -> how the page labels them.
OFFER_KIND = {"FLATRATE": "sub", "FREE": "free", "ADS": "free", "FAST": "free", "RENT": "rent", "BUY": "buy"}

TYPE_GROUPS = {
    "Movie": "Movie",
    "TV Movie": "Movie",
    "Short": "Movie",
    "TV Series": "Series",
    "TV Mini Series": "Series",
    "TV Episode": "Series",
    "TV Special": "Special",
    "Video": "Movie",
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


def clean_service(name):
    """Tidy JustWatch's package names so one service shows under one name."""
    for suffix in (" Standard with Ads", " Basic with Ads", " with Ads", " Free"):
        if name.endswith(suffix) and not name.startswith("Pluto"):
            name = name[: -len(suffix)]
    # Add-on channels sold through another store are the same service (Apple TV via Amazon is still Apple TV).
    for suffix in (" Amazon Channel", " Apple TV Channel", " Apple TV channel", " Roku Premium Channel", " Roku Channel"):
        if name.endswith(suffix) and name != "The Roku Channel":
            name = name[: -len(suffix)]
    for prefix, base in (("Paramount Plus", "Paramount+"), ("Paramount+", "Paramount+"), ("Peacock", "Peacock"),
                         ("MGM Plus", "MGM+"), ("MGM+", "MGM+"), ("HBO Max", "HBO Max"), ("Starz", "Starz"),
                         ("Plex", "Plex"), ("AMC+", "AMC+"), ("AMC Plus", "AMC+")):
        if name.startswith(prefix):
            name = base
            break
    aliases = {
        "Amazon Prime Video": "Prime Video",
        "Apple TV Plus": "Apple TV",
        "Apple TV+": "Apple TV",
        "YouTube Premium": "YouTube Premium",
        "Netflix Kids": "Netflix",
        "Tubi TV": "Tubi",
        "The Roku Channel": "Roku Channel",
        "Pluto TV": "Pluto TV",
    }
    return aliases.get(name, name)


def justwatch_lookup(tid, title, year):
    """Return {"where": [[service, kind, url], ...], "buy": bool, "jw": path, "jwposter": url} or None."""
    body = json.dumps({
        "query": JUSTWATCH_QUERY,
        "variables": {
            "country": "US", "language": "en", "first": 6,
            "filter": {"searchQuery": title},
            "offerFilter": {"bestOnly": True},
        },
    }).encode("utf-8")
    req = urllib.request.Request(JUSTWATCH_URL, data=body, headers={
        "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    payload = None
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as err:
            if err.code != 429 or attempt == 5:
                raise
            wait = int(err.headers.get("Retry-After") or 0) or 15 * (attempt + 1)
            time.sleep(min(wait, 120))
    edges = (((payload.get("data") or {}).get("popularTitles") or {}).get("edges")) or []
    nodes = [edge["node"] for edge in edges if edge.get("node")]
    match = None
    for node in nodes:
        if ((node.get("content") or {}).get("externalIds") or {}).get("imdbId") == tid:
            match = node
            break
    if match is None:
        for node in nodes:
            content = node.get("content") or {}
            same_title = (content.get("title") or "").strip().lower() == title.strip().lower()
            near_year = year and content.get("originalReleaseYear") and abs(content["originalReleaseYear"] - year) <= 1
            if same_title and near_year:
                match = node
                break
    if match is None:
        return None
    where, seen, buy = [], set(), False
    for offer in match.get("offers") or []:
        kind = OFFER_KIND.get(offer.get("monetizationType"))
        if not kind:
            continue
        if kind in ("rent", "buy"):
            buy = True
            continue
        name = clean_service(((offer.get("package") or {}).get("clearName") or "").strip())
        if not name or (name, kind) in seen:
            continue
        seen.add((name, kind))
        # No deep links: they carry store catalog IDs, and the page links to JustWatch instead.
        where.append([name, kind])
    where.sort(key=lambda item: (item[1] != "sub", item[0]))
    content = match.get("content") or {}
    poster = content.get("posterUrl")
    return {
        "where": where,
        "buy": buy,
        "jw": content.get("fullPath"),
        "jwposter": JUSTWATCH_IMG + poster.replace("{profile}", "s332").replace("{format}", "jpg") if poster else None,
    }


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
    cache = {}
    for key in ("titles", "want"):
        for row in old.get(key, []):
            if row.get("poster"):
                cache[row["id"]] = row["poster"]
    return cache


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def make_entry(row, poster):
    kind = row["Title Type"].strip()
    genres = [genre.strip() for genre in row["Genres"].split(",") if genre.strip()]
    group = TYPE_GROUPS.get(kind, "Movie")
    if "Documentary" in genres and group in ("Movie", "Series"):
        group = "Doc"
    return {
        "id": row["Const"].strip(),
        "title": row["Title"].strip(),
        "type": kind,
        "group": group,
        "imdb": to_float(row["IMDb Rating"]),
        "votes": to_int(row["Num Votes"]),
        "runtime": to_int(row["Runtime (mins)"]),
        "year": to_int(row["Year"]),
        "genres": genres,
        "directors": [name.strip() for name in row["Directors"].split(",") if name.strip()],
        "poster": poster,
    }


def build(offline):
    rated_rows = read_csv(CSV_PATH)
    want_rows = read_csv(WATCHLIST_PATH)
    cache = load_existing()
    stats = {"lookups": 0, "missing": 0, "streaming": 0, "streaming_failed": 0, "unmatched": 0}
    flags = {"streaming": not offline and "--no-streaming" not in sys.argv[1:]}

    def add_streaming(entry):
        if not flags["streaming"]:
            return
        try:
            found = justwatch_lookup(entry["id"], entry["title"], entry["year"])
            stats["streaming"] += 1
            time.sleep(1.0)  # JustWatch rate-limits at about 100 quick calls
        except Exception as err:
            stats["streaming_failed"] += 1
            detail = ""
            if hasattr(err, "read") and stats["streaming_failed"] <= 2:
                detail = " " + err.read().decode("utf-8", "replace")[:300]
            print("streaming lookup failed for {}: {}{}".format(entry["id"], type(err).__name__, detail))
            if stats["streaming_failed"] >= 8 and stats["streaming"] == 0:
                print("JustWatch lookups are all failing; keeping last known availability")
                flags["streaming"] = False
            return
        if found is None:
            stats["unmatched"] += 1
            entry["where"] = []
            return
        entry["where"] = found["where"]
        entry["buy"] = found["buy"]
        entry["jw"] = found["jw"]
        if not entry.get("poster") and found["jwposter"]:
            entry["poster"] = found["jwposter"]

    def poster_for(tid):
        poster = cache.get(tid)
        if not poster and not offline:
            try:
                poster = fetch_poster(tid)
                stats["lookups"] += 1
                time.sleep(0.12)
            except Exception as err:  # keep going; the page has a placeholder
                print("poster lookup failed for {}: {}".format(tid, type(err).__name__))
        if poster:
            cache[tid] = poster
        else:
            stats["missing"] += 1
        return poster

    titles = []
    for row in rated_rows:
        entry = make_entry(row, poster_for(row["Const"].strip()))
        entry["rating"] = to_int(row["Your Rating"])
        entry["date"] = row["Date Rated"].strip()
        add_streaming(entry)
        titles.append(entry)
    titles.sort(key=lambda item: (item["date"], item["id"]), reverse=True)

    rated_ids = {item["id"] for item in titles}
    want = []
    for row in want_rows:
        tid = row["Const"].strip()
        if tid in rated_ids or row["Title Type"].strip() in SKIP_TYPES:
            continue
        entry = make_entry(row, poster_for(tid))
        entry["date"] = row["Created"].strip()
        entry["pos"] = to_int(row["Position"])
        add_streaming(entry)
        want.append(entry)

    streaming = flags["streaming"]
    if not streaming:
        # keep the last known availability when this run didn't look it up
        old = {}
        if os.path.exists(DATA_PATH):
            with open(DATA_PATH, encoding="utf-8") as handle:
                previous = json.load(handle)
            for key in ("titles", "want"):
                for row in previous.get(key, []):
                    old[row["id"]] = row
        for entry in titles + want:
            prev = old.get(entry["id"])
            if prev and "where" in prev:
                for field in ("where", "buy", "jw"):
                    if field in prev:
                        entry[field] = prev[field]
    streaming_checked = time.strftime("%Y-%m-%d") if streaming and stats["streaming"] else None
    if streaming_checked is None and os.path.exists(DATA_PATH):
        with open(DATA_PATH, encoding="utf-8") as handle:
            streaming_checked = json.load(handle).get("streaming_checked")
    model = imdb_model.apply(titles, want)
    data = {
        "count": len(titles),
        "streaming_checked": streaming_checked,
        "updated": max(item["date"] for item in titles),
        "titles": titles,
        "want": want,
        "model": model,
    }
    with open(DATA_PATH, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, separators=(",", ":"))
        handle.write("\n")
    print("wrote {} rated + {} watchlist titles: {} poster lookups, {} without a poster".format(
        len(titles), len(want), stats["lookups"], stats["missing"]))
    print("streaming: {} looked up, {} not found on JustWatch, {} failed".format(
        stats["streaming"], stats["unmatched"], stats["streaming_failed"]))


if __name__ == "__main__":
    build(offline="--offline" in sys.argv[1:])
