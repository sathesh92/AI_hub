from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from transformers import pipeline

# 🧠 1️⃣ Embedding model – turns sentences into numeric vectors
embedder = SentenceTransformer('all-MiniLM-L6-v2')

# 🗂️ 2️⃣ Our small travel knowledge base
knowledge_base = [
    "The check-in time for domestic flights is two hours before departure.",
    "Indigo Airlines allows 15 kilograms of check-in baggage and 7 kilograms of cabin baggage.",
    "SpiceJet provides complimentary snacks on selected flights.",
    "Passengers must carry a valid government-issued photo ID for air travel.",
    "Top tourist attractions in Chennai include Marina Beach, Kapaleeshwarar Temple, and Fort St. George.",
    "For international flights, passengers must arrive three hours before departure.",
    "To reschedule a flight, visit the airline’s website or contact customer support.",
    "Most hotels in Chennai offer 24-hour check-in service.",
    "Uber and Ola are the most popular cab services from Chennai airport.",
    "Travel insurance is recommended for all international journeys."
]

# 🧮 3️⃣ Convert the KB into vectors
kb_embeddings = embedder.encode(knowledge_base, convert_to_numpy=True)
kb_index = faiss.IndexFlatL2(kb_embeddings.shape[1])
kb_index.add(kb_embeddings)

# 💬 4️⃣ Light-weight LLM for generating natural replies
qa_model = pipeline("text2text-generation", model="google/flan-t5-base")

def chat_about_travel(user_query):
    """
    🌍 Travel Chatbot using RAG-style retrieval
    1. Retrieve most relevant knowledge-base sentences
    2. Feed to small language model to form natural response
    """
    try:
        # Step 1️⃣: Embed user question
        query_vec = embedder.encode([user_query], convert_to_numpy=True)

        # Step 2️⃣: Find top 2 most relevant sentences
        _, indices = kb_index.search(query_vec, k=2)
        retrieved = [knowledge_base[i] for i in indices[0]]

        # Step 3️⃣: Build context for model
        context = " ".join(retrieved)
        prompt = f"Context: {context}\n\nQuestion: {user_query}\nAnswer:"

        # Step 4️⃣: Generate answer
        answer = qa_model(prompt, max_length=120, do_sample=False)[0]['generated_text']

        return f"🤖 Answer: {answer}"

    except Exception as e:
        return f"❌ Error in chatbot: {e}"
