from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# BotFather'dan aldığın kendi Bot Token'ını buraya tırnak içine yaz:
TOKEN = "8966654620:AAEXlaT9P-MYOt5ArmtauOTBLjGSASsrBtM"
KANAL_ID = "@EmirLazSohbet"

kullanicilar = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in kullanicilar:
        kullanicilar[user_id] = {"davet": 0}
    
    # Kanal için tek kullanımlık özel davet linki üretir
    invite_link = await context.bot.create_chat_invite_link(
        chat_id=KANAL_ID,
        member_limit=1
    )
    
    await update.message.reply_text(
        f"Kanalımıza katılmak için özel linkin:\n{invite_link.invite_link}\n\n"
        f"Davet ettiğin kişi sayısı: {kullanicilar[user_id]['davet']} / 30"
    )

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    
    print("Bot aktif ediliyor...")
    app.run_polling()