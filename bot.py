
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


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привіт! Я мудрий провідник мандрівників! 🧭"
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
