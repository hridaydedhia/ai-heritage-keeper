from typing import Optional
def image_to_text(path: str) -> Optional[str]:
    try:
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore
        return pytesseract.image_to_string(Image.open(path))
    except Exception:
        return None
