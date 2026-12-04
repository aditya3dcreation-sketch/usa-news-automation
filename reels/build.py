"""Build a Reel from a JSON spec.

Usage: python3 -m reels.build reels/specs/quiz_us_states_01.json [out.mp4]
"""
import json
import os
import sys

from reels.engine.templates import TEMPLATES

spec_path = sys.argv[1]
spec = json.load(open(spec_path))
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
    os.path.dirname(__file__), "output", os.path.basename(spec_path).replace(".json", ".mp4"))
os.makedirs(os.path.dirname(out), exist_ok=True)
TEMPLATES[spec["template"]](spec, out)
with open(out.replace(".mp4", "_caption.txt"), "w") as f:
    f.write(spec["caption"] + "\n")
if os.path.exists(out.replace(".mp4", ".wav")):
    os.remove(out.replace(".mp4", ".wav"))
print(out)
