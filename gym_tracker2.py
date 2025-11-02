import json
import os
from datetime import datetime

# -----------------------------------------------------------------
# Utility functions for JSON handling
# -----------------------------------------------------------------
def load_json(filepath):
    if not os.path.exists(filepath):
        return {}
    with open(filepath, "r") as f:
        content = f.read().strip()
        if not content:
            return {}
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            print(f"Invalid JSON format in {filepath}. Starting fresh.")
            return {}


def save_json(filepath, data):
    with open(filepath, "w") as f:
        json.dump(data, f, indent=4)


# -----------------------------------------------------------------
# Exercise and Workout Models
# -----------------------------------------------------------------
class Exercise:
    def __init__(self, name, sets, reps, weight):
        self.name = name
        self.sets = sets
        self.reps = reps
        self.weight = weight

    def update(self, sets=None, reps=None, weight=None):
        if sets is not None:
            self.sets = sets
        if reps is not None:
            self.reps = reps
        if weight is not None:
            self.weight = weight

    def to_dict(self):
        return vars(self)


class Workout:
    def __init__(self, date=None):
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.exercises = []

    def add_or_update_exercise(self, name, sets, reps, weight):
        for ex in self.exercises:
            if ex.name.lower() == name.lower():
                ex.update(sets, reps, weight)
                print(f" Updated exercise '{name}' on {self.date}")
                return
        self.exercises.append(Exercise(name, sets, reps, weight))
        print(f" Added exercise '{name}' on {self.date}")

    def delete_exercise(self, name):
        before = len(self.exercises)
        self.exercises = [ex for ex in self.exercises if ex.name.lower() != name.lower()]
        if len(self.exercises) < before:
            print(f" Deleted exercise '{name}'")
        else:
            print(f" No such exercise found.")

    def to_dict(self):
        return {"date": self.date, "exercises": [ex.to_dict() for ex in self.exercises]}


# -----------------------------------------------------------------
# User Model
# -----------------------------------------------------------------
class User:
    def __init__(self, email, name, slot, is_admin=False, workout_plan=None):
        self.email = email
        self.name = name
        self.slot = slot
        self.is_admin = is_admin
        self.workouts = []
        self.workout_plan = workout_plan or []  # NEW FIELD

    # --- Workout management ---
    def get_workout(self, date):
        for w in self.workouts:
            if w.date == date:
                return w
        return None

    def add_or_update_workout(self, date=None):
        date = date or datetime.now().strftime("%Y-%m-%d")
        workout = self.get_workout(date)
        if workout:
            print(f" Existing workout found for {date}")
            return workout
        print(f" New workout created for {date}")
        workout = Workout(date)
        self.workouts.append(workout)
        return workout

    # --- Workout Plan CRUD ---
    def add_to_plan(self, exercise):
        if exercise not in self.workout_plan and exercise is not None:
            self.workout_plan.append(exercise)
            print(f" Added '{exercise}' to your plan.")
        else:
            print(f" '{exercise}' already exists in your plan.")

    def remove_from_plan(self, exercise):
        if exercise in self.workout_plan:
            self.workout_plan.remove(exercise)
            print(f" Removed '{exercise}' from your plan.")
        else:
            print(f" '{exercise}' not found in your plan.")

    def view_plan(self):
        if not self.workout_plan:
            print(" No workout plan found.")
        else:
            print("\n Your Workout Plan:")
            for i, ex in enumerate(self.workout_plan, 1):
                print(f" {i}. {ex}")

    def clear_plan(self):
        self.workout_plan = []
        print(" Cleared your workout plan.")

    def to_dict(self):
        return {
            "email": self.email,
            "name": self.name,
            "slot": self.slot,
            "is_admin": self.is_admin,
            "workouts": [w.to_dict() for w in self.workouts],
            "workout_plan": self.workout_plan,
        }


# -----------------------------------------------------------------
# Weight Suggestion System
# -----------------------------------------------------------------
def detect_weight_range(weight_input):
    weight_input = weight_input.strip()
    valid_ranges = ["60-70", "70-80", "80-90", "90-100", "100-110", "110-120"]
    if weight_input in valid_ranges:
        return weight_input
    try:
        w = float(weight_input)
        for r in valid_ranges:
            low, high = map(float, r.split("-"))
            if low <= w < high:
                return r
    except ValueError:
        pass
    return None


def suggest_exercises(weight_input, goal):
    weight_range = detect_weight_range(weight_input)
    goal = goal.lower().strip()
    suggestions = {
        "loss": {
            "60-70": ["Running", "Jump Rope", "Squats", "Push Ups"],
            "70-80": ["Cycling", "Burpees", "Lunges", "Plank"],
            "80-90": ["Treadmill", "Mountain Climbers", "Rowing"],
            "90-100": ["Walking", "Bodyweight Circuit", "Swimming"],
            "100-110": ["Elliptical Trainer", "Low-Impact Cardio"],
            "110-120": ["Stretching", "Light Resistance Band Workouts"],
        },
        "gain": {
            "60-70": ["Bench Press", "Deadlift", "Pull Ups", "Overhead Press"],
            "70-80": ["Squats", "Incline Dumbbell Press", "Barbell Rows"],
            "80-90": ["Weighted Lunges", "Lat Pulldown", "Leg Press"],
            "90-100": ["Chest Fly", "Cable Row", "Shoulder Press"],
            "100-110": ["Seated Leg Extension", "Tricep Dips"],
            "110-120": ["Resistance Band Workouts", "Assisted Weight Machines"],
        },
    }
    plan = suggestions.get(goal, {}).get(weight_range, [])
    if not plan:
        print(" Invalid range or goal. Please enter a valid number or range.")
        return []
    print(f"\n Suggested exercises for {goal.upper()} ({weight_range} kg):")
    for ex in plan:
        print(f" - {ex}")
    return plan


# -----------------------------------------------------------------
# GymTracker Core
# -----------------------------------------------------------------
class GymTracker:
    FILE = "users2.json"

    def __init__(self):
        self.users = self.load_users()

    def load_users(self):
        data = load_json(self.FILE)
        users = {}
        for email, info in data.items():
            user = User(
                info["email"],
                info["name"],
                info["slot"],
                info["is_admin"],
                info.get("workout_plan", []),
            )
            for w in info.get("workouts", []):
                workout = Workout(w["date"])
                for ex in w.get("exercises", []):
                    workout.add_or_update_exercise(ex["name"], ex["sets"], ex["reps"], ex["weight"])
                user.workouts.append(workout)
            users[email] = user
        return users

    def save(self):
        save_json(self.FILE, {email: u.to_dict() for email, u in self.users.items()})

    def create_user(self, email, name, slot, is_admin=False):
        if email in self.users:
            print(" User already exists.")
            return
        user = User(email, name, slot, is_admin)
        self.users[email] = user
        self.save()
        print(f" Created {'Admin' if is_admin else 'User'}: {name}")

    def delete_user(self, email):
        if email in self.users:
            del self.users[email]
            self.save()
            print(" User deleted.")
        else:
            print(" No user found.")

    def list_users(self):
        print("\n All Registered Users:")
        for user in self.users.values():
            role = "Admin" if user.is_admin else "User"
            print(f" - {user.name} ({user.email}) | Slot: {user.slot} | Role: {role}")

    def get_user(self, email):
        return self.users.get(email)


# -----------------------------------------------------------------
# Interactive CLI
# -----------------------------------------------------------------
def main():
    tracker = GymTracker()
    print("\n=== Gym Tracker System ===")
    try:
        email = input("Enter your email to login: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting safely.")
        return

    user = tracker.get_user(email)
    if not user:
        print("No account found. Please ask admin to create one.")
        return

    try:
        if user.is_admin:
            print(f"\nWelcome Admin {user.name}!")
            while True:
                print(
                    """
                1. Create User
                2. Delete User
                3. View Users
                4. Exit
                """
                )
                choice = input("Choose: ").strip()
                if choice == "1":
                    name = input("Name: ")
                    email_new = input("Email: ")
                    slot = input("Slot (Morning/Afternoon/Evening): ")
                    is_admin = input("Admin? (y/n): ").lower() == "y"
                    tracker.create_user(email_new, name, slot, is_admin)
                elif choice == "2":
                    email_del = input("Email to delete: ")
                    tracker.delete_user(email_del)
                elif choice == "3":
                    tracker.list_users()
                elif choice == "4":
                    tracker.save()
                    break
                else:
                    print("Invalid choice.")
        else:
            print(f"\nWelcome {user.name}! (Slot: {user.slot})")
            while True:
                try:
                    print(
                        """
                    1. Add / Update Exercise
                    2. View My Workouts
                    3. Delete Exercise
                    4. Get Weight-based Suggestions
                    5. Manage My Workout Plan
                    6. Exit
                    """
                    )
                    choice = input("Choose: ").strip()
                    if choice == "1":
                        workout = user.add_or_update_workout()
                        name = input("Exercise Name: ")
                        sets = int(input("Sets: "))
                        reps = int(input("Reps: "))
                        weight = float(input("Weight (kg): "))
                        workout.add_or_update_exercise(name, sets, reps, weight)
                        tracker.save()
                    elif choice == "2":
                        if not user.workouts:
                            print(" No workouts yet.")
                        else:
                            for w in user.workouts:
                                print(f"\n{w.date}")
                                for ex in w.exercises:
                                    print(f" - {ex.name}: {ex.sets}x{ex.reps} @ {ex.weight}kg")
                    elif choice == "3":
                        date = input("Enter date (YYYY-MM-DD): ")
                        workout = user.get_workout(date)
                        if not workout:
                            print("No workout found on that date.")
                            continue
                        name = input("Exercise to delete: ")
                        workout.delete_exercise(name)
                        tracker.save()
                    elif choice == "4":
                        weight_input = input("Enter your weight or range (e.g., 78 or 70-80): ")
                        goal = input("Enter goal (loss/gain): ")
                        plan = suggest_exercises(weight_input, goal)
                        if plan:
                            add = input("Add these to your workout plan? (y/n): ").lower()
                            if add == "y":
                                for ex in plan:
                                    user.add_to_plan(ex)
                                tracker.save()
                    elif choice == "5":
                        while True:
                            print(
                                """
                                --- Manage Workout Plan ---
                                1. View Plan
                                2. Add Exercise
                                3. Remove Exercise
                                4. Clear Plan
                                5. Back
                                """
                            )
                            c = input("Choose: ").strip()
                            if c == "1":
                                user.view_plan()
                            elif c == "2":
                                ex = input("Exercise to add: ")
                                user.add_to_plan(ex)
                                tracker.save()
                            elif c == "3":
                                ex = input("Exercise to remove: ")
                                user.remove_from_plan(ex)
                                tracker.save()
                            elif c == "4":
                                user.clear_plan()
                                tracker.save()
                            elif c == "5":
                                break
                            else:
                                print("Invalid choice.")
                    elif choice == "6":
                        print("Logging out...")
                        tracker.save()
                        break
                    else:
                        print("Invalid option.")
                except (ValueError):
                    print("Invalid input")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting safely. Goodbye!")


# -----------------------------------------------------------------
# Entry Point
# -----------------------------------------------------------------
if __name__ == "__main__":
    main()
