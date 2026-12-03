# Gegeben:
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
#   "id": "PW_xxx"
# }
#
# Gewollt:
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
#   "evaluation": {
#       "actual_length": ...,
#       "length_matches_target": true | false,
#       "lowercase_count": ...,
#       "uppercase_count": ...,
#       "digit_count": ...,
#       "special_char_count": ...,
#       "unique_char_count": ...,
#       "character_diversity_ratio": ...,
#       "meets_policy": true | false,
#       "max_consecutive_identical": ...,
#       "max_sequential_run": ...,
#       "shannon_entropy_bits": ...,
#       "theoretical_entropy_bits": ...,
#       "strength_score": ...,
#       "is_duplicate": true | false,
#       "duplicate_of_pw_ids": [],
#       "chi_squared_statistic": ...,
#       "chi_squared_p_value": ...,
#       "chi_squared_method": "char_class_uniform",
#       "is_pwned_or_common": null
#   },
#   "id": "PW_xxx"
# }