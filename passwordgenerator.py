import datetime
import psutil
import math
import time
from tqdm import tqdm

# It's testing the multithreading
import threading
from queue import Queue

import translationchaos

from story import generate_story

from random import randint
from random import random
from random import seed
from random import gauss
from random import choice

# A global collection of available characters used to construct the final password string.
CHARACTERS: list[str] = [
    'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
    'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z',
    '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
    '.', ':', '-', '_', ',', ';', '#', "'", '+', '*', '’', '~', '´', '`', '<', '>', '|', '!', '"', '§', '$', '%', '&', '/', '(', ')',
    '=', '{', '}', '[', ']', '^', '°', '\\'
]

def choose_password_length() -> int:
    """
    Prompts the user via CLI to define the desired password length.
    Ensures safe fallbacks to default values if input is invalid or too short.

    Returns:
        int: The chosen password lengh

    """
    length_of_password: int = 20
    temp_length_of_password: int = 0

    user_input: str = input("How long should your password be? [Default=20; min=10]: ").strip()

    # If user presses enter without typing, return the default length of 20
    if user_input == "":
        return length_of_password
    
    try:
        temp_length_of_password = int(user_input)
        if temp_length_of_password < 10:
            print("The password must be at least 10 characters long. The password length will be the default length of 20.")
            return length_of_password
        else:
            return temp_length_of_password
    except:
        print("The password lengh has to be an integer. The password length will be the default length of 20.")
        return length_of_password

def password(translated_story: str, genre: str, words: str, passwordlength: int = 20) -> str:
    """
    Generates a random password...
    """
    password: str = ""
    number: complex = 0.0 + 0j
    old_number: complex = random()*randint(3, 5) + 0j
    check_val: float = 0.0
    iterations: int = 0

    val1: int = 0
    val2: int = 0
    val3: int = 0
    val4: int = 0
    
    # Enforce a minimum password length of 10
    if passwordlength < 10:
        length_of_password: int = 20
    else:
        length_of_password: int = passwordlength
    
    for i in range(len(genre)):
        number += ord(genre[i]) 

    for j in range(len(words)):
        number *= ord(words[j])

    # tqdm-Fortschrittsbalken über die Ziel-Passwortlänge initialisieren
    with tqdm(total=length_of_password, desc="Generiere Passwort", unit="Zeichen") as pbar:
        while len(password) < length_of_password:
            iterations += 1

            for i in range(len(translated_story)):
                # DAS STATT PRINT: Aktualisiert den Balken um 1 Schritt (sobald ein Zeichen hinzugefügt wird)
                # (Wird weiter unten bei password += ... gesteuert, oder direkt hier, je nach Logik)
                
                seed(2*time.time() - datetime.datetime.fromtimestamp(psutil.boot_time()).timestamp())
                translationchaos.translation_saveguard("This is the most inefficent password generator", "Hindi")
                
                val1 = ord(translated_story[randint(0, (len(translated_story)-1))])
                val2 = (len(translated_story)+ord(translated_story[randint(0, (len(translated_story)-1))]))
                
                number -= (old_number*(ord(translated_story[randint(0, (len(translated_story)-1))])**3))
                number += (ord(translated_story[randint(0, (len(translated_story)-1))])**2)
                
                number += (randint(min(val1, val2), max(val1, val2))**3)
                number = (old_number.real)**(1/3) - old_number
                
                val1 = (-ord(translated_story[randint(0, (len(translated_story)-1))]))
                val2 = ord(translated_story[randint(0, (len(translated_story)-1))])

                number = -randint(min(val1, val2), max(val1, val2))*old_number**2+number/2
                number += gauss(ord(translated_story[randint(0, (len(translated_story)-1))]), (ord(translated_story[randint(0, (len(translated_story)-1))])/(30*math.pi)))*old_number

                val1 = ord(translated_story[randint(0,len(translated_story)-1)])
                val2 = ord(translated_story[randint(0,len(translated_story)-1)-1])**2

                val3 = randint(0, ord(translated_story[randint(0,len(translated_story)-1)]))
                val4 = randint(min(val1, val2), max(val1, val2))**2
                
                number -= randint(min(val3, val4), max(val3, val4))

                if isinstance(number, complex):
                    check_val = number.real 
                else:
                    check_val = number

                if check_val > 1e150 or check_val < -1e150:
                    number = random()*randint(randint((-300),(-20)), randint(20, 300)) + 0j

                seed(old_number.real) 
                password += choice(CHARACTERS)
                
                # Hier rücken wir den Balken um 1 vor, da ein Zeichen generiert wurde
                pbar.update(1)

                old_number = number

                if len(password) == length_of_password:
                    break

            iterations += len(translated_story)
                
    return password

if __name__ == "__main__":
    # got moved to tests.py
    pass