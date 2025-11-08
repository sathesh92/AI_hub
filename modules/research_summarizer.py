from transformers import pipeline, MBartForConditionalGeneration, MBart50TokenizerFast
import warnings

warnings.filterwarnings("ignore", message="Your max_length is set")

# Summarization model (English)
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# Multilingual translator (English ↔ Tamil)
model_name = "facebook/mbart-large-50-many-to-many-mmt"
tokenizer = MBart50TokenizerFast.from_pretrained(model_name)
model = MBartForConditionalGeneration.from_pretrained(model_name)

# Hindi translator
translator_hi = pipeline("translation_en_to_hi", model="Helsinki-NLP/opus-mt-en-hi")


def translate_to_tamil(text):
    """Translate English text to Tamil using mBART"""
    tokenizer.src_lang = "en_XX"
    encoded = tokenizer(text, return_tensors="pt")
    generated = model.generate(**encoded, forced_bos_token_id=tokenizer.lang_code_to_id["ta_IN"])
    return tokenizer.batch_decode(generated, skip_special_tokens=True)[0]


def summarize_research(input_data, target_lang="en"):
    """
    🔬 Research Summarizer AI
    Summarizes text and optionally translates to Tamil or Hindi.
    """
    try:
        # Summarize text safely
        result = summarizer(input_data, max_length=60, min_length=20, do_sample=False)

        # Normalize output to plain string
        if isinstance(result, list):
            summary = result[0].get("summary_text", str(result[0]))
        elif isinstance(result, dict):
            summary = result.get("summary_text", str(result))
        else:
            summary = str(result)

        # Translate if needed
        if target_lang == "ta":
            translated = translate_to_tamil(summary)
            return f"🔬 Summary:\n{summary}\n\n🌍 Tamil Translation:\n{translated}"

        elif target_lang == "hi":
            translated = translator_hi(summary)[0]["translation_text"]
            return f"🔬 Summary:\n{summary}\n\n🌍 Hindi Translation:\n{translated}"

        else:
            return f"🔬 Summary:\n{summary}"

    except Exception as e:
        return f"❌ Error in summarization: {e}"