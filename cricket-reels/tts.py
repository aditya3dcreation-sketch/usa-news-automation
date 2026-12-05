"""Hindi/English voiceover using Microsoft Edge neural voices (free, no API key).

usage: python3 tts.py <voice> <rate> <out.mp3> <out_words.json>   (text is read from stdin)
"""
import asyncio
import json
import os
import sys

if os.environ.get("REEL_CA_BUNDLE"):  # only needed behind a TLS-intercepting proxy
    import certifi
    certifi.where = lambda: os.environ["REEL_CA_BUNDLE"]

import edge_tts


async def main(voice, rate, out_mp3, out_json, text):
    try:
        com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    except TypeError:  # older edge-tts: word boundaries are the default
        com = edge_tts.Communicate(text, voice, rate=rate)
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({"t": chunk["offset"] / 1e7, "d": chunk["duration"] / 1e7, "w": chunk["text"]})
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False)


if __name__ == "__main__":
    v, r, o, j = sys.argv[1:5]
    asyncio.run(main(v, r, o, j, sys.stdin.read().strip()))
