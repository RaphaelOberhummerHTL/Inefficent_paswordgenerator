import ollama
import random
import time
import os

# --- GLOBAL CONFIGURATION VARIABLES ---

# MODEL (str): The specific local LLM checkpoint identifier to execute via Ollama.
# Note: 'gemma4:12b' balances inference speed and linguistic accuracy on higher midrange gaming hardware or higher.
# 
# OPEN SOURCE NOTE ON MODEL SWAPPING:
# If you change this model identifier (e.g., to a different generation or a model from another company),
# please manually verify that your chosen model supports the languages listed in the `LANGUAGES` list.
# Unsupported languages may result in incoherent translations or hallucinations.
MODEL = 'gemma3:4b' 

# LANGUAGES (list[str]): A curated collection of global target languages categorized by region.
# Used by the translation engine to introduce semantic variations and structural linguistic changes.
#
# EXTENSIBILITY NOTE:
# This list is completely open to modification. If your chosen MODEL supports additional regional 
# languages, dialects, or historical scripts not listed below, you can freely append them directly 
# to this list (e.g., "Esperanto", "Latin"). Conversely, feel free to remove any languages that 
# your custom model struggles to process accurately.
LANGUAGES: list[str] = [
    # --- CENTRAL & WESTERN EUROPE ---
    "German", "English", "French", "Dutch",
    # --- NORTHERN EUROPE & SCANDINAVIA ---
    "Swedish",
    "Norwegian",
    "Finnish",
    "Icelandic",
    # --- EASTERN EUROPE & BALTICS ---
    "Russian",
    "Polish",
    "Czech",
    "Romanian",
    "Hungarian",
    "Lithuanian",
    "Estonian",
    # --- SOUTHERN EUROPE ---
    "Italian",
    "Spanish",
    "Portuguese",
    "Greek",
    "Catalan",
    # --- CELTIC REGION ---
    "Welsh",
    # --- MIDDLE EAST & NORTH AFRICA ---
    "Arabic",
    "Hebrew",
    "Persian",
    "Turkish",
    # --- CAUCASUS & CENTRAL ASIA ---
    "Georgian",
    "Armenian",
    "Kazakh",
    # --- SOUTH ASIA (Indian Subcontinent) ---
    "Hindi",
    "Bengali",
    "Tamil",
    "Telugu",
    "Marathi",
    "Urdu",
    "Nepali",
    # --- EAST ASIA ---
    "Mandarin",
    "Cantonese",
    "Japanese",
    "Korean",
    "Tibetan",
    # --- SOUTHEAST ASIA ---
    "Thai",
    "Vietnamese",
    "Indonesian",
    "Tagalog",
    "Malay",
    # --- SUB-SAHARAN AFRICA ---
    "Swahili",
    "Amharic",
    "Yoruba",
    "Zulu",
    "Hausa",
    "Somali",
]

# GENRE (dict[str, str]): A map linking structural numerical strings to story genres.
GENRE: dict[str, str] = {
    "1": "Science Fiction",
    "2": "Fantasy",
    "3": "Thriller",
    "4": "Comedy",
    "5": "Everyday Horror",
    "6": "Romance",
    "7": "Cyberpunk",
    "8": "Fairytale",
    "9": "Mystery",
    "10": "Absurd",
    "11": "Young Adult",
    "12": "Coming of Age",
    "13": "Slice of Life",
    "14": "Cosmic Horror",
    "15": "Action",
    "16": "Adventure",
    "17": "Crime",
    "18": "Historical Fiction",
    "19": "Drama",
    "20": "Dystopia",
    "21": "Post-Apocalyptic",
    "22": "Urban Fantasy",
    "23": "Steampunk",
    "24": "Satire",
    "25": "Parody",
    "26": "Magical Realism",
    "27": "Gothic",
    "28": "Noir",
    "29": "Political Fiction",
    "30": "Western",
    "31": "Mythology",
    "32": "Espionage",
    "33": "Biographical",
    "34": "Historical Romance",
    "35": "Supernatural",
    "36": "Time Travel",
    "37": "Alternate History",
    "38": "Epic",
    "39": "Satirical Fantasy",
    "40": "Dark Comedy",
    "41": "Psychological Thriller",
    "42": "Romantic Comedy",
    "43": "Science Fantasy",
    "44": "Space Opera",
    "45": "Military Fiction",
    "46": "Legal Thriller",
    "47": "Medical Drama",
    "48": "Political Satire",
    "49": "Environmental Fiction",
    "50": "Experimental Fiction",
    "51": "Gothic Romance",
    "52": "Hardboiled Noir",
    "53": "Urban Thriller",
    "54": "High Fantasy Epik",
    "55": "Low Fantasy",
    "56": "Sword and Sorcery",
    "57": "Heroic Fantasy", 
    "58": "Dark Fantasy",
    "59": "Romantic Fantasy",
    "60": "Historical Mystery",
    "61": "Paranormal Romance",
    "62": "Science Fiction Mystery",
    "63": "Fantasy Mystery",
    "64": "Romantic Suspense",
    "65": "Psychological Horror",
    "66": "Supernatural Thriller",
    "67": "Historical Thriller",
    "68": "Political Thriller",
    "69": "True Crime Podcast",
    "70": "Historical Drama",
    "71": "Dime Novel",
    "72": "Pulp Romance",
    "73": "Hardboiled Noir Detective",
    "74": "Bureaucracy",
    "75": "Corporate Buzzword",
    "76": "PR",
    "77": "Clickbait",
    "78": "Influencer Drama",
    "79": "Teleshopping",
    "80": "Infomercial",
    "81": "Gothic Horror",
    "82": "Trash B-Movie",
    "83": "Philosophical Manifesto",
    "84": "Recipe",
    "85": "Tutorial",
    "86": "Grimdark Fantasy",
    "87": "Grimdark Future"
}


# --- UTILITY AND GENERATION FUNCTIONS ---

def choose_genre() -> str:
    """Displays the mapped dictionary of genres and prompts the user via CLI to choose one."""
    
    # 1. Einmalige Ausgabe des Menüs in 3 Spalten (verhindert erneutes Printen bei Fehleingabe)
    print("\n--- Available Genres ---")
    
    items: list[tuple[str, str]] = list(GENRE.items())
    num_columns: int = 3
    num_items: int = len(items)
    # Berechne die Zeilenanzahl für eine gleichmäßige Spaltenbefüllung
    rows: int = (num_items + num_columns - 1) // num_columns

    for r in range(rows):
        line: str = ""
        for c in range(num_columns):
            idx: int = r + c * rows
            if idx < num_items:
                num, genre = items[idx]
                # Formatierung: Nummer 3-stellig rechtsbündig, Genre auf 28 Zeichen aufgefüllt
                line += f"{num.rjust(3)}: {genre:<28}"
        print(line)
        
    print("-" * 80)

    # 2. Eingabeschleife
    choice: str = ""
    while choice not in GENRE:
        choice = input(f"Please select a genre (1-{len(GENRE)}): ").strip()
        
        if choice not in GENRE:
            print("Invalid choice. Please type a number from the list.")

    return GENRE[choice]

def choose_startingwords() -> str:
    """
    Collects a set of 5 seed words from the user via CLI prompts.

    Returns:
        str: A single string containing the 5 collected words, separated by semicolons.
    """
    word_list = []
    print("With which random words should the story get generated?")
    
    # Loop strictly 5 times to gather exactly 5 distinct words
    for i in range(5):
        while True:
            # Read input and instantly clear out leading or trailing whitespaces
            user_input = input(f"Please input the word {i+1}: ").strip()
            
            # Reject inputs that contain empty string blocks or spaces entirely
            if user_input == "":
                print("An empty string or a string containing only spaces doesn't carry any meaning.")
                continue  # Force the loop to ask for this word index again
            
            # Append valid word entry and break out of inner validation loop
            word_list.append(user_input)
            break
            
    # Combine the collected word list entries into a single semicolon-delimited string
    return "; ".join(word_list)

def generate_story(genre: str, words: str) -> str:
    """
    Interfaces with the local Ollama instance to construct a narrative context 
    based on the selected genre and starting keywords.

    Args:
        genre (str): The chosen structural thematic style for the story.
        words (str): The semicolon-separated string containing the 5 required 
            narrative seed words.

    Returns:
        str: The clean generated story from the model, stripped of leading 
            and trailing whitespaces.
    """
    # Construct a highly specialized prompt to force linguistic matching to seed words and block introductory fluff
    prompt = (
        f"You are a versatile multilingual author and professional content creator.\n"
        f"TASK:\n"
        f"Write a text in the genre or style of '{genre}' incorporating these words: {words}\n\n"
        f"CONTENT GUIDELINES BY TYPE:\n"
        f"- If the type is a story (e.g., High Fantasy, Sci-Fi): Create an engaging narrative with plot, characters, and atmosphere.\n"
        f"- If the type is a factual text (e.g., Kochrezept, Anleitung): Create a clear, structured, and practical guide with precise steps, ingredients, or instructions, maintaining a natural tone.\n\n"
        f"SAFETY & LANGUAGE RULES:\n"
        f"1. IDENTIFY THE DOMINANT LANGUAGE: Analyze the input words. Determine which language they primarily belong to (e.g., German, Japanese, Mandarin, Zulu, English).\n"
        f"2. OUTPUT LANGUAGE: You MUST write the entire text in that identified language. Do NOT write the text in English unless English is the dominant language.\n"
        f"3. MIXED LANGUAGES & TRANSLATION LOGIC: If the input words are a mix of languages, you must integrate them into the dominant language based on these strict rules:\n"
        f"   - TRANSLATE basic vocabulary: If an input word is a basic, common word in a foreign language, you MUST translate it into the dominant language so the text flows naturally.\n"
        f"   - DO NOT TRANSLATE loanwords/slang: If a foreign word is commonly used as a loanword or modern slang in the dominant language (e.g., 'weird', 'cool', 'chill' in German), keep it exactly as it is.\n"
        f"   - POETIC/EXOTIC INTEGRATION: If a word is in a completely different script or language that cannot be directly translated without losing its flair, integrate it grammatically into the sentence structure of the dominant language.\n"
        f"4. NO EXTRA TEXT: Output ONLY the requested text. No introduction, no explanations, no 'Here is your text:'.\n\n"
        f"Text:"
    )
    safeguard: str = ""

    while safeguard == "":
        try:
            # Dispatch request payload configurations directly to the active Ollama container engine
            story = ollama.generate(
                model=MODEL,
                prompt=prompt,
                options={
                    # Temperature balanced at 0.8 to provide creative phrase variety while maintaining readable narrative logic
                    'temperature': 0.8
                }
            )
            safeguard = story['response'].strip()
        except Exception as e:
            print(f"Story generation failed ({e}). Retrying...")
            safeguard = ""

    # Return the clean generation string, stripping accidental outer whitespace artifacts
    return safeguard

def choose_language() -> str:
    """
    Prompts the user via CLI to choose a valid output language from the available list.

    Returns:
        str: The validated, capitalized target language chosen by the user.
    """
    output_language: str = ""
    # Loop until the user provides a language that exists in story.LANGUAGES
    while output_language.strip().title() not in LANGUAGES:
        print("In which language do you want the output to be?")
        
        # Format and display the available languages in a clean grid (8 columns)
        languages_grid = "".join(f"{lang:<15}" + ("\n" if (i+1) % 8 == 0 else "") for i, lang in enumerate(LANGUAGES))
        
        output_language = input(f"Here are the available languages:\n{languages_grid}\n\nYour choice for the output language: ").capitalize()
    return output_language

if __name__ == "__main__":
    WORDS_TO_SELECT: list[str] = [
        'hallo', 'springen', 'Sophie', 'salzig', 'Computer', 'grün', 'Teezeremonie', 'laufen', 
        'Kakadu', 'schnell', 'Laura', 'kuscheln', 'rot', 'Pfefferminze', 'schwimmen', 'Felix', 
        'Baum', 'himmelblau', 'kitzeln', 'Wellensittich', 'warm', 'Jonas', 'Geruch', 'kochen', 
        'Pferd', 'dunkel', 'Anna', 'schwul', 'fliegen', 'Schokolade', 'Mia', 'klingeln', 
        'süß', 'Paul', 'lachen', 'der', 'müde', 'Freund', 'traumen', 'Max', 
        'glücklich', 'See', 'Philipp', 'tanzen', 'Kaffee', 'scharf', 'Fabien', 'flüstern', 
        'Viki', 'langsam', 'Raphael', 'schlafen', 'gelb', 'Sonne', 'reisen', 'Leon', 
        'dunkel', 'Mond', 'denken', 'Emma', 'Ozean', 'leise', 'Berg', 'hören', 
        'Noah', 'Wald', 'laut', 'Blume', 'schreiben', 'Hannah', 'Regenbogen', 'weich', 
        'Elias', 'Elefant', 'spielen', 'hart', 'Katze', 'Sommer', 'Hund', 'Winter', 
        'Pinguin', 'Morgen', 'Schmetterling', 'Nacht', 'Gitarre', 'Stadt', 'Buch', 'Fahrrad', 
        'Sessel', 'Spiegel', 'Kuchen', 'Pizza', 'Zitrone', 'Apfel', 'Wasser', 'singen', 
        'malen', 'hell', 'kalt', 'lachen'
    ]
    words: str = ""
    word: str = ""

    for i in range(5):
        while word in words:
            word:str = random.choice(WORDS_TO_SELECT)
        words += word + "; "

    print(f"The starting words for every story are: {words}")

    start = time.time()

    start_gemma3_4b: float = time.time()
    with open(f"story_{MODEL}.txt", "a") as f:
        f.write("Starting Parameters:\n")
        f.write(f"temperature: 0.8\n")
        f.write(f"Starting words: {words}\n")

    for genre_name in GENRE.values():
        with open(f"story_{MODEL}.txt", "a") as f:
            print(f"starting generating a story with {MODEL} in {genre_name}")
            f.write(genre_name + ":\n")
            f.write(f"{generate_story(genre_name, words)}\n\n")
            print("finished")
            print("---"*30)
        os.system(f"ollama stop {MODEL}")
    end_gemma3_4b: float = time.time()

    start_gemma3_12b: float = time.time()
    MODEL = 'gemma3:12b'
    with open(f"story_{MODEL}.txt", "a") as f:
        f.write("Starting Parameters:\n")
        f.write(f"temperature: 0.8\n")
        f.write(f"Starting words: {words}\n")

    for genre_name in GENRE.values():
        with open(f"story_{MODEL}.txt", "a") as f:
            print(f"starting generating a story with {MODEL} in {genre_name}")
            f.write(genre_name + ":\n")
            f.write(f"{generate_story(genre_name, words)}\n\n")
            print("finished")
            print("---"*30)
        os.system(f"ollama stop {MODEL}")
    end_gemma3_12b: float = time.time()

    start_gemma4_e4b: float = time.time()
    MODEL = 'gemma4:e4b'
    with open(f"story_{MODEL}.txt", "a") as f:
        f.write("Starting Parameters:\n")
        f.write(f"temperature: 0.8\n")
        f.write(f"Starting words: {words}\n")

    for genre_name in GENRE.values():
        with open(f"story_{MODEL}.txt", "a") as f:
            print(f"starting generating a story with {MODEL} in {genre_name}")
            f.write(genre_name + ":\n")
            f.write(f"{generate_story(genre_name, words)}\n\n")
            print("finished")
            print("---"*30)
        os.system(f"ollama stop {MODEL}")
    end_gemma4_e4b: float = time.time()

    start_gemma4_12b: float = time.time()     
    MODEL = 'gemma4:12b'
    with open(f"story_{MODEL}.txt", "a") as f:
        f.write("Starting Parameters:\n")
        f.write(f"temperature: 0.8\n")
        f.write(f"Starting words: {words}\n")

    for genre_name in GENRE.values():
        with open(f"story_{MODEL}.txt", "a") as f:
            print(f"starting generating a story with {MODEL} in {genre_name}")
            f.write(genre_name + ":\n")
            f.write(f"{generate_story(genre_name, words)}\n\n")
            print("finished")
            print("---"*30)
        os.system(f"ollama stop {MODEL}")
    end_gemma4_12b: float = time.time()

    end:float = time.time()
    print(f"The programm ran: {end - start:.2f} seconds")
    print(f"gemma3:4b ran: {end_gemma3_4b - start_gemma3_4b:.2f} seconds")
    print(f"gemma3:12b ran: {end_gemma3_12b - start_gemma3_12b:.2f} seconds")
    print(f"gemma4:e4b ran: {end_gemma4_e4b - start_gemma4_e4b:.2f} seconds")
    print(f"gemma4:12b ran: {end_gemma4_12b - start_gemma4_12b:.2f} seconds")
