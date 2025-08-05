import cv2
import numpy as np
import streamlit as st
import time
from utils.face_detect import detect_face
from utils.emotion_utils import predict_emotion
from utils.leaderboard import save_score, load_leaderboard
import pygame

# Initialize audio
pygame.init()
pygame.mixer.init()

def play_sound(file):
    pygame.mixer.music.load(file)
    pygame.mixer.music.play()

# Streamlit UI
st.set_page_config(layout="wide")
st.title("🧠 NeuroRacer AI")
st.markdown("Real-time emotion-based reaction game using your **webcam** 🎮")

run = st.button("🎬 Start Game")
FRAME_WINDOW = st.image([])

if run:
    score = 0
    cap = cv2.VideoCapture(0)
    st.markdown("Game starting in 3 seconds...")
    time.sleep(3)

    cue_interval = 4  # seconds between cues
    total_cues = 5
    cue_duration = 1.5  # seconds to respond

    for i in range(total_cues):
        ret, frame = cap.read()
        if not ret:
            st.error("Webcam not found.")
            break

        FRAME_WINDOW.image(frame, channels="BGR")

        # Wait before next cue
        st.markdown(f"Prepare... Cue {i+1} of {total_cues}")
        time.sleep(cue_interval)

        # Show cue and start timer
        play_sound("assets/sounds/beep.mp3")
        st.markdown("### ⏱️ REACT NOW!")

        cue_start = time.time()
        reacted = False

        while time.time() - cue_start < cue_duration:
            ret, frame = cap.read()
            if not ret:
                break
            faces, gray = detect_face(frame)

            if len(faces) > 0:
                for face in faces:
                    emotion, confidence = predict_emotion(gray, face)
                    x, y, w, h = face
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)
                    cv2.putText(frame, f"{emotion} ({confidence:.2f})", (x, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,0,0), 2)

                    if emotion in ['Surprise', 'Happy']:
                        reacted = True
                        score += 1
                        play_sound("assets/sounds/success.mp3")
                        break

            FRAME_WINDOW.image(frame, channels="BGR")

            if reacted:
                break

        if not reacted:
            play_sound("assets/sounds/fail.mp3")
            st.markdown("❌ Missed it!")

    cap.release()
    st.success(f"🏁 Game Over! Final Score: {score}")

    # Save to leaderboard
    name = st.text_input("Enter your name:")
    if st.button("💾 Save Score"):
        if name:
            save_score(name, score)
            st.success("Score saved to leaderboard!")
        else:
            st.warning("Please enter your name before saving.")

    # Show leaderboard
    st.subheader("🏆 Leaderboard")
    leaderboard = load_leaderboard()
    for i, entry in enumerate(leaderboard[:5], 1):
        st.markdown(f"**{i}. {entry['name']}** — {entry['score']} pts")
