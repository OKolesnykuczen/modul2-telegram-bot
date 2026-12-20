import os
from dotenv import load_dotenv

load_dotenv()

required_keys = ["BOT_TOKEN", "TREASURE_CODE"]

for key in required_keys:
    value = os.getenv(key)

    if value:
        print(f"[OK] {key} присутній.")
    else:
        print(f"[FAIL] {key} відсутній у .env.")