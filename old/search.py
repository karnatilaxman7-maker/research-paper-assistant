import os
from google import genai
from chunk import make_chunks

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def embed(texts):
    result = client.models.embed_content(model="gemini-embedding-001", contents=texts)
    return [e.values for e in result.embeddings]

def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (sum(x * x for x in a) ** 0.5 * sum(y * y for y in b) ** 0.5)

chunks = make_chunks("paper.pdf")
vectors = embed([c["text"] for c in chunks])
print("Ready. Chunks:", len(chunks))

while True:
    question = input("\nYour question (or 'exit'): ").strip()
    if question == "exit":
        break
    if not question:
        continue
    try:
        q = embed([question])[0]
        ranked = sorted(zip(chunks, vectors), key=lambda p: similarity(q, p[1]), reverse=True)
        context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c, v in ranked[:5])
        prompt = f"""Answer from these parts of a paper, with page numbers.
If nothing is related, say "Not found in the paper".

{context}

QUESTION: {question}"""
        response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        print(response.text)
        print("Pages searched:", sorted({c["page"] for c, v in ranked[:5]}))
    except Exception as error:
        print("Failed:", error)