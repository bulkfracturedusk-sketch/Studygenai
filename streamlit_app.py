import os
import tempfile

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError


def load_streamlit_secrets():
    load_dotenv()
    for key in ("GEMINI_API_KEY", "HF_TOKEN", "huggingface_api_key", "HUGGINGFACE_API_KEY"):
        try:
            secret_value = st.secrets.get(key)
        except StreamlitSecretNotFoundError:
            secret_value = None
        if secret_value and not os.getenv(key):
            os.environ[key] = secret_value


load_streamlit_secrets()

from utils.gemini_service import analyze_image, ask_gemini
from utils.pdf_reader import extract_text
from utils.whisper_service import transcribe_audio


st.set_page_config(page_title="StudyGenie AI", page_icon="📚", layout="wide")

if "notes_text" not in st.session_state:
    st.session_state.notes_text = ""
if "history" not in st.session_state:
    st.session_state.history = []

st.title("StudyGenie AI")
st.caption("Upload notes, ask questions, generate quizzes, analyze images, and transcribe audio.")

with st.sidebar:
    st.header("Study Inputs")
    pdf = st.file_uploader("Upload PDF notes", type=["pdf"])
    image = st.file_uploader("Upload study image", type=["png", "jpg", "jpeg", "webp"])
    audio = st.file_uploader("Upload lecture audio", type=["mp3", "wav", "m4a"])

    if pdf:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(pdf.getbuffer())
            pdf_path = tmp.name
        st.session_state.notes_text = extract_text(pdf_path)
        st.success("PDF notes loaded.")

notes_text = st.session_state.notes_text

tab_chat, tab_tools, tab_media = st.tabs(["Tutor", "Study Tools", "Media"])

with tab_chat:
    question = st.text_area("Ask your AI Tutor", placeholder="Explain this topic in simple words...")
    if st.button("Ask StudyGenie AI", type="primary") and question:
        prompt = f"""
        Use the study notes below to answer the question.

        Notes:
        {notes_text}

        Question:
        {question}

        Give a clear and student-friendly answer.
        """
        answer = ask_gemini(prompt)
        st.session_state.history.insert(0, {"q": question, "a": answer})
        st.write(answer)

    if st.session_state.history:
        st.subheader("Recent Chats")
        for item in st.session_state.history[:5]:
            st.markdown(f"**Q:** {item['q']}")
            st.write(item["a"])

with tab_tools:
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Generate Summary"):
            st.write(ask_gemini(f"Summarize these notes for exam revision:\n\n{notes_text}"))
    with col2:
        if st.button("Generate Quiz"):
            st.write(ask_gemini(f"Generate 8 MCQs with answers from these notes:\n\n{notes_text}"))
    with col3:
        if st.button("Generate Flashcards"):
            st.write(ask_gemini(f"Create 10 flashcards in Front/Back format from these notes:\n\n{notes_text}"))

with tab_media:
    if image and st.button("Analyze Image"):
        suffix = os.path.splitext(image.name)[1] or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(image.getbuffer())
            image_path = tmp.name
        result = analyze_image(
            image_path,
            """
            Analyze this study image. Extract important text, explain key concepts,
            add short revision notes, and suggest 3 quiz questions.
            """,
        )
        st.subheader("Image Study Notes")
        st.write(result)

    if audio and st.button("Transcribe Audio"):
        suffix = os.path.splitext(audio.name)[1] or ".mp3"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio.getbuffer())
            audio_path = tmp.name
        transcript = transcribe_audio(audio_path)
        st.subheader("Transcript")
        st.write(transcript)
        st.subheader("Summary")
        st.write(ask_gemini(f"Summarize this lecture transcript in 5 bullet points:\n\n{transcript}"))
