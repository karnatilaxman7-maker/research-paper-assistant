# Research Paper Assistant

Ask questions about research papers and get answers with the paper name and page number.

## How it works
PDF → chunks → Gemini embeddings → search each paper → Gemini agent → answer

## Run it
1. Put PDFs in a `papers` folder
2. `py -m pip install google-genai pypdf streamlit`
3. Set `GEMINI_API_KEY`
4. `py -m streamlit run app.py`

## Testing
Tested on 14 questions (keyword check plus manual review): 14 passed.
Problems found and fixed:
- Agent mixed up papers → added the paper name to search results
- Missed methods → searched each paper separately
- Wrong file name from the model → added a check in the tool
- Test too strict for "not found" answers → widened accepted phrases

Limits: small test set, tested on 3 papers only.