"""Hand gesture based music controller.

Controls media playback using webcam hand gestures:
- Open palm (5 fingers): Play/Pause toggle
- Thumbs up: Volume up
- Thumbs down: Volume down
- One finger (index): Next track
- Two fingers (index + middle): Previous track

Dependencies:
    pip install opencv-python mediapipe pyautogui
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import List, Optional

import cv2
import mediapipe as mp
import pyautogui


# Prevent pyautogui fail-safe interruptions when cursor reaches screen corner.
pyautogui.FAILSAFE = False


@dataclass
class CooldownAction:
    """Handle action cooldowns so gestures do not fire repeatedly."""

    cooldown_seconds: float
    _last_fired_at: float = 0.0

    def ready(self) -> bool:
        return (time.time() - self._last_fired_at) >= self.cooldown_seconds

    def fire(self, action) -> bool:
        if not self.ready():
            return False
        action()
        self._last_fired_at = time.time()
        return True


class GestureMusicController:
    """Detect gestures from hand landmarks and map them to media controls."""

    def __init__(self) -> None:
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        )

        self.actions = {
            "play_pause": CooldownAction(1.2),
            "volume_up": CooldownAction(0.45),
            "volume_down": CooldownAction(0.45),
            "next_track": CooldownAction(0.9),
            "prev_track": CooldownAction(0.9),
        }

    def _count_fingers(self, landmarks) -> List[bool]:
        """Return [thumb, index, middle, ring, pinky] as open/closed booleans."""
        tips = [4, 8, 12, 16, 20]
        pip_joints = [2, 6, 10, 14, 18]

        finger_open = []

        # Thumb: compare x for simple single-hand case (camera mirrored in preview).
        thumb_open = landmarks.landmark[tips[0]].x < landmarks.landmark[pip_joints[0]].x
        finger_open.append(thumb_open)

        # Other fingers: tip above PIP joint means finger is up.
        for tip, pip in zip(tips[1:], pip_joints[1:]):
            finger_open.append(landmarks.landmark[tip].y < landmarks.landmark[pip].y)

        return finger_open

    def _gesture_from_fingers(self, fingers: List[bool], landmarks) -> Optional[str]:
        thumb, index, middle, ring, pinky = fingers
        total_open = sum(fingers)

        # Strongly separated gestures for reliability.
        if total_open == 5:
            return "play_pause"

        if index and not middle and not ring and not pinky:
            return "next_track"

        if index and middle and not ring and not pinky:
            return "prev_track"

        # Thumb direction checks.
        thumb_tip = landmarks.landmark[4]
        thumb_ip = landmarks.landmark[3]

        if thumb and thumb_tip.y < thumb_ip.y and not index and not middle and not ring and not pinky:
            return "volume_up"

        if thumb and thumb_tip.y > thumb_ip.y and not index and not middle and not ring and not pinky:
            return "volume_down"

        return None

    def _trigger_action(self, gesture: str) -> None:
        key_map = {
            "play_pause": "playpause",
            "volume_up": "volumeup",
            "volume_down": "volumedown",
            "next_track": "nexttrack",
            "prev_track": "prevtrack",
        }

        action = self.actions[gesture]
        action.fire(lambda: pyautogui.press(key_map[gesture]))

    def run(self) -> None:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Unable to open webcam. Check camera permissions/device.")

        print("\nGesture Music Controller running...")
        print("Press 'q' to quit.")

        active_label = "No hand"

        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    continue

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = self.hands.process(rgb)

                if result.multi_hand_landmarks:
                    hand_landmarks = result.multi_hand_landmarks[0]
                    self.mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                    )

                    fingers = self._count_fingers(hand_landmarks)
                    gesture = self._gesture_from_fingers(fingers, hand_landmarks)

                    if gesture is not None:
                        self._trigger_action(gesture)
                        active_label = gesture.replace("_", " ").title()
                    else:
                        active_label = "Unknown gesture"
                else:
                    active_label = "No hand"

                cv2.putText(
                    frame,
                    f"Gesture: {active_label}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2,
                )
                cv2.putText(
                    frame,
                    "Open palm=Play/Pause | 1 finger=Next | 2 fingers=Prev",
                    (20, frame.shape[0] - 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    1,
                )
                cv2.putText(
                    frame,
                    "Thumb up/down=Volume up/down",
                    (20, frame.shape[0] - 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    1,
                )

                cv2.imshow("Maestro Gesture Controller", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()


def main() -> None:
    GestureMusicController().run()


if __name__ == "__main__":
    main()
