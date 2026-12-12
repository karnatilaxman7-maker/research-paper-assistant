import os

import numpy as np
import streamlit as st
from google import genai
from pypdf import PdfReader

CHAT_MODEL = "gemini-3.5-flash"
EMBED_MODEL = "gemini-embedding-001"

st.set_page_config(page_title="Research Paper Assistant")
st.title("Research Paper Assistant")


def get_key():
    if os.getenv("GEMINI_API_KEY"):
        return os.getenv("GEMINI_API_KEY")
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        st.error("Add GEMINI_API_KEY to your environment or Streamlit secrets.")
        st.stop()


client = genai.Client(api_key=get_key(), http_options={"api_version": "v1beta"})


def embed(texts):
    vectors = []
    for i in range(0, len(texts), 50):
        result = client.models.embed_content(model=EMBED_MODEL, contents=texts[i:i + 50])
        vectors += [e.values for e in result.embeddings]
    array = np.array(vectors)
    return array / np.linalg.norm(array, axis=1, keepdims=True)


@st.cache_data(show_spinner="Reading your paper...", max_entries=5)
def index_pdf(file):
    chunks = []
    for number, page in enumerate(PdfReader(file).pages, start=1):
        text = page.extract_text() or ""
        for start in range(0, len(text), 800):
            chunks.append((number, text[start:start + 1000]))
    if not chunks:
        return [], None
    return chunks, embed([text for _, text in chunks])


uploaded = st.file_uploader("Upload a research paper (PDF)", type="pdf")
question = st.text_input("Ask a question about the paper")

if uploaded and question.strip():
    try:
        chunks, vectors = index_pdf(uploaded)
        if not chunks:
            st.warning("No text found. Scanned PDFs are not supported yet.")
            st.stop()
        scores = vectors @ embed([question])[0]
        top = [int(i) for i in np.argsort(scores)[::-1][:8]]
        best = sorted(set(top + list(range(min(3, len(chunks))))))  # always add the start
        context = "\n\n".join(f"[Page {chunks[i][0]}] {chunks[i][1]}" for i in best)
        prompt = (
            "Answer using only the paper excerpts below. Mention page numbers. "
            "If the answer is not there, say you don't know.\n\n"
            f"Excerpts:\n{context}\n\nQuestion: {question}"
        )
        answer = client.models.generate_content(model=CHAT_MODEL, contents=prompt)
        st.write(answer.text)
    except Exception as error:
        st.error(f"Could not get an answer: {error}")
