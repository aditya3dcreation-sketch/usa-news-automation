import argparse
import asyncio
import logging
import os
from pathlib import Path

import aiohttp
import yaml

from .avatar import Avatar
from .chat import ChatInbox, chat_readers
from .director import Director
from .news import NewsDesk

ROOT = Path(__file__).resolve().parent.parent


async def main(config: dict, state_file: Path) -> None:
    timeout = aiohttp.ClientTimeout(total=30)
    # trust_env: honour HTTPS_PROXY where one is set.
    async with (
        aiohttp.ClientSession(timeout=timeout, trust_env=True) as web,
        aiohttp.ClientSession() as local,
    ):
        news = NewsDesk(config["news"], state_file)
        inbox = ChatInbox(config["chat"])
        readers = chat_readers(
            web, inbox, config["chat"], os.environ.get("YOUTUBE_API_KEY")
        )
        avatar = Avatar(local, config["avatar"])
        director = Director(avatar, news, inbox, config["show"])
        try:
            async with asyncio.TaskGroup() as tasks:
                for job in (news.run(web), director.run(), *readers):
                    tasks.create_task(job)
        finally:
            await avatar.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live AI news host")
    parser.add_argument("--config", type=Path, default=ROOT / "config.yaml")
    parser.add_argument("--state", type=Path, default=ROOT / "state" / "covered.json")
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    try:
        asyncio.run(main(yaml.safe_load(args.config.read_text()), args.state))
    except KeyboardInterrupt:
        pass
