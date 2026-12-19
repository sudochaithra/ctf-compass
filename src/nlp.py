import re

import spacy
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer, TfidfVectorizer

_FENCE = re.compile(r"```.*?```", re.S)
_URL = re.compile(r"https?://\S+")
_CVE = re.compile(r"CVE-\d{4}-\d{4,7}", re.I)

# Words every writeup says; they make topic labels useless ("used, flag, found").
FILLER = {
    "used", "use", "using", "flag", "found", "find", "challenge", "got", "get", "took", "made",
    "opened", "checked", "showed", "ran", "tried", "just", "easy", "task", "solve", "solved",
    "recover", "recovered", "called", "short", "small", "produced", "valid", "revealed", "read", "program", "script", "wrote", "write", "turned", "gave", "need", "needed", "step", "steps",
}
STOP = sorted(ENGLISH_STOP_WORDS | FILLER)

TOOLS = [
    "burp suite", "burp", "ghidra", "pwntools", "gdb", "wireshark", "nmap", "sqlmap",
    "john the ripper", "hashcat", "cyberchef", "binwalk", "volatility", "radare2",
    "ffuf", "gobuster", "metasploit", "steghide", "exiftool", "autopsy", "sagemath",
    "angr", "z3", "ida", "ltrace", "strace", "upx", "ropgadget", "one_gadget", "foremost",
    "zsteg", "tshark", "regripper", "jwt_tool", "rsactftool", "pycryptodome",
]
TECHNIQUES = [
    "sql injection", "xss", "cross-site scripting", "ssrf", "lfi", "rce", "idor", "ssti", "xxe",
    "csrf", "nosql injection", "buffer overflow", "rop", "ret2libc", "format string",
    "heap overflow", "got overwrite", "rsa", "padding oracle", "xor", "frequency analysis",
    "steganography", "lsb", "path traversal", "deserialization", "jwt", "command injection",
    "privilege escalation", "memory forensics", "packet analysis", "reverse engineering",
    "symbolic execution", "anti-debugging", "obfuscation", "ecb", "cbc", "hash length extension",
    "disk forensics", "file carving", "diffie-hellman",
]


def clean(text):
    """Drop code fences and URLs, lowercase, keep word characters only."""
    text = _URL.sub(" ", _FENCE.sub(" ", text))
    return re.sub(r"[^a-z0-9\s_-]", " ", text.lower())


def augment(text, ents, weight=3):
    """Cleaned text + detected tools/techniques repeated `weight` times, so domain terms
    (ghidra, rop, padding_oracle...) outweigh generic prose when comparing writeups."""
    tokens = [e.replace(" ", "_") for e in ents["TOOL"] + ents["TECHNIQUE"]]
    return clean(text) + " " + " ".join(tokens * weight)


def fit_tfidf(docs):
    vec = TfidfVectorizer(stop_words=STOP, max_df=0.8, ngram_range=(1, 2), sublinear_tf=True)
    return vec, vec.fit_transform(docs)


def top_terms(vec, X, i, n=8):
    row = X[i].toarray().ravel()
    terms = vec.get_feature_names_out()
    return [terms[j] for j in row.argsort()[::-1][:n] if row[j] > 0]


def fit_lda(docs, k=6, seed=42):
    cv = CountVectorizer(stop_words=STOP, max_df=0.8, min_df=2)
    counts = cv.fit_transform(docs)
    lda = LatentDirichletAllocation(n_components=k, random_state=seed,
                                    learning_method="batch", max_iter=40)
    return lda, cv, lda.fit_transform(counts)


def topic_labels(lda, cv, n=3):
    terms = cv.get_feature_names_out()
    return [f"T{i + 1}: " + ", ".join(terms[j] for j in comp.argsort()[::-1][:n])
            for i, comp in enumerate(lda.components_)]


def build_ner():
    """Rule-based NER: spaCy EntityRuler with tool and technique gazetteers."""
    pipe = spacy.blank("en")
    ruler = pipe.add_pipe("entity_ruler", config={"phrase_matcher_attr": "LOWER"})
    ruler.add_patterns([{"label": "TOOL", "pattern": t} for t in TOOLS]
                       + [{"label": "TECHNIQUE", "pattern": t} for t in TECHNIQUES])
    return pipe


def extract_entities(pipe, text):
    found = {"TOOL": set(), "TECHNIQUE": set(), "CVE": {m.upper() for m in _CVE.findall(text)}}
    for ent in pipe(text).ents:
        if ent.label_ in found:
            found[ent.label_].add(ent.text.lower())
    return {k: sorted(v) for k, v in found.items()}
