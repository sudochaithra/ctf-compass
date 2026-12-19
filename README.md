# ── ୨ৎ ── CTF COMPASS ── ୨ৎ ──

Most CTF learners solve a few challenges and then wonder what to practise next. CTF Compass reads a stash of writeups, finds the hidden topics inside them, and recommends your next one with a "why this?" note.<br>Built with Python and NLP (TF-IDF, LDA, rule-based NER), served as a Streamlit app.

## ✦ʚ♡ɞ✦ ARCHITECTURE
```
ctf-compass/
├── app.py
├── src/
│   ├── store.py
│   ├── nlp.py
│   └── recommend.py
├── scripts/
│   └── seed_demo_data.py
├── data/
│   └── writeups/<category>/*.md
├── tests/
│   └── test_compass.py
├── Dockerfile
└── requirements.txt
```

## ✦ʚ♡ɞ✦ INSTALLATION

* **Local (any OS):** Python `3.9+`

```
git clone https://github.com/sudochaithra/ctf-compass.git
cd ctf-compass
pip install -r requirements.txt
python -m src.store
streamlit run app.py
```

* **Docker:**

```
docker build -t ctf-compass .
docker run -p 8501:8501 ctf-compass
```

## ✦ʚ♡ɞ✦ TESTS

```
python -m pytest
```

* `test_recommend_excludes_solved_categories`
* `test_scores_in_range`
* `test_ner_finds_tools_and_cves`
* `test_clean_strips_code_and_urls`

## ✦ʚ♡ɞ✦ SKILLS
![topic modelling](https://img.shields.io/badge/Topic%20modelling-462b30?style=flat-square)
![recommender systems](https://img.shields.io/badge/Recommender%20systems-462b30?style=flat-square)
![explainable recs](https://img.shields.io/badge/Explainable%20recommendations-462b30?style=flat-square)
![Python](https://img.shields.io/badge/Python-dae7a1?style=flat-square&logo=python&logoColor=462b30)
![scikit-learn](https://img.shields.io/badge/scikit--learn-dae7a1?style=flat-square&logo=scikitlearn&logoColor=462b30)
![spaCy](https://img.shields.io/badge/spaCy-dae7a1?style=flat-square&logo=spacy&logoColor=462b30)
![SQLite](https://img.shields.io/badge/SQLite-dae7a1?style=flat-square&logo=sqlite&logoColor=462b30)
![Streamlit](https://img.shields.io/badge/Streamlit-dae7a1?style=flat-square&logo=streamlit&logoColor=462b30)
![Plotly](https://img.shields.io/badge/Plotly-dae7a1?style=flat-square&logo=plotly&logoColor=462b30)
![Docker](https://img.shields.io/badge/Docker-39426d?style=flat-square&logo=docker&logoColor=white)
![Git](https://img.shields.io/badge/Git-39426d?style=flat-square&logo=git&logoColor=white)
