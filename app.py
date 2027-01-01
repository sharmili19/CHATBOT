import streamlit as st
from chatbot import local_answer

st.title("Python AI Chatbot")

if "context" not in st.session_state:
    st.session_state.context = {}

question = st.chat_input("Ask me anything...")

if question:
    st.write("You:", question)
    answer = local_answer(question, st.session_state.context)
    st.write("AI:", answer)
