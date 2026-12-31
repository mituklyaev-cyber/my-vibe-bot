# My Vibe Bot

## Стек
- Python 3.12 (установлен с python.org, путь: /Library/Frameworks/Python.framework/Versions/3.12/bin)
- aiogram 3
- python-dotenv

## Структура проекта
- main.py — код бота
- PROJECT.md — этот файл (паспорт проекта)
- .env — BOT_TOKEN (не коммитить!)
- .gitignore — исключения для Git
- .venv/ — виртуальное окружение (не коммитить)
- notes.db — база SQLite (появится после миграции, не коммитить)

## Что работает
- /start — приветствие "Привет! Я работаю."
- /menu — inline-кнопки "О боте" и "Помощь"
- Callback-обработчики: about_bot, help_bot
- Catch-all ловушки для неизвестных сообщений и кнопок
- /note <текст> — сохранить заметку в SQLite (notes.db)
- /notes — нумерованный список заметок пользователя
- /note без текста — "Использование: /note <текст>"
- /notes при пустом списке — "У тебя пока нет заметок."
- Данные переживают перезапуск бота (SQLite)

## Важные технические моменты
- В start_polling ОБЯЗАТЕЛЬНО: allowed_updates=["message", "callback_query"]
- Перед polling: await bot.delete_webhook(drop_pending_updates=True)
  (сбрасывает кэш настроек бота в Telegram)
- Роутер регистрируется через dp.include_router(router) до start_polling
- Ловушки (catch_all_message, catch_all_callback) идут ПОСЛЕ основных хендлеров
- VPN включён при локальном запуске (иначе TelegramNetworkError: Request timeout)

## Запуск
cd ~/projects/mybot
source .venv/bin/activate
python3 main.py

## Остановка
Ctrl + C в терминале (не Cmd + C!)

## Что дальше (план)
1. Внешний API — /weather <город> через open-meteo.com (бесплатно, без ключа)
2. Деплой 24/7 — GitHub → Render (чтобы работал без Mac и без VPN на локали)

## Правила работы с ИИ
- Один промт = одна новая фича
- Всегда вставлять весь актуальный main.py в контекст
- При ошибке: копировать traceback целиком, не пересказывать
- Чат разрастается (10+ сообщений) → новый чат с PROJECT.md + main.py + задача
- После каждой работающей фичи — обновлять этот файл