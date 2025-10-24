import cv2
import mediapipe as mp
import os
from gtts import gTTS
import pygame
import time
import numpy as np
import platform

# === Inisialisasi pygame mixer hanya sekali ===
if not pygame.mixer.get_init():
    pygame.mixer.init()

os.makedirs("audio_cache", exist_ok=True)

def speak(text):
    """Text to speech Bahasa Indonesia (cached, stabil)."""
    try:
        filename = f"audio_cache/{text}.mp3"
        if not os.path.exists(filename):
            tts = gTTS(text=text, lang='id')
            tts.save(filename)
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
    except Exception as e:
        print("Error saat memutar suara:", e)

# === Pilih backend kamera sesuai OS ===
if platform.system() == "Darwin":  # macOS
    cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
else:
    cap = cv2.VideoCapture(0)

# === Inisialisasi MediaPipe Hands ===
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)

# === Fungsi deteksi jari ===
def finger_status(hand_landmarks, h, w):
    finger_states = []
    tips = [4, 8, 12, 16, 20]
    if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0] - 1].x:
        finger_states.append(1)
    else:
        finger_states.append(0)
    for id in range(1, 5):
        if hand_landmarks.landmark[tips[id]].y < hand_landmarks.landmark[tips[id] - 2].y:
            finger_states.append(1)
        else:
            finger_states.append(0)
    return finger_states

# === Fungsi deteksi telapak tangan ===
def is_palm_facing_camera_advanced(img, hand_landmarks):
    h, w, _ = img.shape
    x_coords = [int(lm.x * w) for lm in hand_landmarks.landmark]
    y_coords = [int(lm.y * h) for lm in hand_landmarks.landmark]
    x_min, x_max = max(min(x_coords) - 20, 0), min(max(x_coords) + 20, w)
    y_min, y_max = max(min(y_coords) - 20, 0), min(max(y_coords) + 20, h)
    hand_region = img[y_min:y_max, x_min:x_max]

    brightness_score = 0
    if hand_region.size > 0:
        gray = cv2.cvtColor(hand_region, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        brightness_score = 1 if brightness > 110 else 0

    wrist = hand_landmarks.landmark[0]
    middle_tip = hand_landmarks.landmark[12]
    depth_score = 1 if middle_tip.z < wrist.z else 0

    p0 = np.array([hand_landmarks.landmark[0].x, hand_landmarks.landmark[0].y, hand_landmarks.landmark[0].z])
    p5 = np.array([hand_landmarks.landmark[5].x, hand_landmarks.landmark[5].y, hand_landmarks.landmark[5].z])
    p17 = np.array([hand_landmarks.landmark[17].x, hand_landmarks.landmark[17].y, hand_landmarks.landmark[17].z])
    v1 = p5 - p0
    v2 = p17 - p0
    normal = np.cross(v1, v2)
    normal_score = 1 if normal[2] > 0 else 0

    total_score = brightness_score + depth_score + normal_score
    confidence = (total_score / 3) * 100
    palm_detected = total_score >= 2
    return palm_detected, confidence

# === Variabel kontrol ===
last_gesture = ""
last_time = 0
cooldown = 2.0
first_hand_detected = False
first_detect_time = 0
initial_delay = 3  # delay 3 detik saat tangan pertama kali muncul

# === Loop utama ===
while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    gesture_text = ""
    palm_status = "Tidak ada tangan terdeteksi"

    # Jika tangan terdeteksi
    if results.multi_hand_landmarks:
        if not first_hand_detected:
            first_hand_detected = True
            first_detect_time = time.time()
            print("Tangan pertama terdeteksi, tunggu 3 detik sebelum mulai...")
            speak("Tangan terdeteksi, mohon tunggu tiga detik.")

        # Masa delay awal
        if time.time() - first_detect_time < initial_delay:
            remaining = int(initial_delay - (time.time() - first_detect_time))
            cv2.putText(img, f"Menunggu {remaining} detik...", (40, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
        else:
            # === Proses gesture setelah delay ===
            h, w, c = img.shape
            hand_data = []

            for handLms in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)
                is_palm, conf = is_palm_facing_camera_advanced(img, handLms)
                fingers = finger_status(handLms, h, w)
                hand_data.append({'is_palm': is_palm, 'fingers': fingers, 'conf': conf})

            num_hands = len(hand_data)

            if num_hands == 2:
                palm_count = sum(1 for h in hand_data if h['is_palm'])
                if palm_count >= 1:
                    open_hands = [sum(h['fingers']) for h in hand_data]
                    if all(f >= 4 for f in open_hands):
                        gesture_text = "Absolute Cinema 🎬"
                        palm_status = f"2 Telapak Tangan ({palm_count}/2)"
                    else:
                        palm_status = f"2 Tangan (Telapak: {palm_count}/2)"
                else:
                    palm_status = "2 tangan tapi bukan telapak"
            elif num_hands == 1:
                hand = hand_data[0]
                fingers = hand['fingers']
                conf = hand['conf']
                palm_status = f"1 Tangan ({'Telapak' if hand['is_palm'] else 'Punggung'}) {conf:.0f}%"

                if fingers == [0,0,0,0,0]:
                    gesture_text = "Salam kenal!"
                elif fingers == [0,1,1,1,1]:
                    gesture_text = "Halo!"
                elif fingers == [1,0,0,0,0]:
                    gesture_text = "Jempol ke atas"
                elif fingers == [0,1,0,0,0]:
                    gesture_text = "Perkenalkan, nama saya Nasya"
                elif fingers == [0,1,1,0,0]:
                    gesture_text = "Saya dari Fakultas Sains dan Teknologi"
                elif fingers == [0,1,1,1,0]:
                    gesture_text = "Hobi saya nyetir"
                elif fingers == [1,1,1,1,1]:
                    gesture_text = "Senang bertemu dengan Anda semua!"
                elif fingers == [1,1,0,0,1]:
                    gesture_text = "Kelas king!"
    else:
        first_hand_detected = False  # Reset jika tangan hilang

    # === Bicara hanya jika gesture baru & cooldown selesai ===
    current_time = time.time()
    if gesture_text and gesture_text != last_gesture and (current_time - last_time) > cooldown and not pygame.mixer.music.get_busy():
        last_gesture = gesture_text
        last_time = current_time
        speak(gesture_text)

    # === Tampilkan hasil hanya sekali ===
    cv2.putText(img, palm_status, (40, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,0), 2)
    if gesture_text:
        cv2.putText(img, gesture_text, (40, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0,255,0), 3)
    else:
        cv2.putText(img, "Tunjukkan telapak tangan 👋", (40, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200,200,200), 2)

    cv2.imshow("Hand Gesture Recognition - Single Camera", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
pygame.mixer.quit()
