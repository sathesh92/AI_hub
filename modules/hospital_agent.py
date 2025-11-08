import os
import re
import pytesseract
import spacy

nlp = spacy.load("en_core_web_sm")

# Common typo fixes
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
def extract_entities(text):
    """Extract named entities from text using spaCy."""
    try:
        doc = nlp(text)
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        return entities
    except Exception as e:
        return f"Error extracting entities: {e}"
import re

def extract_with_regex(text):
    """Extract hospital-related information using regex."""
    try:
        # Apply typo fixes (case-insensitive)
        text_lower = text.lower()
        for typo, correct in COMMON_FIXES.items():
            text_lower = re.sub(r'\b' + typo + r'\b', correct, text_lower)

        # Keep the processed text
        text = text_lower

        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        time_pattern = r"\b\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm)\b"

        # More flexible date pattern
        months = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
        date_pattern = fr"\b(?:\d{{1,2}}(?:st|nd|rd|th)?\s*{months}[a-z]*)\b"

        # More flexible doctor pattern (handles variations)
        doctor_pattern = r"\b(?:dr\.?|doctor|doc)\s+[a-zA-Z]+\b"

        # More flexible name pattern (handles different case patterns)
        name_pattern = r"\b[A-Za-z][a-z]+\s+[A-Za-z][a-z]+\b"

        # Extract all information
        phones = re.findall(phone_pattern, text)
        emails = re.findall(email_pattern, text)
        times = re.findall(time_pattern, text, re.IGNORECASE)
        dates = re.findall(date_pattern, text, re.IGNORECASE)
        doctors = re.findall(doctor_pattern, text, re.IGNORECASE)
        names = re.findall(name_pattern, text)

        # Extract time
        times = re.findall(time_pattern, text, re.IGNORECASE)

        # Extract date - Added handling for 'tomorrow' and 'today'
        dates = re.findall(date_pattern, text, re.IGNORECASE)
        if not dates:
            lower_text = text.lower()
            if "tomorrow" in lower_text:
                dates = ["tomorrow"]
            elif "today" in lower_text:
                dates = ["today"]
            elif "next" in lower_text:
                 match = re.search(r"next\s+\w+", lower_text)
                 if match:
                     dates = [match.group(0)]


        doctors = re.findall(doctor_pattern, text)
        names = re.findall(name_pattern, text)

        return {
            "phones": phones,
            "emails": emails,
            "times": times,  # Fixed: was incorrectly using pattern instead of results
            "dates": dates,  # Fixed: was incorrectly using pattern instead of results
            "doctors": doctors,
            "names": names
        }
    except Exception as e:
        return f"Error extracting with regex: {e}"
def manage_hospital(input_data):
    try:
        entities = extract_entities(input_data)
        regex_data = extract_with_regex(input_data)

        patient, doctor, date, time = "", "", "", ""

        # First try to extract doctor from regex
        if regex_data["doctors"]:
            doctor = regex_data["doctors"][0]

        # Also check for doctor in the input text with case-insensitive matching
        if not doctor:
            dr_pattern = re.compile(r'\b(?:dr\.?|doctor)\s+\w+', re.IGNORECASE)
            dr_match = dr_pattern.search(input_data)
            if dr_match:
                doctor = dr_match.group(0)

        # Then try to find patient by looking for "patient" keyword
        patient_pattern = re.compile(
            r"(?:for|patient)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)", re.IGNORECASE
        )
        patient_match = patient_pattern.search(input_data)
        if patient_match:
            patient = patient_match.group(1)
        else:
            # fallback: look through names list that aren't doctors
            if regex_data["names"]:
                for name in regex_data["names"]:
                    if doctor.lower() not in name.lower():
                        patient = name
                        break

        # If we still don't have patient/doctor, try spaCy entities
        if not (patient and doctor):
            for entity, label in entities:
                if label == "PERSON":
                    if not doctor and any(title in entity for title in ["Dr", "Dr.", "Doctor"]):
                        doctor = entity
                    elif not patient:
                        patient = entity

        # Extract date
        if regex_data.get("dates"):
            date = regex_data["dates"][0]

        # Extract time
        if regex_data.get("times"):
            time = regex_data["times"][0]

        # Try spaCy entities for date and time if not found
        if not date:
            # First try regex matches
            if regex_data.get("dates"):
                date = regex_data["dates"][0]
            else:
                # Try plain word match for 'tomorrow' or 'today'
                lower_text = input_data.lower()
                if "tomorrow" in lower_text:
                    date = "tomorrow"
                elif "today" in lower_text:
                    date = "today"
                elif "next" in lower_text:
                    # catch phrases like "next Monday"
                    match = re.search(r"next\s+\w+", lower_text)
                    if match:
                        date = match.group(0)
                        # Add keyword-based dates (like 'tomorrow', 'today', 'next Monday')
                    if "tomorrow" in text:
                        dates = ["tomorrow"]
                    elif "today" in text:
                        dates = ["today"]
                    elif "next" in text:
                        match = re.search(r"next\s+\w+", text)
                        if match:
                            dates = [match.group(0)]
                    else:
                            dates = []


        # Clean up date if it contains time
        if date and time and time.lower() in date.lower():
            date = date.replace(time, "").strip()
        result = [
            f"Patient: {patient or 'Not found'}",
            f"Doctor: {doctor or 'Not found'}",
            f"Date: {date or 'Not found'}",
            f"Time: {time or 'Not found'}"
        ]

        return "🏥 Extracted Appointment Details:\n" + "\n".join(result)

    except Exception as e:
        return f"❌ Error processing hospital appointment: {e}"