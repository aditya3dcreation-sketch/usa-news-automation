"""Script format: one JSON file per Short (see scripts/*.json)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

FX = ["none", "rain", "snow", "wind", "sparkle", "confetti", "heat", "night"]
RESULTS = ["", "fail", "win"]


@dataclass
class Scene:
    say: str
    props: list[str] = field(default_factory=list)
    tag: str = ""
    fx: str = "none"
    result: str = ""
    outro: bool = False


@dataclass
class Script:
    object: str
    title: str
    scenes: list[Scene]
    description: str = ""
    hashtags: list[str] = field(default_factory=list)

    @property
    def header(self) -> str:
        return f"HOW YOU INVENTED {self.object.upper()}"

    @property
    def slug(self) -> str:
        name = re.sub(r"^(the|a|an)\s+", "", self.object.lower())
        return re.sub(r"[^a-z0-9]+", "-", name).strip("-")

    @classmethod
    def from_dict(cls, d: dict) -> "Script":
        scenes = []
        for s in d["scenes"]:
            fx = s.get("fx") or "none"
            res = s.get("result") or ""
            if fx not in FX:
                fx = "none"
            if res not in RESULTS:
                res = ""
            scenes.append(Scene(
                say=s["say"].strip(), props=list(s.get("props") or [])[:4], tag=s.get("tag") or "",
                fx=fx, result=res, outro=bool(s.get("outro")),
            ))
        if not scenes:
            raise ValueError("script has no scenes")
        return cls(object=d["object"], title=d.get("title") or f"How you invented {d['object']}!",
                   scenes=scenes, description=d.get("description", ""), hashtags=d.get("hashtags", []))

    @classmethod
    def load(cls, path: Path) -> "Script":
        return cls.from_dict(json.loads(Path(path).read_text()))

    def to_dict(self) -> dict:
        return {
            "object": self.object, "title": self.title, "description": self.description,
            "hashtags": self.hashtags,
            "scenes": [s.__dict__ for s in self.scenes],
        }

    def word_count(self) -> int:
        return sum(len(s.say.split()) for s in self.scenes)
