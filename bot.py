
import telebot
import random

from config import BOT_TOKEN

bot = telebot.TeleBot(BOT_TOKEN)

MOOD_REPLIES = {
    "втомився": "Відпочинь трохи, мандрівнику! Ти заслужив на перепочинок. 🧭",
    "радію": "Чудово! Нехай ця радість супроводжує тебе в дорозі! 🌟",
    "боюся": "Не бійся труднощів! Кожна пригода робить тебе сильнішим! 💪"
}

DEFAULT_REPLIES = [
    "Привіт, мандрівнику! Куди вирушаємо сьогодні? 🗺️",
    "Скоро початок нової пригоди! Готуйся! 🚀",
    "Кожен день — це нова можливість відкрити щось цікаве!",
    "Ти все зможеш! Продовжуй рухатися вперед! 🧭"
]

HELP_TEXT = (
    "📜 Що вміє твій провідник:\n\n"
    "/start - почати подорож\n"
    "/help - показати довідку\n"
    "/quest - отримати завдання\n"
    "/inventory - переглянути інвентар\n"
    "/riddle - отримати загадку\n"
    "/dice - кинути кубик"
)

QUEST_TASKS = [
    "Знайди стародавній храм і розгадай його таємницю! 🏛️",
    "Відшукай загублену карту скарбів! 🗺️",
    "Перетни чарівний ліс і знайди вихід! 🌲",
    "Допоможи мандрівнику знайти дорогу додому! 🧭",
    "Знайди таємничий артефакт у горах! 💎"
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
    "Що має міста, але не має будинків, ліси, але не має дерев? (Карта)",
    "Що завжди попереду тебе, але ти ніколи його не наздоженеш? (Майбутнє)",
    "Що можна побачити із заплющеними очима? (Сон)"
]


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_name = message.from_user.first_name

    text = (
        f"Вітаю у світі пригод, {user_name}! 🗺️\n"
        "Я твій мудрий провідник. Готовий до подорожі? 🧭"
    )

    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(message.chat.id, HELP_TEXT)


@bot.message_handler(commands=["quest"])
def handle_quest(message):
    quest = random.choice(QUEST_TASKS)

    bot.send_message(
        message.chat.id,
        f"🗺️ Твоє завдання:\n{quest}"
    )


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

    bot.send_message(
        message.chat.id,
        f"🧩 Загадка провідника:\n{riddle}"
    )


@bot.message_handler(commands=["dice"])
def handle_dice(message):
    number = random.randint(1, 6)

    bot.send_message(
        message.chat.id,
        f"🎲 Кубик долі показав: {number}! Твоя удача зростає!"
    )


@bot.message_handler(func=lambda message: True)
def handle_any_message(message):
    user_text = message.text.lower()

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
    bot.polling()
