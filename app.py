import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode, AudioProcessorBase
import speech_recognition as sr
import tempfile
import wave

st.set_page_config(page_title="Chat vocal style WhatsApp", layout="centered")
st.title("💬 Chat vocal avec micro")

# Historique des messages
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

# Capture audio via le micro du navigateur
class AudioProcessor(AudioProcessorBase):
    def __init__(self):
        self.frames = []

    def recv_audio(self, frame):
        # Récupère les données audio
        self.frames.append(frame.to_ndarray().tobytes())
        return frame

# Interface micro
ctx = webrtc_streamer(
    key="speech",
    mode=WebRtcMode.SENDONLY,
    audio_receiver_size=256,
    media_stream_constraints={"audio": True, "video": False},
    audio_processor_factory=AudioProcessor,
)

# Bouton pour transcrire
if ctx.audio_processor and st.button("📝 Transcrire le message vocal"):
    # Sauvegarde temporaire du flux audio
    temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    wf = wave.open(temp_wav.name, "wb")
    wf.setnchannels(1)
    wf.setsampwidth(2)  # 16 bits
    wf.setframerate(16000)
    wf.writeframes(b"".join(ctx.audio_processor.frames))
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
