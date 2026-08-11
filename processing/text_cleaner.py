import re
import unicodedata


def clean_text(text: str) -> str:
    """Normalize and clean raw user input."""
    if not text:
        return ""

    # Normalize unicode
    text = unicodedata.normalize("NFKC", text)

    # Remove URLs (we handle them separately)
    text = re.sub(r"http\S+|www\.\S+", " ", text)

    # Remove excessive whitespace but keep single newlines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove non-printable characters
    text = re.sub(r"[^\x20-\x7E\n]", " ", text)

    return text.strip()


def get_summary(text: str, max_chars: int = 1000) -> str:
    """Trim text to a manageable size for API calls."""
    if len(text) <= max_chars:
        return text
    # Cut at sentence boundary
    truncated = text[:max_chars]
    last_period = truncated.rfind(".")
    if last_period > max_chars // 2:
        return truncated[: last_period + 1]
    return truncated + "..."
