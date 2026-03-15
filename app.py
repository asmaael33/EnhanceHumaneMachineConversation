import streamlit as st
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import speech_recognition as sr
import tempfile
import os

# Paramètres
samplerate = 16000
duration = 5  # durée d'enregistrement en secondes

st.set_page_config(page_title="Chat vocal style WhatsApp", layout="centered")
st.title("💬 Chat style WhatsApp")

# Stockage des messages dans la session
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Affichage des messages
for msg in st.session_state["messages"]:
    if msg["type"] == "text":
        st.chat_message("user").write(msg["content"])
    elif msg["type"] == "audio":
        st.chat_message("user").write("🎤 Message vocal")
        st.chat_message("assistant").write(f"📝 Transcription : {msg['content']}")

# Zone d'entrée texte
user_text = st.chat_input("Écris ton message ici...")
if user_text:
    st.session_state["messages"].append({"type": "text", "content": user_text})
    st.rerun()

# Bouton pour enregistrer un audio
if st.button("🎙️ Envoyer un message vocal"):
    st.write("⏺️ Enregistrement en cours...")

    # Enregistrement audio
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype='int16')
    sd.wait()

    # Sauvegarde temporaire
    temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    wav.write(temp_wav.name, samplerate, audio)

    # Lecture audio dans l’interface
    st.audio(temp_wav.name, format="audio/wav")

    # Transcription
    recognizer = sr.Recognizer()
    with sr.AudioFile(temp_wav.name) as source:
        audio_data = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio_data, language="fr-FR")
            st.success(f"📝 Transcription : {text}")
            st.session_state["messages"].append({"type": "audio", "content": text})
        except sr.UnknownValueError:
            st.error("❌ Impossible de comprendre l'audio.")
        except sr.RequestError as e:
            st.error(f"⚠️ Erreur du service Google: {e}")

    os.remove(temp_wav.name)
    st.rerun()
