from pyfirmata import Arduino, util
import time

# Initialize the Arduino board
board = Arduino('COM13')  # Replace 'COMx' with your Arduino port

# Start an iterator thread to read analog input
it = util.Iterator(board)
it.start()

# Define the analog pin for the force sensor and servo pin for the servo motor
force_pin = board.get_pin('a:0:i')
servo_pin = board.get_pin('d:9:s')  # Assuming the servo is connected to digital pin 9

# Define initial servo position
servo_position = 0 # Adjust as needed for your setup

# Main loop to read force sensor and control servo
while True:
    force_value = force_pin.read()
    if force_value is not None:
        # Convert the analog value (0-1) to force value
        force_value = (force_value * 1023) / 10.0  # Assuming the sensor range is 0-10N
        print("Force Value:", force_value)
        
        # Move the servo motor based on force sensor value
        if force_value < 50:
            servo_position += 1  # Move servo to increase force
        elif force_value > 50:
            servo_position -= 1  # Move servo to decrease force
        
        # Clamp servo position to valid range (0-180)
        servo_position = max(0, min(180, servo_position))
        
        # Set the servo position
        board.digital[servo_pin.pin_number].write(servo_position)
        
        # Print servo position
        print("Servo Position:", servo_position)
    
    time.sleep(0.1)  # Delay between readings
