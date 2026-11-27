import telebot, random, os
from telebot import types
from flask import Flask
import threading

TOKEN = os.getenv("TOKEN")
bot = telebot.TeleBot(TOKEN)
players = {}

app = Flask(__name__)
@app.route('/')
def home():
    return "البوت شغال!"

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🎲 خمن الرقم", callback_data="guess"),
        types.InlineKeyboardButton("✊✋✌️ حجر ورقة مقص", callback_data="rps"),
        types.InlineKeyboardButton("🧠 سؤال و جواب", callback_data="quiz")
    )
    bot.send_message(message.chat.id, "اهلا بيك في بوت العاب! 🎮🔥\nاختار لعبة:", reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data == "guess")
def guess(call):
    num = random.randint(1, 10)
    players[call.message.chat.id] = num
    bot.send_message(call.message.chat.id, "خمنت رقم من 1 لـ 10 🎲\nابعت رقمك ونشوف!")

@bot.callback_query_handler(func=lambda c: c.data == "rps")
def rps(call):
    markup = types.InlineKeyboardMarkup(row_width=3)
    markup.add(
        types.InlineKeyboardButton("✊ حجر", callback_data="rps_حجر"),
        types.InlineKeyboardButton("✋ ورقة", callback_data="rps_ورقة"),
        types.InlineKeyboardButton("✌️ مقص", callback_data="rps_مقص")
    )
    bot.send_message(call.message.chat.id, "اختار:", reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data.startswith("rps_"))
def rps_play(call):
    user = call.data.replace("rps_", "")
    comp = random.choice(["حجر", "ورقة", "مقص"])
    if user == comp: res = "تعادل! 🤝"
    elif (user=="حجر" and comp=="مقص") or (user=="ورقة" and comp=="حجر") or (user=="مقص" and comp=="ورقة"): res = "فزت انت! 🎉"
    else: res = "فزت انا! 😈"
    bot.send_message(call.message.chat.id, f"انت: {user}\nانا: {comp}\n{res}\n\nابعت /start تلعب تاني")

@bot.callback_query_handler(func=lambda c: c.data == "quiz")
def quiz(call):
    questions = [("شن عاصمة مصر؟", "القاهرة"), ("كم 2+2؟", "4"), ("شن لون السماء؟", "ازرق")]
    q, ans = random.choice(questions)
    players[f"quiz_{call.message.chat.id}"] = ans
    bot.send_message(call.message.chat.id, f"سؤال: {q}")

@bot.message_handler(func=lambda m: True)
def check(message):
    cid = message.chat.id
    if cid in players:
        if message.text.strip() == str(players[cid]):
            bot.send_message(cid, "صح! فزت! 🎉🎉\nابعت /start العب تاني")
            del players[cid]
        else: bot.send_message(cid, "غلط، حاول تاني 😜")
    elif f"quiz_{cid}" in players:
        if message.text.strip().lower() in players[f"quiz_{cid}"].lower():
            bot.send_message(cid, "صح عليك! 🧠🎉")
        else: bot.send_message(cid, f"غلط! الصح هو: {players[f'quiz_{cid}']}")
        del players[f"quiz_{cid}"]

def run_bot():
    while True:
        try: bot.polling(none_stop=True, timeout=60)
        except: pass

threading.Thread(target=run_bot).start()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
