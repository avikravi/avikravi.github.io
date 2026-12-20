"""Predict how Avi would rate the titles on his IMDb watchlist, from his own ratings.

Pure Python (no numpy), so the GitHub Action needs no extra installs.

Two models, blended:
  1. Ridge regression on title features: IMDb score, how popular it is (log of votes), type
     (movie / series / documentary / special), length, release decade and genres.
  2. Nearest neighbours: the 7 rated titles most like this one (shared genres, same type, similar
     IMDb score). Their "my rating minus IMDb" gap is added to this title's IMDb score.
The blend weight and the ridge penalty are picked by cross-validation, and every model is scored
against simple baselines with repeated 5-fold cross-validation, so the page can say honestly how
much better than "just use the IMDb score" it is.

Each watchlist title gets:
  pred  the predicted rating, 1-10, one decimal
  why   up to 3 short reasons in plain words
  like  the most similar title Avi rated 8 or higher: [title, rating]
"""
import math
import random

MIN_GENRE_COUNT = 4      # a genre needs this many rated titles to get its own weight
NEIGHBOURS = 7
FOLDS = 5
REPEATS = 8
PENALTIES = (3.0, 10.0, 30.0, 100.0, 300.0)
BLENDS = (0.0, 0.25, 0.5, 0.75, 1.0)  # share of the ridge model in the blend
GROUPS = ("Series", "Doc", "Special")  # Movie is the baseline


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else 0.0


# ---------- features ----------

class Featurizer:
    def __init__(self, rated):
        counts = {}
        for item in rated:
            for genre in item["genres"]:
                counts[genre] = counts.get(genre, 0) + 1
        # "Documentary" is what makes a title a Doc, so it would just duplicate the type feature
        self.genres = sorted(genre for genre, num in counts.items() if num >= MIN_GENRE_COUNT and genre != "Documentary")
        self.imdb_mean = mean(item["imdb"] for item in rated if item.get("imdb")) or 7.0
        self.names = (["IMDb score", "No IMDb score", "Popularity", "Length", "Release decade",
                       "IMDb score for docs", "IMDb score for series"]
                      + ["Type: " + grp for grp in GROUPS] + ["Genre: " + genre for genre in self.genres])

    def row(self, item):
        imdb = item.get("imdb")
        votes = item.get("votes") or 0
        runtime = item.get("runtime") or 0
        year = item.get("year") or 2015
        vals = [
            (imdb - self.imdb_mean) if imdb else 0.0,
            0.0 if imdb else 1.0,
            math.log10(votes + 10) - 4.0,
            min(runtime, 240) / 60.0 - 1.5,
            (year - 2010) / 10.0,
        ]
        centred = (imdb - self.imdb_mean) if imdb else 0.0
        vals += [centred if item.get("group") == "Doc" else 0.0, centred if item.get("group") == "Series" else 0.0]
        vals += [1.0 if item.get("group") == grp else 0.0 for grp in GROUPS]
        vals += [1.0 if genre in item["genres"] else 0.0 for genre in self.genres]
        return vals


# ---------- ridge regression ----------

def solve(matrix, rhs):
    """Gaussian elimination with partial pivoting. matrix is n x n, rhs length n."""
    size = len(rhs)
    aug = [list(matrix[idx]) + [rhs[idx]] for idx in range(size)]
    for col in range(size):
        piv = max(range(col, size), key=lambda rid: abs(aug[rid][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        lead = aug[col][col]
        if abs(lead) < 1e-12:
            continue
        for rid in range(size):
            if rid != col and aug[rid][col]:
                fac = aug[rid][col] / lead
                aug[rid] = [val - fac * top for val, top in zip(aug[rid], aug[col])]
    return [aug[idx][size] / aug[idx][idx] if abs(aug[idx][idx]) > 1e-12 else 0.0 for idx in range(size)]


class Ridge:
    def fit(self, rows, target, penalty):
        cols = len(rows[0])
        self.mu = [mean(row[col] for row in rows) for col in range(cols)]
        self.sd = []
        for col in range(cols):
            var = mean((row[col] - self.mu[col]) ** 2 for row in rows)
            self.sd.append(math.sqrt(var) if var > 1e-9 else 1.0)
        std = [[(row[col] - self.mu[col]) / self.sd[col] for col in range(cols)] for row in rows]
        self.bias = mean(target)
        resid = [val - self.bias for val in target]
        gram = [[sum(row[aaa] * row[bbb] for row in std) for bbb in range(cols)] for aaa in range(cols)]
        for col in range(cols):
            gram[col][col] += penalty
        rhs = [sum(row[col] * res for row, res in zip(std, resid)) for col in range(cols)]
        self.coef = solve(gram, rhs)
        return self

    def parts(self, row):
        """Each feature's contribution, in rating points, relative to an average title."""
        return [cof * (row[col] - self.mu[col]) / self.sd[col] for col, cof in enumerate(self.coef)]

    def predict(self, row):
        return self.bias + sum(self.parts(row))


# ---------- nearest neighbours ----------

def similarity(aaa, bbb):
    ga, gb = set(aaa["genres"]), set(bbb["genres"])
    jac = len(ga & gb) / len(ga | gb) if ga | gb else 0.0
    same = 1.0 if aaa.get("group") == bbb.get("group") else 0.0
    if aaa.get("imdb") and bbb.get("imdb"):
        close = max(0.0, 1.0 - abs(aaa["imdb"] - bbb["imdb"]) / 3.0)
    else:
        close = 0.3
    shared_dir = 1.0 if set(aaa.get("directors") or []) & set(bbb.get("directors") or []) else 0.0
    return 0.55 * jac + 0.2 * same + 0.15 * close + 0.1 * shared_dir


def neighbours(item, rated, count=NEIGHBOURS):
    scored = [(similarity(item, other), other) for other in rated if other["id"] != item["id"]]
    scored.sort(key=lambda pair: -pair[0])
    return scored[:count]


def knn_predict(item, rated, base_avg, gap_avg):
    near = neighbours(item, rated)
    weight = sum(sim for sim, _ in near) or 1.0
    gap = sum(sim * (other["rating"] - (other.get("imdb") or base_avg)) for sim, other in near) / weight
    # shrink toward my overall gap when the neighbours are only loosely similar
    trust = min(1.0, weight / (NEIGHBOURS * 0.6))
    gap = trust * gap + (1 - trust) * gap_avg
    return (item.get("imdb") or base_avg) + gap


# ---------- the full model ----------

def clip(val):
    return max(1.0, min(10.0, val))


class TasteModel:
    def fit(self, rated, penalty, blend):
        self.rated = rated
        self.feat = Featurizer(rated)
        self.base_avg = mean(item["rating"] for item in rated)
        # The ridge learns my gap from IMDb (my rating minus IMDb's), so a heavy penalty falls back to
        # "IMDb score plus my usual gap" instead of to a flat average.
        self.ridge = Ridge().fit([self.feat.row(item) for item in rated],
                                 [item["rating"] - self.anchor(item) for item in rated], penalty)
        self.gap_avg = mean(item["rating"] - item["imdb"] for item in rated if item.get("imdb"))
        self.blend = blend
        return self

    def anchor(self, item):
        return item.get("imdb") or self.base_avg

    def predict(self, item):
        ridge = self.anchor(item) + self.ridge.predict(self.feat.row(item))
        knn = knn_predict(item, self.rated, self.base_avg, self.gap_avg)
        return clip(self.blend * ridge + (1 - self.blend) * knn)


def old_heuristic(train):
    """The page's first version: IMDb + 0.6 x genre gap + 0.4 x type gap, gaps shrunk (k=3)."""
    rows = [item for item in train if item.get("imdb")]
    overall = mean(item["rating"] - item["imdb"] for item in rows)

    def shrunk(lst):
        return (sum(item["rating"] - item["imdb"] for item in lst) + 3 * overall) / (len(lst) + 3)
    by_genre, by_group = {}, {}
    for item in rows:
        for genre in item["genres"]:
            by_genre.setdefault(genre, []).append(item)
        by_group.setdefault(item["group"], []).append(item)
    gdelta = {key: shrunk(val) for key, val in by_genre.items()}
    tdelta = {key: shrunk(val) for key, val in by_group.items()}
    avg = mean(item["rating"] for item in train)

    def predict(item):
        gaps = [gdelta.get(genre, overall) for genre in item["genres"]]
        return clip((item.get("imdb") or avg) + 0.6 * (mean(gaps) if gaps else overall) + 0.4 * tdelta.get(item["group"], overall))
    return predict


def folds_of(items, seed):
    order = list(range(len(items)))
    random.Random(seed).shuffle(order)
    return [order[part::FOLDS] for part in range(FOLDS)]


def cross_validate(rated, make_predictor, seed_base=2000):
    """Repeated k-fold. Returns (mean absolute error, root mean squared error, predictions per repeat)."""
    abs_err, sq_err, runs = [], [], []
    for rep in range(REPEATS):
        preds = [None] * len(rated)
        for fold in folds_of(rated, seed_base + rep):
            held = set(fold)
            train = [item for idx, item in enumerate(rated) if idx not in held]
            predictor = make_predictor(train)
            for idx in fold:
                preds[idx] = predictor(rated[idx])
        for item, pred in zip(rated, preds):
            abs_err.append(abs(pred - item["rating"]))
            sq_err.append((pred - item["rating"]) ** 2)
        runs.append(preds)
    return mean(abs_err), math.sqrt(mean(sq_err)), runs


def spearman(xs, ys):
    def ranks(vals):
        order = sorted(range(len(vals)), key=lambda idx: vals[idx])
        out = [0.0] * len(vals)
        pos = 0
        while pos < len(order):
            end = pos
            while end + 1 < len(order) and vals[order[end + 1]] == vals[order[pos]]:
                end += 1
            for kkk in range(pos, end + 1):
                out[order[kkk]] = (pos + end) / 2.0
            pos = end + 1
        return out
    rx, ry = ranks(xs), ranks(ys)
    mx, my = mean(rx), mean(ry)
    num = sum((aaa - mx) * (bbb - my) for aaa, bbb in zip(rx, ry))
    den = math.sqrt(sum((aaa - mx) ** 2 for aaa in rx) * sum((bbb - my) ** 2 for bbb in ry))
    return num / den if den else 0.0


def top_quarter_hit_rate(rated, runs):
    """Of the titles a model ranks in its top 25%, the share Avi actually rated 8 or higher."""
    rates = []
    for preds in runs:
        order = sorted(range(len(rated)), key=lambda idx: -preds[idx])[: max(1, len(rated) // 4)]
        rates.append(mean(1.0 if rated[idx]["rating"] >= 8 else 0.0 for idx in order))
    return mean(rates)


def evaluate(rated):
    results = {}

    def add(name, label, make_predictor):
        mae, rmse, runs = cross_validate(rated, make_predictor)
        rho = mean(spearman(preds, [item["rating"] for item in rated]) for preds in runs)
        if name == "mean":
            rho = None  # a constant guess has no order to compare
        results[name] = {"label": label, "mae": round(mae, 3), "rmse": round(rmse, 3), "rank_corr": None if rho is None else round(rho, 3),
                         "top_hit": round(top_quarter_hit_rate(rated, runs), 3)}

    add("mean", "Guess my average every time", lambda train: (lambda item, avg=mean(t["rating"] for t in train): avg))

    def imdb_plus_gap(train):
        gap = mean(item["rating"] - item["imdb"] for item in train if item.get("imdb"))
        avg = mean(item["rating"] for item in train)
        return lambda item: clip((item.get("imdb") or avg) + gap)
    add("imdb", "IMDb score, shifted by my usual gap", imdb_plus_gap)
    add("old", "First version (genre and type gaps)", old_heuristic)

    best = None
    for penalty in PENALTIES:
        for blend in BLENDS:
            # tuned on different fold splits (seed 1000+) from the ones the scores below use (2000+)
            mae, rmse, _ = cross_validate(rated, lambda train, pen=penalty, bl=blend: TasteModel().fit(train, pen, bl).predict, 1000)
            if best is None or mae < best[0] - 1e-9:
                best = (mae, penalty, blend)
    _, penalty, blend = best
    add("ridge", "Ridge regression only", lambda train: TasteModel().fit(train, penalty, 1.0).predict)
    add("knn", "Nearest neighbours only", lambda train: TasteModel().fit(train, penalty, 0.0).predict)
    add("model", "Blended model (used on the page)", lambda train: TasteModel().fit(train, penalty, blend).predict)
    return results, penalty, blend


# ---------- explanations ----------

def reasons(model, item, limit=3):
    """The biggest pushes away from the IMDb score, in rating points, in plain words."""
    row = model.feat.row(item)
    pushes = [("Your usual gap from IMDb", model.blend * model.ridge.bias, 1.0)]
    pushes += [(name, model.blend * val, raw) for name, val, raw in zip(model.feat.names, model.ridge.parts(row), row)]
    knn_gap = knn_predict(item, model.rated, model.base_avg, model.gap_avg) - model.anchor(item)
    pushes.append(("Similar titles", (1 - model.blend) * knn_gap, 1.0))
    out = []
    for name, val, raw in sorted(pushes, key=lambda trip: -abs(trip[1])):
        if abs(val) < 0.05 or (name.startswith(("Genre:", "Type:")) and not raw):
            continue
        up = val > 0
        if name.startswith("Genre: "):
            text = "{}: you rate it {} than IMDb does".format(name[7:], "higher" if up else "lower")
        elif name.startswith("Type: "):
            kind = {"Series": "Series", "Doc": "Documentaries", "Special": "Specials"}[name[6:]]
            text = "{} land {} with you".format(kind, "better" if up else "worse")
        elif name.startswith("IMDb score for"):
            text = "IMDb tends to {} {} like this for you".format("underrate" if up else "overrate", name[15:])
        elif name == "Popularity":
            text = "Widely watched titles land well with you" if up else "Lesser-known titles land lower with you"
        elif name == "Length":
            text = "Its length suits you" if up else "Its length tends to drag for you"
        elif name == "Release decade":
            text = "Newer titles land better with you" if up else "Older titles land lower with you"
        elif name == "Similar titles":
            text = "Titles like this one, you rated {} than IMDb".format("higher" if up else "lower")
        elif name == "Your usual gap from IMDb":
            text = "You usually rate a bit {} than IMDb".format("higher" if up else "lower")
        else:
            continue
        out.append("{}{:.1f} {}".format("+" if up else "−", abs(val), text))
        if len(out) >= limit:
            break
    return out


def best_match(model, item):
    for sim, other in neighbours(item, model.rated, 20):
        if other["rating"] >= 8 and sim >= 0.45:
            return [other["title"], other["rating"]]
    return None


def apply(rated, want):
    """Fit on every rated title, fill pred/why/like on the watchlist, return the model summary."""
    rated = [item for item in rated if item.get("rating")]
    if len(rated) < 30:
        return None
    results, penalty, blend = evaluate(rated)
    model = TasteModel().fit(rated, penalty, blend)
    for item in want:
        item["pred"] = round(model.predict(item), 1)
        item["why"] = reasons(model, item)
        like = best_match(model, item)
        if like:
            item["like"] = like
        else:
            item.pop("like", None)
    weights = sorted(zip(model.feat.names, model.ridge.coef), key=lambda pair: -abs(pair[1]))
    return {
        "trained_on": len(rated),
        "penalty": penalty,
        "blend": blend,
        "features": len(model.feat.names),
        "folds": FOLDS,
        "repeats": REPEATS,
        "results": results,
        "top_weights": [[name, round(val, 2)] for name, val in weights[:10]],
    }


if __name__ == "__main__":
    import json
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "imdb/data.json"
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    summary = apply(data["titles"], data["want"])
    print(json.dumps(summary, indent=1))
