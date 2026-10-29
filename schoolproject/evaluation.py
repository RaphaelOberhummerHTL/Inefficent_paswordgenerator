# {
#   "set_name": <set name>,
#   "parameters": {
#     "starting_words": <string of 5 words, separated by a semicolon>,
#     "genre": <Genre>,
#     "translation_rounds": <rounds how many times the text got translatet>,
#     "languages_chain": <list of languages, set in translationrounds>,
#     "llm_model": {
#       "story_generation": "gemma3:4b",
#       "translation": "translategemma:4b"
#     },
#     "llm_temperature": {
#       "story_generation": 0.8,
#       "translation": 0.9
#     },
#     "target_password_length": <password length>
#   },
#   "output": {
#     "generated_password": <password string>,
#     "start_time": <starting time in isoformat>
#   },
#   "id": "PW_1"
# }