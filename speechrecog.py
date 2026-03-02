import streamlit as st
import speech_recognition as sr
import sounddevice as sd
import numpy as np
import wavio
import os

# -------------------------
# Audio Recording Function
# -------------------------
def record_audio(duration=5, fs=44100):
    """Records audio using sounddevice and returns numpy array and sampling rate"""
    st.info(f"Recording for {duration} seconds...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()  # Wait until recording is finished
    st.info("Recording finished!")
    return audio, fs

# -------------------------
# Transcription Function
# -------------------------
def transcribe_audio(audio, fs, api="Google", language="en-US"):
    """Transcribes numpy audio array using SpeechRecognition"""
    recognizer = sr.Recognizer()
    # Save to temporary WAV file
    wavio.write("temp.wav", audio, fs, sampwidth=2)

    text = ""
    try:
        with sr.AudioFile("temp.wav") as source:
            audio_data = recognizer.record(source)
            if api == "Google":
                text = recognizer.recognize_google(audio_data, language=language)
            elif api == "Sphinx":
                text = recognizer.recognize_sphinx(audio_data)
            else:
                text = "Selected API is not supported."
    except sr.UnknownValueError:
        text = "Sorry, the speech was not recognized."
    except sr.RequestError as e:
        text = f"Could not request results from {api} API; {e}"
    except Exception as e:
        text = f"An unexpected error occurred: {e}"
    finally:
        # Make sure the file is closed before deleting
        try:
            if os.path.exists("temp.wav"):
                os.remove("temp.wav")  # Delete after the file is fully closed
        except Exception as e:
            st.warning(f"Could not delete temp file: {e}")
    
    return text
# -------------------------
# Main Streamlit App
# -------------------------
def main():
    st.title("Enhanced Speech Recognition App (Python 3.13 Compatible)")

    # Sidebar settings
    st.sidebar.header("Settings")
    api_choice = st.sidebar.selectbox("Select Speech Recognition API", ["Google", "Sphinx"])
    language_choice = st.sidebar.selectbox("Select Language", ["en-US", "fr-FR", "es-ES", "de-DE"])
    duration = st.sidebar.slider("Recording duration (seconds)", min_value=1, max_value=20, value=5)

    # Pause/Resume
    if "paused" not in st.session_state:
        st.session_state.paused = False
    if st.sidebar.button("Pause/Resume"):
        st.session_state.paused = not st.session_state.paused

    if st.session_state.paused:
        st.warning("Recording is paused. Click 'Pause/Resume' in the sidebar to continue.")
        return

    # Record button
    if st.button("Start Recording"):
        audio, fs = record_audio(duration)
        transcription = transcribe_audio(audio, fs, api_choice, language_choice)
        st.write("**Transcription:**", transcription)

        # Save transcription
        save_file = st.text_input("Enter filename to save transcription", "transcription.txt")
        if st.button("Save Transcription") and save_file.strip():
            with open(save_file.strip(), "w", encoding="utf-8") as f:
                f.write(transcription)
            st.success(f"Transcription saved as {save_file.strip()}")

if __name__ == "__main__":
    main()