import socket
import json
import sys
import time
from gpiozero import AngularServo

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
# Servo setup (pins for shoulder, elbow, wrist, bubble)
# ---------------------------
shoulder_servo = AngularServo(
    18, min_angle=0, max_angle=180, min_pulse_width=0.0005, max_pulse_width=0.001833
)
elbow_servo = AngularServo(
    19, min_angle=0, max_angle=180, min_pulse_width=0.0005, max_pulse_width=0.001833
)

# 🔹BUBBLE SERVO
bubble_servo = AngularServo(
    14, min_angle=180, max_angle=0,  # reversed direction
    min_pulse_width=0.0005, max_pulse_width=0.0025
)

# ---------------------------
# Sensitivity / mapping settings
# ---------------------------
MAX_BETA = 40    # max tilt in degrees for elbow (up/down)
MAX_GAMMA = 30   # max tilt in degrees for shoulder (left/right)
DEADZONE = 2     # ignore tiny hand tremors
SMOOTH = 0.2     # 0..1, lower = smoother / slower

# ---------------------------
# 🔹Bubble trigger settings
# ---------------------------
TARGET_BETA  = 0    # target collective angle (up/down)
TARGET_GAMMA = 0    # target collective angle (left/right)
BETA_TOL     = 10   # allowable +/- range (deg)
GAMMA_TOL    = 10
TRIGGER_DELAY = 2.0 # seconds everyone must stay in range
BUBBLE_ON_ANGLE  = 148
BUBBLE_OFF_ANGLE = 0
BUBBLE_ON_TIME   = 3.0

# state tracking
prev_shoulder = 90
prev_elbow = 90
last_in_range = None
bubble_fired = False

def clamp(x, mn, mx):
    return max(mn, min(mx, x))

def monotonic():
    from time import monotonic as m
    return m()

def maybe_fire_bubble(beta, gamma):
    """Fire bubble gun if collective angles stay inside window long enough."""
    global last_in_range, bubble_fired
    in_zone = (abs(beta - TARGET_BETA) <= BETA_TOL and
               abs(gamma - TARGET_GAMMA) <= GAMMA_TOL)

    if in_zone:
        if last_in_range is None:
            last_in_range = monotonic()
        elif not bubble_fired and (monotonic() - last_in_range) >= TRIGGER_DELAY:
            print("🎯 Target reached! Firing bubble gun…")
            bubble_servo.angle = BUBBLE_ON_ANGLE
            time.sleep(BUBBLE_ON_TIME)
            bubble_servo.angle = BUBBLE_OFF_ANGLE
            bubble_fired = True
    else:
        last_in_range = None
        bubble_fired = False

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

            # Deadzone
            if abs(beta) < DEADZONE: beta = 0
            if abs(gamma) < DEADZONE: gamma = 0

            # Clamp
            beta  = clamp(beta,  -MAX_BETA,  MAX_BETA)
            gamma = clamp(gamma, -MAX_GAMMA, MAX_GAMMA)

            # Map to servo angles (0-180)
            shoulder = 90 + (gamma / MAX_GAMMA) * 45
            elbow    = 90 + (beta  / MAX_BETA)  * 45

            # Smooth
            shoulder = prev_shoulder * (1 - SMOOTH) + shoulder * SMOOTH
            elbow    = prev_elbow * (1 - SMOOTH) + elbow * SMOOTH
            prev_shoulder, prev_elbow = shoulder, elbow

            # Send to arm servos
            shoulder_servo.angle = shoulder
            elbow_servo.angle = elbow
            # wrist_servo.angle = ... (optional)

            # 🔹Bubble check
            maybe_fire_bubble(beta, gamma)

            # Debug
            count = msg.get('cCount', 0)
            avg   = msg.get('avg', 0)
            print(f"avg accel: {avg:.2f} avg beta: {beta:.2f} avg gamma: {gamma:.2f} "
                  f"-> shoulder: {shoulder:.1f}, elbow: {elbow:.1f} from {count} clients")

except KeyboardInterrupt:
    print("\nShutting down gracefully...")

finally:
    conn.close()
    server.close()
    # Optionally park servos
    shoulder_servo.angle = 90
    elbow_servo.angle = 90
    bubble_servo.angle = BUBBLE_OFF_ANGLE
    sys.exit(0)
