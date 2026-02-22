import html
import logging
import os
import sys
from dataclasses import dataclass
from typing import Iterable

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

TRIGGER_HASHTAG = "#капризныедетикапитолия"


@dataclass(frozen=True)
class MentionTarget:
    """Target that can be mentioned by username or Telegram user id."""

    label: str
    username: str | None = None
    user_id: int | None = None

    def as_html_mention(self) -> str:
        if self.username:
            return f"@{self.username}"

        if self.user_id is None:
            raise ValueError("Mention target must contain username or user_id")

        escaped_label = html.escape(self.label)
        return f'<a href="tg://user?id={self.user_id}">{escaped_label}</a>'


def _split_csv(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(",") if item.strip()]


def load_targets_from_env() -> list[MentionTarget]:
    usernames = _split_csv(os.getenv("MENTION_USERNAMES", ""))
    ids = _split_csv(os.getenv("MENTION_USER_IDS", ""))

    targets: list[MentionTarget] = [
        MentionTarget(label=username, username=username.lstrip("@"))
        for username in usernames
    ]

    for value in ids:
        parts = [p.strip() for p in value.split(":", maxsplit=1)]
        if len(parts) != 2 or not parts[0].isdigit() or not parts[1]:
            raise ValueError(
                "MENTION_USER_IDS must be in format '123456789:Имя,987654321:Имя2'"
            )

        targets.append(MentionTarget(label=parts[1], user_id=int(parts[0])))

    if not targets:
        raise ValueError(
            "No mention targets configured. Set MENTION_USERNAMES and/or MENTION_USER_IDS"
        )

    return targets


def build_mention_message(targets: Iterable[MentionTarget]) -> str:
    mentions = [target.as_html_mention() for target in targets]
    return " ".join(mentions)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if not message or not message.text:
        return

    text = message.text.casefold()
    if TRIGGER_HASHTAG not in text:
        return

    mention_message: str = context.bot_data["mention_message"]
    await message.reply_html(mention_message)


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Environment variable {name} is required")
    return value


def run() -> None:
    load_dotenv()

    token = require_env("TELEGRAM_BOT_TOKEN")
    targets = load_targets_from_env()

    app = Application.builder().token(token).build()
    app.bot_data["mention_message"] = build_mention_message(targets)

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logging.info("Bot started")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


def main() -> None:
    logging.basicConfig(
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
        level=logging.INFO,
    )

    try:
        run()
    except Exception as exc:  # noqa: BLE001
        logging.error("Bot stopped: %s", exc)
        logging.info(
            "Проверьте .env: TELEGRAM_BOT_TOKEN и MENTION_USERNAMES/MENTION_USER_IDS"
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
