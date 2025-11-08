import os
import pytesseract
import spacy
from PIL import Image
import fitz  # PyMuPDF
import re
from utiles.nlp_helper import extract_entities_spacy, find_emails, find_phone_numbers

nlp = spacy.load("en_core_web_sm")

def extract_text(image_path):
    """Extract text from an image using OCR."""
    try:
        image = Image.open(image_path)
        text = pytesseract.image_to_string(image)
        return text.strip()
    except Exception as e:
        return f"Error extracting text: {e}"
def extract_text_from_pdf(file_path):
    """Extract text from all pages of a PDF using PyMuPDF."""
    try:
        text = ""
        with fitz.open(file_path) as pdf_doc:
            for page_num, page in enumerate(pdf_doc, start=1):
                text += f"\n--- Page {page_num} ---\n"
                text += page.get_text("text")
        return text.strip()
    except Exception as e:
        return f"[PDF Extraction Error] {e}"
def extract_entities(text):
    """Extract named entities from text using spaCy."""
    try:
        doc = nlp(text)
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        return entities
    except Exception as e:
        return f"Error extracting entities: {e}"

def process_document(text):
    """
    Enhanced document processor combining NER + regex rules
    """
    try:
        # entities = extract_entities_spacy(text) # Using the local extract_entities function
        entities = extract_entities(text)

        # find_emails function logic inlined
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)

        # find_phone_numbers function logic inlined
        # More specific phone number pattern to capture formats like +XX-XXXXX-XXXXX
        phone_pattern = r'\b(?:\+\d{1,3}[-.\s]?)?\d{3,5}[-.\s]?\d{4,10}\b'
        phones = re.findall(phone_pattern, text)


        # Regex for date + amount
        date_pattern = r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b"
        # Refined amount pattern: Looks for optional currency, digits with optional commas, and optional decimal part.
        # Added word boundaries and lookarounds to prevent matching parts of other numbers like invoice numbers or phone numbers.
        # Further refined to require either a currency symbol or a word boundary followed by digits not part of date/phone.
        amount_pattern = r"(?:[₹$€]\s?\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?|\b\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?\b(?![-\/]))"


        dates = re.findall(date_pattern, text)
        amounts = re.findall(amount_pattern, text)

        # Refine entities based on regex matches
        refined_entities = []
        for ent, label in entities:
            # Check if the entity text is exactly in the list of regex matches for a specific type
            if ent in dates:
                refined_entities.append((ent, "DATE"))
            elif ent in emails:
                 refined_entities.append((ent, "EMAIL"))
            elif ent in phones:
                 refined_entities.append((ent, "PHONE"))
            # For amounts, also consider variations without currency/commas if the original entity had them
            elif ent.replace('₹', '').replace('$', '').replace('€', '').replace(',', '') in [a.replace('₹', '').replace('$', '').replace('€', '').replace(',', '') for a in amounts]:
                 refined_entities.append((ent, "AMOUNT"))
            else:
                refined_entities.append((ent, label))


        # Build structured result
        structured = {
            "Dates": dates or [],
            "Amounts": amounts or [],
            "Emails": emails or [],
            "Phones": phones or [],
            "Entities": refined_entities or []
        }

        # Clean formatting
        output = "📃 **Extracted Information:**\n"
        if structured["Dates"]:
            output += f"- 🗓️ **Dates:** {', '.join(str(x) for x in structured['Dates'])}\n"
        if structured["Amounts"]:
            output += f"- 💰 **Amounts:** {', '.join(str(x) for x in structured['Amounts'])}\n"
        if structured["Emails"]:
            output += f"- 📧 **Emails:** {', '.join(str(x) for x in structured['Emails'])}\n"
        if structured["Phones"]:
            output += f"- 📞 **Phones:** {', '.join(str(x) for x in structured['Phones'])}\n"
        if structured["Entities"]:
            output += f"- 🧠 **Detected Entities:** {', '.join(f'{ent}: {label}' for ent, label in structured['Entities'])}\n"


        return output.strip() if output else "⚠️ No entities detected."

    except Exception as e:
        return f"❌ Error processing document: {e}"