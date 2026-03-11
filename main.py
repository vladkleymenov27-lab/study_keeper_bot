import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command

TOKEN = "8273373587:AAHBrqR11TqGPzv8_YGgVlydUlG4nQ2CFqk"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Клавиатура с кнопками
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Добавить заметку")],
        [KeyboardButton(text="📚 Мои заметки")],
        [KeyboardButton(text="🔎 Поиск")],
        [KeyboardButton(text="🗑 Удалить заметку")]
    ],
    resize_keyboard=True
)

# База данных
conn = sqlite3.connect("notes.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        text TEXT
    )
""")
conn.commit()


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Привет! Я бот для конспектов.\n\n"
        "Используй кнопки или команды:\n"
        "/save <текст> — сохранить заметку\n"
        "/list — все заметки\n"
        "/search <слово> — поиск\n"
        "/delete <номер> — удалить",
        reply_markup=keyboard
    )


@dp.message(Command("save"))

# Обработчики для новых кнопок
@dp.message(F.text == "➕ Добавить заметку")
async def add_note_button(message: Message):
    await message.answer("Отправь заметку так:\n/save текст_заметки")

@dp.message(F.text == "📚 Мои заметки")
async def list_button(message: Message):
    cursor.execute("SELECT id, text FROM notes WHERE user_id = ?", (message.from_user.id,))
    notes = cursor.fetchall()
    if not notes:
        await message.answer("Заметок пока нет")
        return
    result = "\n".join([f"{n[0]}. {n[1]}" for n in notes])
    await message.answer(result)

@dp.message(F.text == "🔎 Поиск")
async def search_button(message: Message):
    await message.answer("Напиши так:\n/search слово")

@dp.message(F.text == "🗑 Удалить заметку")
async def delete_button(message: Message):
    await message.answer("Напиши так:\n/delete номер_заметки")

@dp.message(Command("save"))
async def save(message: Message):
    text = message.text.replace("/save", "").strip()
    if not text:
        await message.answer("Напиши текст после /save")
        return
    cursor.execute("INSERT INTO notes (user_id, text) VALUES (?, ?)", (message.from_user.id, text))
    conn.commit()
    await message.answer("✅ Заметка сохранена")


@dp.message(Command("list"))
async def list_notes(message: Message):
    cursor.execute("SELECT id, text FROM notes WHERE user_id = ?", (message.from_user.id,))
    notes = cursor.fetchall()
    if not notes:
        await message.answer("Заметок пока нет")
        return
    result = "\n".join([f"{n[0]}. {n[1]}" for n in notes])
    await message.answer(result)


@dp.message(Command("search"))
async def search(message: Message):
    query = message.text.replace("/search", "").strip()
    if not query:
        await message.answer("Напиши слово после /search")
        return
    cursor.execute("SELECT id, text FROM notes WHERE user_id = ? AND text LIKE ?", (message.from_user.id, f"%{query}%"))
    notes = cursor.fetchall()
    if not notes:
        await message.answer("Ничего не найдено")
        return
    result = "\n".join([f"{n[0]}. {n[1]}" for n in notes])
    await message.answer(result)


@dp.message(Command("delete"))
async def delete(message: Message):
    try:
        note_id = int(message.text.replace("/delete", "").strip())
    except ValueError:
        await message.answer("Напиши номер после /delete")
        return
    cursor.execute("DELETE FROM notes WHERE id = ? AND user_id = ?", (note_id, message.from_user.id))
    conn.commit()
    await message.answer("🗑 Заметка удалена")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())