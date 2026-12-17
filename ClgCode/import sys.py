import sys
import time
from telemetrix import telemetrix
import msvcrt  # For Windows, to check for key press

# some globals
SERVO_PIN = 25  # Example pin for the servo motor

# Create a Telemetrix instance.
board = telemetrix.Telemetrix()

# Set the SERVO_PIN as a servo output pin
board.set_pin_mode_servo(SERVO_PIN)

# Function to check if a key is pressed (for Windows)
def is_key_pressed():
    return msvcrt.kbhit()

# Sweep the servo motor back and forth and provide feedback on the console.
try:
    while True:
        for angle in range(0, 180, 10):  # Rotate from 0 to 180 degrees in steps of 10
            print(f"Rotating servo to angle: {angle}")
            board.servo_write(SERVO_PIN, angle)
            time.sleep(0.5)

            # Check if 'q' key is pressed to exit
            if is_key_pressed() and msvcrt.getch() == b'q':
                raise KeyboardInterrupt

        for angle in range(180, 0, -10):  # Rotate from 180 to 0 degrees in steps of 10
            print(f"Rotating servo to angle: {angle}")
            board.servo_write(SERVO_PIN, angle)
            time.sleep(0.5)

            # Check if 'q' key is pressed to exit
            if is_key_pressed() and msvcrt.getch() == b'q':
                raise KeyboardInterrupt

except KeyboardInterrupt:
    # Move the servo to a neutral position before shutting down
    board.servo_write(SERVO_PIN, 90)
    board.shutdown()
    sys.exit(0)
