
import json
import os
import database as db


def migrate():
    if not os.path.exists("users_data.json"):
        print("Файл users_data.json не знайдено!")
        return

    db.init_db()

    with open("users_data.json", "r", encoding="utf-8") as file:
        users_data = json.load(file)

    migrated = 0

    for user_id, data in users_data.items():
        db.get_or_create_user(
            user_id,
            data.get("first_name", "Мандрівник")
        )

        db.update_user(
            user_id,
            state=data.get("state", "idle"),
            current_quest=data.get("current_quest"),
            completed_quests=data.get("completed_quests", 0),
            solved_riddles=data.get("solved_riddles", 0)
        )

        for item in data.get("inventory", []):
            db.add_inventory_item(user_id, item)

        migrated += 1

    print(f"Успішно перенесено користувачів: {migrated}")


if __name__ == "__main__":
    migrate()
