import fitz  # PyMuPDF
import pytesseract
from PIL import Image

def extract_text_from_pdf(file_path):
    """
    Extracts all text from a PDF file.
    Works for digital PDFs (not scanned images).
    """
    text = ""
    try:
        with fitz.open(file_path) as pdf:
            for page in pdf:
                text += page.get_text()
        return text.strip()
    except Exception as e:
        return f"❌ Error extracting text from PDF: {e}"

def extract_text_from_image(image_path):
    """
    Extracts text from image using Tesseract OCR.
    """
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        return text.strip()
    except Exception as e:
        return f"❌ Error extracting text from image: {e}"