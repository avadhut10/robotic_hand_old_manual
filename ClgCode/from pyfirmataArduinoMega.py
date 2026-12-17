from pyfirmata import ArduinoMega
import tkinter as tk

# Define the port where the Arduino Mega is connected
port = 'COM17'

# Create a new Arduino Mega board instance
board = ArduinoMega(port)

# Servo configurations with pin numbers and angle ranges
servo_pins = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
servo_positions = [37, 58, 0, 20, 180, 2, 0, 20, 0, 0]

# Initialize servo objects
servos = [board.get_pin(f"d:{pin}:s") for pin in servo_pins]

# Function to move all servos to the given positions
def move_all_servos():
    for servo, position in zip(servos, servo_positions):
        servo.write(position)

# Create the GUI
root = tk.Tk()
root.title("Servo Control")

# Create a button to move all servos to the given positions
move_button = tk.Button(root, text="Move All Servos", command=move_all_servos)
move_button.pack(padx=10, pady=5)

# Function to close the Arduino connection when the GUI is closed
def on_closing():
    board.exit()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
