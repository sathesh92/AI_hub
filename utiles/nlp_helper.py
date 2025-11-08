import spacy
import re

# Load English spaCy model only once
nlp = spacy.load("en_core_web_sm")

# ✅ Common typo fixes (used by hospital agent)
COMMON_FIXES = {
    'docter': 'doctor',
    'doctr': 'doctor',
    'appt': 'appointment',
    'appointmnt': 'appointment',
    'appoinment': 'appointment',
    'paitent': 'patient',
    'patint': 'patient',
    'tommorow': 'tomorrow',
    'tmrw': 'tomorrow',
    'nxt': 'next'
}

def clean_text(text):
    """
    Basic cleanup: remove extra spaces, line breaks, and lowercase.
    """
    if not text:
        return ""
    text = text.strip().lower()
    text = re.sub(r'\s+', ' ', text)
    return text

def fix_typos(text):
    """
    Replace common spelling errors or abbreviations using COMMON_FIXES dict.
    """
    text = text.lower()
    for typo, correct in COMMON_FIXES.items():
        text = re.sub(r'\b' + typo + r'\b', correct, text)
    return text

def extract_entities_spacy(text):
    """
    Extract entities using spaCy NLP model.
    Returns a list of (entity_text, entity_label).
    """
    try:
        doc = nlp(text)
        return [(ent.text, ent.label_) for ent in doc.ents]
    except Exception as e:
        return f"❌ Error extracting entities: {e}"

def find_emails(text):
    """
    Extract all emails from text.
    """
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(email_pattern, text)

def find_phone_numbers(text):
    """
    Extract all phone numbers (basic pattern).
    """
    phone_pattern = r'\b\d{3,4}[-.\s]?\d{3,4}[-.\s]?\d{4}\b'
    return re.findall(phone_pattern, text)