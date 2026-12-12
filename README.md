# Research Paper Assistant

Ask questions about research papers and get answers with the paper name and page number.

## Demo

![Screenshot 1](<Screenshot 2026-12-12 104115.png>)
![Screenshot 2](<Screenshot 2026-12-12 111456.png>)
![Screenshot 3](<Screenshot 2026-12-12 111507.png>)
![Screenshot 4](<Screenshot 2026-12-12 111520.png>)
![Screenshot 5](<Screenshot 2026-12-12 111539.png>)
![Screenshot 6](<Screenshot 2026-12-12 112639.png>)

## How it works
PDF → chunks → Gemini embeddings → search each paper → Gemini agent → answer

## Run it
1. Put PDFs in a `papers` folder
2. `py -m pip install google-genai pypdf streamlit`
3. Set `GEMINI_API_KEY`
4. `py multi.py` (builds the search index; the free tier needs a few minutes)
5. `py -m streamlit run app.py`

## Testing
Tested on 14 questions (keyword check plus manual review): 14 passed.
Problems found and fixed:
- Agent mixed up papers → added the paper name to search results
- Missed methods → searched each paper separately
- Wrong file name from the model → added a check in the tool
- Test too strict for "not found" answers → widened accepted phrases

Limits: small test set, tested on 3 papers only.
