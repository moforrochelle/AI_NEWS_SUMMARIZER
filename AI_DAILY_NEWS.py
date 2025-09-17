import os
import requests
import gradio as gr
import cohere

try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass

GNEWS_API_KEY = os.environ.get("GNEWS_API_KEY")
COHERE_API_KEY = os.environ.get(
    "COHERE_API_KEY")


# connecting to cohere
co = cohere.Client(COHERE_API_KEY)

# gradio's interface


def summarize_news(topic):
    # ---fetch news from GNews ---
    url = f"https://gnews.io/api/v4/search?q={topic}&lang=en&max=3&apikey={GNEWS_API_KEY}"
    response = requests.get(url)
    data = response.json()
    try:
        data = response.json()
    except Exception as e:
        return f"Error parsing news API response: {e}"

    print("GNews API response:", data)

    if "articles" not in data or not data["articles"]:
        return "No news found for this topic"

    text = "\n\n".join(
        [f"{a['title']}\n{a.get('description', '')}" for a in data["articles"]])

    # -- summarizing with cohere
    try:
        chat_response = co.chat(
            model="command-nightly",
            message=f"Summarize the following news:\n\n{text}",
            temperature=0.3

        )

        summary = chat_response.text
        return summary
    except Exception as e:
        return f"Error summarizing with Cohere: {e}"


# launching gradio directly
interface = gr.Interface(
    fn=summarize_news,
    inputs=gr.Textbox(label="enter a topic",
                      placeholder="e.g artificial intelligence"),
    outputs=gr.Textbox(label="Summary"),
    title="ai news summarizer",
    description="fetches top news from GNews and summarizes with CohereAI."
)

interface.launch()
