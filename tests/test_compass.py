import pandas as pd
import pytest

from src import nlp, recommend, store

ROWS = [
    ("web", "SQLi", "sql injection login bypass with sqlmap and burp suite dumped users table"),
    ("web", "JWT", "jwt token forged with burp suite to become admin on the web app"),
    ("web", "IDOR", "idor on invoices iterating ids in burp suite exposed customer data"),
    ("crypto", "RSA", "rsa small exponent cube root recovered plaintext with sagemath"),
    ("crypto", "XOR", "repeating key xor broken with frequency analysis and cyberchef"),
    ("crypto", "ECB", "aes in ecb mode leaked identical blocks and a secret suffix"),
    ("pwn", "BOF", "buffer overflow in gdb and ghidra with pwntools to overwrite return address"),
    ("pwn", "ROP", "rop chain built with pwntools to bypass nx and call win function"),
    ("pwn", "FMT", "format string leak in gdb then got overwrite with pwntools"),
]


@pytest.fixture
def corpus():
    df = pd.DataFrame(ROWS, columns=["category", "title", "text"])
    df["source"] = "test"
    docs = df["text"].map(nlp.clean).tolist()
    vec, X = nlp.fit_tfidf(docs)
    _, _, dt = nlp.fit_lda(docs, 2)
    return df, vec, X, dt


def test_recommend_excludes_solved_categories(corpus):
    df, vec, X, dt = corpus
    recs = recommend.recommend(df, X, vec, dt, ["web"], 3)
    assert not recs.empty and "web" not in set(recs["category"])


def test_scores_in_range_and_sorted(corpus):
    df, vec, X, dt = corpus
    s = recommend.recommend(df, X, vec, dt, ["crypto"], 4)["score"]
    assert s.between(0, 1).all() and s.is_monotonic_decreasing


def test_why_is_never_empty(corpus):
    df, vec, X, dt = corpus
    recs = recommend.recommend(df, X, vec, dt, ["web", "crypto"], 3)
    assert all(len(w) > 0 for w in recs["why"])


def test_all_or_nothing_solved_gives_empty(corpus):
    df, vec, X, dt = corpus
    assert recommend.recommend(df, X, vec, dt, [], 3).empty
    assert recommend.recommend(df, X, vec, dt, ["web", "crypto", "pwn"], 3).empty


def test_skill_gap_non_negative(corpus):
    df, _, _, dt = corpus
    gap = recommend.skill_gap(dt, df["category"].eq("web").to_numpy())
    assert (gap >= 0).all() and len(gap) == dt.shape[1]


def test_metrics_between_0_and_1(corpus):
    df, _, X, _ = corpus
    assert 0 <= recommend.neighbour_category_agreement(df, X) <= 1
    assert 0 <= recommend.precision_at_k(df, X, 2) <= 1


def test_ner_finds_tools_and_cves():
    ents = nlp.extract_entities(nlp.build_ner(), "Used Burp Suite and sqlmap against CVE-2021-44228 for SQL injection.")
    assert "burp suite" in ents["TOOL"] and "CVE-2021-44228" in ents["CVE"]
    assert "sql injection" in ents["TECHNIQUE"]


def test_clean_strips_code_and_urls():
    out = nlp.clean("Hello ```print('x')``` see https://example.com NOW")
    assert "print" not in out and "example" not in out and out.strip().startswith("hello")


def test_store_roundtrip_and_refresh(tmp_path):
    root, db = tmp_path / "w", str(tmp_path / "t.db")
    (root / "web").mkdir(parents=True)
    (root / "web" / "a.md").write_text("# A\n\nbody")
    store.ensure_fresh(root, db)
    assert list(store.read_all(db)["category"]) == ["web"]
    (root / "pwn").mkdir()
    (root / "pwn" / "b.md").write_text("# B\n\nbody")
    store.ensure_fresh(root, db)  # picks up the new file
    assert sorted(store.read_all(db)["category"]) == ["pwn", "web"]


def test_data_has_no_typo_categories():
    cats = {p.name for p in store.WRITEUPS.iterdir() if p.is_dir()}
    assert cats == {"web", "crypto", "pwn", "forensics", "reverse"}
