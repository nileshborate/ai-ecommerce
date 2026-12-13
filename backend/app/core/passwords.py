"""Password rules for sign-up (Episode 028).

We follow the modern NIST advice: LENGTH matters most. A long passphrase like
"blue mango river 2026" is stronger and easier to remember than "P@s5w0rd".
So: at least 8 characters, a letter and a digit, not a well-known password,
and not the user's own email or name.
"""
import re

MIN_LENGTH = 8
# Argon2 itself has no length limit, but hashing a 1 MB "password" costs CPU and
# memory on every request: a cheap denial-of-service attack. 128 is plenty.
MAX_LENGTH = 128

# The most leaked passwords. A real project can load a bigger list from a file.
COMMON_PASSWORDS = {
    "password", "password1", "password123", "12345678", "123456789", "1234567890",
    "qwerty123", "qwertyuiop", "iloveyou1", "admin123", "welcome1", "abc12345",
    "india123", "letmein1", "11111111", "00000000",
}

def password_problems(password: str, *, email: str = "", full_name: str = "") -> list[str]:
    """Return every rule the password breaks (empty list = strong enough).
    All problems at once, so the user can fix them in one try."""
    problems: list[str] = []
    if len(password) < MIN_LENGTH:
        problems.append(f"at least {MIN_LENGTH} characters")
    if len(password) > MAX_LENGTH:
        problems.append(f"at most {MAX_LENGTH} characters")
    if not re.search(r"[A-Za-z]", password):
        problems.append("at least one letter")
    if not re.search(r"\d", password):
        problems.append("at least one digit")
    if password.lower() in COMMON_PASSWORDS:
        problems.append("not a common password")
    lowered = password.lower()
    local_part = email.split("@")[0].lower()
    if len(local_part) >= 4 and local_part in lowered:
        problems.append("must not contain your email")
    first_name = full_name.strip().split(" ")[0].lower() if full_name.strip() else ""
    if len(first_name) >= 4 and first_name in lowered:
        problems.append("must not contain your name")
    return problems