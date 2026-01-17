import streamlit as st
from google import genai
from google.genai.errors import ServerError
from dotenv import load_dotenv
from datetime import datetime
import os
import time

# ------------------- CONFIG -------------------
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    st.error("GEMINI_API_KEY missing in .env")
    st.stop()

client = genai.Client(api_key=API_KEY)

LANGUAGE_MAP = {
    "English": "English",
    "Hindi": "Hindi",
    "Malayalam": "Malayalam",
    "Telugu": "Telugu",
    "Kannada": "Kannada",
    "Bengali": "Bengali",
    "Marathi": "Marathi",
    "Gujarati": "Gujarati",
    "Punjabi": "Punjabi",
    "Odia": "Odia",
    "Tamil": "Tamil",
}

# ------------------- PAGE CONFIG -------------------
st.set_page_config(
    page_title="AI File Transcriber", layout="wide", initial_sidebar_state="expanded"
)

# ------------------- UI STYLING -------------------
st.markdown(
    """
<style>
html, body, [class*="css"] {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    color: #e0e0e0;
    font-family: 'Segoe UI', sans-serif;
}
h1, h2, h3 { color: #00ffe0; text-shadow: 0 0 8px rgba(0,255,224,0.4); }
.stButton>button {
    background: linear-gradient(90deg, #00ffe0, #00b3ff);
    color: black; border-radius: 12px; height: 3em; width: 100%; border: none; font-size: 16px;
}
.stTextArea textarea {
    background-color: #0e1f26 !important; color: #eaffff !important; border-radius: 12px;
    border: 1px solid rgba(0,255,224,0.45); font-size: 15px; line-height: 1.6;
}
.stTextArea textarea::placeholder { color: #7fdcdc; opacity: 1; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #091921, #0b2b36); }
section[data-testid="stSidebar"] * { color: #eaffff !important; }
</style>
""",
    unsafe_allow_html=True,
)

# ------------------- SIDEBAR -------------------
with st.sidebar:
    st.markdown(
        "<h3 style='margin-bottom:14px;'>🚀 Upload & Transcribe</h3>", unsafe_allow_html=True
    )
    st.markdown(
        """
        <div style="font-size:15px; line-height:1.6;">
            🎧 <b>Local File Transcription</b><br>
            Upload your audio or video files directly and get verbatim transcripts.
        </div>
        <hr style="margin:14px 0; border-color:rgba(0,255,224,0.25);">
        <div style="font-size:15px; line-height:1.6;">
            🧠 <b>Gemini 1.5 Flash</b><br>
            Powered by Google's latest model for accurate multi-language detection.
        </div>
    """,
        unsafe_allow_html=True,
    )

# ------------------- SESSION STATE -------------------
for key in [
    "file_path",
    "transcription",
    "translation_text",
    "translation_language",
    "timestamp",
]:
    st.session_state.setdefault(key, None)


# ------------------- GEMINI RETRY -------------------
def generate_with_retry(prompt, uploaded_file=None, retries=3, delay=5):
    for _ in range(retries):
        try:
            contents = [prompt]
            if uploaded_file:
                contents.append(uploaded_file)
            response = client.models.generate_content(
                model="gemini-2.5-flash", contents=contents
            )
            return response.text.strip()
        except ServerError:
            time.sleep(delay)
    st.error("Gemini service unavailable. Try later.")
    return None


# =================== UI ===================
st.title("🎙️ Local Audio Transcription")
col1, col2 = st.columns(2, gap="large")

# =================== COLUMN 1 ===================
with col1:
    st.subheader("📤 Upload Audio / Video")
    uploaded_file = st.file_uploader("Choose a file", type=["mp3", "m4a", "wav", "mp4", "webm"])

    if uploaded_file:
        # Save temp file
        os.makedirs("temp_uploads", exist_ok=True)
        temp_path = os.path.join("temp_uploads", uploaded_file.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.session_state.file_path = temp_path
        st.session_state.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        st.success(f"File '{uploaded_file.name}' uploaded!")

        # ---------- AUDIO PREVIEW ----------
        st.subheader("🔊 Preview")
        st.audio(temp_path)

        # ---------- TRANSCRIPTION ----------
        if st.session_state.transcription is None:
            if st.button("✨ Transcribe Now"):
                with st.spinner("🎧 Transcribing..."):
                    try:
                        uploaded = client.files.upload(file=temp_path)
                        prompt = (
                            "You are performing VERBATIM speech-to-text transcription. "
                            "Ignore music, background sounds, chanting, and echoes. "
                            "Transcribe EVERY spoken word from start to end EXACTLY as heard. "
                            "Do NOT summarize, compress, merge, paraphrase, or omit any content. "
                            "Include short words, filler words, repetitions, and partial sentences. "
                            "Do NOT clean up grammar. "
                            "Do NOT translate. "
                            "Do NOT normalize words. "
                            "Transcribe the audio accurately as spoken in the audio. "
                            "Preserve the original language, punctuation, and sentence structure. "
                        )
                        st.session_state.transcription = generate_with_retry(prompt, uploaded)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

    if st.session_state.transcription:
        st.subheader("📝 Transcription")
        st.text_area("Transcription Output", st.session_state.transcription, height=300)
        st.download_button(
            "⬇️ Download Transcription",
            st.session_state.transcription,
            file_name=f"transcription_{st.session_state.timestamp}.txt",
        )

# =================== COLUMN 2 ===================
with col2:
    st.subheader("🌐 Translation")
    target_language = st.selectbox("Select target language", list(LANGUAGE_MAP.keys()))

    if st.button("🔁 Translate"):
        if not st.session_state.transcription:
            st.warning("Transcription required first.")
        else:
            with st.spinner("Translating..."):
                prompt = f"Translate the following text into {LANGUAGE_MAP[target_language]}. Rules: No explanation, No summarization, Preserve meaning.\n\nText:\n{st.session_state.transcription}"
                result = generate_with_retry(prompt)
                if result:
                    st.session_state.translation_text = result
                    st.session_state.translation_language = target_language

    if st.session_state.translation_text:
        st.subheader(f"✅ Translated Output ({st.session_state.translation_language})")
        st.text_area(
            "Translation Output", st.session_state.translation_text, height=300
        )
        st.download_button(
            "⬇️ Download Translation",
            st.session_state.translation_text,
            file_name=f"translation_{st.session_state.translation_language}_{st.session_state.timestamp}.txt",
        )
