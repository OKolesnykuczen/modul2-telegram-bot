import os
import telebot
import random
import json
from dotenv import load_dotenv
from telebot import types

from settings import BOT_TOKEN, MINIAPP_URL, BOT_MODE, mask_token
import database as db


load_dotenv()

TREASURE_CODE = os.getenv("TREASURE_CODE")
if not TREASURE_CODE:
    raise RuntimeError("Не налаштовано TREASURE_CODE у файлі .env!")

ADMIN_ID = os.getenv("ADMIN_ID")

bot = telebot.TeleBot(BOT_TOKEN)
db.init_db()

riddle_attempts = {}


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
    user_id = str(message.from_user.id)
    record = db.get_or_create_user(
        user_id,
        message.from_user.first_name
    )
    inventory = db.get_inventory(user_id)

    user_name = record["first_name"]
    prefix = "[DEV] " if BOT_MODE == "dev" else ""

    if record["completed_quests"] > 0 or inventory:
        bot.send_message(
            message.chat.id,
            f"{prefix}З поверненням, {user_name}! 🗺️\n"
            f"Виконано квестів: {record['completed_quests']}\n"
            f"Предметів у наплічнику: {len(inventory)}\n"
            "Радий знову бачити тебе, мандрівнику! 🧭"
        )
    else:
        bot.send_message(
            message.chat.id,
            f"{prefix}Вітаю у світі пригод, {user_name}! 🗺️\n"
            "Я твій мудрий провідник. Готовий до подорожі? 🧭"
        )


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
    user_id = str(message.from_user.id)
    db.get_or_create_user(user_id, message.from_user.first_name)

    task = random.choice(QUEST_TASKS)

    db.update_user(
        user_id,
        current_quest=task,
        state="waiting_for_report"
    )

    bot.send_message(
        message.chat.id,
        f"🗺️ Твоє завдання:\n{task}\n\n"
        "Коли виконаєш завдання, надішли мені звіт!"
    )


@bot.message_handler(commands=["treasure"])
def handle_treasure(message):
    user_id = str(message.from_user.id)
    db.get_or_create_user(user_id, message.from_user.first_name)
    inventory = db.get_inventory(user_id)

    if TREASURE_ITEM in inventory:
        bot.send_message(
            message.chat.id,
            "🏆 Ти вже знайшов цей скарб! Він є у твоєму наплічнику."
        )
        return

    db.update_user(user_id, state="waiting_for_treasure_code")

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

    conn = db.get_connection()
    try:
        rows = conn.execute(
            "SELECT first_name FROM users ORDER BY first_name"
        ).fetchall()
        user_names = [
            row["first_name"] or "Без імені"
            for row in rows
        ]
    finally:
        conn.close()

    names_text = "\n".join(f"- {name}" for name in user_names)

    if not names_text:
        names_text = "Користувачів поки немає."

    bot.send_message(
        message.chat.id,
        "🔐 Адміністративна панель\n\n"
        f"Зареєстровано користувачів: {len(user_names)}\n\n"
        f"Список імен:\n{names_text}"
    )


@bot.message_handler(commands=["inventory"])
def handle_inventory(message):
    user_id = str(message.from_user.id)
    db.get_or_create_user(user_id, message.from_user.first_name)
    inventory = db.get_inventory(user_id)

    if inventory:
        inventory_text = "\n".join(
            f"- {item}" for item in inventory
        )
    else:
        inventory_text = "Твій наплічник поки порожній."

    bot.send_message(
        message.chat.id,
        f"🎒 Твій інвентар:\n\n{inventory_text}"
    )


@bot.message_handler(commands=["progress"])
def handle_progress(message):
    user_id = str(message.from_user.id)
    record = db.get_or_create_user(
        user_id,
        message.from_user.first_name
    )

    inventory = db.get_inventory(user_id)
    history = db.get_quest_history(user_id)
    guide_title = get_guide_title(record["completed_quests"])

    if inventory:
        items_str = "\n".join(
            f"- {item}" for item in inventory
        )
    else:
        items_str = "поки порожньо"

    if history:
        history_lines = []
        for quest in history[:3]:
            history_lines.append(
                f"- {quest['quest_text']} ({quest['completed_at']})"
            )
        history_text = "\n".join(history_lines)
    else:
        history_text = "Поки немає завершених квестів."

    bot.send_message(
        message.chat.id,
        f"📊 Твій прогрес:\n\n"
        f"Ім'я: {record['first_name']}\n"
        f"🏅 Звання: {guide_title}\n"
        f"Виконано квестів: {record['completed_quests']}\n"
        f"Розгадано загадок: {record['solved_riddles']}\n\n"
        f"🎒 Наплічник:\n{items_str}\n\n"
        f"📜 Останні виконані квести:\n{history_text}"
    )


@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    user_id = str(message.from_user.id)
    db.get_or_create_user(user_id, message.from_user.first_name)

    riddle_attempts[user_id] = 0
    riddle = random.choice(RIDDLES)

    db.update_user(
        user_id,
        current_riddle_question=riddle["question"],
        current_riddle_answer=riddle["answer"],
        state="waiting_for_riddle_answer"
    )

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

        user_id = str(message.from_user.id)
        record = db.get_or_create_user(
            user_id,
            message.from_user.first_name
        )

        if payload.get("type") == "quest":
            task = str(payload.get("task", "")).strip()

            if not task:
                bot.send_message(
                    message.chat.id,
                    "Не вдалося зарахувати квест: назва завдання порожня."
                )
                return

            new_total = record["completed_quests"] + 1
            db.update_user(
                user_id,
                completed_quests=new_total
            )
            db.add_quest_history(user_id, task)

            bot.send_message(
                message.chat.id,
                f"🎯 Провідник отримав твоє завдання!\n\n"
                f"Твій квест:\n«{task}»\n\n"
                "Квест зараховано до прогресу! Гарної подорожі! 🧭"
            )

        elif payload.get("type") == "inventory":
            items = payload.get("items", [])

            if not isinstance(items, list):
                raise ValueError("Неправильний формат інвентарю")

            for item in items:
                db.add_inventory_item(user_id, str(item))

            inventory = db.get_inventory(user_id)

            if inventory:
                inventory_text = "\n".join(
                    f"- {item}" for item in inventory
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
    user_id = str(message.from_user.id)
    record = db.get_or_create_user(
        user_id,
        message.from_user.first_name
    )

    user_text = (message.text or "").strip()

    if record["state"] == "waiting_for_treasure_code":
        user_answer = user_text.lower()

        if user_answer == TREASURE_CODE.strip().lower():
            db.add_inventory_item(user_id, TREASURE_ITEM)
            db.update_user(user_id, state="idle")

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
        and record["current_riddle_answer"]
    ):
        user_answer = user_text.lower()
        correct_answer = record["current_riddle_answer"].strip().lower()

        if user_answer == correct_answer:
            attempt_number = riddle_attempts.get(user_id, 0) + 1
            solved_total = record["solved_riddles"] + 1

            db.update_user(
                user_id,
                solved_riddles=solved_total,
                current_riddle_question=None,
                current_riddle_answer=None,
                state="idle"
            )

            riddle_attempts.pop(user_id, None)

            bot.send_message(
                message.chat.id,
                f"🎉 Вітаю! Ти вгадав загадку з {attempt_number}-ї спроби!\n\n"
                f"Розгадано загадок загалом: {solved_total}"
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
        completed_total = record["completed_quests"] + 1

        db.update_user(
            user_id,
            completed_quests=completed_total,
            current_quest=None,
            state="idle"
        )
        db.add_quest_history(user_id, finished_task)

        bot.send_message(
            message.chat.id,
            f"🎉 Чудова робота!\n"
            f"Квест виконано:\n{finished_task}\n\n"
            f"Загалом виконано квестів: {completed_total}"
        )
        return

    lower_text = user_text.lower()

    for mood in MOOD_REPLIES:
        if mood in lower_text:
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
