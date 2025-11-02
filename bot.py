import logging
from datetime import datetime, timedelta, timezone

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config import (
    TELEGRAM_TOKEN, MANAGER_CHAT_ID,
    BITRIX_WEBHOOK_URL, BITRIX_STATUS_NEW,
    BITRIX_RESPONSIBLE_ID, EXPIRED_HOURS, EXPIRED_SECONDS,
)
from bitrix import BitrixAPI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bx = BitrixAPI(BITRIX_WEBHOOK_URL)


def build_keyboard(lead_id: str):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Called", callback_data=f"called|{lead_id}"),
            InlineKeyboardButton("Wrote", callback_data=f"wrote|{lead_id}"),
            InlineKeyboardButton("Postpone 2h", callback_data=f"postpone|{lead_id}")
        ]
    ])


def format_lead(lead):
    phone = "—"
    if isinstance(lead.get("PHONE"), list) and lead["PHONE"]:
        phone = lead["PHONE"][0].get("VALUE", "—")
    return f"ID: {lead['ID']}\nName: {lead.get('TITLE','')}\nPhone: {phone}\nCreated: {lead['DATE_CREATE']}"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Бот запущен. Используй /send_leads чтобы получить просроченные лиды")


async def send_leads(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != MANAGER_CHAT_ID:
        await update.message.reply_text("Доступ запрещён.")
        return
    await update.message.reply_text("Получаю лиды из Bitrix...")
    leads = bx.get_leads(BITRIX_STATUS_NEW)
    # expired = bx.filter_expired_leads(leads, hours=EXPIRED_HOURS)
    expired = bx.filter_expired_leads(leads, seconds=EXPIRED_SECONDS)
    if not expired:
        await update.message.reply_text("Нет просроченных лидов.")
        return
    for lead in expired:
        await context.bot.send_message(
            chat_id=MANAGER_CHAT_ID,
            text=format_lead(lead),
            reply_markup=build_keyboard(lead["ID"])
        )


async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    action, _, lead_id = data.partition('|')

    if not lead_id:
        await query.edit_message_text("Ошибка данных.")
        return

    if action == "called":
        ok = bx.update_lead_comment(lead_id, "manager called")
        msg = "Отмечено как Called." if ok else "Ошибка при обновлении."
        await query.edit_message_text(msg)
    elif action == "wrote":
        ok = bx.update_lead_comment(lead_id, "manager wrote")
        msg = "Отмечено как Wrote." if ok else "Ошибка при обновлении."
        await query.edit_message_text(msg)
    elif action == "postpone":
        deadline = datetime.now(timezone.utc) + timedelta(hours=2)
        result = bx.create_task(
            title=f"Follow up lead #{lead_id}",
            description=f"Reminder for lead {lead_id}",
            responsible_id=BITRIX_RESPONSIBLE_ID,
            deadline=deadline
        )
        msg = "Задача создана (+2 часа)." if result else "Ошибка при создании задачи."
        await query.edit_message_text(msg)
    else:
        await query.edit_message_text("Неизвестное действие.")


def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("send_leads", send_leads))
    app.add_handler(CallbackQueryHandler(handle_button))
    logger.info("Бот запущен.")
    app.run_polling()


if __name__ == "__main__":
    main()
