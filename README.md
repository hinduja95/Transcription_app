# AI Transcription & Translation Tool

A production-ready project providing two powerful interfaces for converting audio/video content into verbatim text using Google's Gemini AI.

## 🚀 Application Modes

This project includes two separate applications depending on your needs:

1.  **`app.py`**: **FOR UPLOADS**
    *   Directly upload local audio or video files from your computer.
    *   Supports `.mp3`, `.m4a`, `.wav`, `.mp4`, and `.webm`.
    *   Perfect for private recordings or local media files.
    *   **Run command**: `streamlit run app.py`

2.  **`link_app.py`**: **FOR URLs**
    *   Paste links from popular platforms like YouTube, Facebook, Instagram, and more.
    *   Automatically extracts and downloads audio for processing.
    *   Perfect for transcribing social media content or online videos.
    *   **Run command**: `streamlit run link_app.py`

## ✨ Features

*   **Verbatim Transcription**: Captures every word with high accuracy.
*   **Multi-language Support**: Detects and transcribes multiple languages in the same audio.
*   **Translation**: Translate transcripts into English, Hindi, Tamil, Telugu, Malayalam, and more.
*   **Premium UI**: Sleek, responsive dark-mode interface.

## 🛠️ Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/transcription-app.git
    cd transcription-app
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Environment Variables**:
    Create a `.env` file in the root directory and add your Gemini API Key:
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```

## 📄 License

MIT License
