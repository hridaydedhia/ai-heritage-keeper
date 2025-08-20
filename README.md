# AI Heritage Keeper

**Tagline:** Preserve endangered languages, folklore, and oral histories with AI — transcribe, translate, summarize, and semantically search cultural memory.

## What does this project do?
AI Heritage Keeper is a minimal, hackathon-ready app that lets communities and researchers:
- Upload **audio** (oral histories, chants, stories), **text**, and **images** (artifacts/inscriptions).
- **Transcribe** speech to text using Whisper (or local Vosk fallback).
- **Detect language**, **translate**, and **summarize** content to create accessible narratives.
- **Index** and **semantically search** across the archive using sentence embeddings.
- Export datasets for research or community review.

This repository includes a working **Streamlit** app for the demo and modular Python utilities for speech, NLP, OCR, and vector search.

## How is AI used?
- **ASR (Speech-to-Text):** OpenAI Whisper or Vosk to transcribe oral histories.
- **NLP:** Language detection, translation, summarization, and topic tagging via `langdetect`, `transformers`, and (optional) `argos-translate` for offline translation.
- **Semantic Search:** `sentence-transformers` embeddings with **FAISS** vector index.
- **OCR (optional):** `pytesseract` for scanned pages or images of artifacts/inscriptions.

## Real-world problem addressed
Many indigenous languages and folk traditions are at risk of disappearing. This project:
- Captures oral traditions in digital, searchable form.
- Bridges language barriers with automatic translation and summarization.
- Creates a **community-owned cold archive** that can run offline (or on low resource hardware) and sync when connectivity returns.

## Quickstart (Hackathon Demo)
### 1) Create & activate environment
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) (Optional) Install OCR/ASR dependencies
- Tesseract binary for OCR (if using `pytesseract`).
- `ffmpeg` for audio handling.
- Whisper or Vosk models will be downloaded on first use.

### 3) Run the Streamlit app
```bash
streamlit run app_streamlit.py
```
The app will create a local `data/` directory for uploads and an on-disk FAISS + SQLite archive.

## Project structure
```
ai-heritage-keeper/
├─ app_streamlit.py
├─ requirements.txt
├─ .gitignore
├─ LICENSE
├─ data/               # created at runtime
├─ storage/
│  ├─ db.sqlite        # created at runtime
│  └─ index.faiss      # created at runtime
├─ utils/
│  ├─ stt.py           # speech-to-text
│  ├─ nlp.py           # lang detect, translate, summarize, keywords
│  ├─ ocr.py           # OCR for images (optional)
│  └─ storage.py       # SQLite metadata + FAISS vector store
└─ scripts/
   └─ batch_index.py   # bulk add existing transcripts/text into the archive
```

## Ethical & community considerations
- **Consent-first:** This tool is intended to be **community-owned**. Always obtain explicit consent from storytellers and elders.
- **Attribution:** Each item tracks **source, contributor, and usage rights**.
- **Privacy:** Sensitive materials can be marked "restricted" and excluded from public search/exports.
- **Bias & Hallucination controls:** Clear provenance and model disclaimers; summarization keeps quotes verbatim where possible.

## Future plans
- Mobile capture app with offline-first sync.
- Named Entity & motif extraction for cross-cultural analysis.
- Speaker diarization and emotion/timbre preservation quality metrics.
- Federated archives with opt-in data exchange across communities.
- Human-in-the-loop validation UI and translation memory.

---

© 2025 AI Heritage Keeper — MIT License
