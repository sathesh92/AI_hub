from transformers import MBartForConditionalGeneration, MBart50TokenizerFast, pipeline
from langdetect import detect

# Load once
model_name = "facebook/mbart-large-50-many-to-many-mmt"
tokenizer = MBart50TokenizerFast.from_pretrained(model_name)
model = MBartForConditionalGeneration.from_pretrained(model_name)
translator_hi = pipeline("translation_en_to_hi", model="Helsinki-NLP/opus-mt-en-hi")

def detect_language(text):
    """Detects language code like 'en', 'ta', 'hi'."""
    try:
        return detect(text)
    except Exception:
        return "unknown"

def translate_to_tamil(text):
    """Translates English → Tamil."""
    tokenizer.src_lang = "en_XX"
    encoded = tokenizer(text, return_tensors="pt")
    generated = model.generate(**encoded, forced_bos_token_id=tokenizer.lang_code_to_id["ta_IN"])
    return tokenizer.batch_decode(generated, skip_special_tokens=True)[0]

def translate_to_hindi(text):
    """Translates English → Hindi."""
    result = translator_hi(text)[0]['translation_text']
    return result