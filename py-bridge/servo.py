from gpiozero import AngularServo
import time
from time import sleep

# these defaults are for the 5g hobby motor i think
class Servo:
	def __init__(self, spin=18, epin=19, wpin=23,
				min_angle=0, max_angle=180,
				min_pulse_width=0.0007, max_pulse_width=0.0023):
		#AngularServo(18, min_angle=0, max_angle=180, min_pulse_width=0.002500, max_pulse_width=0.000500)
		self.shoulder = AngularServo(
			spin,
			min_angle=0,
			max_angle=180,
			# these were reversed tho from calibration butttttttttttt huuuh smaller was maxed
			#min_pulse_width=0.000500,
			# this one currently
			#min_pulse_width=0.000980,
			min_pulse_width=0.0005,
			max_pulse_width=0.001833
			#max_pulse_width=0.002500
			# this one currently
			#max_pulse_width=0.002320
		) 
		self.elbow = AngularServo(
			epin,
			min_angle=0,
			max_angle=180,
			min_pulse_width=0.0005,
			max_pulse_width=0.001833
		)
		self.wrist = AngularServo(
			wpin,
			min_angle=min_angle,
			max_angle=max_angle,
			min_pulse_width=0.0005,
			max_pulse_width=0.0025
		)

		self.arm = {"shoulder": self.shoulder, "elbow": self.elbow, "wrist": self.wrist}

	def rest(self):
		#self.shoulder.angle = 0
		self.elbow.angle = 0
		self.wrist.angle = 0
	
	def move_shoulder(self, ang):
		self.shoulder.angle = ang

	def move_elbow(self, ang):
		self.elbow.angle = ang

	def move_wrist(self, ang):
		self.wrist.angle = ang

	def point_at_face(self, x, y, ymin=0, ymax=250, amin=90, amax=180):
		#print("x: ", x)
		self.shoulder.angle = x*0.45
		#print(f"angle: {self.shoulder.angle}\n")
		#self.elbow.angle = 180-y*0.3
		proportion = (y - ymin) / (ymax - ymin)
		a_target = amin + proportion * (amax - amin)
		if a_target > 180:
			a_target = 180
		self.elbow.angle = a_target
		#self.wrist.angle = 120
		#self.wrist.angle = 90
		self.wrist.angle = a_target

	def y_range(self):
		print('y_range function')
		self.wrist.angle = 120
		for ang in range(0,181,45):
			self.elbow.angle = ang
			time.sleep(2)

	def x_range(self):
		print('x_range function')
		for ang in range(0,181,5):
			print(f"\nmove to {ang}? press q to quit. press enter to continue.")
			key = input().strip()
			if key.lower() == 'q':
				break
			self.shoulder.angle = ang
			print(f"moved to angle: {ang} degrees")
			#time.sleep(2)

	def range(self, joint):
		print('x_range function')
		for ang in range(0,181,5):
			print(f"\nmove to {ang}? press q to quit. press enter to continue.")
			key = input().strip()
			if key.lower() == 'q':
				break
			self.arm[joint].angle = ang
			print(f"moved to angle: {ang} degrees")

	def oscillate(self, x, y, ymin=0, ymax=250, amin=90, amax=180):
		time.sleep(1)
		self.point_at_face(x, y, ymin=ymin, ymax=ymax, amin=amin, amax=amax)
		time.sleep(1)
		self.rest()
