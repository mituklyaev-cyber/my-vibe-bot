import asyncio
import logging
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv

router = Router()

# Путь к базе привязан к расположению main.py, а не к текущей директории запуска.
DB_PATH = Path(__file__).resolve().parent / "notes.db"


def init_db() -> None:
    """Создаёт таблицу notes, если её ещё нет. Вызывается при старте бота."""
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def add_note(user_id: int, text: str) -> None:
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute(
            "INSERT INTO notes (user_id, text) VALUES (?, ?)",
            (user_id, text),
        )


def get_notes(user_id: int) -> list[str]:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        rows = conn.execute(
            "SELECT text FROM notes WHERE user_id = ? ORDER BY id",
            (user_id,),
        ).fetchall()
    return [row[0] for row in rows]


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    logging.info(">>> /start handler triggered")
    await message.answer("Привет! Я работаю.")


@router.message(Command("menu"))
async def cmd_menu(message: Message) -> None:
    logging.info(">>> /menu handler triggered")
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="О боте", callback_data="about_bot")],
            [InlineKeyboardButton(text="Помощь", callback_data="help_bot")],
        ]
    )
    await message.answer("Выберите действие:", reply_markup=keyboard)


@router.message(Command("note"))
async def cmd_note(message: Message, command: CommandObject) -> None:
    logging.info(">>> /note handler triggered, args=%r", command.args)
    text = (command.args or "").strip()
    if not text:
        await message.answer("Использование: /note <текст>")
        return

    user_id = message.from_user.id
    add_note(user_id, text)
    total = len(get_notes(user_id))
    await message.answer(f"Заметка сохранена! Всего заметок: {total}")


@router.message(Command("notes"))
async def cmd_notes(message: Message) -> None:
    logging.info(">>> /notes handler triggered")
    user_notes = get_notes(message.from_user.id)
    if not user_notes:
        await message.answer("У тебя пока нет заметок.")
        return

    numbered_list = "\n".join(
        f"{i}. {note}" for i, note in enumerate(user_notes, start=1)
    )
    await message.answer(numbered_list)


@router.callback_query(F.data == "about_bot")
async def callback_about_bot(callback_query: CallbackQuery) -> None:
    logging.info(">>> callback about_bot triggered")
    await callback_query.message.answer("Я учебный бот, сделан вайбкодингом")
    await callback_query.answer()


@router.callback_query(F.data == "help_bot")
async def callback_help_bot(callback_query: CallbackQuery) -> None:
    logging.info(">>> callback help_bot triggered")
    await callback_query.message.answer("Пиши /start чтобы начать")
    await callback_query.answer()


@router.callback_query()
async def catch_all_callback(callback_query: CallbackQuery) -> None:
    logging.info(">>> catch-all callback, data=%r", callback_query.data)
    await callback_query.answer(
        f"Неизвестное действие: {callback_query.data}", show_alert=True
    )


@router.message()
async def catch_all_message(message: Message) -> None:
    logging.info(">>> catch-all message, text=%r", message.text)
    await message.answer("Я не понимаю эту команду. Используйте /menu.")


async def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN не найден: проверь файл .env")

    init_db()
    logging.info("База данных: %s", DB_PATH)

    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)

    # Сбрасываем возможный webhook и кэш allowed_updates
    await bot.delete_webhook(drop_pending_updates=True)

    await dp.start_polling(
        bot,
        allowed_updates=["message", "callback_query"],
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен")