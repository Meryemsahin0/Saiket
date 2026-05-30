import random
import time

def print_header(text):
    print("\n" + "=" * 50)
    print(f" {text} ".center(50, "•"))
    print("=" * 50)

def cyber_effect(text, delay=0.02):
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

def start_game():
    print_header("🎯 CYBER QUANTUM GUESSING SYSTEM 🎯")
    cyber_effect("Loading system modules... [OK]")
    cyber_effect("AI Opponent (AI-X) has connected to the network.\n")
    
    print(" [1] EASY      -> Range: 1-50   | Lives: 10 | No AI")
    print(" [2] HARD      -> Range: 1-150  | Lives: 7  | Active AI")
    print(" [3] NIGHTMARE -> Range: 1-500  | Lives: 5  | Aggressive AI (Number shifts!)")
    
    while True:
        choice = input("\nSelect difficulty level (1-3): ").strip()
        if choice in ['1', '2', '3']:
            break
        print("❌ Invalid frequency. Please enter 1, 2, or 3.")

    # Difficulty Configurations
    if choice == '1':
        num_range, lives, mode = 50, 10, "EASY"
    elif choice == '2':
        num_range, lives, mode = 150, 7, "HARD"
    else:
        num_range, lives, mode = 500, 5, "NIGHTMARE"

    secret_number = random.randint(1, num_range)
    total_lives = lives
    guess_count = 0
    ai_pool = list(range(1, num_range + 1))
    
    print_header(f"MODE: {mode} | RANGE: 1-{num_range}")
    cyber_effect(f"System has quantum-locked a number between 1 and {num_range}.")
    cyber_effect(f"You have {lives} total attempts. Good luck, Agent.\n")

    while lives > 0:
        print(f"\n❤️ Lives Left: {lives}/{total_lives} | ⏱️ Guesses Made: {guess_count}")
        
        # User Input
        user_input = input(f"➤ Guess (1-{num_range}) or type 'HACK' to breach: ").strip()
        
        # Hack Mechanic (Requires at least 2 guesses made first)
        if user_input.upper() == 'HACK':
            if total_lives - lives >= 2:
                luck = random.random()
                if luck > 0.4:
                    min_leak = max(1, secret_number - random.randint(5, 15))
                    max_leak = min(num_range, secret_number + random.randint(5, 15))
                    print(f"📡 [HACK SUCCESSFUL] Data leak detected: Number is between {min_leak} and {max_leak}!")
                else:
                    print("❌ [HACK FAILED] Firewall detected you! You lost 1 life.")
                    lives -= 1
                continue
            else:
                print("⚠️ Cannot hack yet. Analyze the system matrix first (Make at least 2 guesses).")
                continue

        # Input Validation
        try:
            guess = int(user_input)
        except ValueError:
            print("❌ ERROR: Enter a valid integer or type 'HACK'.")
            continue

        if guess < 1 or guess > num_range:
            print(f"⚠️ Boundary breach! Number must be between 1 and {num_range}.")
            continue

        guess_count += 1
        lives -= 1

        # Check Result
        if guess == secret_number:
            print_header("🎉 SYSTEM BREACHED! SUCCESS! 🎉")
            # Title Ranking System
            if guess_count <= 3:
                title = "Legendary Cyber Entity (The Neo)"
            elif guess_count <= 6:
                title = "Senior Data Infiltrator"
            else:
                title = "Amateur Script Kiddie"
            
            cyber_effect(f"Target Number: {secret_number} | Located in {guess_count} attempts.")
            print(f"🏅 Earned Rank: **{title}**")
            break
        
        # Hints
        if guess < secret_number:
            print("📉 Weak Signal! Try a HIGHER number.")
        else:
            print("📈 Overloaded Signal! Try a LOWER number.")

        # --- AI OPPONENT TURN (Hard & Nightmare Modes) ---
        if mode in ["HARD", "NIGHTMARE"] and lives > 0:
            time.sleep(0.6)
            ai_guess = random.choice(ai_pool)
            print(f"\n🤖 AI-X is calculating... Processing... Guess: {ai_guess}")
            
            if ai_guess == secret_number:
                print_header("❌ SYSTEM OVERRIDDEN BY AI! ❌")
                print(f"The AI intercepted the mainframe and found the number ({secret_number}) first. Mission Failed!")
                break
            else:
                # AI narrows down its guessing pool intelligently
                if ai_guess < secret_number:
                    ai_pool = [x for x in ai_pool if x > ai_guess]
                    print("🤖 AI-X: 'Analyzing feedback... Calibrating higher.'")
                else:
                    ai_pool = [x for x in ai_pool if x < ai_guess]
                    print("🤖 AI-X: 'Analyzing feedback... Calibrating lower.'")

        # --- NIGHTMARE MODE EXTRA HAZARD: Quantum Shifting ---
        if mode == "NIGHTMARE" and guess_count % 3 == 0 and lives > 0:
            shift = random.choice([-10, -5, 5, 10])
            secret_number = max(1, min(num_range, secret_number + shift))
            print("\n⚡⚠️ [WARNING] Quantum fluctuation detected! The target number has shifted position! ⚠️⚡")

    if lives == 0 and guess != secret_number:
        print_header("💀 TERMINAL LOCKED - GAME OVER 💀")
        print(f"Mainframe locked you out. System tracking initiated.")
        print(f"For your information, the decrypted number was: {secret_number}")

if __name__ == "__main__":
    while True:
        start_game()
        retry = input("\nWould you like to reboot and play again? (Y/N): ").strip().lower()
        if retry != 'y':
            print("\nShutting down terminal. Goodbye, Agent.")
            break
