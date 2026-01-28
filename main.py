from pathlib import Path
import os
import random
import re

import chainlit as cl
from my_secrets import Secrets
from PyPDF2 import PdfReader

# ---------------- CONFIG ----------------
USE_FAKE_AI = os.getenv("USE_FAKE_AI") == "true"
secrets = Secrets()
print("Program started")
print("Secrets loaded:", secrets.gemini_api_key, secrets.gemini_api_model, secrets.gemini_base_url)
print(f"FAKE AI mode: {USE_FAKE_AI}")

# ---------------- UTILS ----------------
def chunk_text(text: str, chunk_size: int = 800):
    words = text.split()
    return [
        " ".join(words[i : i + chunk_size])
        for i in range(0, len(words), chunk_size)
    ]

def thinking_message():
    return random.choice([
        "🧠 Thinking...",
        "📚 Processing content...",
        "⏳ Generating microlearning material...",
    ])

# ---------------- SMART FAKE AI FUNCTIONS ----------------
def fake_summary(text):
    sentences = re.split(r'\. |\.\n', text)
    bullets = [s.strip() for s in sentences if len(s.strip()) > 20]
    return "\n".join(f"• {b}" for b in bullets[:10]) or "• No summary could be generated."

def fake_flashcards(text):
    key_terms = {
        "Java": "A high-level, class-based, object-oriented programming language.",
        "JVM": "Java Virtual Machine, runs Java bytecode on any platform.",
        "Inheritance": "Mechanism where one class acquires properties of another class.",
        "Encapsulation": "Wrapping data and methods into a single unit or class.",
        "Polymorphism": "Ability of an object to take many forms.",
        "Garbage collection": "Automatic memory management in Java.",
        "Multithreading": "Concurrent execution of multiple threads.",
        "JDK": "Java Development Kit, used for developing Java applications.",
        "JRE": "Java Runtime Environment, used for running Java applications.",
    }
    cards = []
    for term, definition in key_terms.items():
        if term in text:
            cards.append({"q": f"What is {term}?", "a": definition})
    return cards or [{"q": "What is AI?", "a": "Artificial Intelligence"}]

def fake_quiz(text):
    questions = [
        {
            "q": "Which language runs on JVM?",
            "options": ["C++", "Java", "Python", "JavaScript"],
            "answer": "Java",
        },
        {
            "q": "Which Java feature handles memory automatically?",
            "options": ["Polymorphism", "Encapsulation", "Garbage collection", "Inheritance"],
            "answer": "Garbage collection",
        },
        {
            "q": "Which kit is used for developing Java apps?",
            "options": ["JRE", "JDK", "JVM", "SDK"],
            "answer": "JDK",
        },
    ]
    return questions

# ---------------- CHAT START ----------------
@cl.on_chat_start
async def start():
    await cl.Message(
        content="📄 Upload a PDF or paste text.\nType **summary**, **flashcard**, or **quiz** in your message."
    ).send()

# ---------------- MESSAGE HANDLER ----------------
@cl.on_message
async def main(message: cl.Message):
    thinking = cl.Message(content=thinking_message())
    await thinking.send()

    file_text = ""

    # -------- FILE HANDLING --------
    if message.elements:
        file = message.elements[0]
        ext = os.path.splitext(file.name)[1].lower()

        if ext != ".pdf":
            await thinking.remove()
            await cl.Message(content="❌ Only PDF files are supported.").send()
            return

        reader = PdfReader(file.path)
        file_text = "\n".join(
            page.extract_text()
            for page in reader.pages
            if page.extract_text()
        )

        if not file_text.strip():
            await thinking.remove()
            await cl.Message(content="❌ Could not extract text from PDF.").send()
            return
    else:
        file_text = message.content.strip()
        if not file_text:
            await thinking.remove()
            await cl.Message(content="❌ Please upload a PDF or paste text.").send()
            return

    # -------- CONTENT LIMITING --------
    chunks = chunk_text(file_text)
    content = "\n".join(chunks[:3])  # prevent token overload
    user_text = message.content.lower()

    # -------- FAKE AI MODE CHECK --------
    if USE_FAKE_AI:
        if "flashcard" in user_text:
            result = fake_flashcards(content)
            output = "\n".join([f"Q: {f['q']}\nA: {f['a']}" for f in result])
        elif "quiz" in user_text or "mcq" in user_text:
            result = fake_quiz(content)
            output = "\n".join([f"Q: {q['q']}\nOptions: {', '.join(q['options'])}\nAnswer: {q['answer']}" for q in result])
        else:
            output = fake_summary(content)

        await thinking.remove()
        await cl.Message(content=output).send()
        return

    # -------- REAL GEMINI LOGIC (Optional later) --------
    await thinking.remove()
    await cl.Message(content="⚠️ Real Gemini not implemented yet.").send()

# ---------------- KEEP WINDOW OPEN ----------------
input("Press Enter to exit...")
