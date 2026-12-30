import os
import time
from typing import Any
import pyttsx3
import streamlit as st
from dotenv import load_dotenv
from transformers import pipeline
import cv2   # ✅ for video support

# -------------------------------
# CONFIG
# -------------------------------
st.set_page_config(
    page_title="VisionStory AI",
    page_icon="🧠",
    layout="wide"
)

load_dotenv()

# -------------------------------
# CUSTOM THEME (BEIGE + BROWN)
# -------------------------------
st.markdown("""
<style>

/* ---------- BACKGROUND ---------- */
.stApp {
    background: linear-gradient(135deg, #fdf6ec, #f5efe6, #ede4d3);
}

/* ---------- TOP HEADER (STREAMLIT BAR) ---------- */
header[data-testid="stHeader"] {
    background-color: #f5efe6 !important;  /* beige */
    border-bottom: 2px solid #8b5e3c !important;  /* ✅ brown border */
}

/* Remove shadow line */
header[data-testid="stHeader"]::after {
    background: none !important;
}

/* Header text/icons */
header[data-testid="stHeader"] * {
    color: #4b2e2e !important;
}

/* ---------- TEXT ---------- */
html, body {
    font-family: 'Poppins', sans-serif;
    color: #4b2e2e;
}

/* ---------- HEADINGS ---------- */
h1 {
    text-align: center;
    color: #3b1f1f;
    font-weight: 700;
}

h2, h3 {
    color: #5c3a3a;
}

/* ---------- GENERAL TEXT ---------- */
p, span, label {
    color: #4b2e2e !important;
}

/* ---------- SIDEBAR ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f5efe6, #ebe2cf);
    color: #4b2e2e;
}

/* ---------- BUTTON ---------- */
.stButton>button {
    background: #8b5e3c;
    color: white;
    border-radius: 10px;
    border: none;
}

/* ---------- FILE UPLOADER ---------- */
[data-testid="stFileUploader"] {
    background-color: #f5efe6 !important;
    border: 2px dashed #8b5e3c !important;
    border-radius: 12px;
    padding: 18px;
}

[data-testid="stFileUploaderDropzone"] {
    background-color: #fffaf3 !important;
    border-radius: 10px;
    padding: 20px;
}

[data-testid="stFileUploader"] button {
    background-color: #8b5e3c !important;
    color: white !important;
    border-radius: 8px;
}

[data-testid="stFileUploader"] button:hover {
    background-color: #6f4630 !important;
}

[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] small {
    color: #4b2e2e !important;
}

/* Remove dark overlays */
.st-emotion-cache-1erivf3,
.st-emotion-cache-1cypcdb {
    background-color: transparent !important;
}

/* ---------- IMAGE ---------- */
img {
    border-radius: 12px;
}

/* ---------- SPACING ---------- */
.block-container {
    padding-top: 2rem;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------
# LOAD MODEL
# -------------------------------
@st.cache_resource
def load_image_model():
    return pipeline("image-to-text", model="Salesforce/blip-image-captioning-base")

# -------------------------------
# TYPEWRITER EFFECT
# -------------------------------
def typewriter(text):
    placeholder = st.empty()
    typed = ""
    for char in text:
        typed += char
        time.sleep(0.01)
        placeholder.markdown(typed)

# -------------------------------
# VIDEO → FRAME
# -------------------------------
def extract_frame_from_video(video_path: str) -> str:
    cap = cv2.VideoCapture(video_path)
    success, frame = cap.read()

    if success:
        frame_path = "frame.jpg"
        cv2.imwrite(frame_path, frame)
        cap.release()
        return frame_path
    else:
        cap.release()
        return None

# -------------------------------
# IMAGE → TEXT
# -------------------------------
def generate_text_from_image(image_path: str) -> str:
    model = load_image_model()
    result = model(image_path)[0]["generated_text"]
    return result.strip()

# -------------------------------
# TEXT → STORY
# -------------------------------
def generate_story_from_text(scenario: str) -> str:
    return (
        f"A short moment captured: {scenario}. "
        f"It reflects a calm and meaningful everyday scene filled with simple beauty."
    )

# -------------------------------
# TEXT → SPEECH
# -------------------------------
def generate_speech_from_text(message: str):
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1.0)
    engine.save_to_file(message, "generated_audio.wav")
    engine.runAndWait()

# -------------------------------
# MAIN APP
# -------------------------------
def main():

    st.title("🧠 VisionStory AI")
    st.markdown("""
    <p style='text-align:center; color:#3b2a2a; font-size:18px;'>
    Turn images & videos into meaningful stories with AI ✨
    </p>
    """, unsafe_allow_html=True)

    # SIDEBAR
    with st.sidebar:
        st.header("⚙️ Settings")
        enable_story = st.toggle("Generate Story", True)
        enable_audio = st.toggle("Generate Audio", True)

        st.write("---")
        st.info("Upload an image or video and let AI describe it 🚀")

    # FILE UPLOADER
    uploaded_file: Any = st.file_uploader(
        "📤 Upload Image or Video",
        type=["jpg", "jpeg", "png", "mp4", "mov", "avi"]
    )

    if uploaded_file is not None:

        # SAVE FILE
        file_path = uploaded_file.name
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        file_type = uploaded_file.type

        # DISPLAY INPUT
        with st.chat_message("user"):
            col1, col2, col3 = st.columns([1,2,1])
            with col2:
                if "video" in file_type:
                    st.video(uploaded_file)
                else:
                    st.image(uploaded_file, caption="📸 Uploaded Image", width=300)

        # PROCESSING
        with st.chat_message("assistant"):
            with st.status("🔍 Analyzing input...", expanded=True) as status:

                # VIDEO HANDLING
                if "video" in file_type:
                    frame_path = extract_frame_from_video(file_path)

                    if frame_path:
                        scenario = generate_text_from_image(frame_path)
                    else:
                        scenario = "Could not process video."

                # IMAGE HANDLING
                else:
                    scenario = generate_text_from_image(file_path)

                st.write("✅ Content understood")

                if enable_story:
                    story = generate_story_from_text(scenario)
                    st.write("✅ Story generated")
                else:
                    story = scenario

                if enable_audio:
                    generate_speech_from_text(story)
                    st.write("✅ Audio created")

                status.update(label="Done!", state="complete")

        # OUTPUT
        with st.chat_message("assistant"):
            st.markdown("### 📝 Description")
            typewriter(scenario)

            if enable_story:
                st.markdown("### 📖 Story")
                typewriter(story)

        # AUDIO
        if enable_audio and os.path.exists("generated_audio.wav"):
            with open("generated_audio.wav", "rb") as audio_file:
                audio_bytes = audio_file.read()

            st.markdown("### 🔊 Listen to Story")
            st.audio(audio_bytes, format="audio/wav")
            st.success("Audio generated successfully!")

# -------------------------------
# RUN
# -------------------------------
if __name__ == "__main__":
    main()