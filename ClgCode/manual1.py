from pyfirmata import ArduinoMega
import tkinter as tk
from tkinter import ttk

# Define the port where the Arduino Mega is connected
port = 'COM18'

# Create a new Arduino Mega board instance
board = ArduinoMega(port)

# Servo configurations with pin numbers and angle ranges
servo_configs = [
    {"pin": 2, "min_angle": 0, "max_angle": 180},   # Servo 1
    {"pin": 3, "min_angle": 20, "max_angle": 120},    # Servo 2
    {"pin": 13, "min_angle": 0, "max_angle": 180},  # Servo 3
    {"pin": 5, "min_angle": 0, "max_angle": 20},  # Servo 3
    {"pin": 6, "min_angle": 0, "max_angle": 180},  # Servo 3
    {"pin": 7, "min_angle": 0, "max_angle": 30},  # Servo 3
    {"pin": 8, "min_angle": 0, "max_angle": 180},  # Servo 3
    {"pin": 9, "min_angle": 0, "max_angle": 20},  # Servo 3
    {"pin": 10, "min_angle":0, "max_angle": 180},  # Servo 3
    {"pin": 11, "min_angle":0, "max_angle": 30},  # Servo 3
    {"pin": 12, "min_angle":0, "max_angle": 100},  # Servo 3
    # Add more servo configurations as needed
]

# Initialize an empty list to hold the servo objects
servos = []

# Attach servo motors based on configurations
for config in servo_configs:
    servo = board.get_pin(f"d:{config['pin']}:s")
    servos.append({"servo": servo, "min_angle": config["min_angle"], "max_angle": config["max_angle"]})

# Function to update the servo angle based on the slider value
def update_servo(servo_index, value):
    angle = int(float(value))  # Convert float to int
    servo = servos[servo_index]["servo"]
    min_angle = servos[servo_index]["min_angle"]
    max_angle = servos[servo_index]["max_angle"]
    angle = min(max(angle, min_angle), max_angle)  # Clamp angle to the servo's range
    servo.write(angle)
    angle_labels[servo_index].config(text=f"{angle}")

# Function to move all servos to predefined positions
def move_to_predefined_positions():
    predefined_positions = [180, 100, 0, 16, 0, 6, 180, 18, 0, 0,44]  # Define the predefined positions
    for i, pos in enumerate(predefined_positions):
        servo = servos[i]["servo"]
        servo.write(pos)
        angle_labels[i].config(text=f"{pos}")

# Function to move all servos to other predefined positions
def move_to_other_positions():
    other_positions = [37, 58, 0, 20, 180, 2, 0, 20, 0, 0,44]  # Define the other predefined positions
    for i, pos in enumerate(other_positions):
        servo = servos[i]["servo"]
        servo.write(pos)
        angle_labels[i].config(text=f"{pos}")

# Function to move all servos to another set of predefined positions
def move_to_another_positions():
    another_positions = [8, 12, 55, 20, 159, 0, 0, 20, 0, 0,44]  # Define another set of predefined positions
    for i, pos in enumerate(another_positions):
        servo = servos[i]["servo"]
        servo.write(pos)
        angle_labels[i].config(text=f"{pos}")

# Function to move all servos to a custom set of positions
def move_to_custom_positions():
    custom_positions = [0, 5, 0, 20, 180, 0, 0, 20, 0, 0,44]  # Define a custom set of predefined positions
    for i, pos in enumerate(custom_positions):
        servo = servos[i]["servo"]
        servo.write(pos)
        angle_labels[i].config(text=f"{pos}")

# Create the GUI
root = tk.Tk()
root.title("Servo Control")

# Create empty list to hold angle label widgets
angle_labels = []

# Create style for sliders
style = ttk.Style()
style.theme_use("default")
style.configure("Horizontal.TScale", background="lightgray", thickness=10, troughcolor="gray", sliderlength=20)

# Create sliders for the servo angles
for i, config in enumerate(servo_configs):
    frame = ttk.Frame(root)
    frame.pack(padx=10, pady=5, fill=tk.X)

    angle_label = ttk.Label(frame, text=f"Servo {i + 1}: {config['min_angle']}")
    angle_label.pack(side=tk.LEFT, padx=5)

    scale = ttk.Scale(frame, from_=config["min_angle"], to=config["max_angle"], orient=tk.HORIZONTAL, command=lambda value, servo_index=i: update_servo(servo_index, value), style="Horizontal.TScale", length=100)
    scale.pack(side=tk.LEFT, fill=tk.X, expand=True)

    angle_labels.append(angle_label)

# Create a button to move all servos to predefined positions
move_button = ttk.Button(root, text="Move to Predefined Positions", command=move_to_predefined_positions)
move_button.pack(padx=10, pady=5)

# Create a button to move all servos to other predefined positions
other_button = ttk.Button(root, text="Move to Other Positions", command=move_to_other_positions)
other_button.pack(padx=10, pady=5)

# Create a button to move all servos to another set of predefined positions
another_button = ttk.Button(root, text="Move to Another Positions", command=move_to_another_positions)
another_button.pack(padx=10, pady=5)

# Create a button to move all servos to a custom set of positions
custom_button = ttk.Button(root, text="Move to Custom Positions", command=move_to_custom_positions)
custom_button.pack(padx=10, pady=5)

# Function to close the Arduino connection when the GUI is closed
def on_closing():
    board.exit()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
