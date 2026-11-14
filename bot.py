import telebot
import random

from config import BOT_TOKEN

bot = telebot.TeleBot(BOT_TOKEN)


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привіт! Я мудрий провідник мандрівників! 🧭"
    )


@bot.message_handler(func=lambda message: True)
def handle_any_message(message):
    phrases = [
        "Привіт!",
        "Скоро початок завдання, готуйся!",
        "Ще не знаю, що сказати.",
        "Ти все зможеш!"
    ]

    bot.send_message(
        message.chat.id,
        random.choice(phrases)
    )


if __name__ == "__main__":
    bot.polling()