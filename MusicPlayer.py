#!/usr/bin/env python3
# -*- coding: utf8 -*-
#
#    Copyright 2018 Daniel Perron
#
#    Base on Mario Gomez <mario.gomez@teubi.co>   MFRC522-Python
#
#    This file use part of MFRC522-Python
#    MFRC522-Python is a simple Python implementation for
#    the MFRC522 NFC Card Reader for the Raspberry Pi.
#
#    MFRC522-Python is free software:
#    you can redistribute it and/or modify
#    it under the terms of
#    the GNU Lesser General Public License as published by the
#    Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    MFRC522-Python is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Lesser General Public License for more details.
#
#    You should have received a copy of the
#    GNU Lesser General Public License along with MFRC522-Python.
#    If not, see <http://www.gnu.org/licenses/>.
#

from gpiozero import TonalBuzzer
from stepperClass import StepperMotor
import MFRC522
import signal
import playsound3

continue_reading = True

block = 6
useMotor = True

if useMotor:
    motor = StepperMotor(21, 20, 16, 25)

song = None
playingSong = None
oldUid = None
errorCount = 0

# function to read uid an conver it to a string

def uidToString(uid):
    mystring = ""
    for i in uid:
        mystring = format(i, '02X') + mystring
    return mystring


# Capture SIGINT for cleanup when the script is aborted
def end_read(signal, frame):
    global continue_reading
    print("Ctrl+C captured, ending read.")
    continue_reading = False

    if useMotor:
        motor.endMotor()

def getSong(songKey):
    match songKey:
        case [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]:
            return "onceUponATime.mp3"
        case [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 1]:
            return "bonetrousle.mp3"
        case [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 1, 2]:
            return "battleAgainstATrueHero.mp3"
        case [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 1, 2, 3]:
            return "lumiere.mp3"
        case [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]:
            return "bonetrousle.mp3"

def playSong():
    global song
    global playingSong

    if playingSong is not None:
        if playingSong.is_alive() :
            playingSong.stop()

    playingSong = playsound3.playsound(f"Songs/{song}", block=False)

    if useMotor:
        motor.forward()

def stopSong():
    global playingSong

    if playingSong is not None:
        if playingSong.is_alive:
            playingSong.stop()
    
    if useMotor and motor.isRunning:
        motor.endMotor()

# Hook the SIGINT
signal.signal(signal.SIGINT, end_read)

# Create an object of the class MFRC522
MIFAREReader = MFRC522.MFRC522()

# Welcome message
print("Welcome to the MFRC522 data read example")
print("Press Ctrl-C to stop.")

# This loop keeps checking for chips.
# If one is near it will get the UID and authenticate
while continue_reading:
    
    # Scan for cards
    (status, TagType) = MIFAREReader.MFRC522_Request(MIFAREReader.PICC_REQIDL)
    
    MIFAREReader.MFRC522_StopCrypto1()

    if status == MIFAREReader.MI_ERR:
        if errorCount < 5:
            errorCount += 1
        elif oldUid is not None:
            stopSong()
            oldUid = None
            print("Card removed")

    # If a card is found
    if status == MIFAREReader.MI_OK:
        errorCount = 0

        # Get the UID of the card
        (status, uid) = MIFAREReader.MFRC522_SelectTagSN()
        # If we have the UID, continue
        if status == MIFAREReader.MI_OK:
            
            if uid == oldUid:
                continue

            print ("Card detected")
            print("Card read UID: %s" % uidToString(uid))
            
            oldUid = uid # This allows nothing to happen if the same card is placed


            # We authenticate to read a specific block
            key = [0xFF, 0XFF, 0XFF, 0XFF, 0XFF, 0XFF]

            MIFAREReader.MFRC522_Auth(MIFAREReader.PICC_AUTHENT1A, block, key, uid)
            songKey = MIFAREReader.MFRC522_Get_Read_Data(block)
            song = getSong(songKey)

            if song == "error":
                print("error")

            playSong()

        else:
            print("Authentication error")

