import os
from cryptography.fernet import Fernet

# -------- CONFIG -------- #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TARGET_FOLDER = os.path.join(BASE_DIR, "../test_files")
KEY_FILE = os.path.join(BASE_DIR, "../logs/secret.key")
LOG_FILE = os.path.join(BASE_DIR, "../logs/detection.log")
EXTENSION = ".locked"
# ------------------------ #


def recover_files():
    if not os.path.exists(KEY_FILE):
        print("[ERROR] Encryption key not found")
        return

    with open(KEY_FILE, "rb") as kf:
        key = kf.read()

    fernet = Fernet(key)
    recovered = 0

    for filename in os.listdir(TARGET_FOLDER):
        if filename.endswith(EXTENSION):
            file_path = os.path.join(TARGET_FOLDER, filename)

            with open(file_path, "rb") as f:
                encrypted_data = f.read()

            decrypted_data = fernet.decrypt(encrypted_data)
            original_file = file_path.replace(EXTENSION, "")

            with open(original_file, "wb") as f:
                f.write(decrypted_data)

            os.remove(file_path)
            recovered += 1

            # ✅ LOG RECOVERY EVENT (CORRECT FILE)
            with open(LOG_FILE, "a") as log:
                log.write("[RECOVERY] File recovered\n")

    print(f"[SUCCESS] Recovered {recovered} files")


if __name__ == "__main__":
    recover_files()
