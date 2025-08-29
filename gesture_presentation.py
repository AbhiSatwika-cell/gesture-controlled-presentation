import mediapipe as mp
import pyautogui
import time

# Mediapipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

# Variables for swipe detection
prev_x = None
prev_time = 0
gesture_cooldown = 1  # seconds to wait between gestures
last_gesture_time = 0

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)  # mirror effect
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    h, w, c = frame.shape

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Index finger tip
            index_x = int(hand_landmarks.landmark[8].x * w)
            index_y = int(hand_landmarks.landmark[8].y * h)

            # Thumb tip
            thumb_x = int(hand_landmarks.landmark[4].x * w)

            # Time for velocity calculation
            curr_time = time.time()

            if prev_x is not None:
                dx = index_x - prev_x
                dt = curr_time - prev_time

                if dt > 0:
                    velocity = dx / dt  # pixels per second

                    # Check for cooldown to avoid multiple triggers
                    if curr_time - last_gesture_time > gesture_cooldown:
                        if velocity > 1000:  # fast swipe right
                            pyautogui.press("right")
                            last_gesture_time = curr_time
                            cv2.putText(frame, "Next Slide", (50, 50),
                                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                        elif velocity < -1000:  # fast swipe left
                            pyautogui.press("left")
                            last_gesture_time = curr_time
                            cv2.putText(frame, "Previous Slide", (50, 100),
                                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            # Open palm detection (distance between thumb & index)
            if abs(index_x - thumb_x) > 150 and curr_time - last_gesture_time > gesture_cooldown:
                pyautogui.press("space")  # pause/resume
                last_gesture_time = curr_time
                cv2.putText(frame, "Pause/Resume", (50, 150),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            # Update previous values
            prev_x = index_x
            prev_time = curr_time

    cv2.imshow("Gesture Controlled Presentation", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

cap.release()
cv2.destroyAllWindows()
import cv2
