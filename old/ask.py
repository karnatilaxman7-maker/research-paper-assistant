import os
import time
from pypdf import PdfReader
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-3.5-flash-lite"

paper = ""
for number, page in enumerate(PdfReader("paper.pdf").pages, start=1):
    paper += f"\n[Page {number}]\n{page.extract_text()}"

print("Paper loaded:", len(paper), "characters")

while True:
    question = input("\nYour question (or 'exit'): ").strip()
    if question == "exit":
        break
    if not question:
        continue

    prompt = f"""Answer using only the paper below, with page numbers.
Keep it short and simple.
If the answer is not there, say "Not found in the paper".

PAPER:
{paper}

QUESTION: {question}"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(model=MODEL, contents=prompt)
            print(response.text)
            break
        except Exception as error:
            print("Failed:", error)
            time.sleep(5)