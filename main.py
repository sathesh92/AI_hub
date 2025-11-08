import os
from modules import (document_processer,hospital_agent,news_filter,research_summarizer,travel_chatbot)

def route_task(task_type,input_data):
    if task_type == "document_processing":
        return document_processer.process_document(input_data)
    elif task_type == "hospital_management":
        return hospital_agent.manage_hospital(input_data)
    elif task_type == "news_filtering":
        return news_filter.filter_news(input_data)
    elif task_type == "research_summarization":
        target_lang = input("Enter target language code (en=English, ta=Tamil, hi=Hindi): ").strip().lower()
        return research_summarizer.summarize_research(input_data, target_lang)
    elif task_type == "travel_chatbot":
        return travel_chatbot.chat_about_travel(input_data)
    else:
        raise ValueError("Unknown task type")
def main():
    print("\n 🧠🧠🧠 Welcome to the Modular AI System 🧠🧠🧠\n")
    print(" 👋Select a task to perform:")
    print(" 📃1. Document Processing")
    print(" 🏥2. Hospital Management")
    print(" 📰3. News Filtering")
    print(" 🔬4. Research Summarization")
    print(" 🌍5. Travel Chatbot")
    task_choice = input("Enter the number of your choice: ")
    task_map = {
        "1": "document_processing",
        "2": "hospital_management",
        "3": "news_filtering",
        "4": "research_summarization",
        "5": "travel_chatbot"
    }
    task_type =task_map.get(task_choice)
    if not task_type:
        print("Invalid choice. Exiting.")
        return
    input_data = input("Enter the input data for the selected task: ")
    result = route_task(task_type, input_data)
    print(f"Result:\n{result}")
if __name__ == "__main__":
    main()