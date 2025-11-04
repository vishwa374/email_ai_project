# ai_bot.py
import os, sys
from pymongo import MongoClient
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MONGO_URI = os.getenv("MONGO_URI")

if not (OPENAI_API_KEY and MONGO_URI):
    print("Missing OPENAI_API_KEY or MONGO_URI in .env")
    sys.exit(1)

openai_client = OpenAI(api_key=OPENAI_API_KEY)
mongo_client = MongoClient(MONGO_URI)
db = mongo_client["email_db"]
collection = db["filtered_emails"]

def ask_bot(query):
    emails = list(collection.find({}, {"_id": 0}))
    if not emails:
        print("⚠️ No emails in DB. Run email_fetch.py first.")
        return

    # Build a short context: only first 300 chars of each email body
    context = "\n\n".join([
        f"From: {e.get('from')}\nSubject: {e.get('subject')}\nBody (snippet): {e.get('raw_snippet', '')}"
        for e in emails
    ])

    prompt = f"""You are an assistant that answers user questions using the following email excerpts.

Emails:
{context}

User question: {query}

Answer concisely and mention which email (subject) the info came from when useful.
"""

    resp = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role":"system", "content":"You are a helpful assistant that uses email excerpts to answer questions."},
            {"role":"user", "content": prompt}
        ],
        max_tokens=400
    )
    text = resp.choices[0].message.content
    print("\n💬 AI Answer:\n")
    print(text)
    print("\n-----------------\n")

if __name__ == "__main__":
    print("🤖 AI Email Bot ready. Type 'exit' to quit.")
    while True:
        q = input("You: ").strip()
        if q.lower() in ("exit", "quit"): break
        if not q:
            continue
        ask_bot(q)
