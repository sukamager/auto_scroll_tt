import cv2
import mediapipe as mp
import pyttsx3
import time

# --- TTS ---
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def speak(text):
    engine.say(text)
    engine.runAndWait()

# --- MEDIAPIPE ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# --- KAMERA ---
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# --- STATE ---
last_gesture = ""
last_time = 0
cooldown = 2  # detik biar nggak spam

# --- DETEKSI GESTURE ---
def detect_gesture(hand_landmarks):
    tips = [8, 12, 16, 20]
    count = 0

    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            count += 1

    if count == 0:
        return "Halo"
    elif count == 1:
        return "Saya ilul"
    elif count == 2:
        return "Lulusan Smk Nuris"
    elif count >= 4:
        return "Salam Kenal Semua"
    return None

print("SUKAMAGER Gesture Translator Aktif!")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    current_text = ""

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            gesture = detect_gesture(hand_landmarks)

            if gesture:
                current_text = gesture

                # Anti spam suara
                now = time.time()
                if gesture != last_gesture or (now - last_time > cooldown):
                    speak(gesture)
                    last_gesture = gesture
                    last_time = now

    # --- TAMPILKAN TEKS ---
    if current_text:
        cv2.putText(frame, current_text, (50,100),
            cv2.FONT_HERSHEY_SIMPLEX, 1.5,
            (255,255,255), 6)

        cv2.putText(
            frame,
            current_text,
            (50, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 0, 0),
            3
        )

    cv2.imshow("SUKAMAGER Translator", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()