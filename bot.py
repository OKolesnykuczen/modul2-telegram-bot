
import telebot
import random
import json
from telebot import types

from config import BOT_TOKEN

MINIAPP_URL = "https://okolesnykuczen.github.io/modul2-telegram-bot/miniapp/index.html"

bot = telebot.TeleBot(BOT_TOKEN)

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
    "/riddle - отримати загадку\n"
    "/dice - кинути кубик"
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

RIDDLES = [
    "Що має міста, але не має будинків? (Карта)",
    "Що завжди попереду тебе? (Майбутнє)",
    "Що можна побачити із заплющеними очима? (Сон)"
]


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_name = message.from_user.first_name

    bot.send_message(
        message.chat.id,
        f"Вітаю у світі пригод, {user_name}! 🗺️\n"
        "Я твій мудрий провідник. Готовий до подорожі? 🧭"
    )


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(message.chat.id, HELP_TEXT)


@bot.message_handler(commands=["app"])
def handle_app(message):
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
    quest = random.choice(QUEST_TASKS)
    bot.send_message(message.chat.id, f"🗺️ Твоє завдання:\n{quest}")


@bot.message_handler(commands=["inventory"])
def handle_inventory(message):
    items = random.sample(INVENTORY_POOL, 3)

    inventory_text = "🎒 Твій інвентар:\n\n"

    for item in items:
        inventory_text += f"- {item}\n"

    bot.send_message(message.chat.id, inventory_text)


@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    riddle = random.choice(RIDDLES)
    bot.send_message(message.chat.id, f"🧩 Загадка:\n{riddle}")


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

            inventory_text = "\n• ".join(str(item) for item in items)

            bot.send_message(
                message.chat.id,
                f"🎒 Провідник отримав твоє спорядження!\n\n"
                f"• {inventory_text}\n\n"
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
    print("Бот запущений!")
    bot.infinity_polling()
