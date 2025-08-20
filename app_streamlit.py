import os
import streamlit as st
from datetime import datetime
from sentence_transformers import SentenceTransformer
from utils.storage import add_item, search_index
from utils.stt import transcribe_audio
from utils.nlp import detect_language, translate_text, summarize_text, keywords
from utils.ocr import image_to_text

st.set_page_config(page_title="AI Heritage Keeper", layout="wide")

st.title("🌀 AI Heritage Keeper")
st.caption("Preserve endangered languages and oral histories with AI — community-owned, offline-first.")

os.makedirs("data", exist_ok=True)

@st.cache_resource
def get_embedder():
    # Small, fast model
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

embedder = get_embedder()

tab_upload, tab_search = st.tabs(["📥 Ingest & Enrich", "🔎 Search Archive"])

with tab_upload:
    st.header("Add a new item")
    source = st.radio("Source type", ["Audio", "Text", "Image"], horizontal=True)

    title = st.text_input("Title (story name, chant, artifact label)", "")
    contributor = st.text_input("Contributor / Storyteller (optional)", "")
    rights = st.selectbox("Usage rights", ["All rights reserved", "CC BY", "CC BY-SA", "CC BY-NC", "Public Domain"], index=0)
    restricted = st.checkbox("Mark as restricted (exclude from public search)", value=False)

    text_content = ""
    file_path = None

    if source == "Audio":
        audio = st.file_uploader("Upload audio (wav/mp3/m4a)", type=["wav","mp3","m4a"])
        if audio:
            path = os.path.join("data", f"{datetime.utcnow().timestamp()}_{audio.name}")
            with open(path, "wb") as f:
                f.write(audio.read())
            st.audio(path)
            st.info("Transcribing (best-effort)...")
            text_content = transcribe_audio(path) or ""
            file_path = path
            st.text_area("Transcript (editable)", value=text_content, height=200, key="tx_audio")
            if st.button("Replace transcript with edited content"):
                text_content = st.session_state.get("tx_audio","")

    elif source == "Text":
        text_content = st.text_area("Paste or type the text", height=200)

    else:
        img = st.file_uploader("Upload image (jpg/png/webp)", type=["jpg","jpeg","png","webp"])
        if img:
            path = os.path.join("data", f"{datetime.utcnow().timestamp()}_{img.name}")
            with open(path, "wb") as f:
                f.write(img.read())
            st.image(path, caption="Uploaded image")
            st.info("Attempting OCR...")
            text_content = image_to_text(path) or ""
            file_path = path
            st.text_area("Extracted text (editable)", value=text_content, height=200, key="tx_img")
            if st.button("Replace with edited content"):
                text_content = st.session_state.get("tx_img","")

    if st.button("➕ Save to archive"):
        if not title:
            st.error("Please provide a title.")
        else:
            lang = detect_language(text_content) if text_content else "unknown"
            translated = translate_text(text_content or "", target_lang="en")
            summary = summarize_text(translated) if translated else ""
            tags = ", ".join(keywords(translated)) if translated else ""

            # store combined text for search (orig + translated + summary + tags)
            fulltext = "\n\n".join([
                f"[Original {lang}]\n{text_content}",
                f"[English Translation]\n{translated}",
                f"[Summary]\n{summary}",
                f"[Keywords]\n{tags}"
            ])

            item_id = add_item({
                "title": title,
                "text": fulltext,
                "lang": lang,
                "source_type": source.lower(),
                "file_path": file_path or "",
                "rights": rights,
                "contributor": contributor,
                "restricted": restricted
            })
            st.success(f"Saved item #{item_id}. You can now find it in Search.")

with tab_search:
    st.header("Semantic search")
    query = st.text_input("Search (any language)")
    k = st.slider("Top-K results", min_value=3, max_value=20, value=5)

    if st.button("Search") and query:
        results = search_index(embedder, query, k=k, filter_restricted=True)
        if not results:
            st.warning("No results yet. Try adding items in the Ingest tab.")
        for score, item in results:
            with st.expander(f"📄 {item.get('title')} — score {score:.3f}"):
                st.write(f"**ID:** {item.get('id')}  |  **Lang:** {item.get('lang')}  |  **Type:** {item.get('source_type')}  |  **Contributor:** {item.get('contributor') or '—'}  |  **Rights:** {item.get('rights') or '—'}  |  **Date:** {item.get('created_at')}")
                st.code(item.get("text") or "", language="markdown")
