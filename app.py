import streamlit as st
import speech_recognition as sr

# Configuration de la page
st.set_page_config(page_title="Chat vocal style WhatsApp", layout="centered")
st.title("💬 Chat style WhatsApp")

# Initialisation de l'historique des messages
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Affichage des messages existants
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

# Upload audio (comme un message vocal)
uploaded_file = st.file_uploader("📤 Envoie un message vocal (WAV/MP3)", type=["wav", "mp3"])
if uploaded_file is not None:
    recognizer = sr.Recognizer()
    with sr.AudioFile(uploaded_file) as source:
        audio_data = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio_data, language="fr-FR")
            st.success(f"📝 Transcription : {text}")
            st.session_state["messages"].append({"type": "audio", "content": text})
            st.rerun()
        except sr.UnknownValueError:
            st.error("❌ Impossible de comprendre l'audio.")
        except sr.RequestError as e:
            st.error(f"⚠️ Erreur du service Google: {e}")
