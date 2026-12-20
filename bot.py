import os
import telebot
import random
import json
from dotenv import load_dotenv
from telebot import types

load_dotenv()

TREASURE_CODE = os.getenv("TREASURE_CODE")
if not TREASURE_CODE:
    raise RuntimeError("Не налаштовано TREASURE_CODE у файлі .env!")

ADMIN_ID = os.getenv("ADMIN_ID")

from settings import BOT_TOKEN, MINIAPP_URL, USERS_DATA_FILE, BOT_MODE, mask_token


bot = telebot.TeleBot(BOT_TOKEN)

riddle_attempts = {}


def load_users_data():
    try:
        with open(USERS_DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_users_data(users_data):
    with open(USERS_DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(users_data, file, ensure_ascii=False, indent=2)


users_data = load_users_data()


def get_or_create_user(users_data, message):
    user_id = str(message.from_user.id)

    if user_id not in users_data:
        users_data[user_id] = {
            "first_name": message.from_user.first_name,
            "state": "idle",
            "completed_quests": 0,
            "current_quest": None,
            "inventory": [],
            "solved_riddles": 0,
            "current_riddle": None
        }

    if "solved_riddles" not in users_data[user_id]:
        users_data[user_id]["solved_riddles"] = 0

    if "current_riddle" not in users_data[user_id]:
        users_data[user_id]["current_riddle"] = None

    if "inventory" not in users_data[user_id]:
        users_data[user_id]["inventory"] = []

    if "state" not in users_data[user_id]:
        users_data[user_id]["state"] = "idle"

    save_users_data(users_data)

    return users_data[user_id]


def get_guide_title(completed_quests):
    if completed_quests <= 1:
        return "Новачок квесту"
    elif completed_quests <= 4:
        return "Досвідчений мандрівник"
    else:
        return "Легенда серед провідників"


MOOD_REPLIES = {
    "втомився": "Відпочинь трохи, мандрівнику! 🧭",
    "радію": "Чудово! Нехай радість супроводжує тебе! 🌟",
    "боюся": "Не бійся труднощів! 💪"
}


DEFAULT_REPLIES = [
    "Привіт, мандрівнику! Куди вирушаємо? 🗺️",
    "Скоро початок нової пригоди! 🚀",
    "Ти все зможеш! 🧭"
]


HELP_TEXT = (
    "📜 Що вміє твій провідник:\n\n"
    "/start - почати подорож\n"
    "/help - показати довідку\n"
    "/app - відкрити Mini App\n"
    "/quest - отримати завдання\n"
    "/inventory - переглянути інвентар\n"
    "/progress - переглянути прогрес\n"
    "/riddle - отримати загадку\n"
    "/treasure - спробувати відкрити скарбницю\n"
    "/dice - кинути кубик\n"
    "/admin - адміністративна статистика"
)


QUEST_TASKS = [
    "Знайди стародавній храм! 🏛️",
    "Відшукай загублену карту! 🗺️",
    "Перетни чарівний ліс! 🌲",
    "Допоможи мандрівнику! 🧭",
    "Знайди таємничий артефакт! 💎"
]


INVENTORY_POOL = [
    "Меч ⚔️",
    "Щит 🛡️",
    "Зілля 🧪",
    "Карта 🗺️",
    "Смолоскип 🔥",
    "Компас 🧭"
]


TREASURE_ITEM = "Старовинний кубок королів 🏆"


RIDDLES = [
    {
        "question": "Що має міста, але не має будинків?",
        "answer": "карта"
    },
    {
        "question": "Що завжди попереду тебе?",
        "answer": "майбутнє"
    },
    {
        "question": "Що можна побачити із заплющеними очима?",
        "answer": "сон"
    },
    {
        "question": "Не має ніг, а йде; не має рота, а каже, коли час рушати в дорогу. Що це?",
        "answer": "годинник"
    }
]


@bot.message_handler(commands=["start"])
def handle_start(message):
    record = get_or_create_user(users_data, message)

    user_name = record["first_name"]
    prefix = "[DEV] " if BOT_MODE == "dev" else ""

    if record["completed_quests"] > 0 or record["inventory"]:
        bot.send_message(
            message.chat.id,
            f"{prefix}З поверненням, {user_name}! 🗺️\n"
            f"Виконано квестів: {record['completed_quests']}\n"
            f"Предметів у наплічнику: {len(record['inventory'])}\n"
            "Радий знову бачити тебе, мандрівнику! 🧭"
        )
    else:
        bot.send_message(
            message.chat.id,
            f"{prefix}Вітаю у світі пригод, {user_name}! 🗺️\n"
            "Я твій мудрий провідник. Готовий до подорожі? 🧭"
        )

    save_users_data(users_data)


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(message.chat.id, HELP_TEXT)


@bot.message_handler(commands=["app"])
def handle_app(message):
    if not MINIAPP_URL:
        bot.send_message(
            message.chat.id,
            "Mini App URL не налаштовано у файлі .env."
        )
        return

    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        one_time_keyboard=True
    )

    web_app = types.WebAppInfo(url=MINIAPP_URL)

    button = types.KeyboardButton(
        text="Відкрити екран асистента 🗺️",
        web_app=web_app
    )

    markup.add(button)

    bot.send_message(
        message.chat.id,
        "Натисни кнопку нижче, щоб відкрити Mini App!",
        reply_markup=markup
    )


@bot.message_handler(commands=["quest"])
def handle_quest(message):
    record = get_or_create_user(users_data, message)

    task = random.choice(QUEST_TASKS)

    record["current_quest"] = task
    record["state"] = "waiting_for_report"

    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"🗺️ Твоє завдання:\n{task}\n\n"
        "Коли виконаєш завдання, надішли мені звіт!"
    )


@bot.message_handler(commands=["treasure"])
def handle_treasure(message):
    record = get_or_create_user(users_data, message)

    if TREASURE_ITEM in record["inventory"]:
        bot.send_message(
            message.chat.id,
            "🏆 Ти вже знайшов цей скарб! Він є у твоєму наплічнику."
        )
        return

    record["state"] = "waiting_for_treasure_code"
    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        "🏛 Ти стоїш перед зачиненими воротами Стародавньої Скарбниці. "
        "Назви таємне слово-пароль!"
    )


@bot.message_handler(commands=["admin"])
def handle_admin(message):
    user_id = str(message.from_user.id)

    if not ADMIN_ID or user_id != ADMIN_ID:
        bot.send_message(
            message.chat.id,
            "⛔ У вас немає прав доступу до цієї команди!"
        )
        return

    user_names = [
        record.get("first_name", "Без імені")
        for record in users_data.values()
    ]

    names_text = "\n".join(f"- {name}" for name in user_names)

    if not names_text:
        names_text = "Користувачів поки немає."

    bot.send_message(
        message.chat.id,
        "🔐 Адміністративна панель\n\n"
        f"Зареєстровано користувачів: {len(users_data)}\n\n"
        f"Список імен:\n{names_text}"
    )


@bot.message_handler(commands=["inventory"])
def handle_inventory(message):
    record = get_or_create_user(users_data, message)

    if record["inventory"]:
        inventory_text = "\n".join(
            f"- {item}" for item in record["inventory"]
        )
    else:
        inventory_text = "Твій наплічник поки порожній."

    bot.send_message(
        message.chat.id,
        f"🎒 Твій інвентар:\n\n{inventory_text}"
    )


@bot.message_handler(commands=["progress"])
def handle_progress(message):
    record = get_or_create_user(users_data, message)

    guide_title = get_guide_title(record["completed_quests"])

    if record["inventory"]:
        items_str = "\n".join(
            f"- {item}" for item in record["inventory"]
        )
    else:
        items_str = "поки порожньо"

    bot.send_message(
        message.chat.id,
        f"📊 Твій прогрес:\n\n"
        f"Ім'я: {record['first_name']}\n"
        f"🏅 Звання: {guide_title}\n"
        f"Виконано квестів: {record['completed_quests']}\n"
        f"Розгадано загадок: {record['solved_riddles']}\n\n"
        f"🎒 Наплічник:\n{items_str}"
    )

    save_users_data(users_data)


@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    record = get_or_create_user(users_data, message)

    user_id = str(message.from_user.id)

    riddle_attempts[user_id] = 0

    riddle = random.choice(RIDDLES)

    record["current_riddle"] = riddle
    record["state"] = "waiting_for_riddle_answer"

    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"🧩 Загадка:\n{riddle['question']}"
    )


@bot.message_handler(commands=["dice"])
def handle_dice(message):
    number = random.randint(1, 6)

    bot.send_message(
        message.chat.id,
        f"🎲 Кубик показав: {number}!"
    )


@bot.message_handler(content_types=["web_app_data"])
def handle_web_app_data(message):
    try:
        payload = json.loads(message.web_app_data.data)

        record = get_or_create_user(users_data, message)

        if payload.get("type") == "quest":
            task = payload.get("task", "")

            bot.send_message(
                message.chat.id,
                f"🎯 Провідник отримав твоє завдання!\n\n"
                f"Твій квест:\n«{task}»\n\n"
                "Гарної подорожі, мандрівнику! 🧭"
            )

        elif payload.get("type") == "inventory":
            items = payload.get("items", [])

            if not isinstance(items, list):
                raise ValueError("Неправильний формат інвентарю")

            record["inventory"] = [
                str(item) for item in items
            ]

            save_users_data(users_data)

            if record["inventory"]:
                inventory_text = "\n".join(
                    f"- {item}" for item in record["inventory"]
                )
            else:
                inventory_text = "Наплічник поки порожній."

            bot.send_message(
                message.chat.id,
                f"🎒 Провідник зберіг твоє спорядження!\n\n"
                f"{inventory_text}\n\n"
                "Тепер ти готовий до пригод! 🚀"
            )

        else:
            bot.send_message(
                message.chat.id,
                "Отримано невідомий тип даних."
            )

    except (ValueError, TypeError):
        bot.send_message(
            message.chat.id,
            "Не вдалося обробити отримані дані."
        )


@bot.message_handler(func=lambda message: True)
def handle_any_message(message):
    record = get_or_create_user(users_data, message)

    user_id = str(message.from_user.id)

    if record["state"] == "waiting_for_treasure_code":
        user_answer = (message.text or "").strip().lower()

        if user_answer == TREASURE_CODE.strip().lower():
            if TREASURE_ITEM not in record["inventory"]:
                record["inventory"].append(TREASURE_ITEM)

            record["state"] = "idle"
            save_users_data(users_data)

            bot.send_message(
                message.chat.id,
                "🎉 Вітаю! Ти відкрив Стародавню Скарбницю!\n"
                f"🏆 Твоя нагорода: {TREASURE_ITEM}\n\n"
                "Скарб додано до твого наплічника!"
            )
        else:
            bot.send_message(
                message.chat.id,
                "Замок навіть не ворухнувся. Пароль невірний, спробуй ще раз!"
            )

        return

    if (
        record["state"] == "waiting_for_riddle_answer"
        and record["current_riddle"]
    ):
        user_answer = (message.text or "").strip().lower()
        correct_answer = record["current_riddle"]["answer"].strip().lower()

        if user_answer == correct_answer:
            attempt_number = riddle_attempts.get(user_id, 0) + 1

            record["solved_riddles"] += 1
            record["current_riddle"] = None
            record["state"] = "idle"

            riddle_attempts.pop(user_id, None)

            save_users_data(users_data)

            bot.send_message(
                message.chat.id,
                f"🎉 Вітаю! Ти вгадав загадку з {attempt_number}-ї спроби!\n\n"
                f"Розгадано загадок загалом: {record['solved_riddles']}"
            )

        else:
            riddle_attempts[user_id] = riddle_attempts.get(user_id, 0) + 1

            bot.send_message(
                message.chat.id,
                f"❌ Не зовсім так!\n"
                f"Кількість невдалих спроб: {riddle_attempts[user_id]}\n\n"
                "Спробуй ще раз або подумай уважніше!"
            )

        return

    if record["state"] == "waiting_for_report" and record["current_quest"]:
        finished_task = record["current_quest"]

        record["completed_quests"] += 1
        record["current_quest"] = None
        record["state"] = "idle"

        save_users_data(users_data)

        bot.send_message(
            message.chat.id,
            f"🎉 Чудова робота!\n"
            f"Квест виконано:\n{finished_task}\n\n"
            f"Загалом виконано квестів: {record['completed_quests']}"
        )
        return

    user_text = (message.text or "").lower()

    for mood in MOOD_REPLIES:
        if mood in user_text:
            bot.send_message(
                message.chat.id,
                MOOD_REPLIES[mood]
            )
            return

    bot.send_message(
        message.chat.id,
        random.choice(DEFAULT_REPLIES)
    )


if __name__ == "__main__":
    print(
        f"Бот запускається у режимі {BOT_MODE}, "
        f"токен: {mask_token(BOT_TOKEN)}"
    )
    bot.infinity_polling()