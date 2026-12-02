"""Paths and video constants shared across the pipeline."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOICES_DIR = ROOT / "voices"
SCRIPTS_DIR = ROOT / "scripts"
OUTPUT_DIR = ROOT / "output"
EMOJI_DIR = ROOT / "assets" / "emoji"
TOPICS_FILE = ROOT / "topics.txt"

W, H = 1080, 1920
FPS = 30
SR = 24000  # internal audio sample rate (Kokoro's native rate)

# Branding: change these to make the channel your own.
CHANNEL_NAME = "You Invented It"
CTA_TEXT = "FOLLOW FOR MORE"

FONT_CANDIDATES = {
    "black": [
        "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
        "/usr/share/fonts/opentype/inter/Inter-Black.otf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "bold": [
        "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf",
        "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
}
NOTO_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# Scene background colours (cycled). Flat, saturated, high-contrast with white text.
PALETTE = [
    # (no reds or greens: red = "nope", green = "it works")
    "#4C7DF0", "#7B5CF5", "#F08A3C", "#1E9BD7",
    "#D9A21B", "#9C4FD8", "#E0679B", "#3F51D6",
]
FAIL_COLOR = "#D64545"
WIN_COLOR = "#1FA463"
