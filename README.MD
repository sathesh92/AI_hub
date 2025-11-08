# 🧠 AI Operations Hub (Learning Edition)
### A Modular AI System built as part of my personal AI learning journey 🚀  

This project was created step-by-step while I learned and practiced real-world AI concepts such as **OCR**, **NER**, **Summarization**, **Translation**, and **RAG Chatbots** using Python and Streamlit.  

It represents my complete hands-on path from beginner to building a mini end-to-end AI automation platform 💪  

---

## 🎯 Purpose
This repository is part of my **AI learning journey** —  
to practice and understand how different AI components (NLP, LLMs, Vector DBs, OCR, etc.) work together inside a unified system.

---

## 🧩 System Overview
The AI Hub unifies **five different AI modules** into one application:

| Module | Description | Key Tech |
|---------|--------------|-----------|
| 📄 **Document Processor** | Reads documents or images and extracts structured data (dates, amounts, contacts, entities) | PyMuPDF, Tesseract OCR, spaCy |
| 🏥 **Hospital Appointment Agent** | Detects patient name, doctor, date & time from free text | Regex, NLP |
| 📰 **News Filter** | Classifies any news article into categories | Hugging Face Zero-Shot Classification |
| 🔬 **Research Summarizer** | Summarizes long text and translates it into Tamil/Hindi/English | BART, MBART, MarianMT |
| 🌍 **Travel Chatbot** | RAG-based question answering system using a small knowledge base | SentenceTransformer, FAISS, Flan-T5 |

---

## ⚙️ Technologies Used
- **Python 3.11+**
- **Streamlit** – Frontend UI  
- **Hugging Face Transformers**
- **SentenceTransformers**
- **FAISS-CPU**
- **spaCy**
- **PyMuPDF** (for PDF text extraction)
- **pytesseract + Pillow** (for image OCR)
- **langdetect** (for multilingual translation detection)

---

## 🧱 Folder Structure
ai_operations_hub/
│
├── app.py # Streamlit Web Frontend
├── main.py # CLI version
│
├── modules/ # Core AI logic
│ ├── document_processor.py
│ ├── hospital_agent.py
│ ├── news_filter.py
│ ├── research_summarizer.py
│ └── travel_chatbot.py
│
└── utils/ # Helper functions
├── ocr_helper.py
├── nlp_helper.py
├── vector_helper.py
├── lang_helper.py
└── file_helper.py
During this project I learned:
1. 🧩 How to design **modular Python architecture** (modules + utils)
2. 🤖 Using **spaCy** for entity extraction (NER)
3. 📚 Integrating **Hugging Face pipelines** for summarization and classification
4. 🧮 Creating a **RAG (Retrieval-Augmented Generation)** chatbot using FAISS
5. 🌐 Building a simple **Streamlit front-end**
6. 💬 Formatting outputs for better readability with Markdown + emojis
7. 🔁 Combining rule-based logic (Regex) + AI models to form hybrid systems

---

## 🚀 How to Run

```bash
# Step 1: Clone repo
git clone https://github.com/<your-username>/ai-operations-hub.git
cd ai-operations-hub

# Step 2: Install dependencies
pip install -r requirements.txt

# Step 3: Run Streamlit app
streamlit run app.py

🧾 Example Outputs
📄 Document Processor
🗓️ Dates: 15-10-2024  
💰 Amounts: ₹52,300  
📧 Emails: sales@smartfiber.in  
📞 Phones: +91-98400-12345

🏥 Hospital Appointment Agent
Patient: Sathesh Kumar  
Doctor: Doctor Arjun  
Date: Tomorrow  
Time: 4 PM

📰 News Filter
📰 Predicted Category: Technology (85.4%)

🔬 Research Summarizer
AI automates complex processes and improves industry efficiency.
🌍 Tamil Translation: செயற்கை நுண்ணறிவு தொழில்துறை செயல்திறனை மேம்படுத்துகிறது.

🌍 Travel Chatbot
🤖 Answer: Indigo Airlines allows 15 kg check-in baggage and 7 kg cabin baggage.

❤️ Acknowledgements

Built entirely for self-learning and exploration — no datasets or APIs from my organization were used.
This project is a personal educational initiative.