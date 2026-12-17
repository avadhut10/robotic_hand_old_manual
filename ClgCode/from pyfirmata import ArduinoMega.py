from pyfirmata import ArduinoMega
import tkinter as tk
from tkinter import ttk
import speech_recognition as sr
from threading import Thread

# Define the port where the Arduino Mega is connected
port = 'COM18'

# Create a new Arduino Mega board instance
board = ArduinoMega(port)

# Servo configurations with pin numbers and angle ranges
servo_configs = [
    {"pin": 2, "min_angle": 0, "max_angle": 180},   # Servo 1
    {"pin": 3, "min_angle": 0, "max_angle": 100},    # Servo 2
    {"pin": 4, "min_angle": 0, "max_angle": 180},  # Servo 3
    {"pin": 5, "min_angle": 0, "max_angle": 20},  # Servo 3
    {"pin": 6, "min_angle": 0, "max_angle": 180},  # Servo 3
    {"pin": 7, "min_angle": 0, "max_angle": 30},  # Servo 3
    {"pin": 8, "min_angle": 0, "max_angle": 180},  # Servo 3
    {"pin": 9, "min_angle": 0, "max_angle": 20},  # Servo 3
    {"pin": 10, "min_angle":0, "max_angle": 180},  # Servo 3
    {"pin": 11, "min_angle":0, "max_angle": 30},  # Servo 3
    {"pin": 12, "min_angle":0, "max_angle": 100},  # Servo 3
]

# Initialize an empty list to hold the servo objects
servos = []

# Attach servo motors based on configurations
for config in servo_configs:
    servo = board.get_pin(f'd:{config["pin"]}:s')
    servos.append({"servo": servo, "min_angle": config["min_angle"], "max_angle": config["max_angle"]})

# Function to update the servo angle based on the slider value
def update_servo(servo_index, value):
    angle = int(float(value))
    servo = servos[servo_index]["servo"]
    min_angle = servos[servo_index]["min_angle"]
    max_angle = servos[servo_index]["max_angle"]
    angle = min(max(angle, min_angle), max_angle)
    servo.write(angle)
    angle_labels[servo_index].config(text=f"{angle}°")

# Function to listen for a voice command and execute actions
# Function to listen for a voice command and execute actions
def listen_for_command():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Please say something")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
    try:
        command = recognizer.recognize_google(audio).lower()
        print("You said: " + command)
        if "open" in command:
            print("Moving all servos to predefined positions")
            predefined_positions = [150, 100, 180, 20, 0, 0, 180, 20, 180, 0, 44]
        elif "close" in command:
            print("Moving all servos to close positions")
            predefined_positions = [37, 58, 0, 20, 180, 2, 0, 20, 0, 0, 44]
        elif "tripod" in command:
            print("Moving all servos to tripod positions")
            predefined_positions = [87, 40, 67, 20, 81, 0, 20, 0, 0, 44]
        else:
            print("Command not recognized")
            return
        for i, pos in enumerate(predefined_positions):
            servo = servos[i]["servo"]
            servo.write(pos)
            angle_labels[i].config(text=f"{pos}")
    except sr.UnknownValueError:
        print("Google Speech Recognition could not understand audio")
    except sr.RequestError as e:
        print("Could not request results from Google Speech Recognition service; {e}")


# Create the GUI
root = tk.Tk()
root.title("Servo Control with Voice Command")

# Create empty list to hold angle label widgets
angle_labels = []

# Create sliders for the servo angles
for i, config in enumerate(servo_configs):
    frame = ttk.Frame(root)
    frame.pack(padx=10, pady=5, fill=tk.X)

    angle_label = ttk.Label(frame, text=f"Servo {i+1}: {config['min_angle']}°")
    angle_label.pack(side=tk.LEFT, padx=5)

    scale = ttk.Scale(frame, from_=config["min_angle"], to=config["max_angle"], orient=tk.HORIZONTAL, command=lambda value, servo_index=i: update_servo(servo_index, value))
    scale.pack(side=tk.LEFT, fill=tk.X, expand=True)

    angle_labels.append(angle_label)

# Function to handle voice command button press
def handle_voice_command():
    thread = Thread(target=listen_for_command)
    thread.start()

# Create a button to start voice command listening
voice_command_button = ttk.Button(root, text="Start Voice Command", command=handle_voice_command)
voice_command_button.pack(padx=10, pady=5)

root.mainloop()
