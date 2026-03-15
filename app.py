import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode, AudioProcessorBase
import speech_recognition as sr
import tempfile, wave

st.set_page_config(page_title="Chat vocal style WhatsApp", layout="centered")
st.title("💬 Chat vocal style WhatsApp")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Affichage des messages
for msg in st.session_state["messages"]:
    if msg["type"] == "text":
        st.chat_message("user").write(msg["content"])
    elif msg["type"] == "audio":
        st.chat_message("user").write("🎤 Message vocal")
        st.chat_message("assistant").write(f"📝 Transcription : {msg['content']}")

# Zone texte
user_text = st.chat_input("Écris ton message ici...")
if user_text:
    st.session_state["messages"].append({"type": "text", "content": user_text})
    st.rerun()

# Classe pour capturer l'audio
class AudioProcessor(AudioProcessorBase):
    def __init__(self):
        self.frames = []
        self.recording = False

    def start_recording(self):
        self.frames = []
        self.recording = True

    def stop_recording(self):
        self.recording = False
        return b"".join(self.frames)

    def recv_audio(self, frame):
        if self.recording:
            self.frames.append(frame.to_ndarray().tobytes())
        return frame

# Initialisation du flux WebRTC
ctx = webrtc_streamer(
    key="speech",
    mode=WebRtcMode.SENDONLY,
    audio_receiver_size=256,
    media_stream_constraints={"audio": True, "video": False},
    audio_processor_factory=AudioProcessor,
)

# Interface bouton "maintenir pour parler"
if ctx.audio_processor:
    st.write("👉 Maintiens le bouton ci-dessous pour enregistrer, relâche pour arrêter.")
    # Utilisation de Streamlit pour simuler mousedown/mouseup
    # En pratique, il faudrait un composant JS custom pour capter ces événements
    if st.button("🎙️ Maintenir pour parler"):
        ctx.audio_processor.start_recording()
        st.info("⏺️ Enregistrement en cours... Relâche pour arrêter.")

    if st.button("🛑 Relâcher pour arrêter"):
        audio_bytes = ctx.audio_processor.stop_recording()

        # Sauvegarde temporaire
        temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        wf = wave.open(temp_wav.name, "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16 bits
        wf.setframerate(16000)
        wf.writeframes(audio_bytes)
        wf.close()

        # Transcription
        recognizer = sr.Recognizer()
        with sr.AudioFile(temp_wav.name) as source:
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
