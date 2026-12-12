import streamlit as st
from paper_agent import ask, names

st.set_page_config(page_title="Research Paper Assistant")
st.title("Research Paper Assistant")
st.caption("Papers: " + ", ".join(names))

if "history" not in st.session_state:
    st.session_state.history = []

for role, text in st.session_state.history:
    st.chat_message(role).write(text)

question = st.chat_input("Ask about the papers")
if question:
    st.chat_message("user").write(question)
    with st.spinner("Searching the papers..."):
        answer = ask(question)
    answer = answer or "Sorry, the model is busy. Please try again."
    st.chat_message("assistant").write(answer)
    st.session_state.history += [("user", question), ("assistant", answer)]