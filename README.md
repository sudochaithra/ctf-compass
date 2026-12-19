# ── ୨ৎ ── CTF COMPASS ── ୨ৎ ──

Solved a few CTF challenges and now wondering what's next? CTF Compass reads a stash of writeups, finds the hidden topics inside them, and points you at your next one with a "why this?" note.<br>Python · NLP (TF-IDF, LDA, rule-based NER) · Streamlit.

## ✦ʚ♡ɞ✦ DEMO

**Live app:** _add your Streamlit link here_ · ![screenshot](docs/screenshot.png)

## ✦ʚ♡ɞ✦ HOW IT WORKS

1. `store.py` loads `data/writeups/<category>/*.md` into SQLite (auto-refreshes when files change).
2. `nlp.py` cleans text, spots tools / techniques / CVEs (spaCy `EntityRuler`), and fits TF-IDF + LDA.
3. `recommend.py` blends topic similarity and term similarity, and explains every pick with shared key terms.

## ✦ʚ♡ɞ✦ INSTALLATION

```
git clone https://github.com/hello-chaithra/ctf-compass.git
cd ctf-compass
pip install -r requirements.txt
streamlit run app.py
```

**Docker:** `docker build -t ctf-compass . && docker run -p 8501:8501 ctf-compass`

## ✦ʚ♡ɞ✦ TESTS

```
pip install -r requirements-dev.txt
python -m pytest
```
Covers recommendations, metrics, NER, DB refresh, data sanity, and a headless run of the app. CI runs them on every push.

## ✦ʚ♡ɞ✦ HONEST LIMITS

* The bundled corpus is **30 hand-written sample writeups** (5 categories), not scraped data. Drop real `.md` writeups into `data/writeups/<category>/` and everything rebuilds.
* The sidebar shows leave-one-out neighbour agreement (~60%) and precision@3 (~54%). They're sanity checks, not proof: related categories (pwn / reverse) *should* overlap.
* Recommendations mean "similar to what you've solved", not "right difficulty".

## ✦ʚ♡ɞ✦ SKILLS
![topic modelling](https://img.shields.io/badge/Topic%20modelling-021F2B?style=flat-square&labelColor=021F2B&color=01FFC3)
![recommender systems](https://img.shields.io/badge/Recommender%20systems-021F2B?style=flat-square&color=00B5B5)
![explainable recs](https://img.shields.io/badge/Explainable%20recommendations-021F2B?style=flat-square&color=FF4D78)
![Python](https://img.shields.io/badge/Python-01FFC3?style=flat-square&logo=python&logoColor=021F2B)
![scikit-learn](https://img.shields.io/badge/scikit--learn-01FFC3?style=flat-square&logo=scikitlearn&logoColor=021F2B)
![spaCy](https://img.shields.io/badge/spaCy-01FFC3?style=flat-square&logo=spacy&logoColor=021F2B)
![SQLite](https://img.shields.io/badge/SQLite-01FFC3?style=flat-square&logo=sqlite&logoColor=021F2B)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4D78?style=flat-square&logo=streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-00B5B5?style=flat-square&logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-00B5B5?style=flat-square&logo=githubactions&logoColor=white)
