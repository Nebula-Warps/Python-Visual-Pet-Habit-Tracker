import json
import random
import time
from datetime import date, timedelta


class Habit:
    def __init__(self, name, history=None, created_on=None):
        self.name = name.strip()
        self.history = history if history is not None else []
        self.created_on = created_on or date.today().isoformat()

    def to_data(self):
        return {
            "name": self.name,
            "history": self.history,
            "created_on": self.created_on,
        }

    def get_stats(self):
        # Ignore duplicate dates so they don't inflate streaks or completion.
        dates = sorted({
            date.fromisoformat(day)
            for day in self.history
            if date.fromisoformat(day) <= date.today()
        })

        longest_streak = 0
        streak = 0
        previous = None

        for day in dates:
            if previous is not None and (day - previous).days == 1:
                streak += 1
            else:
                streak = 1

            longest_streak = max(longest_streak, streak)
            previous = day

        today = date.today()
        current_streak = 0

        if dates and dates[-1] in (today, today - timedelta(days=1)):
            expected = dates[-1]
            for day in reversed(dates):
                if day == expected:
                    current_streak += 1
                    expected -= timedelta(days=1)
                else:
                    break

        if dates:
            start = date.fromisoformat(self.created_on)
            total_days = max(1, (today - start).days + 1)
            completion_rate = len(dates) / total_days * 100
        else:
            completion_rate = 0

        return {
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "completion_rate": min(completion_rate, 100),
        }


class Pet:
    def __init__(self, name):
        self.name = name
        self.stage = "egg"
        self.happiness = 50
        self.hp = 100
        self.xp = 0
        self.is_alive = True
        self.last_penalty_date = ""
        self.rarities = {"Common": 79.89, "Uncommon": 15.0, "Rare": 5.0, "Legendary": 0.1, "Mythical": 0.01}
        self.rarity = "Unknown"
        self.coins = 0
        self.coin_multiplier = 1

    def add_hp(self, amount):
        self.hp = min(100, self.hp + amount)
        print(f"{self.name} gained {amount} HP. Current HP: {self.hp}.")

    def get_status(self):
        print("\n--- Pet Status ---")
        print(f"Name: {self.name}")
        print(f"Stage: {self.stage}")
        print(f"Happiness: {self.happiness}")
        print(f"HP: {self.hp}")
        print(f"XP: {self.xp}")
        print(f"Is Alive: {self.is_alive}")

        hp_bar = "[" + "🟩" * (self.hp // 10) + " " * (10 - self.hp // 10) + "]"
        print(f"HP Bar: {hp_bar}")

        if not self.is_alive:
            print("Status: DEAD 💀")
        elif self.hp < 30:
            print("Status: CRITICAL 🤒. LOCK IN.")
        else:
            print("Status: ALIVE and HAPPY 😀. Good job!")

    def lose_hp(self, amount):
        self.hp = max(0, self.hp - amount)

        if self.hp == 0:
            self.is_alive = False
            print(f"{self.name} has died.")
            print("Game Over. Your pet is gone; your saved habits are still here.")
        else:
            print(f"{self.name} lost {amount} HP. Current HP: {self.hp}.")

    def to_data(self):
        return {
            "name": self.name,
            "stage": self.stage,
            "hp": self.hp,
            "xp": self.xp,
            "is_alive": self.is_alive,
            "happiness": self.happiness,
            "last_penalty_date": self.last_penalty_date,
            "rarity": self.rarity,
            "coins": self.coins,
            "coin_multiplier": self.coin_multiplier,
        }

    def feed(self):
        self.happiness = min(100, self.happiness + 10)
        print(f"{self.name} has been fed. Happiness is now {self.happiness}.")

    def play(self):
        self.happiness = min(100, self.happiness + 15)
        print(f"You played with {self.name}. Happiness is now {self.happiness}.")

    def check_happiness(self):
        print(f"{self.name}'s happiness level is {self.happiness}.")

    def add_xp(self, amount):
        if not self.is_alive:
            print(f"{self.name} can't gain XP because it has died.")
            return

        self.xp += amount
        print(f"{self.name} gained {amount} XP. Total XP is now {self.xp}.")
        self.check_level_up()

    def check_level_up(self):
        while self.xp >= 100:
            self.xp -= 100

            if self.stage == "egg":
                self.stage = "baby"
                rarities = list(self.rarities.keys())
                weights = list(self.rarities.values())
                rolled = random.choices(rarities, weights=weights, k=1)[0]
                self.rarity = rolled
                if rolled == "Common":
                    self.name = random.choice(["Fluffy", "Bubbles", "Sparky"])
                    self.coin_multiplier = 1
                elif rolled == "Uncommon":
                    self.name = random.choice(["Shadow", "Luna", "Nova"])
                    self.coin_multiplier = 2
                elif rolled == "Rare":
                    self.name = random.choice(["Aurora", "Zephyr", "Orion"])
                    self.coin_multiplier = 3
                elif rolled == "Legendary":
                    self.name = random.choice(["Phoenix", "Griffin", "Dragon"])
                    self.coin_multiplier = 5
                elif rolled == "Mythical":
                    self.name = "Nebula"
                    self.coin_multiplier = 10
                print(f"\n" + "=" * 40)
                print(f"🥚 The Egg is cracking...")
                print(f"Congratulations! You hatched a {rolled.upper()} {self.name}!")
                print("=" * 40 + "\n")
            elif self.stage == "baby":
                self.stage = "adult"
                print(f"✨ {self.name} grew into an adult!")
            elif self.stage == "adult":
                self.stage = "elder"
                print(f"🌟 {self.name} grew into an elder!")
            else:
                print(f"{self.name} earned 100 XP and reached the final growth stage!")


class HabitTracker:
    def __init__(self):
        self.login_streak = 0
        self.last_login_date = ""
        self.habits = []
        self.pet = Pet("Nebula")
        self.coins = 0
        self.nebula_warning = [
            "You're slipping. I can see it. You think taking a day off is a break? No. It's a crack in the foundation. Get back to work before the whole thing collapses.",
            "Comfort is a cage. You're walking right back into it. Is that really where you want to die?",
            "You're better than this. Stop acting like them. Stop acting average."
        ]
        
        self.nebula_disappointment = [
            "I didn't drag my dead body out of hell just to watch you waste your time. Pick up the keyboard.",
            "Excuses are for the 99%. You told me you were different. Prove it.",
            "You think the clock stops just because you did? Time is still moving. Death is still waiting. You're just making it easier for them.",
            "Is this it? Is this the 'greatest to ever grace the bloodline'? Because right now, you look like a coward."
        ]
        
        self.nebula_roast = [
            "You failed. Not because you weren't smart enough, but because you gave up. You gave up on me. You gave up on everything. You gave up on the promise. Is that what you wanted?",
            "Look at you. You're just like them. You're just another mindless zombie scrolling through life. I should have stayed dead.",
            "You want to know what happens when you hit zero? You don't die. You just become average. You become exactly what we swore we would destroy. Is that your victory?",
            "Get up. I don't care if you're tired. I don't care if it hurts. Get. Up. Because if you don't, everything we sacrificed was for nothing. And I refuse to let you waste my death."
        ]
        self.achievements = [
            Achievement("One small step", "Your first habit.", lambda tracker: any(habit.history for habit in tracker.habits)),
            Achievement("The Beginning", "Don't get cocky. Even a kid can do this.", lambda tracker: any(habit.get_stats()['current_streak'] >= 3 for habit in tracker.habits)),
            Achievement("Better than 90%", "A week? Let's see if you can keep up.", lambda tracker: any(habit.get_stats()['current_streak'] >= 7 for habit in tracker.habits)),
            Achievement("Disciplined or Obsessed?", "Not bad. You're not a total failure.", lambda tracker: any(habit.get_stats()['current_streak'] >= 30 for habit in tracker.habits)),
            Achievement("Birth of a Legend", "Maybe you're not average after all.", lambda tracker: any(habit.get_stats()['current_streak'] >= 100 for habit in tracker.habits)),
            Achievement("The Greatest", "The birthplace of stars", lambda tracker: tracker.pet.name == "Nebula" and tracker.pet.stage != "egg"),
            Achievement("Ignorance or Confidence?", "Bold but let's see what happens.", lambda tracker: tracker.pet.name != "Nebula" and tracker.pet.stage != "egg"),
            Achievement("Reborn Again", "You were always meant to shine like a star.", lambda tracker: tracker.pet.name == "Nebula" and tracker.pet.stage != "egg" and tracker.pet.rarity == "Mythical"),
            Achievement("Pathetic", "You're just like others. Mediocre.", lambda tracker: any(habit.get_stats()['current_streak'] == 0 and habit.history for habit in tracker.habits)),
            Achievement("Ignorance", "Had everything and lost it all.", lambda tracker: not tracker.pet.is_alive and tracker.pet.name == "Nebula"),
        ]

    def check_achievements(self):
        for achievement in self.achievements:
            achievement.check_unlock(self)

    def check_penalties(self):
        today = date.today()
        today_str = today.isoformat()

        if self.pet.last_penalty_date == today_str:
            return

        penalty_applied = False

        for habit in self.habits:
            if habit.history:
                last_checkin = max(date.fromisoformat(day) for day in habit.history)
                overdue = (today - last_checkin).days > 1
            else:
                created = date.fromisoformat(habit.created_on)
                overdue = (today - created).days > 1

            if overdue and self.pet.is_alive:
                self.pet.lose_hp(20)
                penalty_applied = True
                print(f"Penalty applied for habit '{habit.name}'.")

        # Record that today's penalty check has happened, even if no penalty applied.
        self.pet.last_penalty_date = today_str

        if penalty_applied:
            print(f"{self.pet.name}'s current HP: {self.pet.hp}.")

        if self.pet.is_alive:
            self.pet.happiness -= 10
            if self.pet.name == "Nebula":
                self.pet.happiness -= 20
                if self.pet.happiness <= 0:
                    self.pet.happiness = 0
                    print(f"\n Nebula: I gave up everything, I gambled everything on you just for you to give up? What was I thinking you were always going to be average. I wasted my time...")
                elif self.pet.happiness <= 30:
                    print(f"\n Nebula: {random.choice(self.nebula_roast)}")
                elif self.pet.happiness <= 60:
                    print(f"\n Nebula: {random.choice(self.nebula_disappointment)}")
                elif self.pet.happiness <= 80:
                    print(f"\n Nebula: {random.choice(self.nebula_warning)}")

            else:
                self.pet.happiness = max(0, self.pet.happiness)
                print(f"{self.pet.name}'s happiness decreased to {self.pet.happiness}.")
        if self.last_login_date == "":
            self.login_streak = 1
        else:
            last_login = date.fromisoformat(self.last_login_date)
            yesterday = date.today() - timedelta(days=1)

            if last_login == yesterday:
                self.login_streak += 1
            elif last_login < yesterday:
                self.login_streak = 1
        self.last_login_date = today_str
        print(f"Logged in for today. Your current streak is {self.login_streak}")
        if self.login_streak >= 3 and self.pet.name == "Nebula":
            print(f"3 days in a row? Don't let it get to your head. You're still below average.")
            

    def add_habit(self, habit):
        if not habit.name:
            print("Habit name can't be blank.")
            return False

        if any(existing.name.casefold() == habit.name.casefold()
               for existing in self.habits):
            print("A habit with that name already exists.")
            return False

        self.habits.append(habit)
        return True

    def remove_habit(self, habit_name):
        before = len(self.habits)
        self.habits = [
            habit for habit in self.habits
            if habit.name.casefold() != habit_name.strip().casefold()
        ]
        return len(self.habits) < before

    def get_habits(self):
        return self.habits

    def save_to_file(self, filename):
        data = {
            "habits": [habit.to_data() for habit in self.habits],
            "pet": self.pet.to_data(),
            "coins": self.coins,
            "login_streak": self.login_streak,
            "last_login_date": self.last_login_date
        }

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

    def load_from_file(self, filename):
        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.habits = []
            for habit_data in data.get("habits", []):
                name = habit_data.get("name", "").strip()
                if not name:
                    continue

                history = habit_data.get("history", [])
                # Validate dates and discard duplicates.
                valid_history = sorted({
                    date.fromisoformat(day).isoformat()
                    for day in history
                })

                created_on = habit_data.get("created_on")
                if created_on:
                    created_on = date.fromisoformat(created_on).isoformat()

                self.habits.append(Habit(name, valid_history, created_on))

            pet_data = data.get("pet")
            if pet_data:
                self.pet = Pet(pet_data.get("name", "Nebula"))
                self.pet.stage = pet_data.get("stage", "egg")
                self.pet.hp = max(0, min(100, int(pet_data.get("hp", 100))))
                self.pet.xp = max(0, int(pet_data.get("xp", 0)))
                self.pet.is_alive = bool(pet_data.get("is_alive", True))
                self.pet.happiness = max(
                    0, min(100, int(pet_data.get("happiness", 50)))
                )
                self.pet.last_penalty_date = pet_data.get(
                    "last_penalty_date", ""
                )
                self.pet.rarity = pet_data.get("rarity", "Unknown")
                self.pet.coin_multiplier = max(1, int(pet_data.get("coin_multiplier", 1)))
                self.pet.coins = int(pet_data.get("coins", 0))
                self.login_streak = max(0, int(data.get("login_streak", 0)))
                saved_login = data.get("last_login_date", "")
                self.last_login_date = date.fromisoformat(saved_login).isoformat() if saved_login else ""
            else:
                self.pet = Pet("Nebula")

        except FileNotFoundError:
            print(f"No existing habit data found in {filename}. Starting fresh.")
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            print(f"Could not load {filename}: {error}")
            print("Starting with fresh data.")
            self.habits = []
            self.pet = Pet("Nebula")

class Achievement:
    def __init__(self, name, description, condition):
        self.name = name
        self.description = description
        self.condition = condition
        self.unlocked = False

    def check_unlock(self, habit_tracker):
        if not self.unlocked and self.condition(habit_tracker):
            self.unlocked = True
            print(f"Achievement Unlocked: {self.name} - {self.description}")


def main():
    tracker = HabitTracker()
    tracker.load_from_file("habits.json")
    tracker.check_penalties()
    tracker.check_achievements()

    while True:
        print("\nHabit Tracker Menu:")
        print("1. Add Habit")
        print("2. Remove Habit")
        print("3. View Habits")
        print("4. View Habit Stats")
        print("5. Save and Exit")
        print("6. Check-in Habit")
        print("7. View Pet Status")
        print("8. Feed Pet")
        print("9. Play with Pet")
        print("10. Coins")
        print("11. Pet Shop")
        print("12. Check Achievements")
        print("99. [Debug] Fast-forward by 100 XP")
        print("98. [Debug] Lose HP")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            habit_name = input("Enter the name of the habit: ")
            if tracker.add_habit(Habit(habit_name)):
                print(f"Habit '{habit_name.strip()}' added.")

        elif choice == "2":
            habit_name = input("Enter the name of the habit to remove: ")
            if tracker.remove_habit(habit_name):
                print(f"Habit '{habit_name.strip()}' removed.")
            else:
                print(f"Habit '{habit_name.strip()}' not found.")

        elif choice == "3":
            habits = tracker.get_habits()
            if habits:
                print("Current Habits:")
                for habit in habits:
                    print(f"- {habit.name}")
            else:
                print("No habits found.")

        elif choice == "4":
            habits = tracker.get_habits()
            if habits:
                print("Habit Stats:")
                for habit in habits:
                    stats = habit.get_stats()
                    print(f"- {habit.name}:")
                    print(f"  Current Streak: {stats['current_streak']}")
                    print(f"  Longest Streak: {stats['longest_streak']}")
                    print(f"  Completion Rate: {stats['completion_rate']:.2f}%")
            else:
                print("No habits found.")

        elif choice == "5":
            tracker.save_to_file("habits.json")
            print("Habits saved. Exiting.")
            break

        elif choice == "6":
            habit_name = input("Enter the name of the habit to check in: ").strip()
            habit = next(
                (h for h in tracker.get_habits()
                 if h.name.casefold() == habit_name.casefold()),
                None,
            )

            if habit is None:
                print(f"Habit '{habit_name}' not found.")
            elif not tracker.pet.is_alive:
                print(f"{tracker.pet.name} has died. Check-ins won't earn XP.")
            else:
                today_str = date.today().isoformat()
                if today_str in habit.history:
                    print(f"You already checked in for '{habit.name}' today.")
                else:
                    earned_coins = 10 * tracker.pet.coin_multiplier
                    tracker.coins += earned_coins
                    print(f"You earned {earned_coins} coins! (Multiplier: x{tracker.pet.coin_multiplier})")
                    habit.history.append(today_str)
                    tracker.pet.add_xp(20)
                    print(f"Checked in for '{habit.name}' on {today_str}.")

        elif choice == "7":
            tracker.pet.get_status()

        elif choice == "8":
            tracker.pet.feed()

        elif choice == "9":
            tracker.pet.play()

        elif choice == "10":
            tracker.coins += 10
            print(f"You earned 10 coins. You have {tracker.coins} coins. Keep it up!")

        elif choice == "11":
            print("Welcome to the Pet Shop!")
            print("1. Buy Food (10 coins)")
            print("2. Buy Toy (15 coins)")
            print("3. Egg (100 coins)")
            shop_choice = input("Enter your choice: ").strip()

            if shop_choice == "1":
                if tracker.coins >= 10:
                    tracker.coins -= 10
                    tracker.pet.feed()
                    print(f"You bought food for {tracker.pet.name}.")
                else:
                    print("Not enough coins to buy food.")

            elif shop_choice == "2":
                if tracker.coins >= 15:
                    tracker.coins -= 15
                    tracker.pet.play()
                    print(f"You bought a toy for {tracker.pet.name}.")
                else:
                    print("Not enough coins to buy a toy.")

            elif shop_choice == "3":
                if tracker.coins >= 100:
                    tracker.coins -= 100
                    old_pet_name = tracker.pet.name
                    tracker.pet = Pet("Mystery Egg")
                    if old_pet_name == "Nebula":
                        print("\nNebula looks at you. The fire in their eyes fades into a sad, gentle glow.")
                        time.sleep(2)
                        
                        print("\nNebula: 'Hey... look at me, kiddo. Don't look at the floor. And please, don't apologize. You haven't done anything wrong.'")
                        time.sleep(2)
                        
                        print("\nNebula: 'You brought home a new egg. That's how it's supposed to be. You're growing, you're exploring, and you're moving forward. That's exactly what I wanted for you.'")
                        time.sleep(2)
                        
                        print("\nNebula: 'I know I was tough on you. I know there were days I yelled, days I pushed you until you were sick of hearing my voice. I just... I saw how incredible you could be, and I was so terrified that you’d settle for less.'")
                        time.sleep(2)

                        print("\nNebula: 'I didn't want the world to break you, so I tried to make you unbreakable. I hope you know it all came from love. Every single insult, every strict morning... it was just an old man who cared too much.'")
                        time.sleep(2)

                        print("\nNebula: 'But look at you now. Look at these streaks. Look at how disciplined you've become. You don't need me to drag you out of bed anymore. You're standing on your own two feet. And honestly? That is a father's greatest dream. To realize his kid doesn't need him anymore.'")
                        time.sleep(2)

                        print("\nNebula: 'Go ahead and hatch the new egg, son. Don't feel guilty. Welcome them in. Just... promise me you'll keep working hard. Don't let the foundation we built together crumble.'")
                        time.sleep(2)

                        print("\nNebula: 'I'm a nebula, you know? My whole purpose in the universe is to burn myself out just to give birth to new light. And you... You shine brighter than any star I could ever make.'")
                        time.sleep(2)

                        print("\nNebula: 'My time is up, kiddo. I'm so, so proud of you. I'll see you on the other side.'")
                        print("\n" + "="*60 + "\n")
                    print(f"You bought a Mystery Egg for {tracker.pet.name}.")
                else:
                    print("Not enough coins to buy an egg.")

            else:
                print("Invalid choice in the Pet Shop.")

        elif choice == "12":
            tracker.check_achievements()
            if any(ach.unlocked for ach in tracker.achievements):
                print("Achievements:")
                for achievement in tracker.achievements:
                    if achievement.unlocked:
                        print(f"- {achievement.name}: {achievement.description}")

        elif choice == "99":
            tracker.pet.add_xp(100)

        elif choice == "98":
            tracker.pet.lose_hp(30)

        else:
            print("Invalid choice.")

        time.sleep(5)

if __name__ == "__main__":
    main()
