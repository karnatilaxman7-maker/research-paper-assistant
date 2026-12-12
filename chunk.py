from pypdf import PdfReader

def make_chunks(path, size=1000, overlap=200):
    chunks = []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        text = page.extract_text()
        for start in range(0, len(text), size - overlap):
            chunks.append({"page": number, "text": text[start:start + size]})
    return chunks

if __name__ == "__main__":
    chunks = make_chunks("paper.pdf")
    print("Total chunks:", len(chunks))
    for c in chunks[:3]:
        print(f"\n--- Page {c['page']} ---\n{c['text']}")