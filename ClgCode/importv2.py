import cv2
import mediapipe as mp
from mediapipe.framework.formats import landmark_pb2
import numpy as np
import asyncio
import time  
from pyfirmata import ArduinoMega

# Constants and controls
NUM_DOFS = 17
JOINT_DEADBAND = 2
MARGIN = 10
FONT_SIZE = 1
FONT_THICKNESS = 1
HANDEDNESS_TEXT_COLOR = (88, 205, 54)
port = 'COM17'
board = ArduinoMega('COM17')  # Replace with the port where your Arduino is connected

# Constants and controls
# ...
servo_pin = 2
servo_pin_1 = 4 
servo_pin_2 = 6
servo_pin_3 = 8
servo_pin_4 =10 # New servo pin for joint angle [5]
servo = board.get_pin('d:{0}:s'.format(servo_pin))
servo_1 = board.get_pin('d:{0}:s'.format(servo_pin_1)) 
servo_2 = board.get_pin('d:{0}:s'.format(servo_pin_2)) 
servo_3 = board.get_pin('d:{0}:s'.format(servo_pin_3)) 
servo_4 = board.get_pin('d:{0}:s'.format(servo_pin_4)) 
 # New servo instance for joint angle [5]
# Toggles
wrist_enabled = True
def draw_landmarks_on_image(rgb_image, detection_result):
    """Draws the hand landmarks on the image for debugging purposes."""
    hand_landmarks_list = detection_result.hand_landmarks
    handedness_list = detection_result.handedness
    annotated_image = np.copy(rgb_image)

    for idx in range(len(hand_landmarks_list)):
        hand_landmarks = hand_landmarks_list[idx]
        handedness = handedness_list[idx]

        hand_landmarks_proto = landmark_pb2.NormalizedLandmarkList()
        hand_landmarks_proto.landmark.extend([
            landmark_pb2.NormalizedLandmark(x=landmark.x, y=landmark.y, z=landmark.z) for landmark in hand_landmarks
        ])
        mp.solutions.drawing_utils.draw_landmarks(
            annotated_image,
            hand_landmarks_proto,
            mp.solutions.hands.HAND_CONNECTIONS,
            mp.solutions.drawing_styles.get_default_hand_landmarks_style(),
            mp.solutions.drawing_styles.get_default_hand_connections_style())

        height, width, _ = annotated_image.shape
        x_coordinates = [landmark.x for landmark in hand_landmarks]
        y_coordinates = [landmark.y for landmark in hand_landmarks]
        text_x = int(min(x_coordinates) * width)
        text_y = int(min(y_coordinates) * height) - MARGIN

        cv2.putText(annotated_image, f"{handedness[0].category_name}",
                    (text_x, text_y), cv2.FONT_HERSHEY_DUPLEX,
                    FONT_SIZE, HANDEDNESS_TEXT_COLOR, FONT_THICKNESS, cv2.LINE_AA)

        for i in range(21):
            cv2.putText(annotated_image, f"{i}",
                        (int(hand_landmarks[i].x * width), int(hand_landmarks[i].y * height)),
                        cv2.FONT_HERSHEY_DUPLEX,
                        FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)

    return annotated_image

def millis():
    """Get the current time in milliseconds."""
    return int(round(time.time() * 1000))

def angle_between(p1, midpt, p2, plane=np.array([1, 1, 1])):
    """Computes the angle between two 3d points and a midpoint"""
    ba = (p1 - midpt) * plane
    bc = (p2 - midpt) * plane

    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(cosine_angle)

    return np.degrees(angle)

def analyze_hand_landmarks(hand_landmarks):
    """Analyze the hand landmarks and return the joint angles."""
    hand_landmarks = hand_landmarks.hand_landmarks[0]
    num_landmarks = len(hand_landmarks)
    assert(num_landmarks == 21)

    joint_xyz = np.zeros((num_landmarks, 3))
    for i in range(num_landmarks):
        joint_xyz[i] = np.array([hand_landmarks[i].x, hand_landmarks[i].y, hand_landmarks[i].z])

    joint_angles = np.zeros(NUM_DOFS)

    joint_angles[0] = 180 - angle_between(joint_xyz[0], joint_xyz[5], joint_xyz[6]) - 10
    joint_angles[1] = 90 - angle_between(joint_xyz[9], joint_xyz[5], joint_xyz[6])
    joint_angles[2] = 180 - angle_between(joint_xyz[5], joint_xyz[6], joint_xyz[7])

    joint_angles[3] = 180 - angle_between(joint_xyz[0], joint_xyz[9], joint_xyz[10])
    joint_angles[4] = angle_between(joint_xyz[5], joint_xyz[9], joint_xyz[10]) - 90 - 15
    joint_angles[5] = 180 - angle_between(joint_xyz[9], joint_xyz[10], joint_xyz[11])

    joint_angles[6] = 180 - angle_between(joint_xyz[0], joint_xyz[13], joint_xyz[14])
    joint_angles[7] = angle_between(joint_xyz[9], joint_xyz[13], joint_xyz[14]) - 90
    joint_angles[8] = 180 - angle_between(joint_xyz[13], joint_xyz[14], joint_xyz[15])

    joint_angles[9] = 180 - angle_between(joint_xyz[0], joint_xyz[17], joint_xyz[18])
    joint_angles[10] = angle_between(joint_xyz[13], joint_xyz[17], joint_xyz[18]) - 90
    joint_angles[11] = 180 - angle_between(joint_xyz[17], joint_xyz[18], joint_xyz[19])

    joint_angles[12] = 180 - angle_between(joint_xyz[1], joint_xyz[2], joint_xyz[4])
    joint_angles[13] = 60 - angle_between(joint_xyz[2], joint_xyz[1], joint_xyz[5])
    joint_angles[14] = 180 - angle_between(joint_xyz[2], joint_xyz[3], joint_xyz[4])

    global wrist_enabled

    if wrist_enabled:
        joint_angles[15] = 90 - angle_between(joint_xyz[13], joint_xyz[0], (joint_xyz[0] + np.array([0, 0, 1])),
                                              plane=[0, 1, 1])
        joint_angles[16] = 90 - angle_between(joint_xyz[13], joint_xyz[0], (joint_xyz[0] + np.array([1, 0, 0])),
                                              plane=[1, 1, 0])
    else:
        joint_angles[15] = 0
        joint_angles[16] = 0
    
    return joint_angles


def draw_angles_on_image(image, joint_angles):
    """Draw the joint angles on the image for debugging purposes"""
    height, width, _ = image.shape

    for i in range(NUM_DOFS):
        cv2.putText(image, f"{i}: {int(joint_angles[i])}",
                    (int(width*0.05 + int(i/3)*width*0.1), int(height*0.1 + (i % 3)*height*0.05)),
                    cv2.FONT_HERSHEY_DUPLEX, FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)

    cv2.putText(image, "idx", (int(width*0.05), int(height*0.05)), cv2.FONT_HERSHEY_DUPLEX,
                FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)
    cv2.putText(image, "mid", (int(width*0.15), int(height*0.05)), cv2.FONT_HERSHEY_DUPLEX,
                FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)
    cv2.putText(image, "rng", (int(width*0.25), int(height*0.05)), cv2.FONT_HERSHEY_DUPLEX,
                FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)
    cv2.putText(image, "pnk", (int(width*0.35), int(height*0.05)), cv2.FONT_HERSHEY_DUPLEX,
                FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)
    cv2.putText(image, "thb", (int(width*0.45), int(height*0.05)), cv2.FONT_HERSHEY_DUPLEX,
                FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)
    cv2.putText(image, "wri", (int(width*0.55), int(height*0.05)), cv2.FONT_HERSHEY_DUPLEX,
                FONT_SIZE/2, (0, 0, 0), FONT_THICKNESS, cv2.LINE_AA)

    return image

async def hand_tracking():
    BaseOptions = mp.tasks.BaseOptions
    HandLandmarker = mp.tasks.vision.HandLandmarker
    HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode

    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=r'C:\Users\avadhut\Desktop\dexhand-ble-main\Python\models\hand_landmarker.task'),
        running_mode=VisionRunningMode.VIDEO)
    with HandLandmarker.create_from_options(options) as landmarker:
        cap = cv2.VideoCapture(0)

        ts = millis()

        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame = cv2.flip(frame, 1)

                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)

                detection_result = landmarker.detect_for_video(mp_image, millis()-ts)

                annotated_image = draw_landmarks_on_image(frame, detection_result)
                if detection_result.hand_landmarks:
                    joint_angles = analyze_hand_landmarks(detection_result)

                    if joint_angles is not None:
                        annotated_image = draw_angles_on_image(annotated_image, joint_angles)
                         # Map joint angle 2 to servo position for the first servo (joint angle [2])
                        servo_position = int(np.clip(np.interp(joint_angles[2], [0, 120], [120, 0]), 0, 220))
                        servo.write(servo_position)

                        servo_position_1 = int(np.clip(np.interp(joint_angles[5], [0, 120], [220, 0]), 0, 220))
                        servo_1.write(servo_position_1) 
                        
                        servo_position_2 = int(np.clip(np.interp(joint_angles[8], [0, 120], [220, 0]), 0, 220))
                        servo_2.write(servo_position_2)

                        servo_position_3 = int(np.clip(np.interp(joint_angles[11], [0, 120], [220, 0]), 0, 220))
                        servo_3.write(servo_position_3)                         
                        
                        servo_position_4 = int(np.clip(np.interp(joint_angles[15], [-30, 30], [220, 0]), 0, 220))
                        servo_4.write(servo_position_4)  
                    if detection_result.hand_landmarks:
                        joint_angles = analyze_hand_landmarks(detection_result)
                    if joint_angles is not None:
                        annotated_image = draw_angles_on_image(annotated_image, joint_angles)

                cv2.imshow('DexHand BLE', annotated_image)

                await asyncio.sleep(0.01)

                key = cv2.waitKey(1) & 0xFF

                if key == 27:
                    for task in asyncio.all_tasks():
                        task.cancel()
                elif key == ord('w'):
                    global wrist_enabled
                    wrist_enabled = not wrist_enabled
                    print(f"Wrist enabled: {wrist_enabled}")
                

                if detection_result.hand_landmarks:
                    joint_angles = analyze_hand_landmarks(detection_result)

                    if joint_angles is not None:
                        annotated_image = draw_angles_on_image(annotated_image, joint_angles)

                          # Check if the servo should not hold its position
                        # Map joint angles to servo positions and update servos
                        servo_position = int(np.clip(np.interp(joint_angles[2], [0, 120], [220, 0]), 0, 220))
                        servo.write(servo_position)

                        servo_position_1 = int(np.clip(np.interp(joint_angles[5], [0, 120], [220, 0]), 0, 220))
                        servo_1.write(servo_position_1)

                        servo_position_2 = int(np.clip(np.interp(joint_angles[8], [0, 120], [220, 0]), 0, 220))
                        servo_2.write(servo_position_2)

                        servo_position_3 = int(np.clip(np.interp(joint_angles[11], [0, 120], [220, 0]), 0, 220))
                        servo_3.write(servo_position_3)

                        servo_position_4 = int(np.clip(np.interp(joint_angles[15], [-30, 30], [220, 0]), 0, 220))
                        servo_4.write(servo_position_4)

            
                cv2.imshow('DexHand BLE', annotated_image)

                await asyncio.sleep(0.01)

        except asyncio.CancelledError:
            print('Hand tracking task has been cancelled.')
            cap.release()
            cv2.destroyAllWindows()
async def main():
    try:
        await hand_tracking()
    except asyncio.exceptions.CancelledError:
        print('Hand tracking task has been cancelled.')

asyncio.run(main())