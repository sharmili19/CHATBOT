# Python AI Chatbot

A command-line chatbot that runs in the VS Code integrated terminal.

## What it does

- Asks your name and gives a personalised welcome.
- Answers questions about AI, Generative AI, Machine Learning, Deep Learning,
  Python, Data Science, Chatbots and real-world applications.
- Handles greetings (Hello, Hi, Good Morning), numbered lists
  ("Give me three examples"), follow-up questions, and unknown questions.
- Type `exit` to quit.

## How it answers

By default it uses a **local knowledge base** with question preprocessing,
keyword/intent detection and simple context memory. This is a **rule-based
system, not a generative AI model**. It only knows the topics listed above.

Optional: if you set an `ANTHROPIC_API_KEY` environment variable, the chatbot
will try a real AI model first and fall back to the local knowledge base if
that fails. You do not need this to run the project.

## Requirements

- Python 3.8 or newer (check with `python --version`)
- VS Code
- No extra libraries to install

## How to run (step by step)

1. **Open the project in VS Code**
   - Open VS Code → `File` → `Open Folder...` → choose the `Python_AI_Chatbot` folder → `Select Folder`.
2. **Save the Python file**
   - Click `chatbot.py` in the left Explorer panel. Press `Ctrl + S` to save.
3. **Open the VS Code terminal**
   - Press `` Ctrl + ` `` (the key above Tab), or go to `Terminal` → `New Terminal`.
4. **Run the chatbot**
   - Make sure the terminal path ends with `Python_AI_Chatbot`, then type:

```
python chatbot.py
```

   (If `python` is not recognised on your system, try `py chatbot.py` on Windows or `python3 chatbot.py` on Mac/Linux.)

## Example

```
================================================
       PYTHON AI CHATBOT
================================================

Enter your name: Sakthi

Welcome Sakthi!
Ask me anything. Type 'exit' to quit.

Sakthi: What is Generative AI?

AI:

Generative AI is a type of artificial
intelligence that creates new content
such as text, images, audio and code.

Sakthi: Give me three real-world applications.

AI:

1. AI chatbots
2. Image generation
3. Code generation

Sakthi: exit

Thank you for using the chatbot!
```

## Things to try

- `Hello`
- `What is machine learning?`
- `How does deep learning work?`
- `Give me 4 examples of python`
- `Tell me about data science`
