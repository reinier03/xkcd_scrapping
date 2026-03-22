import telebot
import os

from telebot.types import *

os.environ["token"] = "5818205719:AAHSnTaMAlcAc2ScDP7qTZByTYmCFXAqiaM"
numero = 3

bot = telebot.TeleBot(os.environ.get("token"))

bot.send_message(os.environ["admin"], """<code>pre-formatted 
fixed-width code block</code>""", parse_mode="html")

# def lol(m, numero):
#     bot.send_message(m.chat.id, "lleguó el mensaje, el numero es: "+ str(numero))

# @bot.message_handler(func=lambda x: True)
# def message(m):
#     bot.send_message(m.chat.id, "presiona aqui", reply_markup=telebot.types.InlineKeyboardMarkup([[InlineKeyboardButton("aqui", callback_data="aqui")]]))

#     bot.register_callback_query_handler(lambda c, m=m, numero=numero: lol(m, numero), lambda c: c.data == "aqui")


bot.infinity_polling()
