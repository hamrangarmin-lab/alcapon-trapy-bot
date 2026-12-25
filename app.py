import os
import json
from flask import Flask, request
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

app = Flask(__name__)

TOKEN = os.environ.get("BOT_TOKEN")
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")
ADMIN_ID = 2132397223

bot = telebot.TeleBot(TOKEN) if TOKEN else None
SONGS_FILE = "songs.json"


def load_songs():
    try:
        with open(SONGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_songs(songs):
    with open(SONGS_FILE, "w", encoding="utf-8") as f:
        json.dump(songs, f, ensure_ascii=False, indent=2)


@app.route("/")
def home():
    return "ALCAPON TRAPY IS ONLINE!"


@app.route("/webhook", methods=["POST"])
def webhook():
    if bot is None:
        return "Bot token missing", 503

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

    @bot.message_handler(commands=["add"])
    def add_song(message):
        if message.from_user.id != ADMIN_ID:
            bot.reply_to(message, "⛔ اجازه دسترسی نداری.")
            return

        bot.reply_to(
            message,
            "🎵 آهنگ MP3 خودت را ارسال کن."
        )

    @bot.message_handler(content_types=["audio"])
    def receive_audio(message):
        if message.from_user.id != ADMIN_ID:
            bot.reply_to(message, "⛔ فقط مدیر می‌تواند آهنگ اضافه کند.")
            return

        audio = message.audio
        title = audio.title or audio.file_name or "آهنگ جدید"

        songs = load_songs()
        songs.append({
            "title": title,
            "file_id": audio.file_id
        })
        save_songs(songs)

        bot.reply_to(
            message,
            f"✅ آهنگ «{title}» به آرشیو اضافه شد."
        )

    @bot.callback_query_handler(func=lambda call: True)
    def callbacks(call):
        bot.answer_callback_query(call.id)

        songs = load_songs()

        if call.data in ["songs", "new", "archive"]:
            if not songs:
                bot.send_message(
                    call.message.chat.id,
                    "🎵 هنوز آهنگی در آرشیو نیست."
                )
                return

            selected = songs[-5:] if call.data == "new" else songs

            keyboard = InlineKeyboardMarkup()
            for song in reversed(selected):
                index = songs.index(song)
                keyboard.add(
                    InlineKeyboardButton(
                        "🎧 " + song["title"],
                        callback_data=f"play:{index}"
                    )
                )

            bot.send_message(
                call.message.chat.id,
                "🎵 آهنگ موردنظرت را انتخاب کن:",
                reply_markup=keyboard
            )

        elif call.data.startswith("play:"):
            index = int(call.data.split(":")[1])

            if 0 <= index < len(songs):
                bot.send_audio(
                    call.message.chat.id,
                    songs[index]["file_id"],
                    title=songs[index]["title"]
                )

        elif call.data == "about":
            bot.send_message(
                call.message.chat.id,
                "👑 ARMIN ALCAPON\n"
                "نام: آرمین همرنگ\n"
                "سبک: Trap | Detroit Rap | Gangsta Rap"
            )


if bot and RENDER_URL:
    bot.set_webhook(url=f"{RENDER_URL}/webhook")
