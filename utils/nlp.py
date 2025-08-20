from typing import Dict, Any, Optional, List
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0

def detect_language(text: str) -> str:
    try:
        return detect(text)
    except Exception:
        return "unknown"

def translate_text(text: str, target_lang: str = "en") -> str:
    """
    Tries argos-translate (offline). If not available, returns the original text.
    """
    try:
        from argostranslate import translate as argos_translate  # type: ignore
        installed_languages = argos_translate.get_installed_languages()
        # naive: pick first that matches target
        src_lang_code = detect_language(text)
        src_lang = next((l for l in installed_languages if l.code == src_lang_code), None)
        tgt_lang = next((l for l in installed_languages if l.code == target_lang), None)
        if src_lang and tgt_lang:
            translation = src_lang.get_translation(tgt_lang)
            return translation.translate(text)
    except Exception:
        pass
    return text  # fallback: no-op

def summarize_text(text: str, max_tokens: int = 256) -> str:
    """
    Lightweight summarization using transformers (if available).
    """
    try:
        from transformers import pipeline  # type: ignore
        summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
        chunks = [text[i:i+2000] for i in range(0, len(text), 2000)]
        outs = []
        for ch in chunks:
            outs.append(summarizer(ch, max_length=200, min_length=60, do_sample=False)[0]["summary_text"])
        return "\n".join(outs)
    except Exception:
        # Fallback: heuristic "summary"
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        return "\n".join(lines[:5])

def keywords(text: str, top_k: int = 8) -> List[str]:
    # Extremely simple keyword extraction (placeholder).
    import re, collections
    words = re.findall(r"[A-Za-z]{4,}", text.lower())
    stop = set(["that","with","have","this","from","were","they","there","about","which","their","would","could","should"])
    words = [w for w in words if w not in stop]
    counts = collections.Counter(words)
    return [w for w,_ in counts.most_common(top_k)]
