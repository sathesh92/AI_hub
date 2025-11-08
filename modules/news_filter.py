from transformers import pipeline

classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
def filter_news(input_data):
    try:
        candidate_labels = [
            "politics",
            "sports",
            "technology",
            "business",
            "entertainment",
            "health",
            "science",
            "environment",
            "education"
        ]

        # Get model predictions
        result = classifier(input_data, candidate_labels)

        top_label = result["labels"][0]
        score = round(result["scores"][0] * 100, 2)

        return f"📰 Predicted Category: {top_label.capitalize()} ({score}% confidence)"

    except Exception as e:
        return f"❌ Error classifying news: {e}"