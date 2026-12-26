#!/usr/bin/env python3
"""Semantic-search index over registry sources, per state shard.

Baseline shipped today: TF-IDF vectors (honestly labeled tfidf-v1), computed
stdlib-only, cosine search client-side. Embeddings upgrade path: if
sentence-transformers is installed (Actions), --embeddings generates real
vectors with all-MiniLM-L6-v2 (Apache-2.0, 384d) into the same shard format
(model field records which). No fake vectors, ever.
Also emits dedupe review queue: pairs with cosine >= threshold.
"""
import argparse, json, math, os, re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "site/data/national/sources")
OUT = os.path.join(ROOT, "site/data/search")
STOP = set("the and for of to in a an or with on by from at is are be this that".split())
def tokens(t): return [w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if w not in STOP and len(w) > 2]
def doc_text(e): return " ".join(str(e.get(k) or "") for k in ("name","category","domain","notes"))[:2000]

def tfidf(docs):
    df = Counter()
    tfs = []
    for d in docs:
        c = Counter(tokens(d)); tfs.append(c); df.update(c.keys())
    n = len(docs); vocab = {w: i for i, w in enumerate(sorted(df))}
    vecs = []
    for c in tfs:
        v = {}
        for w, cnt in c.items():
            idf = math.log((n + 1) / (df[w] + 1)) + 1
            v[vocab[w]] = round((1 + math.log(cnt)) * idf, 4)
        norm = math.sqrt(sum(x*x for x in v.values())) or 1
        vecs.append({str(k): round(x/norm, 4) for k, x in v.items()})
    return vocab, vecs

def cosine_sparse(a, b):
    if len(a) > len(b): a, b = b, a
    return sum(x * b.get(k, 0) for k, x in a.items())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--embeddings", action="store_true")
    ap.add_argument("--threshold", type=float, default=0.92)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    shards = {}
    for fn in sorted(os.listdir(SRC)):
        if fn.endswith(".json") and fn[:-5].isdigit():
            d = json.load(open(os.path.join(SRC, fn))); shards[d["state"]] = d["entries"]
    fed = json.load(open(os.path.join(SRC, "federal.json")))["entries"]
    supp = json.load(open(os.path.join(SRC, "supplemental.json")))["entries"]
    shards["FEDERAL"] = fed + supp
    model = "tfidf-v1"; embedder = None
    if args.embeddings:
        from sentence_transformers import SentenceTransformer  # optional, Actions only
        embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        model = "all-MiniLM-L6-v2"
    all_docs, dedupe = [], []
    for code, entries in shards.items():
        entries = [e for e in entries if e.get("url")]
        docs = [doc_text(e) for e in entries]
        if embedder:
            vecs = [[round(float(x), 4) for x in v] for v in embedder.encode(docs, normalize_embeddings=True)]
            vocab = None
        else:
            vocab, vecs = tfidf(docs)
        shard = {"schema": "icare.search-shard.v1", "jurisdiction_code": code, "model": model,
                 "vocab": vocab, "docs": [{"id": e["id"], "name": e.get("name"), "category": e["category"],
                 "url": e["url"], "level": e.get("verification_level")} for e in entries], "vectors": vecs}
        json.dump(shard, open(os.path.join(OUT, f"{code}.json"), "w"))
        for e, v in zip(entries, vecs): all_docs.append((e["id"], code, v))
    # dedupe within model space (sparse cosine for tfidf; dense dot for embeddings)
    for i in range(len(all_docs)):
        for j in range(i + 1, len(all_docs)):
            a, b = all_docs[i][2], all_docs[j][2]
            sim = cosine_sparse(a, b) if isinstance(a, dict) else sum(x*y for x, y in zip(a, b))
            if sim >= args.threshold:
                dedupe.append({"a": all_docs[i][0], "b": all_docs[j][0],
                               "jurisdictions": [all_docs[i][1], all_docs[j][1]],
                               "similarity": round(sim, 4), "action": "human_review_duplicate"})
    json.dump({"schema": "icare.dedupe-queue.v1", "model": model, "threshold": args.threshold,
               "pairs": dedupe}, open(os.path.join(OUT, "dedupe-queue.json"), "w"), indent=1)
    json.dump({"schema": "icare.search-index.v1", "model": model, "shards": sorted(shards),
               "docs": len(all_docs), "dedupe_pairs": len(dedupe)},
              open(os.path.join(OUT, "index.json"), "w"), indent=1)
    print(f"model={model} shards={len(shards)} docs={len(all_docs)} dedupe_pairs={len(dedupe)}")

if __name__ == "__main__":
    main()
