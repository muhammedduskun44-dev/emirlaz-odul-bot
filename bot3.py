import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ChatMemberHandler, ContextTypes

TOKEN = "8966654620:AAEXlaT9P-MYOt5ArmtauOTBLjGSASsrBtM"
# Grubunuzun kullanıcı adı (Botun bu grupta yönetici olması şarttır!)
CHAT_ID = "@EmirLazSohbet" 

# Davet takibi veritabanı
# { user_id: { "invites": 0, "link": "..." } }
user_data = {}
# Bağlantı bazlı takip: { link: inviter_user_id }
link_to_user = {}

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    if user_id not in user_data:
        user_data[user_id] = {"invites": 0, "link": None}

    # Kullanıcının daha önceden oluşturulmuş grubu açan sabit linki var mı?
    if not user_data[user_id]["link"]:
        try:
            # Bot, grup için kullanıcıya özel benzersiz bir davet linki üretiyor
            invite_link = await context.bot.create_chat_invite_link(
                chat_id=CHAT_ID,
                name=f"Invite by {user_id}"
            )
            user_data[user_id]["link"] = invite_link.invite_link
            link_to_user[invite_link.invite_link] = user_id
        except Exception as e:
            await update.message.reply_text(
                "❌ Hata: Botun grupta 'Bağlantı Oluştur' yetkisi olduğundan ve grubun kamuya açık/doğru ayarlandığından emin olun."
            )
            return

    my_link = user_data[user_id]["link"]
    count = user_data[user_id]["invites"]

    await update.message.reply_text(
        f"Selam {user.first_name}!\n\n"
        f"🎁 **Ödül Kampanyası:** Gruba 30 üye getiren ödülü kapıyor!\n\n"
        f"🔗 **Senin Gruba Özel Sabit Davet Linkin:**\n{my_link}\n\n"
        f"📊 Mevcut Davet Sayın: **{count} / 30**\n\n"
        f"Bu linke tıklayan kişiler **doğrudan gruba katılır** ve davetiniz sayılır!"
    )

async def track_joins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = update.chat_member
    if not result:
        return

    # Sadece yeni katılanları yakala
    old_status = result.old_chat_member.status
    new_status = result.new_chat_member.status

    if old_status in ["left", "kicked"] and new_status in ["member", "administrator"]:
        invite_link_used = result.invite_link
        if invite_link_used and invite_link_used.invite_link in link_to_user:
            inviter_id = link_to_user[invite_link_used.invite_link]
            user_data[inviter_id]["invites"] += 1
            current_invites = user_data[inviter_id]["invites"]

            # Davet edene haber ver
            await context.bot.send_message(
                chat_id=inviter_id,
                text=f"🎉 Harika! Senin verdiğin linkle gruba biri katıldı. Toplam: {current_invites}/30"
            )

            if current_invites >= 30:
                await context.bot.send_message(
                    chat_id=inviter_id,
                    text="🏆 Tebrikler! 30 üyeyi gruba davet ettin ve ödülü kazandın!"
                )

def main():
    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(ChatMemberHandler(track_joins, ChatMemberHandler.CHAT_MEMBER))

    print("Doğrudan Grup Linkli Bot Çalışıyor...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()