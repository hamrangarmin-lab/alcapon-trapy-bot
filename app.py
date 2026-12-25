import os
from flask import Flask, request
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

app = Flask(__name__)

TOKEN = os.environ.get("BOT_TOKEN")
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")

bot = telebot.TeleBot(TOKEN) if TOKEN else None


@app.route("/")
def home():
    return "ALCAPON TRAPY IS ONLINE!"


@app.route("/webhook", methods=["POST"])
def webhook():
    if bot is None:
        return "Bot token is missing", 503

    update = telebot.types.Update.de_json(
        request.get_data().decode("utf-8")
    )
    bot.process_new_updates([update])
    return "OK", 200


if bot:

    @bot.message_handler(commands=["start"])
    def start(message):
        keyboard = InlineKeyboardMarkup(row_width=2)

        keyboard.add(
            InlineKeyboardButton("🎵 پخش آهنگ‌ها", callback_data="songs"),
            InlineKeyboardButton("🔥 جدیدترین آثار", callback_data="new"),
            InlineKeyboardButton("📀 آرشیو موسیقی", callback_data="archive"),
            InlineKeyboardButton("👑 معرفی خواننده", callback_data="about"),
            InlineKeyboardButton(
                "🌐 سایت رسمی",
                url="https://hamrangarmin-lab.github.io"
            )
        )

        bot.send_message(
            message.chat.id,
            "🎤 به دنیای ALCAPON TRAPY خوش آمدید!",
            reply_markup=keyboard
        )

    @bot.callback_query_handler(func=lambda call: True)
    def callbacks(call):
        bot.answer_callback_query(call.id)

        if call.data in ["songs", "new", "archive"]:
            bot.send_message(
                call.message.chat.id,
                "🎵 آرشیو آهنگ‌های ARMIN ALCAPON به‌زودی تکمیل می‌شود."
            )

        elif call.data == "about":
            bot.send_message(
                call.message.chat.id,
                "👑 ARMIN ALCAPON\n"
                "نام: آرمین همرنگ\n"
                "سبک: Trap | Detroit Rap | Gangsta Rap\n\n"
                "🌐 hamrangarmin-lab.github.io"
            )


if bot and RENDER_URL:
    bot.set_webhook(url=f"{RENDER_URL}/webhook")
