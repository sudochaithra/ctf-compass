import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

COLS = ["idx", "title", "category", "score", "why", "shared", "source"]


def skill_gap(doc_topic, mask):
    """Topics the corpus covers that your solved set doesn't (>= 0)."""
    return np.clip(doc_topic.mean(axis=0) - doc_topic[mask].mean(axis=0), 0, None)


def recommend(df, X, vec, doc_topic, solved, n=5, alpha=0.5):
    """Rank unsolved writeups by a blend of topic similarity (LDA) and term similarity (TF-IDF).

    `why` = top terms shared with what you solved; if nothing is shared, the writeup's own
    top terms (shared=False) so the explanation is never empty.
    """
    mask = df["category"].isin(solved).to_numpy()
    if not mask.any() or mask.all():
        return pd.DataFrame(columns=COLS)
    cand = np.where(~mask)[0]
    topic_prof = doc_topic[mask].mean(axis=0).reshape(1, -1)
    prof_tfidf = np.asarray(X[mask].mean(axis=0)).reshape(1, -1)
    scores = (alpha * cosine_similarity(topic_prof, doc_topic[cand]).ravel()
              + (1 - alpha) * cosine_similarity(prof_tfidf, X[cand]).ravel())
    terms = vec.get_feature_names_out()
    rows = []
    for idx, s in sorted(zip(cand, scores), key=lambda p: -p[1])[:n]:
        row = X[idx].toarray().ravel()
        overlap = prof_tfidf.ravel() * row
        why = [terms[j] for j in overlap.argsort()[::-1][:5] if overlap[j] > 0]
        shared = bool(why)
        if not why:
            why = [terms[j] for j in row.argsort()[::-1][:5] if row[j] > 0]
        rows.append({"idx": int(idx), "title": df["title"].iloc[idx],
                     "category": df["category"].iloc[idx], "score": round(float(min(s, 1.0)), 3),
                     "why": why, "shared": shared, "source": df["source"].iloc[idx]})
    return pd.DataFrame(rows, columns=COLS)


def neighbour_category_agreement(df, X):
    """Sanity check: how often a writeup's nearest TF-IDF neighbour shares its category."""
    sim = cosine_similarity(X)
    np.fill_diagonal(sim, -1)
    cats = df["category"].to_numpy()
    return float((cats[sim.argmax(axis=1)] == cats).mean())


def precision_at_k(df, X, k=3):
    """Leave-one-out: of a writeup's k nearest neighbours, what share is in its category?"""
    sim = cosine_similarity(X)
    np.fill_diagonal(sim, -1)
    cats = df["category"].to_numpy()
    hits = [(cats[np.argsort(-sim[i])[:k]] == cats[i]).mean() for i in range(len(df))]
    return float(np.mean(hits))
