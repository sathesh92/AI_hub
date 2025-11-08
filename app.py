import streamlit as st
from modules import (
    document_processer,
    hospital_agent,
    news_filter,
    research_summarizer,
    travel_chatbot
)

st.set_page_config(page_title="AI Operations Hub", page_icon="🤖", layout="wide")

# Title
st.title("🧠 AI Operations Hub")
st.markdown("Your unified platform for OCR, NLP, Summarization, Translation, and Chatbot intelligence!")

# Sidebar Navigation
st.sidebar.header("Select AI Module")
choice = st.sidebar.radio(
    "Choose a task:",
    [
        "📄 Document Processor",
        "🏥 Hospital Appointment Agent",
        "📰 News Filter",
        "🔬 Research Summarizer",
        "🌍 Travel Chatbot"
    ]
)

# Main input area
st.markdown("### 💬 Input")
input_data = st.text_area("Enter your text or query here:")

# Execute selected module
if st.button("🚀 Run AI"):
    if not input_data.strip():
        st.warning("Please enter some input text first.")
    else:
        with st.spinner("🤖 Processing..."):
            if choice == "📄 Document Processor":
                result = document_processer.process_document(input_data)

            elif choice == "🏥 Hospital Appointment Agent":
                result = hospital_agent.manage_hospital(input_data)

            elif choice == "📰 News Filter":
                result = news_filter.filter_news(input_data)

            elif choice == "🔬 Research Summarizer":
                lang = st.selectbox("Choose Output Language:", ["English", "Tamil", "Hindi"])
                lang_code = lang[0:2].lower()
                result = research_summarizer.summarize_research(input_data, lang_code)

            elif choice == "🌍 Travel Chatbot":
                result = travel_chatbot.chat_about_travel(input_data)

        st.success("✅ Task Completed!")
        st.markdown("### 🧾 Output")
        st.markdown(result, unsafe_allow_html=True)

# Footer
st.sidebar.markdown("---")
st.sidebar.info("Developed by Satheshkumar palanisamy 🧑‍💻 | AI Friday Prep 🚀")
