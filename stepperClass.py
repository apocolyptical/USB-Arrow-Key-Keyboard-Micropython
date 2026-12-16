from gpiozero import OutputDevice
from time import sleep
import threading

class StepperMotor:
    def __init__(self, IN1, IN2, IN3, IN4):
        self.IN1 = OutputDevice(IN1)
        self.IN2 = OutputDevice(IN2)
        self.IN3 = OutputDevice(IN3)
        self.IN4 = OutputDevice(IN4)
        self.isRunning = True
        self.fullStepSequence = [
        [1, 0, 0, 1], 
        [1, 1, 0, 0], 
        [0, 1, 1, 0],
        [0, 0, 1, 1]
        ]
    
    def endMotor(self):
        print("Motor Ended")
        self.isRunning = False

    def setStep(self, stepList):
        self.IN1.value = stepList[0]
        self.IN2.value = stepList[1]
        self.IN3.value = stepList[2]
        self.IN4.value = stepList[3]

    def forward(self, stepCount=0, speed=1, background=True):
        if background:
            backgroundThread = threading.Thread(target=self.forward, args=(stepCount, speed, False))
            backgroundThread.start()
            return

        
        print("Thread working")
        self.isRunning = True

        try:
            if stepCount == 0:
                while True:
                    for stepList in self.fullStepSequence:
                        self.setStep(stepList)
                        sleep(0.005 / speed)
                    if not self.isRunning:
                        self.setStep([0, 0, 0, 0,])
                        return

            else:
                for i in range(stepCount):
                    for stepList in self.fullStepSequence:
                        self.setStep(stepList)
                        sleep(0.005 / speed)
                    if not self.isRunning:
                        self.setStep([0, 0, 0, 0,])
                        return
                    
        except KeyboardInterrupt:
                print("User ended script")

    def backward(self, stepCount=0, speed=1):
        self.isRunning = True

        try:
            if stepCount == 0:
                while True:
                    for stepList in reversed(self.fullStepSequence):
                        self.setStep(stepList)
                        sleep(0.005 / speed)
                    if not self.isRunning:
                        self.setStep([0, 0, 0, 0,])
                        return
                    

            else:
                for i in range(stepCount):
                    for stepList in reversed(self.fullStepSequence):
                        self.setStep(stepList)
                        sleep(0.005 / speed)
                    if not self.isRunning:
                        self.setStep([0, 0, 0, 0,])
                        return
                    
        except KeyboardInterrupt:
                print("User ended script")
