import os
import pygame
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from googletrans import LANGUAGES, Translator
import base64

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Real-Time Language Translator",
    page_icon="🎧",
    layout="centered"
)

# ---------------- BACKGROUND IMAGE ----------------
def set_background(image_path):
    with open(image_path, "rb") as img:
        encoded = base64.b64encode(img.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background:
                linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.55)),
                url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# image is inside /source folder
set_background("source/background.jpg")

# ---------------- CUSTOM STYLES ----------------
st.markdown("""
<style>

/* GLOBAL TEXT */
html, body, [class*="css"] {
    color: #ffffff !important;
}

/* TITLE & SUBTITLE */
.title {
    text-align: center;
    font-size: 38px;
    font-weight: 700;
    color: #ffffff !important;
}

.subtitle {
    text-align: center;
    font-size: 16px;
    color: #e5e7eb !important;
    margin-bottom: 30px;
}

/* LABELS */
label {
    color: #ffffff !important;
    font-weight: 500;
}

/* RADIO TEXT */
.stRadio div {
    color: #ffffff !important;
}

/* SELECTED DROPDOWN TEXT */
.stSelectbox div[data-baseweb="select"] span {
    color: #000000 !important;
}

/* TEXT AREA */
textarea {
    color: #000000 !important;
    background-color: #ffffff !important;
}

/* BUTTON */
button {
    color: #000000 !important;
    font-weight: 600;
}

/* RESULT BOX */
.result {
    background-color: #e0f2fe;
    padding: 16px;
    border-radius: 12px;
    color: #000000 !important;
    border-left: 6px solid #0284c7;
}

/* WARNING */
.warning {
    background-color: #fff7ed;
    padding: 16px;
    border-radius: 12px;
    color: #92400e !important;
    border-left: 6px solid #f97316;
}

</style>
""", unsafe_allow_html=True)

# ---------------- INITIALIZE ----------------
translator = Translator()
pygame.mixer.init()

language_mapping = {name: code for code, name in LANGUAGES.items()}

speech_lang_map = {
    "en": "en-IN",
    "hi": "hi-IN",
    "fr": "fr-FR",
    "de": "de-DE",
    "ar": "ar-SA"
}

# ---------------- FUNCTIONS ----------------
def get_language_code(language_name):
    return language_mapping.get(language_name, language_name)

def speak_text(text, lang):
    tts = gTTS(text=text, lang=lang)
    tts.save("temp.mp3")
    sound = pygame.mixer.Sound("temp.mp3")
    sound.play()
    pygame.time.wait(int(sound.get_length() * 1000))
    os.remove("temp.mp3")

def translate_text(text, src, dest):
    return translator.translate(text, src=src, dest=dest).text

# ---------------- HEADER ----------------
st.markdown("<div class='title'>🎧 Real-Time Language Translator</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Text or Voice → Translate → Text + Speech</div>", unsafe_allow_html=True)

# ---------------- LANGUAGE SELECTION ----------------
col1, col2 = st.columns(2)

with col1:
    from_language_name = st.selectbox("Source Language", list(LANGUAGES.values()))
with col2:
    to_language_name = st.selectbox("Target Language", list(LANGUAGES.values()))

from_language = get_language_code(from_language_name)
to_language = get_language_code(to_language_name)

input_mode = st.radio(
    "Choose Input Mode",
    ["Speech", "Text"],
    horizontal=True
)

# ---------------- INPUT ----------------
user_text = ""

if input_mode == "Text":
    user_text = st.text_area("Enter text", height=120)

# ---------------- START BUTTON ----------------
start = st.button("Start Translation", use_container_width=True)
output_area = st.empty()

# ---------------- PROCESS ----------------
if start:
    try:
        if input_mode == "Speech":
            with st.spinner("Listening..."):
                recognizer = sr.Recognizer()
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, phrase_time_limit=10)

                speech_lang = speech_lang_map.get(from_language, "en-IN")
                user_text = recognizer.recognize_google(audio, language=speech_lang)

        translated_text = translate_text(user_text, from_language, to_language)

        output_area.markdown(f"""
        <div class='result'>
        <b>You Said:</b><br>{user_text}<br><br>
        <b>Translated:</b><br>{translated_text}
        </div>
        """, unsafe_allow_html=True)

        speak_text(translated_text, to_language)

    except sr.UnknownValueError:
        output_area.markdown(
            "<div class='warning'>Could not understand audio</div>",
            unsafe_allow_html=True
        )

    except Exception as e:
        output_area.markdown(
            f"<div class='warning'>Error: {str(e)}</div>",
            unsafe_allow_html=True
        )
