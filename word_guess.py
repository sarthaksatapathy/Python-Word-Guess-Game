from typing import List, Tuple
import random
import sys
import os

#-----Configuration------
WORDS_FILE = "words.txt"
SCORES_FILE = "scores.txt"
MAX_ATTEMPTS_FOR_SCORES = 9999  #just for safe cap

#------Load and Standardize Word Bank-----
def load_words(filename: str) -> List[str]:
    """
    Read words from filename. Standardize:
    -strip whitespace
    -convert to lowercase
    -drop blank or non alpha lines
    """
    if not os.path.exists(filename):
        print(f"Error:{filename!r} not found. Create it with one word per line.")
        sys.exit(1)

    with open(filename, "r", encoding="utf-8") as f:
        raw = [line.strip().lower() for line in f if line.strip()]

    words = [w for w in raw if w.isalpha()]
    if not words:
        print(f"No valid words found in {filename!r}.Add alphabetic words one per line,")
        sys.exit(1)
    return words

#-----Utility Functions--------
def choose_word(words:List[str], difficulty:str) -> str:
    """Pick a word from the bank according to difficulty by length"""
    if difficulty == "easy":
        pool = [w for w in words if 3 <= len(w) <= 5]
    elif difficulty == "hard":
        pool = [w for w in words if len(w) >= 9]
    else:
        pool = [w for w in words if 5<= len(w) <=8]

    if not pool:
        pool = words
    return random.choice(pool)

def mask_word(secret:str, guessed:List[str]) -> str:
    """Return the masked display showing guessed letter and underscore."""
    return " ".join([c if c in guessed else "_" for c in secret])

def remaining_letters(secret:str, guessed:List[str]) -> str:
    """Return number of unique letters still unguessed."""
    return len(set(secret) - set(guessed))

#------Input Validation---------
def validate_guess(raw: str,already_guessed:List[str]) -> Tuple[bool,str]:
    """validate raw inputs, returns(is_valid, normalized_value_or_error_msg).
    valid forms:
    -single alphabetic letters not already guessed
    -whole word alphabetic guessed
    -caller handles 'hint' and 'quit'
    """
    if not raw or not raw.strip():
        return False, "Empty Input"
    guess = raw.strip().lower()
    if len(guess) == 1:
        if not guess.isalpha():
            return False, "Please enter an alphabetic letter"
        if guess in already_guessed:
            return False, f"You already guessed '{guess}'."
        return True, guess
    else:
        if not guess.isalpha():
            return False, "Whole word guesses must contain only letters."
        return True, guess

#----------Scoring Persistence------
def compute_score(secret: str, attempts: int, lives_left: int, hints_used: int, wrong_whole: int) -> int:
    """
    Simple scoring:
      base = len(secret) * 10
      lives bonus = lives_left * 5
      attempts penalty = attempts * 2
      hint penalty = hints_used * 10
      whole-word wrong penalty = wrong_whole * 5
    """
    base = len(secret) * 10
    bonus = lives_left * 5
    penalty = attempts * 2 + hints_used * 10 + wrong_whole * 5
    raw = base + bonus - penalty
    return max(0, int(raw))
def save_score(name: str, secret: str, score: int, filename: str = SCORES_FILE) -> None:
    """Append a simple scoreline to score_file"""
    try:
        with open(filename, "a", encoding="utf-8") as f:
            f.write(f"{name} | {secret} | score:{score}\n")
    except Exception as e:
        print("Warning could not write score file: ", e)

#---------Game Round--------
def get_difficulty() -> Tuple[str, int]:
    """Asking player for difficulty and then return"""
    print("Choose difficulty: 1.Easy, 2.Medium , 3.Hard (default 2)")
    choice = input("Enter 1/2/3: ").strip()
    if choice == "1":
        return "easy", 8
    if choice == "3":
        return "hard", 4
    return "medium", 6
def play_round(words: List[str]) -> bool:
    """Play one round; return true if player won or false otherwise"""
    difficulty, lives = get_difficulty()
    secret = choose_word(words, difficulty)
    guessed: List[str] = []
    wrong: List[str] = []
    attempts = 0
    hints_used = 0
    wrong_whole = 0

    print("\nInstructions: Enter a single letter or whole word.")
    print("Commands: 'hint' (reveal one letter, cost 1 life), 'quit' (exit round)\n")

    while True:
        attempts += 1
        print("-" * 40)
        print(f"Word: {mask_word(secret, guessed)}")
        print(f"Guessed letters: {' '.join(sorted(guessed)) if guessed else '(none)'}")
        print(f"Wrong letters: {', '.join(wrong) if wrong else '(none)'}")
        print(f"Lives: {lives}")
        raw = input("Your guess: ").strip()

        if raw.lower() == "quit":
            print("You quit the round")
            return False
        if raw.lower() == "hint":
            if hints_used > 0:
                print("Hints already used in this round")
                continue
            unrevealed = [c for c in set(secret) if c not in guessed]
            if not unrevealed:
                print("No hint available — nothing left to reveal.")
                continue
            reveal = random.choice(unrevealed)
            guessed.append(reveal)
            hints_used += 1
            lives -= 1
            print(f"Hint: revealed letter '{reveal}'. (1 life lost)")
            if remaining_letters(secret, guessed) == 0:
                print(f"\nCongratulations! You guessed the word '{secret}'!")
                name = input("Enter your name to save score (or press Enter to skip): ").strip() or "Anonymous"
                score = compute_score(secret, attempts, lives, hints_used, wrong_whole)
                save_score(name, secret, score)
                print(f"Saved score: {score}")
                return True
            continue
        valid , val = validate_guess(raw, guessed + wrong)
        if not valid:
            print("Invalid input", val)
            continue
        guess = val
        if len(guess) == 1:
            if guess in secret:
                guessed.append(guess)
                print(f"Nice — '{guess}' is in the word!")
                if remaining_letters(secret, guessed) == 0:
                    print(f"\nCongratulations! You guessed the word '{secret}'!")
                    name = input("Enter your name to save score (or press Enter to skip): ").strip() or "Anonymous"
                    score = compute_score(secret, attempts, lives, hints_used, wrong_whole)
                    save_score(name, secret, score)
                    print(f"Saved score: {score}")
                    return True
            else:
                print(f"Sorry — '{guess}' is NOT in the word.")
                wrong.append(guess)
                lives -= 1
        else:
            # whole-word guess
            if guess == secret:
                print(f"\nBoom — exact match! You win. The word was '{secret}'.")
                name = input("Enter your name to save score (or press Enter to skip): ").strip() or "Anonymous"
                score = compute_score(secret, attempts, lives, hints_used, wrong_whole)
                save_score(name, secret, score)
                print(f"Saved score: {score}")
                return True
            else:
                print(f"Wrong whole-word guess: '{guess}' (penalty -2 lives).")
                wrong_whole += 1
                lives -= 2

        if lives <= 0:
            print("\nNo lives left. Game over!")
            print(f"The secret word was: {secret}")
            return False
#--------Main Entry--------
def main():
    words = load_words(WORDS_FILE)
    print("Welcome to Python Word Guess Game!\n")
    while True:
        won = play_round(words)
        again = input("\nPlay again? (y/n): ").strip().lower()
        if again != "y":
            print("Thanks for playing — goodbye!")
            break


if __name__ == "__main__":
    main()

