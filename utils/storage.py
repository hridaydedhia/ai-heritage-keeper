import os
import sqlite3
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

try:
    import faiss  # type: ignore
except Exception:
    faiss = None

DB_PATH = os.getenv("AHK_DB", "storage/db.sqlite")
INDEX_PATH = os.getenv("AHK_INDEX", "storage/index.faiss")
EMBED_DIM = int(os.getenv("AHK_EMBED_DIM", "384"))  # all-MiniLM-L6-v2

os.makedirs("storage", exist_ok=True)

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        text TEXT,
        lang TEXT,
        source_type TEXT,   -- audio, text, image
        file_path TEXT,
        rights TEXT,
        contributor TEXT,
        restricted INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    return conn

def init_faiss(d: int = EMBED_DIM):
    if faiss is None:
        return None
    if os.path.exists(INDEX_PATH):
        return faiss.read_index(INDEX_PATH)
    index = faiss.IndexFlatIP(d)
    faiss.write_index(index, INDEX_PATH)
    return index

def load_faiss():
    if faiss is None:
        return None
    if os.path.exists(INDEX_PATH):
        return faiss.read_index(INDEX_PATH)
    return init_faiss()

def save_faiss(index):
    if faiss is None:
        return
    faiss.write_index(index, INDEX_PATH)

def add_item(meta: Dict[str, Any]) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""INSERT INTO items (title, text, lang, source_type, file_path, rights, contributor, restricted)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (meta.get("title"), meta.get("text"), meta.get("lang"),
                 meta.get("source_type"), meta.get("file_path"),
                 meta.get("rights"), meta.get("contributor"),
                 int(meta.get("restricted", 0))))
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return item_id

def get_item(item_id: int) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, title, text, lang, source_type, file_path, rights, contributor, restricted, created_at FROM items WHERE id=?", (item_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return {}
    keys = ["id","title","text","lang","source_type","file_path","rights","contributor","restricted","created_at"]
    return dict(zip(keys, row))

def search_index(emb_model, query: str, k: int = 5, filter_restricted: bool = True) -> List[Tuple[float, Dict[str, Any]]]:
    """Return top-k (score, item) tuples."""
    conn = get_conn()
    df = conn.execute("SELECT id, text FROM items" + (" WHERE restricted=0" if filter_restricted else "")).fetchall()
    conn.close()
    if not df:
        return []

    ids = [r[0] for r in df]
    texts = [r[1] or "" for r in df]
    q_emb = emb_model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
    t_embs = emb_model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

    if faiss is None:
        # Dot product search in numpy
        sims = (t_embs @ q_emb.T).ravel()
        order = np.argsort(-sims)[:k]
        results = []
        for idx in order:
            item = get_item(ids[idx])
            results.append((float(sims[idx]), item))
        return results

    # FAISS path
    index = load_faiss()
    if index is None or index.ntotal != t_embs.shape[0]:
        index = init_faiss(t_embs.shape[1])
        index.add(t_embs.astype("float32"))
        save_faiss(index)

    D, I = index.search(q_emb.astype("float32"), k)
    results = []
    for score, i in zip(D[0], I[0]):
        if i < 0 or i >= len(ids):
            continue
        item = get_item(ids[i])
        results.append((float(score), item))
    return results
