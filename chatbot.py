"""
Python AI Chatbot
-----------------
A command-line chatbot that runs in the VS Code integrated terminal.

How it answers:
  1. If you set an ANTHROPIC_API_KEY environment variable, it can ask a real
     AI model (optional enhancement).
  2. Otherwise (the default) it uses a LOCAL knowledge base with keyword and
     intent detection. This is a rule-based system, NOT a generative AI model.
"""

import json
import os
import re
import textwrap
import urllib.request

# ----------------------------------------------------------------------
# Display settings
# ----------------------------------------------------------------------
LINE = "=" * 48
WRAP_WIDTH = 40  # width of the answer text, like the sample output

# ----------------------------------------------------------------------
# Knowledge base
# Each topic has: keywords to detect it, a definition, a "more" text
# (how it works), and a list of real-world applications/examples.
# ----------------------------------------------------------------------
KNOWLEDGE = {
    "generative ai": {
        "keywords": ["generative ai", "gen ai", "genai", "generative artificial intelligence"],
        "definition": (
            "Generative AI is a type of artificial intelligence that "
            "creates new content such as text, images, audio and code."
        ),
        "more": (
            "Generative AI models learn patterns from huge amounts of "
            "data and then use those patterns to produce new, original "
            "output when given a prompt. Large language models are a "
            "popular example."
        ),
        "items": [
            "AI chatbots",
            "Image generation",
            "Code generation",
            "Music and audio creation",
            "Video generation",
            "Content writing and summarization",
        ],
    },
    "artificial intelligence": {
        "keywords": ["artificial intelligence", "ai"],
        "definition": (
            "Artificial Intelligence (AI) is the field of computer "
            "science that builds machines able to perform tasks that "
            "normally need human intelligence, such as learning, "
            "reasoning and understanding language."
        ),
        "more": (
            "AI systems learn from data or follow rules to make "
            "decisions. Modern AI mostly relies on machine learning and "
            "deep learning."
        ),
        "items": [
            "Virtual assistants like Siri and Alexa",
            "Medical diagnosis support",
            "Self-driving cars",
            "Fraud detection in banking",
            "Product recommendations",
            "Language translation",
        ],
    },
    "machine learning": {
        "keywords": ["machine learning", "ml"],
        "definition": (
            "Machine Learning is a branch of AI where computers learn "
            "patterns from data and improve with experience, without "
            "being explicitly programmed for every rule."
        ),
        "more": (
            "A model is trained on example data, then tested on new "
            "data. Main types are supervised, unsupervised and "
            "reinforcement learning."
        ),
        "items": [
            "Spam email filtering",
            "Movie and music recommendations",
            "House price prediction",
            "Credit risk scoring",
            "Customer churn prediction",
            "Handwriting recognition",
        ],
    },
    "deep learning": {
        "keywords": ["deep learning", "neural network", "neural networks", "dl"],
        "definition": (
            "Deep Learning is a part of machine learning that uses "
            "multi-layered neural networks to learn complex patterns "
            "from large amounts of data."
        ),
        "more": (
            "Each layer of a neural network learns a more abstract "
            "feature, for example edges, then shapes, then whole "
            "objects in an image. It needs lots of data and computing "
            "power."
        ),
        "items": [
            "Face recognition",
            "Speech recognition",
            "Self-driving car vision",
            "Medical image analysis",
            "Machine translation",
            "Large language models",
        ],
    },
    "python": {
        "keywords": ["python"],
        "definition": (
            "Python is a simple, readable programming language. It is "
            "very popular for AI, data science, automation and web "
            "development."
        ),
        "more": (
            "Python has a huge ecosystem of libraries such as NumPy, "
            "pandas, scikit-learn, TensorFlow and PyTorch, which make "
            "AI and data work much easier."
        ),
        "items": [
            "Artificial intelligence and machine learning",
            "Data analysis and visualization",
            "Web development",
            "Automation and scripting",
            "Game development",
            "Scientific computing",
        ],
    },
    "data science": {
        "keywords": ["data science", "data scientist", "data analysis", "data analytics"],
        "definition": (
            "Data Science is the practice of collecting, cleaning, "
            "analysing and visualizing data to find useful insights "
            "and support decisions."
        ),
        "more": (
            "A typical workflow is: collect data, clean it, explore "
            "it, build a model, and share the results with charts or "
            "reports."
        ),
        "items": [
            "Sales forecasting",
            "Customer behaviour analysis",
            "Healthcare analytics",
            "Fraud detection",
            "Traffic and route optimization",
            "Sports performance analysis",
        ],
    },
    "chatbot": {
        "keywords": ["chatbot", "chatbots", "chat bot", "chat bots"],
        "definition": (
            "A chatbot is a program that talks with people through "
            "text or voice. Simple chatbots follow rules, while "
            "advanced ones use AI to understand language."
        ),
        "more": (
            "A chatbot reads your message, finds your intent, and "
            "picks or generates a reply. Rule-based bots use keywords; "
            "AI bots use language models."
        ),
        "items": [
            "Customer support",
            "Virtual assistants",
            "Online shopping help",
            "Banking and booking services",
            "Education and tutoring",
            "Healthcare appointment assistance",
        ],
    },
}

# Simple replies for small talk
GREETING_WORDS = ["hello", "hi", "hey", "hii", "helo"]
GREETING_PHRASES = ["good morning", "good afternoon", "good evening", "good night"]

# Words that mean "give me a list of examples"
LIST_WORDS = ["example", "examples", "application", "applications",
              "use case", "use cases", "uses", "list", "usage"]

# Words that mean "explain more / how does it work"
MORE_WORDS = ["more", "how", "works", "work", "explain", "detail", "details"]

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

FALLBACK = (
    "I'm sorry, I don't have information about that yet. "
    "Try asking about AI, Generative AI, Machine Learning, "
    "Deep Learning, Python, Data Science or Chatbots."
)


# ----------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------
def preprocess(text):
    """Lowercase, remove punctuation and extra spaces."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def contains(text, phrase):
    """True if the whole word/phrase appears in the text."""
    return re.search(r"\b" + re.escape(phrase) + r"\b", text) is not None


def detect_topic(text):
    """Find which topic the question is about (longest keyword wins)."""
    best_topic, best_length = None, 0
    for topic, data in KNOWLEDGE.items():
        for keyword in data["keywords"]:
            if contains(text, keyword) and len(keyword) > best_length:
                best_topic, best_length = topic, len(keyword)
    return best_topic


def detect_count(text):
    """Find a number like 'three' or '3' in the question (or None)."""
    for word, number in NUMBER_WORDS.items():
        if contains(text, word):
            return number
    match = re.search(r"\b(\d+)\b", text)
    return int(match.group(1)) if match else None


def is_greeting(text):
    words = text.split()
    if any(contains(text, p) for p in GREETING_PHRASES):
        return True
    # Treat it as a greeting only if it is a short message
    return len(words) <= 3 and any(w in GREETING_WORDS for w in words)


def wrap(text):
    """Wrap long text into short lines for a tidy terminal look."""
    return textwrap.fill(text, width=WRAP_WIDTH)


def numbered_list(items):
    return "\n".join(f"{i}. {item}" for i, item in enumerate(items, start=1))


# ----------------------------------------------------------------------
# Optional: real AI model (only used if ANTHROPIC_API_KEY is set)
# ----------------------------------------------------------------------
def ask_ai_api(question):
    """Ask an external AI model. Returns None if not configured or failed."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    model = os.environ.get("CHATBOT_MODEL", "claude-sonnet-5-5")
    body = json.dumps({
        "model": model,
        "max_tokens": 300,
        "system": "You are a helpful assistant. Answer in plain text "
                  "(no markdown), in under 80 words. Use a numbered list "
                  "when the user asks for several examples.",
        "messages": [{"role": "user", "content": question}],
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        headers={
            "content-type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
        return "".join(b.get("text", "") for b in data["content"]).strip() or None
    except Exception:
        return None  # fall back to the local knowledge base


# ----------------------------------------------------------------------
# Local response engine
# ----------------------------------------------------------------------
def local_answer(question, context):
    """Build an answer from the knowledge base.

    `context` is a dictionary that remembers the last topic discussed,
    so follow-up questions like "Give me three applications" work.
    """
    text = preprocess(question)

    if not text:
        return "Please type a question."

    # Small talk
    if is_greeting(text):
        return "Hello! How can I help you today?"
    if contains(text, "thanks") or contains(text, "thank you"):
        return "You're welcome! Ask me anything else."
    if contains(text, "how are you"):
        return "I'm doing well, thank you! What would you like to know?"
    if contains(text, "your name") or contains(text, "who are you"):
        return ("I'm a simple Python chatbot that answers from a local "
                "knowledge base about AI and technology.")
    if text in ("help", "what can you do"):
        return wrap("I can answer questions about AI, Generative AI, "
                    "Machine Learning, Deep Learning, Python, Data "
                    "Science and Chatbots. Try: 'Give me three "
                    "examples of machine learning.'")

    # Find the topic; fall back to the last topic for follow-up questions
    topic = detect_topic(text)
    used_context = False
    if topic is None and context.get("topic"):
        topic = context["topic"]
        used_context = True

    asks_list = any(contains(text, w) for w in LIST_WORDS)
    asks_more = any(contains(text, w) for w in MORE_WORDS)

    # A follow-up with no topic and no list/more intent is not understood
    if topic is None or (used_context and not (asks_list or asks_more)):
        return wrap(FALLBACK)

    data = KNOWLEDGE[topic]
    context["topic"] = topic  # remember for the next question

    if asks_list:
        count = detect_count(text) or 3
        items = data["items"][:count]
        return numbered_list(items)
    if asks_more and not contains(text, "what is") and not contains(text, "what are"):
        return wrap(data["more"])
    return wrap(data["definition"])


def get_answer(question, context):
    """Try the optional API first, then the local knowledge base."""
    api_reply = ask_ai_api(question)
    if api_reply:
        return api_reply
    return local_answer(question, context)


# ----------------------------------------------------------------------
# Main program
# ----------------------------------------------------------------------
def show_header():
    print(LINE)
    print("       PYTHON AI CHATBOT")
    print(LINE)
    print()


def main():
    show_header()

    try:
        name = input("Enter your name: ").strip() or "Friend"
    except (EOFError, KeyboardInterrupt):
        print("\n\nThank you for using the chatbot!")
        return

    print()
    print(f"Welcome {name}!")
    print("Ask me anything. Type 'exit' to quit.")

    context = {}  # remembers the last topic

    while True:
        print()
        try:
            question = input(f"{name}: ").strip()
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C or Ctrl+Z should not crash the program
            print()
            break

        if question.lower() in ("exit", "quit", "bye"):
            break
        if not question:
            continue  # ignore empty input

        try:
            answer = get_answer(question, context)
        except Exception:
            answer = "Sorry, something went wrong. Please try again."

        print()
        print("AI:")
        print()
        print(answer)

    print()
    print("Thank you for using the chatbot!")


if __name__ == "__main__":
    main()
