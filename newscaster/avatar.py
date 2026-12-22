"""Drive Open-LLM-VTuber through its /proxy-ws endpoint.

The browser showing the avatar must use the same endpoint: the proxy shares one
conversation between every client connected to it.
"""

import asyncio
import json
import logging

import aiohttp

log = logging.getLogger(__name__)

# Some of Open-LLM-VTuber's model adapters return failures as ordinary speech.
_SPOKEN_ERRORS = ("Error calling the chat endpoint", "[Error")


class AvatarError(Exception):
    """The segment was not (fully) delivered."""


class Avatar:
    def __init__(self, session: aiohttp.ClientSession, config: dict):
        self.session = session
        self.url = config["proxy_url"]
        self.timeout = config["speak_timeout_seconds"]
        self.reset_every = config["reset_memory_every"]
        self.segments = 0
        self.ws: aiohttp.ClientWebSocketResponse | None = None

    async def _connect(self) -> aiohttp.ClientWebSocketResponse:
        if self.ws is None or self.ws.closed:
            # No size limit: speech arrives as large base64 audio messages.
            self.ws = await self.session.ws_connect(self.url, max_msg_size=0)
            log.info("Connected to the avatar at %s", self.url)
        return self.ws

    async def close(self) -> None:
        if self.ws:
            await self.ws.close()
            self.ws = None

    async def speak(self, prompt: str) -> str:
        """Have the avatar respond to `prompt`; return once playback finished."""
        try:
            ws = await self._connect()
            if self.segments and self.segments % self.reset_every == 0:
                await ws.send_json({"type": "create-new-history"})
            await self._drain(ws)
            await ws.send_json({"type": "text-input", "text": prompt})
            try:
                spoken = await asyncio.wait_for(self._listen(ws), self.timeout)
            except asyncio.TimeoutError:
                # The server waits forever for the browser's "playback complete",
                # and its queue stays blocked until someone interrupts.
                await ws.send_json({"type": "interrupt-signal", "text": ""})
                raise AvatarError(
                    "no playback confirmation; check that the avatar page is open "
                    f"and its WebSocket URL is {self.url}"
                ) from None
        except (aiohttp.ClientError, OSError) as e:
            await self.close()
            raise AvatarError(f"cannot reach the avatar at {self.url}: {e}") from e
        self.segments += 1
        return spoken

    async def _drain(self, ws) -> None:
        """Drop messages that piled up between segments."""
        while True:
            try:
                message = await asyncio.wait_for(ws.receive(), 0.05)
            except asyncio.TimeoutError:
                return
            self._check_open(message)

    @staticmethod
    def _check_open(message) -> None:
        if message.type in (
            aiohttp.WSMsgType.CLOSE,
            aiohttp.WSMsgType.CLOSING,
            aiohttp.WSMsgType.CLOSED,
            aiohttp.WSMsgType.ERROR,
        ):
            raise aiohttp.ClientConnectionError("connection closed")

    async def _listen(self, ws) -> str:
        started = False
        error = None
        spoken: list[str] = []
        while True:
            message = await ws.receive()
            self._check_open(message)
            if message.type != aiohttp.WSMsgType.TEXT:
                continue
            data = json.loads(message.data)
            kind, text = data.get("type"), data.get("text")
            if kind == "control" and text == "conversation-chain-start":
                started = True
            elif not started:
                continue
            elif kind == "audio":
                spoken.append((data.get("display_text") or {}).get("text", ""))
            elif kind == "error":
                error = data.get("message", "unknown error")
            elif kind == "control" and text == "conversation-chain-end":
                break
        said = " ".join(s.strip() for s in spoken if s and s.strip())
        if error or any(marker in said for marker in _SPOKEN_ERRORS):
            raise AvatarError(f"language model or speech failed: {error or said}")
        if not said:
            raise AvatarError("the avatar said nothing; check the Open-LLM-VTuber log")
        return said
