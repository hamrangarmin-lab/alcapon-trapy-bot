import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


TOKEN = os.environ.get("BOT_TOKEN")


bot = telebot.TeleBot(TOKEN)


songs = []


@bot.message_handler(commands=['start'])
def start(message):
keyboard = InlineKeyboardMarkup(row_width=2)
keyboard.add(
InlineKeyboardButton("🎵 پخش آهنگ‌ها", callback_data="songs"),
InlineKeyboardButton("🔥 جدیدترین آثار", callback_data="new"),
InlineKeyboardButton("📀 آرشیو موسیقی", callback_data="archive"),
InlineKeyboardButton("👑 درباره آرمین آلکاپون", callback_data="about"),
InlineKeyboardButton("🌐 سایت رسمی", url="https://hamrangarmin-lab.github.io")
)


bot.send_message(
    message.chat.id,
    "🎤 به دنیای موسیقی ALCAPON TRAPY خوش آمدید!\n\n"
    "موسیقی با صدای ARMIN ALCAPON 🎧",
    reply_markup=keyboard
)



@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
if call.data in ["songs", "new", "archive"]:
bot.answer_callback_query(call.id)
bot.send_message(
call.message.chat.id,
"🎵 آرشیو آهنگ‌ها به‌زودی تکمیل می‌شود."
)


elif call.data == "about":
    bot.answer_callback_query(call.id)
    bot.send_message(
        call.message.chat.id,
        "👑 ARMIN ALCAPON\n\n"
        "نام: آرمین همرنگ\n"
        "نام هنری: ARMIN ALCAPON\n"
        "سبک: Gangsta Rap | Detroit Rap | Trap\n\n"
        "برای آشنایی بیشتر با آثار و مسیر هنری:\n"
        "https://hamrangarmin-lab.github.io"
    )



bot.infinity_polling()


