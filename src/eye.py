import cv2
import mediapipe as mp
import pyautogui
import os

# mediapipe 0.10+ Tasks API
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions
from mediapipe.tasks.python.vision.core.vision_task_running_mode import VisionTaskRunningMode
from mediapipe import Image as MpImage, ImageFormat

_MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_landmarker.task")

cam = cv2.VideoCapture(0)

def eye_move():
    screen_w, screen_h = pyautogui.size()

    base_options = mp_python.BaseOptions(model_asset_path=_MODEL_PATH)
    options = FaceLandmarkerOptions(
        base_options=base_options,
        running_mode=VisionTaskRunningMode.IMAGE,
        num_faces=1,
        min_face_detection_confidence=0.5,
        min_face_presence_confidence=0.5,
        min_tracking_confidence=0.5,
        output_face_blendshapes=False,
        output_facial_transformation_matrixes=False,
    )

    with FaceLandmarker.create_from_options(options) as face_landmarker:
        while True:
            _, frame = cam.read()
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_h, frame_w, _ = frame.shape

            mp_image = MpImage(image_format=ImageFormat.SRGB, data=rgb_frame)
            result = face_landmarker.detect(mp_image)

            if result.face_landmarks:
                landmarks = result.face_landmarks[0]  # first face

                # Iris landmarks: indices 474-477 (eye tracking)
                for id, landmark in enumerate(landmarks[474:478]):
                    x = int(landmark.x * frame_w)
                    y = int(landmark.y * frame_h)
                    cv2.circle(frame, (x, y), 3, (0, 255, 0))
                    if id == 1:
                        screen_x = screen_w * landmark.x
                        screen_y = screen_h * landmark.y
                        pyautogui.moveTo(screen_x, screen_y)

                        # Blink detection using eye landmarks 145 and 159
                        left = [landmarks[145], landmarks[159]]
                        for lm in left:
                            x = int(lm.x * frame_w)
                            y = int(lm.y * frame_h)
                            cv2.circle(frame, (x, y), 3, (0, 255, 255))
                        if (left[0].y - left[1].y) < 0.004:
                            pyautogui.click()
                            pyautogui.sleep(1)

            cv2.imshow('Eye Controlled Mouse', frame)
            if cv2.waitKey(1) == 113:  # Q=113
                break

    cv2.destroyAllWindows()
