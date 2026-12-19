import html

import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.decomposition import TruncatedSVD

from src import nlp, recommend, store

MINT, TEAL, PINK, NAVY, PANEL = "#01FFC3", "#00B5B5", "#FF4D78", "#021F2B", "#06384A"

st.set_page_config(page_title="CTF Compass", page_icon="🧭", layout="wide")
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input {{ font-family: 'Montserrat', sans-serif !important; }}
.stApp {{ background: radial-gradient(circle at 85% 0%, #04546a 0%, {NAVY} 55%); }}
[data-testid="stSidebar"] {{ background: {NAVY}; border-right: 1px solid {TEAL}55; }}
.hero {{ padding: 8px 0 18px; }}
.hero small {{ letter-spacing: .35em; color: {TEAL}; font-weight: 600; }}
.hero h1 {{ margin: 4px 0; font-size: 3rem; font-weight: 800; color: {MINT}; }}
.hero p {{ color: #bfeee6; margin: 0; }}
.card {{ background: {PANEL}; border: 1px solid {TEAL}66; border-radius: 16px; padding: 14px 18px; margin-bottom: 12px; }}
.card h4 {{ margin: 0 0 6px; color: #fff; }}
.score {{ float: right; background: {PINK}; color: #fff; border-radius: 999px; padding: 2px 12px; font-weight: 700; font-size: .85rem; }}
.chip {{ display: inline-block; border-radius: 999px; padding: 2px 10px; margin: 2px 4px 2px 0; font-size: .78rem; font-weight: 600; }}
.chip.why {{ background: {MINT}; color: {NAVY}; }}
.chip.tool {{ border: 1px solid {MINT}; color: {MINT}; }}
.chip.tech {{ border: 1px solid {TEAL}; color: #7ff; }}
.chip.cve {{ border: 1px solid {PINK}; color: {PINK}; }}
.cat {{ color: {TEAL}; font-weight: 600; font-size: .85rem; }}
div[data-testid="stMetric"] {{ background: {PANEL}; border-radius: 14px; padding: 10px 14px; border: 1px solid {TEAL}55; }}
</style>
<div class="hero"><small>CAPTURE · LEARN · REPEAT</small><h1>🧭 CTF Compass</h1>
<p>Pick what you've solved. Get told what to practise next, and why.</p></div>
""", unsafe_allow_html=True)

fp = store.ensure_fresh()
if len(store.read_all()) < 10:
    st.warning("Need at least 10 writeups in data/writeups/<category>/*.md (see README).")
    st.stop()


@st.cache_resource
def build(k, fp):
    df = store.read_all()
    ner = nlp.build_ner()
    ents = [nlp.extract_entities(ner, t) for t in df["text"]]
    docs = [nlp.augment(t, e) for t, e in zip(df["text"], ents)]
    vec, X = nlp.fit_tfidf(docs)
    lda, cv, dt = nlp.fit_lda(docs, k)
    xy = TruncatedSVD(2, random_state=42).fit_transform(X)
    return df, vec, X, dt, nlp.topic_labels(lda, cv), ents, xy


def chips(items, cls):
    return "".join(f'<span class="chip {cls}">{html.escape(i)}</span>' for i in items) or "–"


def style(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      colorway=[MINT, PINK, TEAL, "#ffd166", "#9b8cff", "#7ff"], margin=dict(t=30, b=10))
    return fig


k = st.sidebar.slider("Number of topics (LDA)", 3, 8, 5)
df, vec, X, dt, labels, ents, xy = build(k, fp)
st.sidebar.caption(f"Corpus: {len(df)} sample writeups · {df['category'].nunique()} categories.")
solved = st.sidebar.multiselect("Categories you've solved", sorted(df["category"].unique()))
n = st.sidebar.slider("Recommendations", 3, 10, 5)
st.sidebar.metric("Nearest-neighbour agreement", f"{recommend.neighbour_category_agreement(df, X):.0%}",
                  help="Does a writeup's closest neighbour share its category?")
st.sidebar.metric("Precision@3 (leave-one-out)", f"{recommend.precision_at_k(df, X, 3):.0%}",
                  help="Share of a writeup's 3 nearest neighbours in its own category.")

left, right = st.columns(2)
with left:
    st.subheader("Topic map")
    plot = pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "title": df["title"], "category": df["category"],
                         "topic": [labels[i] for i in dt.argmax(axis=1)]})
    st.plotly_chart(style(px.scatter(plot, x="x", y="y", color="topic", symbol="category", hover_name="title")),
                    use_container_width=True)
with right:
    st.subheader("Skill gap")
    if solved:
        mask = df["category"].isin(solved).to_numpy()
        gap = recommend.skill_gap(dt, mask)
        st.plotly_chart(style(px.bar(x=labels, y=gap, labels={"x": "topic", "y": "gap vs. corpus"})),
                        use_container_width=True)
    else:
        st.info("Pick at least one solved category in the sidebar.")

if solved:
    st.subheader("Practise next")
    recs = recommend.recommend(df, X, vec, dt, solved, n)
    if recs.empty:
        st.info("Select some, but not all, categories to get recommendations.")
    for r in recs.itertuples():
        e = ents[r.idx]
        kind = "Shared with what you've solved" if r.shared else "Key ideas in this one"
        st.markdown(
            f'<div class="card"><span class="score">match {r.score:.2f}</span>'
            f'<h4>{html.escape(r.title)}</h4><span class="cat">{html.escape(r.category)}</span><br>'
            f'<b>Why this?</b> {kind}:<br>{chips(r.why, "why")}<br>'
            f'<b>Tools</b> {chips(e["TOOL"], "tool")}<br>'
            f'<b>Techniques</b> {chips(e["TECHNIQUE"], "tech")}<br>'
            f'<b>CVEs</b> {chips(e["CVE"], "cve")}'
            f'<br><small>{html.escape(r.source)}</small></div>', unsafe_allow_html=True)
