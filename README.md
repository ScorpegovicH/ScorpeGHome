## Telegram-бот для автотегов по хэштегу

Бот отслеживает сообщения в чате. Если в тексте есть `#капризныедетикапитолия`, бот отправляет ответ с упоминанием нужных пользователей (аналогично ручному `@mention`).

### 1) Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Настройка

1. Скопируйте `.env.example` в `.env`.
2. Заполните `TELEGRAM_BOT_TOKEN`.
3. Укажите людей для тега:
   - `MENTION_USERNAMES` — список username через запятую (с `@` или без).
   - `MENTION_USER_IDS` — список `id:ОтображаемоеИмя` через запятую.

Пример:

```env
TELEGRAM_BOT_TOKEN=123456:ABCDEF
MENTION_USERNAMES=@petya,@masha
MENTION_USER_IDS=123456789:Иван
```

### 3) Запуск

```bash
python bot.py
```

`bot.py` автоматически читает переменные из файла `.env` (если файл существует).

### 4) Важные настройки в Telegram

- Добавьте бота в группу.
- Дайте право отправлять сообщения.
- Для удобства отключите privacy mode у бота через @BotFather (`/setprivacy` → `Disable`), чтобы бот видел все сообщения группы.

