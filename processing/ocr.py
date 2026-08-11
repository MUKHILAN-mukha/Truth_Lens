from PIL import Image
import io

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False


def extract_text_from_image(image_bytes: bytes) -> dict:
    """
    Extract text from an uploaded image using Tesseract OCR.

    Returns:
        text    : extracted text string
        success : bool
        error   : error message if failed
    """
    if not TESSERACT_AVAILABLE:
        return {
            "text": "",
            "success": False,
            "error": "pytesseract is not installed. Run: pip install pytesseract",
        }

    try:
        image = Image.open(io.BytesIO(image_bytes))

        # Convert to RGB if needed
        if image.mode not in ("RGB", "L"):
            image = image.convert("RGB")

        # OCR with English + Hindi support if available
        try:
            extracted = pytesseract.image_to_string(image, lang="eng")
        except Exception:
            extracted = pytesseract.image_to_string(image)

        extracted = extracted.strip()

        if not extracted:
            return {
                "text": "",
                "success": False,
                "error": "No text could be extracted from the image.",
            }

        return {"text": extracted, "success": True, "error": None}

    except Exception as e:
        return {"text": "", "success": False, "error": str(e)}
