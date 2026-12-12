import os, json, time
from pathlib import Path
from google import genai
from chunk import make_chunks

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def embed(texts):
    vectors = []
    for i in range(0, len(texts), 50):
        for attempt in range(5):
            try:
                result = client.models.embed_content(model="gemini-embedding-001", contents=texts[i:i + 50])
                break
            except Exception as error:
                if "429" not in str(error) or attempt == 4:
                    raise
                print("Limit reached. Waiting 60 seconds...")
                time.sleep(60)
        vectors += [e.values for e in result.embeddings]
        print("Embedded", len(vectors), "of", len(texts))
    return vectors

def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (sum(x * x for x in a) ** 0.5 * sum(y * y for y in b) ** 0.5)

chunks = []
for path in Path("papers").glob("*.pdf"):
    for c in make_chunks(path):
        c["paper"] = path.name
        chunks.append(c)

texts = [c["text"] for c in chunks]
saved = Path("vectors.json")
data = json.loads(saved.read_text()) if saved.exists() else {}
if data.get("texts") == texts:
    vectors = data["vectors"]
else:
    vectors = embed(texts)
    saved.write_text(json.dumps({"texts": texts, "vectors": vectors}))
print("Ready. Chunks:", len(chunks))

while True:
    question = input("\nYour question (or 'exit'): ").strip()
    if question == "exit":
        break
    if not question:
        continue
    try:
        q = embed([question])[0]
        everything = sorted(zip(chunks, vectors), key=lambda p: similarity(q, p[1]), reverse=True)
        ranked = []
        for name in sorted({c["paper"] for c in chunks}):
            ranked += [p for p in everything if p[0]["paper"] == name][:4]
        context = "\n\n".join(f"[{c['paper']}, page {c['page']}] {c['text']}" for c, v in ranked)
        prompt = f"""Answer from these parts of research papers.
Give the paper name and page for each point.
If nothing is related, say "Not found in the papers".

{context}

QUESTION: {question}"""
        response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        print(response.text)
        print("Searched:", sorted({(c["paper"], c["page"]) for c, v in ranked}))
    except Exception as error:
        print("Failed:", error)