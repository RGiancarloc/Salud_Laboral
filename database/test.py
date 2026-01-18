from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

passwords = {
    "admin": "admin123",
    "medico1": "medico123",
    "admisiones1": "admisiones123",
    "lab1": "lab123",
}

print("=== HASHES bcrypt ===")
for user, pwd in passwords.items():
    h = pwd_context.hash(pwd)
    print(f"{user} -> {pwd} -> {h}")
