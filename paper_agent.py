import os, json, time
from pathlib import Path
from google import genai
from google.genai import types
from chunk import make_chunks

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

chunks = []
for path in Path("papers").glob("*.pdf"):
    for c in make_chunks(path):
        c["paper"] = path.name
        chunks.append(c)
vectors = json.loads(Path("vectors.json").read_text())["vectors"]
names = sorted({c["paper"] for c in chunks})

def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (sum(x * x for x in a) ** 0.5 * sum(y * y for y in b) ** 0.5)

def search_paper(paper: str, query: str) -> str:
    """Search inside one paper. paper is the file name, query is what to look for."""
    if paper not in names:
        return f"Unknown paper. Choose one of: {names}"
    print("Searching", paper, "for:", query)
    q = client.models.embed_content(model="gemini-embedding-001", contents=query).embeddings[0].values
    found = [(c, v) for c, v in zip(chunks, vectors) if c["paper"] == paper]
    found.sort(key=lambda p: similarity(q, p[1]), reverse=True)
    return "\n\n".join(f"[{paper}, page {c['page']}] {c['text']}" for c, v in found[:4])

config = types.GenerateContentConfig(
    system_instruction=f"""You are a research assistant. The papers are: {names}.
Always use search_paper before answering. For each paper, search twice:
1) "proposed system methodology pipeline stages"
2) the user's question in detail.
Answer only from the search results.
If the papers do not contain the answer, say exactly: "Not found in the papers."
Show the paper's own method first, then other people's work. Give paper name and page.""",
    tools=[search_paper],
)

def ask(question):
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite", contents=question, config=config)
            return response.text or ""
        except Exception as error:
            print("Failed:", error)
            time.sleep(20)
    return ""

if __name__ == "__main__":
    while True:
        question = input("\nYour question (or 'exit'): ").strip()
        if question == "exit":
            break
        if question:
            print(ask(question))