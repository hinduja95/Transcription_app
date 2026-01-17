import streamlit as st
from google import genai
from google.genai.errors import ServerError
from dotenv import load_dotenv
from datetime import datetime
import os
import yt_dlp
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
    page_title="AI Transcriber", layout="wide", initial_sidebar_state="expanded"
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
        "<h3 style='margin-bottom:14px;'>🚀 About This App</h3>", unsafe_allow_html=True
    )
    st.markdown(
        """
        <div style="font-size:15px; line-height:1.6;">
            🎧 <b>Audio Transcription & Translation</b><br>
            Convert multilingual speech into text and translate it into a chosen language.
        </div>
        <hr style="margin:14px 0; border-color:rgba(0,255,224,0.25);">
        <div style="font-size:15px; line-height:1.6;">
            🧠 <b>Gemini Flash Model</b><br>
            Fast and reliable AI for multilingual speech recognition and translation.
        </div>
        <hr style="margin:14px 0; border-color:rgba(0,255,224,0.25);">
        <div style="font-size:15px; line-height:1.6;">
            🔗 <b>How to use</b><br>
            Paste the required video or audio link in the <b>main input box</b> <br>
            Supported sources include YouTube, Facebook, Instagram, and direct audio links.
        </div>
    """,
        unsafe_allow_html=True,
    )

# ------------------- SESSION STATE -------------------
for key in [
    "audio_path",
    "audio_downloaded",
    "transcription",
    "translation_text",
    "translation_language",
    "timestamp",
    "last_url",
]:
    st.session_state.setdefault(key, None)

if st.session_state.audio_downloaded is None:
    st.session_state.audio_downloaded = False


# ------------------- GEMINI RETRY -------------------
def generate_with_retry(prompt, uploaded_file=None, retries=3, delay=5):
    for _ in range(retries):
        try:
            contents = [prompt]
            if uploaded_file:
                contents.append(uploaded_file)
            # Fixed model name based on previous 404 error
            response = client.models.generate_content(
                model="gemini-2.5-flash", contents=contents
            )
            return response.text.strip()
        except ServerError:
            time.sleep(delay)
    st.error("Gemini service unavailable. Try later.")
    return None


# =================== UI ===================
st.title("🎙️ Audio Transcription & Translation")
col1, col2 = st.columns(2, gap="large")

# =================== COLUMN 1 ===================
with col1:
    st.subheader("📤 Paste Audio / Video URL")
    video_url = st.text_input("Paste URL here")

    # RESET when URL changes
    if video_url and video_url != st.session_state.get("last_url"):
        st.session_state.last_url = video_url
        st.session_state.audio_path = None
        st.session_state.audio_downloaded = False
        st.session_state.transcription = None
        st.session_state.translation_text = None
        st.session_state.translation_language = None
        st.session_state.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # ---------- AUDIO DOWNLOAD ----------
    if video_url and not st.session_state.audio_downloaded:
        with st.spinner("🎵 Downloading audio..."):
            os.makedirs("downloads", exist_ok=True)
            audio_path = os.path.abspath(
                f"downloads/audio_{st.session_state.timestamp}.mp3"
            )

            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": f"downloads/temp_{st.session_state.timestamp}.%(ext)s",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ],
                "quiet": True,
                "noplaylist": True,
                "nocheckcertificate": True,
            }

            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.extract_info(video_url, download=True)

                # Rename temp mp3 to final audio_path
                for f in os.listdir("downloads"):
                    if f.startswith(
                        f"temp_{st.session_state.timestamp}"
                    ) and f.endswith(".mp3"):
                        os.replace(os.path.join("downloads", f), audio_path)
                        break

                st.session_state.audio_path = audio_path
                st.session_state.audio_downloaded = True
                st.success("Audio downloaded successfully")

            except Exception as e:
                st.error(f"Download failed: {e}")
                st.session_state.audio_downloaded = False

    # ---------- AUDIO PREVIEW ----------
    if st.session_state.audio_path:
        st.subheader("🔊 Audio Preview")
        st.audio(st.session_state.audio_path)

    # ---------- TRANSCRIPTION ----------
    if st.session_state.audio_path and st.session_state.transcription is None:
        with st.spinner("🎧 Transcribing audio..."):
            uploaded = client.files.upload(file=st.session_state.audio_path)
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
                "Don't hallucinate any words or phrases. "
                "This audio may contain multiple languages spoken in the same recording. "
                "Transcribe the ENTIRE audio from start to end without stopping, "
                "even if the language changes mid-sentence or mid-conversation. "
                "DO NOT assume the previous language continues. "
                "Re-detect the spoken language continuously. "
                "You MUST transcribe each segment in the language actually spoken, "
                "even if it contradicts the previous segment. "
                "Preserve the original spoken language for each segment exactly as heard. "
                "Do NOT translate during transcription. "
                "If the language switches, continue transcription normally. "
                "Optionally prefix segments with the language name in square brackets "
                "only when the language clearly changes (example: [English], [Tamil], [Hindi]). "
                "Do not infer suffixes or honorifics unless clearly spoken. "
                "If unsure, write the phonetic form as heard."
            )
            st.session_state.transcription = generate_with_retry(prompt, uploaded)

    if st.session_state.transcription:
        st.subheader("📝 Transcription")
        st.text_area("Transcription Output", st.session_state.transcription, height=260)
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
                prompt = f"""
Translate the following text into {LANGUAGE_MAP[target_language]}.
Rules: No explanation, No summarization, Preserve meaning.

Text:
{st.session_state.transcription}
"""
                result = generate_with_retry(prompt)
                if result:
                    st.session_state.translation_text = result
                    st.session_state.translation_language = target_language

    if st.session_state.translation_text:
        st.subheader(f"✅ Translated Output ({st.session_state.translation_language})")
        st.text_area(
            "Translation Output", st.session_state.translation_text, height=260
        )
        st.download_button(
            "⬇️ Download Translation",
            st.session_state.translation_text,
            file_name=f"translation_{st.session_state.translation_language}_{st.session_state.timestamp}.txt",
        )