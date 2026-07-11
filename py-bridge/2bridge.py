import socket
import json
from gpiozero import AngularServo
import time

# ---------------------------
# TCP server to Node
# ---------------------------
server = socket.socket()
server.bind(('0.0.0.0', 4000))
server.listen(1)
print("Waiting for Node connection...")
conn, addr = server.accept()
print(f"Node connected: {addr}")

# ---------------------------
# Servo setup (pins for shoulder, elbow, wrist)
# ---------------------------
shoulder_servo = AngularServo(
    18, min_angle=0, max_angle=180, min_pulse_width=0.0005, max_pulse_width=0.001833
)
elbow_servo = AngularServo(
    19, min_angle=0, max_angle=180, min_pulse_width=0.0005, max_pulse_width=0.001833
)
wrist_servo = AngularServo(
    23, min_angle=0, max_angle=180, min_pulse_width=0.0005, max_pulse_width=0.0025
)

# ---------------------------
# Sensitivity / mapping settings
# ---------------------------
MAX_BETA = 40    # max tilt in degrees for elbow (up/down)
MAX_GAMMA = 30   # max tilt in degrees for shoulder (left/right)
DEADZONE = 2     # ignore tiny hand tremors
SMOOTH = 0.2     # 0..1, lower = smoother / slower

# store previous angles for smoothing
prev_shoulder = 90
prev_elbow = 90

def clamp(x, mn, mx):
    return max(mn, min(mx, x))

# ---------------------------
# Main loop
# ---------------------------
try:
	buffer = ""
	while True:
		data = conn.recv(1024).decode()
		if not data:
			break
		buffer += data
		while "\n" in buffer:
			line, buffer = buffer.split("\n", 1)
			msg = json.loads(line)

			# get averages from Node
			beta = msg.get("avgBeta", 0)
			gamma = msg.get("avgGamma", 0)

			# ---------------------------
			# Apply deadzone
			# ---------------------------
			if abs(beta) < DEADZONE:
				beta = 0
			if abs(gamma) < DEADZONE:
				gamma = 0

			# ---------------------------
			# Clamp to max comfortable tilt
			# ---------------------------
			beta  = clamp(beta,  -MAX_BETA,  MAX_BETA)
			gamma = clamp(gamma, -MAX_GAMMA, MAX_GAMMA)

			# ---------------------------
			# Map to servo angles (0-180)
			# Neutral = 90, tilt max = ±45
			# ---------------------------
			shoulder = 90 + (gamma / MAX_GAMMA) * 45   # left/right
			elbow    = 90 + (beta  / MAX_BETA)  * 45   # up/down
			#elbow = 180 - elbow  # optional invert if servo moves opposite

			# ---------------------------
			# Optional smoothing
			# ---------------------------
			shoulder = prev_shoulder * (1 - SMOOTH) + shoulder * SMOOTH
			elbow    = prev_elbow * (1 - SMOOTH) + elbow * SMOOTH

			prev_shoulder = shoulder
			prev_elbow = elbow

			# ---------------------------
			# Send to servo
			# ---------------------------
			shoulder_servo.angle = shoulder
			elbow_servo.angle = elbow
			# wrist can be added later if desired
			# wrist_servo.angle = ...

			# ---------------------------
			# Debug output
			# ---------------------------
			count = msg.get('cCount', 0)
			avg = msg.get('avg', 0)
			print(f"avg accel: {avg:.2f} avg beta: {beta:.2f} avg gamma: {gamma:.2f} "
				  f"-> shoulder: {shoulder:.1f}, elbow: {elbow:.1f} from {count} clients")
except KeyboardInterrupt:
	print("\nShutting down gracefully...")

finally:
    conn.close()      # close the client connection
    server.close()    # release the port
    arm.rest()        # optional: move servos to safe position
    sys.exit(0)
