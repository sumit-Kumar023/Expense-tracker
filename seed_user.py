import datetime
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from werkzeug.security import generate_password_hash

from database.db import get_db, get_user_by_email

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Krishna", "Rohan",
    "Rahul", "Amit", "Kabir", "Aryan", "Ishaan", "Raghav", "Dev", "Ananya",
    "Priya", "Anjali", "Pooja", "Kavya", "Diya", "Sneha", "Aisha", "Zara",
    "Fatima", "Aanya", "Riya", "Meera", "Neha", "Kajal", "Simran",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Agarwal", "Jain", "Reddy", "Naidu", "Rao",
    "Patel", "Shah", "Desai", "Singh", "Kumar", "Yadav", "Nair", "Menon",
    "Iyer", "Pillai", "D'Souza", "Fernandes", "Khan", "Malik", "Ahmed",
]


def generate_user():
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    name = f"{first} {last}"
    suffix = random.randint(10, 999)
    email = f"{first.lower()}.{last.lower()}{suffix}@gmail.com"
    return name, email


def main():
    random.seed()

    while True:
        name, email = generate_user()
        if not get_user_by_email(email):
            break

    password_hash = generate_password_hash("password123")
    created_at = datetime.datetime.now().isoformat()

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (name, email, password_hash, created_at),
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    print(f"id: {user_id}")
    print(f"name: {name}")
    print(f"email: {email}")


if __name__ == "__main__":
    main()
