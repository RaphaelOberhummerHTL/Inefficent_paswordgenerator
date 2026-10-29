# Target structure for one password:
# {
#     "set_name": "<setting>",
#     "parameters": {
#         "starting_words": "",
#         "genre": "",
#         "translation_rounds": <randomly chosen between 10 and 30>,
#         "languages_chain": "",
#         "llm_model": {
#             "story_generation": "gemma3:4b",
#             "translation": "translategemma:4b"
#         },
#         "llm_temperature": {
#             "story_generation": 0.8,
#             "translation": 0.9
#         },
#         "target_password_length": <randomly chosen between 10 and 30>
#     },
#     "output": {
#         "generated_password": "",
#         "start_time": <starting time set before story gets generated 
#     },
#     "id": "PW_<password ID, begining from 0 and ends with the last password>"
# }

import datetime
import json
import os
import random
import re
from pathlib import Path
from tqdm import tqdm

import os
import sys

# Fügt den Ordner *über* dem Test-Ordner zum Suchpfad hinzu
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Jetzt kannst du alle drei Module problemlos importieren
import passwordgenerator
import story
import translationchaos

SETTING: list[str] = [
    "full random",

    # 1 common thing
    "same starting words", "same genre", "same translation rounds", "same length", "same translation path",

    # 2 common things
    "same starting words and same genre", "same starting words and same translation rounds", " same starting words and same length", "same words and same translation path",
    "same genre and same translation rounds", "same genre and same length", "same genre and same translation path",
    "same traslation rounds and same length",
    "same length and same translation path",

    # 3 common things
    "same starting words, same genre and same translation rounds", "same starting words, same genre and same lenght", "same starting words, same genre and same translation path",
    "same starting genre, same translation rounds and same lenght", "same genre, same length and same translation path",

    # everything in common
    "everything in common",
]

with open("words.json", 'r') as file:
    WORDS = json.load(file)

RUNS_PER_SETTING: int = 10_000

def choose_words_for_passwords() -> str:
    final_words: str = ""
    # 1. Eine zufällige Sprache aus den Schlüsseln des Dictionaries auswählen
    random_language = random.choice(list(WORDS.keys()))

    # 2. Die Wortliste für diese Sprache holen
    word_list = WORDS[random_language]

    # 3. 5 zufällige Wörter auswählen (mit min() fangen wir den Fall ab, 
    # falls eine Sprache weniger als 5 Wörter haben sollte)
    num_to_select = min(5, len(word_list))
    sample_words =random.sample(word_list, num_to_select)
    for i in range(5):
        final_words += sample_words[i] + "; "
    return final_words


def choose_genre_for_passwords() -> str:
    # There are 87 languages in that dictonary, that could chosen randomly. Every language key is a number as a string
    return story.GENRE[str(random.randint(0, 86))]

def choose_languages_for_passwords() -> list[str]:
    languages: list[str] = []
    for i in range(1):#random.randint(10, 50)):
        languages.append(random.choice(story.LANGUAGES))
    return languages

def translationpath(text: str, languages: list[str]) -> tuple[str, list[str]]:
    """Führt den Text durch eine gegebene Liste von Sprachen und gibt
    sowohl den finalen Text als auch die exakte Sprachkette zurück."""
    used_languages: list[str] = []
    
    # tqdm um die Sprachen-Schleife legen
    for language in tqdm(languages, desc="Übersetzungskette", unit="Sprache"):
        text = translationchaos.translation_saveguard(text, language)
        used_languages.append(language)
        
    return text, used_languages

def _slugify(setting: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", setting.lower()).strip("_")

def _parse_shared_parameters(setting: str) -> set[str]:
    """Welche Parameter bleiben innerhalb des Settings konstant?"""
    if setting == "full random":
        return set()
    
    if setting == "everything in common":
        return {"starting_words", "genre", "translation_rounds",
                "length", "translation_path"}

    s = setting.lower()
    shared: set[str] = set()

    if "same starting words" in s or "same words" in s:
        shared.add("starting_words")

    if "same genre" in s or "same starting genre" in s:
        shared.add("genre")

    if "same translation rounds" in s or "same traslation rounds" in s:
        shared.add("translation_rounds")

    if "same length" in s or "same lenght" in s:
        shared.add("length")

    if "same translation path" in s:
        shared.add("translation_path")
    return shared

def _initialize_fixed_parameters(shared: set[str]) -> dict:
    """Erstellt ein Dictionary mit fixen Werten für das gesamte Setting, falls gefordert."""
    fixed: dict = {}

    if "starting_words" in shared:
        fixed["starting_words"] = choose_words_for_passwords()

    if "genre" in shared:
        fixed["genre"] = choose_genre_for_passwords()

    if "translation_rounds" in shared:
        fixed["translation_rounds"] = random.randint(10, 50)

    if "length" in shared:
        fixed["length"] = random.randint(10, 50)

    if "translation_path" in shared:
        # Hier wird der feste Pfad einmalig für das gesamte Setting generiert
        fixed["languages"] = choose_languages_for_passwords()
    return fixed

def _execute_single_run(setting: str, fixed: dict, run_index: int) -> dict:
    """Führt einen einzelnen Generierungs-Durchlauf aus und gibt die Daten zurück."""
    words = fixed.get("starting_words") or choose_words_for_passwords()
    genre = fixed.get("genre") or choose_genre_for_passwords()
    passwordlength = fixed.get("length") or random.randint(10, 50)
    
    # Entweder den fixen Pfad nutzen ODER für diesen Run einen neuen zufälligen Pfad generieren
    fixed_languages = fixed.get("languages")

    start_time = datetime.datetime.now().isoformat()

    # Story generieren
    story_for_password = story.generate_story(genre, words)
    print(f"[{setting}] {run_index + 1}/{RUNS_PER_SETTING} story generated")
    os.system(f"ollama stop {story.MODEL}")

    # Übersetzung & Sprachkette ermitteln
    if fixed_languages is not None:
        # Fester Pfad (wird über alle Runs hinweg geteilt, wenn "same translation path" aktiv ist)
        languages_to_use = fixed_languages
    else:
        # Zufälliger Pfad für diesen spezifischen Run (Zufälligkeit bleibt voll erhalten!)
        # Falls `choose_languages_for_passwords()` eine feste Länge hat, kannst du hier alternativ 
        # eine Funktion nutzen, die `translation_rounds` berücksichtigt.
        languages_to_use = choose_languages_for_passwords() # Alternativ: basierend auf translation_rounds

    # Text durch die Sprachen leiten und die Kette abfangen
    translated_story, languages_chain = translationpath(story_for_password, languages_to_use)
    used_rounds = len(languages_chain)

    os.system(f"ollama stop {translationchaos.MODEL}")

    # Passwort generieren
    password = passwordgenerator.password(
        translated_story=translated_story,
        genre=genre,
        words=words,
        passwordlength=passwordlength,
    )
    print(f"[{setting}] {run_index + 1} password generated: {password}")

    return {
        "set_name": setting,
        "parameters": {
            "starting_words": words,
            "genre": genre,
            "translation_rounds": used_rounds,
            "languages_chain": languages_chain,  # Hier wird nun IMMER die echte Kette gespeichert
            "llm_model": {
                "story_generation": story.MODEL,
                "translation": translationchaos.MODEL,
            },
            "llm_temperature": {
                "story_generation": 0.8,
                "translation": 0.9,
            },
            "target_password_length": passwordlength,
        },
        "output": {
            "generated_password": password,
            "start_time": start_time,
        },
        "id": f"PW_{run_index + 1}",
    }

def _save_passwords_to_json(setting: str, passwords_data: list[dict]) -> None:
    """Speichert die gesammelten Passwort-Daten in eine JSON-Datei."""
    file_name = f"{_slugify(setting)}_passwords.json"
    with open(file_name, "w", encoding="utf-8") as f:
        json.dump(passwords_data, f, ensure_ascii=False, indent=2)
    print(f"{RUNS_PER_SETTING} Passwörter für '{setting}' in '{file_name}' gespeichert.")

def _run_setting(setting: str) -> None:
    shared = _parse_shared_parameters(setting)
    fixed = _initialize_fixed_parameters(shared)
    
    passwords_data: list[dict] = []
    for i in range(RUNS_PER_SETTING):
        run_data = _execute_single_run(setting, fixed, i)
        passwords_data.append(run_data)
        
    _save_passwords_to_json(setting, passwords_data)

def passwords() -> None:
    for setting in SETTING:
        shared = _parse_shared_parameters(setting)
        print(f"\n=== Setting: '{setting}' "
              f"({sorted(shared) if shared else 'nichts geteilt'}) ===")
        _run_setting(setting)

# This just looks if skipping the AI part would make a difference, if you know the text where the password gets generated from
def generating_passwords_from_the_same_text() -> None:
    words: str = choose_words_for_passwords()
    genre: str = choose_genre_for_passwords()
    languages: list[str] = choose_languages_for_passwords()

    text: str = story.generate_story(genre, words)
    os.system(f"ollama stop {story.MODEL}")
    print("story generated")

    text, languages = translationpath(text, languages)
    print(text)

    # Zielordner erstellen, falls er nicht existiert
    output_dir = Path()
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / f"password_same_text.json"
    with open(file_path, 'a', encoding="utf-8") as f:
        f.write('[\n')

    for i in range(RUNS_PER_SETTING):
        start_time = datetime.datetime.now().isoformat()
        password: str = passwordgenerator.password(text, genre, words, 10)

        # 1. Daten im gewünschten JSON-Format strukturieren
        data = {
            "set_name": "passwords from the same text",
            "parameters": {
                "starting_words": words,
                "genre": genre,
                "translation_rounds": len(languages),
                "languages_chain": languages,
                "llm_model": {
                    "story_generation": "gemma3:4b",
                    "translation": "translategemma:4b"
                },
                "llm_temperature": {
                    "story_generation": 0.8,
                    "translation": 0.9
                },
                "target_password_length": 10
            },
            "output": {
                "generated_password": password,
                "start_time": start_time
            },
            "id": f"PW_{i + 1}"  # Erzeugt fortlaufende IDs: PW_1, PW_2, ...
        }

        with open(file_path, "a", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write(',\n')
            print(f"PW_{i+1} saved")

    with open(file_path, 'a', encoding="utf-8") as f:
        f.write(']')
    os.system(f"ollama stop {translationchaos.MODEL}")

if __name__ == "__main__":
    #passwords()
    generating_passwords_from_the_same_text()
    print("finished!")
