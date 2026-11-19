import streamlit as st
from pypdf import PdfReader

from ai_assistant import generate_study_content

st.set_page_config(page_title="Study AI Assistant", page_icon="📚", layout="wide")
st.title("📚 Study AI Assistant")
st.caption("OpenAI como principal · Gemini como fallback")

mode = st.selectbox("O que deseja criar?", ["Resumo", "Perguntas", "Flashcards"])
text = st.text_area("Cole o conteúdo para estudar", height=260)

uploaded = st.file_uploader("Ou envie um PDF", type=["pdf"])
if uploaded:
    reader = PdfReader(uploaded)
    text = "\n".join(page.extract_text() or "" for page in reader.pages)

if st.button("Gerar", type="primary"):
    try:
        with st.spinner("Gerando conteúdo..."):
            result = generate_study_content(text, mode)
        st.markdown("### Resultado")
        st.markdown(result)
    except Exception as error:
        st.error(str(error))
