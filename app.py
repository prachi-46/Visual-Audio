
import os
import time
from typing import Any
import pyttsx3
import streamlit as st
from dotenv import load_dotenv
from transformers import pipeline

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
# CUSTOM CSS (MODERN UI)
# -------------------------------
st.markdown("""
<style>

/* GLOBAL TEXT */
html, body, [class*="css"]  {
    color: #EAEAEA !important;
    font-family: 'Inter', sans-serif;
}

/* BACKGROUND */
.stApp {
    background: linear-gradient(135deg, #0f172a, #1e293b);
}

/* CHAT MESSAGE CARDS */
[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 15px;
    margin-bottom: 12px;
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.1);
}

/* HEADINGS */
h1 {
    color: #ffffff;
    font-weight: 700;
}

h2, h3 {
    color: #cbd5e1;
}

/* PARAGRAPH TEXT */
p, span, label {
    color: #e2e8f0 !important;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: #020617;
    color: white;
}

/* BUTTON */
.stButton>button {
    background: linear-gradient(90deg, #38bdf8, #6366f1);
    color: white;
    border-radius: 12px;
    border: none;
    padding: 8px 16px;
    font-weight: 500;
}

/* FILE UPLOADER */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.05);
    padding: 10px;
    border-radius: 10px;
}

/* AUDIO PLAYER */
audio {
    width: 100%;
    margin-top: 10px;
}

/* STATUS BOX */
[data-testid="stStatus"] {
    background: rgba(255,255,255,0.05);
    border-radius: 12px;
    padding: 10px;
}

/* IMAGE ROUNDING */
img {
    border-radius: 12px;
}

/* REMOVE WEIRD WHITE BLOCKS */
.block-container {
    padding-top: 2rem;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------
# LOAD MODEL (CACHED)
# -------------------------------
@st.cache_resource
def load_image_model():
    return pipeline("image-to-text", model="Salesforce/blip-image-captioning-large")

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
    return f"A meaningful short story: {scenario}"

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

    # HEADER
    st.title("🧠 VisionStory AI")
    st.caption("Turn images into stories with AI ✨")

    # SIDEBAR
    with st.sidebar:
        st.header("⚙️ Settings")
        enable_story = st.toggle("Generate Story", True)
        enable_audio = st.toggle("Generate Audio", True)

        st.write("---")
        st.info("Upload an image and watch AI explain it like magic 🚀")

    # FILE UPLOAD
    uploaded_file: Any = st.file_uploader(
        "📤 Upload an image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        # SAVE FILE
        file_path = uploaded_file.name
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        # USER MESSAGE (CHAT STYLE)
        with st.chat_message("user"):
            # st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
            st.image(uploaded_file, caption="Uploaded Image", width=300)

        # AI PROCESSING STATUS
        with st.chat_message("assistant"):
            with st.status("🔍 Analyzing image...", expanded=True) as status:

                scenario = generate_text_from_image(file_path)
                st.write("✅ Image understood")

                if enable_story:
                    story = generate_story_from_text(scenario)
                    st.write("✅ Story generated")
                else:
                    story = scenario

                if enable_audio:
                    generate_speech_from_text(story)
                    st.write("✅ Audio created")

                status.update(label="Done!", state="complete")

        # AI RESPONSE (TYPING EFFECT)
        with st.chat_message("assistant"):
            st.markdown("### 📝 Description")
            typewriter(scenario)

            if enable_story:
                st.markdown("### 📖 Story")
                typewriter(story)

        # AUDIO PLAYER
        if enable_audio and os.path.exists("generated_audio.wav"):
            with open("generated_audio.wav", "rb") as audio_file:
                audio_bytes = audio_file.read()

            st.markdown("### 🔊 Listen to Story")
            st.audio(audio_bytes, format="audio/wav")

            st.success("Audio generated successfully!")

        # CLEANUP (optional)
        # os.remove(file_path)

# -------------------------------
# RUN
# -------------------------------
if __name__ == "__main__":
    main()