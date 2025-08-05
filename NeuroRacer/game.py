# ✅ MODIFIED game.py to FIX emotion detection in webcam mode

import streamlit as st
import pygame
import cv2
import numpy as np
from utils.face_detect import detect_face
from utils.emotion_utils import predict_emotion
import time
import random

# Initialize pygame
pygame.init()

# Set up screen
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NeuroRacer AI")

# Load assets
road_bg = pygame.image.load("assets/sounds/background/road_background.png")
road_bg = pygame.transform.scale(road_bg, (WIDTH, HEIGHT))

car_img = pygame.image.load("assets/sounds/cars/car.png")
car_img = pygame.transform.scale(car_img, (60, 100))
car_x = WIDTH // 2 - 30
car_y = HEIGHT - 120

hurdle_img = pygame.image.load("assets/sounds/cars/hurdle.png")
hurdle_img = pygame.transform.scale(hurdle_img, (60, 100))
hurdle_x = random.randint(100, WIDTH - 160)
hurdle_y = -100

# Load sounds
beep_sound = pygame.mixer.Sound("assets/sounds/sounds/beep.mp3")
fail_sound = pygame.mixer.Sound("assets/sounds/sounds/fail.mp3")
success_sound = pygame.mixer.Sound("assets/sounds/sounds/success.mp3")

# Emotion thresholding
def emotion_to_action(emotion):
    if emotion.lower() == 'happy':
        return 'LEFT'
    elif emotion.lower() == 'surprise':
        return 'RIGHT'
    else:
        return 'STAY'

# Game loop
def run_game():
    try:
        print("🎥 Trying to open webcam...")
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Webcam not available.")
            return

        print("✅ Webcam opened successfully.")
        clock = pygame.time.Clock()
        hurdle_speed = 7
        score = 0

        global car_x, hurdle_x, hurdle_y
        running = True

        while running:
            print("🔄 New frame in game loop")
            screen.blit(road_bg, (0, 0))

            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame from webcam.")
                break

            faces, gray = detect_face(frame)
            emotion = "Neutral"
            print(f"👀 Faces detected: {len(faces)}")

            for face in faces:
                emotion, confidence = predict_emotion(gray, face)
                print(f"🙂 Emotion: {emotion}, Confidence: {confidence:.2f}")
                x, y, w, h = face
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, f"{emotion} ({confidence:.2f})", (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
                break  # Process only the first detected face

            action = emotion_to_action(emotion.lower())

            if action == 'LEFT' and car_x > 100:
                car_x -= 10
                print("⬅️ Moving left")
            elif action == 'RIGHT' and car_x < WIDTH - 160:
                car_x += 10
                print("➡️ Moving right")

            hurdle_y += hurdle_speed
            if hurdle_y > HEIGHT:
                hurdle_y = -100
                hurdle_x = random.randint(100, WIDTH - 160)
                score += 1
                print("✅ Avoided hurdle, score:", score)
                success_sound.play()

            car_rect = pygame.Rect(car_x, car_y, 60, 100)
            hurdle_rect = pygame.Rect(hurdle_x, hurdle_y, 60, 100)
            if car_rect.colliderect(hurdle_rect):
                fail_sound.play()
                pygame.time.delay(1000)
                pygame.quit()
                print(f"💥 Game Over! Final Score: {score}")
                return

            # Draw game elements
            screen.blit(car_img, (car_x, car_y))
            screen.blit(hurdle_img, (hurdle_x, hurdle_y))

            font = pygame.font.SysFont(None, 36)
            score_text = font.render(f"Score: {score}", True, (255, 255, 255))
            screen.blit(score_text, (10, 10))

            # Display webcam in corner
            cam_view = cv2.resize(frame, (200, 150))
            cam_view = cv2.cvtColor(cam_view, cv2.COLOR_BGR2RGB)
            cam_surface = pygame.surfarray.make_surface(np.rot90(cam_view))
            screen.blit(cam_surface, (WIDTH - 220, 20))

            pygame.display.update()
            clock.tick(30)

        cap.release()
        pygame.quit()
        print("✅ Game ended cleanly.")
    except Exception as e:
        print("💥 ERROR during game loop:", e)
        cap.release()
        pygame.quit()
if __name__ == "__main__":
    run_game()