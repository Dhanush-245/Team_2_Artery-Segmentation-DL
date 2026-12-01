"""One password rule shared by sign-up, reset and password change."""
import re

RULES = "12–128 characters, starting with a capital letter, with a lowercase letter, a number and a special symbol"


def password_problems(password: str) -> list[str]:
    problems = []
    if not 12 <= len(password) <= 128:
        problems.append("be 12–128 characters long")
    if not password[:1].isupper():
        problems.append("start with a capital letter")
    if not re.search(r"[a-z]", password):
        problems.append("include a lowercase letter")
    if not re.search(r"[0-9]", password):
        problems.append("include a number")
    if not re.search(r"[^A-Za-z0-9]", password):
        problems.append("include a special symbol such as ! @ # $")
    return problems


def strong_password(value: str) -> str:
    problems = password_problems(value)
    if problems:
        raise ValueError("Password must " + ", ".join(problems))
    return value
