"""Visuals: Wikimedia Commons images (free licences only), maps, title cards."""

from __future__ import annotations

import hashlib
import html
import io
import json
import re
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import Config
from .script import iter_scenes

COMMONS_API = "https://commons.wikimedia.org/w/api.php"
NATURAL_EARTH_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    "ne_50m_admin_0_countries.geojson"
)

OCEAN = "#16232F"
LAND = "#39464F"
BORDER = "#56656F"

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


# ---------------------------------------------------------------- fonts/text

def load_font(cfg: Config, size: int) -> ImageFont.FreeTypeFont:
    for candidate in [cfg.font_path, *FONT_CANDIDATES]:
        if candidate and Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_caption(cfg: Config, img: Image.Image, caption: str) -> None:
    if not caption:
        return
    draw = ImageDraw.Draw(img, "RGBA")
    scale = img.width / 1920
    font = load_font(cfg, int(44 * scale))
    pad = int(22 * scale)
    w = draw.textlength(caption, font=font)
    x0, y1 = int(70 * scale), img.height - int(80 * scale)
    y0 = y1 - int(44 * scale) - 2 * pad
    draw.rectangle([x0, y0, x0 + w + 2 * pad + int(8 * scale), y1], fill=(10, 14, 20, 200))
    draw.rectangle([x0, y0, x0 + int(8 * scale), y1], fill=cfg.accent_color)
    draw.text((x0 + int(8 * scale) + pad, y0 + pad), caption, font=font, fill="white")


# ---------------------------------------------------------------- title cards

def title_card(cfg: Config, kicker: str, title: str, out: Path, size=(2560, 1440)) -> Path:
    img = Image.new("RGB", size, "#0E141B")
    # Soft vignette-like gradient.
    grad = Image.radial_gradient("L").resize(size).point(lambda p: int(p * 0.55))
    img = Image.composite(Image.new("RGB", size, "#05080B"), img, grad)
    draw = ImageDraw.Draw(img)
    scale = size[0] / 1920
    big = load_font(cfg, int(110 * scale))
    small = load_font(cfg, int(42 * scale))
    lines = wrap_text(draw, title.upper(), big, int(size[0] * 0.8))
    line_h = int(125 * scale)
    total = line_h * len(lines)
    y = (size[1] - total) // 2
    if kicker:
        kw = draw.textlength(kicker.upper(), font=small)
        draw.text(((size[0] - kw) / 2, y - int(90 * scale)), kicker.upper(), font=small, fill=cfg.accent_color)
    for line in lines:
        lw = draw.textlength(line, font=big)
        draw.text(((size[0] - lw) / 2, y), line, font=big, fill="white")
        y += line_h
    bar_w = int(160 * scale)
    draw.rectangle([(size[0] - bar_w) // 2, y + int(30 * scale), (size[0] + bar_w) // 2, y + int(38 * scale)],
                   fill=cfg.accent_color)
    img.save(out, quality=92)
    return out


# ---------------------------------------------------------------- maps

class WorldMap:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        path = cfg.cache_dir / "ne_50m_admin_0_countries.geojson"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            resp = requests.get(NATURAL_EARTH_URL, timeout=120, headers={"User-Agent": cfg.user_agent})
            resp.raise_for_status()
            path.write_bytes(resp.content)
        self.features: list[tuple[set[str], list]] = []
        for feature in json.loads(path.read_text())["features"]:
            props = feature["properties"]
            keys = {k for k in (props.get("ADM0_A3"), props.get("ISO_A3")) if k and k != "-99"}
            self.features.append((keys, _rings(feature["geometry"])))

    def rings_for(self, codes: list[str]) -> list:
        wanted = {c.upper() for c in codes}
        return [r for keys, rings in self.features if keys & wanted for r in rings]

    def render(self, regions: list[str], caption: str, out: Path, size=(2560, 1440)) -> Path:
        highlighted = self.rings_for(regions)
        lons = [p[0] for ring in highlighted for p in ring]
        shift = bool(lons) and (max(lons) - min(lons) > 180)

        def wrap(ring):
            # Move whole polygons (never single points) east across the date line, so
            # Russia's Chukotka or Alaska's Aleutians sit next to the rest of the country.
            if shift and max(p[0] for p in ring) < 0:
                return [(lon + 360, lat) for lon, lat in ring]
            return ring

        framed = _main_cluster([wrap(r) for r in highlighted], lambda lon: lon)
        if framed:
            xs = [p[0] for ring in framed for p in ring]
            ys = [p[1] for ring in framed for p in ring]
            bbox = [min(xs), min(ys), max(xs), max(ys)]
        else:
            bbox = [-170, -60, 190, 80]
        proj = _Projection(bbox, size)

        img = Image.new("RGB", size, OCEAN)
        draw = ImageDraw.Draw(img)
        hl_set = {id(r) for r in highlighted}
        for _, rings in self.features:
            for ring in rings:
                if id(ring) in hl_set:
                    continue
                pts = [proj(lon, lat) for lon, lat in wrap(ring)]
                draw.polygon(pts, fill=LAND, outline=BORDER)
        glow = Image.new("RGBA", size, (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        for ring in highlighted:
            pts = [proj(lon, lat) for lon, lat in wrap(ring)]
            gdraw.polygon(pts, fill=self.cfg.accent_color, outline="#FFF1CF")
        halo = glow.filter(ImageFilter.GaussianBlur(18))
        img = Image.alpha_composite(img.convert("RGBA"), halo)
        img = Image.alpha_composite(img, glow).convert("RGB")
        draw_caption(self.cfg, img, caption)
        img.save(out, quality=92)
        return out


class _Projection:
    """Equirectangular projection fitted to a bbox with padding and 16:9 framing."""

    def __init__(self, bbox, size):
        x0, y0, x1, y1 = bbox
        self.k = max(0.35, _cos_deg((y0 + y1) / 2))
        px0, px1 = x0 * self.k, x1 * self.k
        w, h = max(px1 - px0, 10.0), max(y1 - y0, 6.0)
        w, h = w * 1.6, h * 1.6  # padding around the highlighted area
        aspect = size[0] / size[1]
        if w / h < aspect:
            w = h * aspect
        else:
            h = w / aspect
        self.cx, self.cy = (px0 + px1) / 2, (y0 + y1) / 2
        self.scale = size[0] / w
        self.size = size

    def __call__(self, lon, lat):
        x = (lon * self.k - self.cx) * self.scale + self.size[0] / 2
        y = (self.cy - lat) * self.scale + self.size[1] / 2
        return (x, y)


def _cos_deg(d):
    import math
    return math.cos(math.radians(d))


def _main_cluster(rings: list, fix) -> list:
    """Rings to frame the camera on: the biggest landmass plus everything near it.

    Keeps overseas territories (French Guiana for France, Hawaii for the USA)
    from zooming the map out to half the planet.
    """
    if not rings:
        return []

    def area(ring):
        return abs(sum(fix(x0) * y1 - fix(x1) * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]))) / 2

    def centre(ring):
        return (sum(fix(p[0]) for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))

    biggest = max(rings, key=area)
    bx, by = centre(biggest)
    reach = max(25.0, (max(fix(p[0]) for p in biggest) - min(fix(p[0]) for p in biggest)) * 0.75)
    return [r for r in rings if abs(centre(r)[0] - bx) <= reach and abs(centre(r)[1] - by) <= reach]


def _rings(geometry) -> list[list[tuple[float, float]]]:
    if geometry["type"] == "Polygon":
        return [[tuple(p) for p in geometry["coordinates"][0]]]
    if geometry["type"] == "MultiPolygon":
        return [[tuple(p) for p in poly[0]] for poly in geometry["coordinates"]]
    return []


# ---------------------------------------------------------------- Wikimedia

def _license_ok(short_name: str) -> bool:
    name = short_name.lower()
    if "nc" in re.split(r"[\s\-]", name) or "nd" in re.split(r"[\s\-]", name):
        return False
    return name.startswith(("public domain", "pd", "cc0", "cc by", "cc-by"))


def _clean(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


class Commons:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.session = requests.Session()
        self.session.headers["User-Agent"] = cfg.user_agent
        self.used: set[str] = set()
        self.cache = cfg.cache_dir / "commons"
        self.cache.mkdir(parents=True, exist_ok=True)

    def _query(self, params: dict, width: int) -> list[dict]:
        for attempt in range(4):
            resp = self.session.get(COMMONS_API, params={
                "action": "query", "format": "json", "prop": "imageinfo",
                "iiprop": "url|extmetadata|size|mime", "iiurlwidth": width, **params,
            }, timeout=60)
            if resp.status_code != 429:
                break
            time.sleep(5 * (attempt + 1))  # Commons rate limit
        resp.raise_for_status()
        pages = resp.json().get("query", {}).get("pages", {})
        results = []
        for page in sorted(pages.values(), key=lambda p: p.get("index", 0)):
            info = (page.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata", {})
            license_name = _clean(meta.get("LicenseShortName", {}).get("value", ""))
            if info.get("mime") not in ("image/jpeg", "image/png"):
                continue
            if not _license_ok(license_name):
                continue
            w, h = info.get("width", 0), info.get("height", 0)
            if w < 900 or not h or not 0.3 <= w / h <= 2.6:
                continue
            results.append({
                "page_title": page["title"],
                "title": page["title"].removeprefix("File:").rsplit(".", 1)[0],
                "artist": _clean(meta.get("Artist", {}).get("value", "")) or "Unknown",
                "license": license_name,
                "page_url": info.get("descriptionurl", ""),
                "image_url": info.get("thumburl") or info.get("url"),
                "width": w, "height": h,
            })
        return results

    def search(self, query: str, thumb_width: int = 1920) -> list[dict]:
        """Free-licence bitmaps matching query, best first."""
        return self._query({"generator": "search", "gsrsearch": f"{query} filetype:bitmap",
                            "gsrnamespace": 6, "gsrlimit": 15}, thumb_width)

    def search_title(self, page_title: str, width: int = 1920) -> dict:
        results = self._query({"titles": page_title}, width)
        if not results:
            raise LookupError(f"{page_title} is not available under a free licence")
        return results[0]

    def fetch(self, url: str) -> bytes:
        key = hashlib.sha1(url.encode()).hexdigest()
        cached = self.cache / f"{key}.img"
        if not cached.exists():
            # Commons now hands out thumbnails on thumb.wikimedia.org; upload.wikimedia.org serves the
            # same path, which helps on networks that only allow the upload host.
            alt = url.replace("://thumb.wikimedia.org/", "://upload.wikimedia.org/").split("?utm_")[0]
            resp = None
            for attempt in range(4):
                try:
                    resp = self.session.get(alt if attempt % 2 == 0 else url, timeout=120)
                except requests.ConnectionError:
                    if url == alt or attempt == 3:
                        raise
                    continue
                if resp.status_code == 429:
                    time.sleep(5 * (attempt + 1))
                    continue
                if resp.ok:
                    break
            if resp is None:
                raise requests.ConnectionError(f"could not reach {alt}")
            resp.raise_for_status()
            cached.write_bytes(resp.content)
        return cached.read_bytes()

    def find(self, query: str) -> dict | None:
        words = query.split()
        attempts = [query] + ([" ".join(words[:3])] if len(words) > 3 else [])
        for attempt in attempts:
            for result in self.search(attempt):
                if result["page_url"] not in self.used:
                    self.used.add(result["page_url"])
                    return result
        return None

    def download(self, result: dict, out: Path, caption: str) -> Path:
        img = Image.open(io.BytesIO(self.fetch(result["image_url"]))).convert("RGB")
        img = fit_cover_with_backdrop(img, (2560, 1440))
        draw_caption(self.cfg, img, caption)
        img.save(out, quality=92)
        return out


def fit_cover_with_backdrop(img: Image.Image, size) -> Image.Image:
    """Show the whole image centred over a blurred, darkened copy of itself.

    Paintings and portraits rarely match 16:9; cropping would cut off heads.
    """
    W, H = size
    bg = img.copy()
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    left, top = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", size, "black"), 0.45)
    s = min(W / img.width, H / img.height)
    fg = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg


# ---------------------------------------------------------------- orchestration

def build_visuals(cfg: Config, script: dict, out_dir: Path, log=print) -> list[dict]:
    """Writes out_dir/<scene_id>.jpg plus card images; returns the credits list."""
    out_dir.mkdir(parents=True, exist_ok=True)
    credits_path = out_dir / "credits.json"
    credits: dict[str, dict] = json.loads(credits_path.read_text()) if credits_path.exists() else {}
    world: WorldMap | None = None
    commons = Commons(cfg)
    commons.used.update(c["page_url"] for c in credits.values())

    def get_world() -> WorldMap:
        nonlocal world
        world = world or WorldMap(cfg)
        return world

    chapter_no = 0
    for section in script["sections"]:
        if section["kind"] == "chapter":
            chapter_no += 1
            card = out_dir / f"card-{chapter_no:02d}.jpg"
            if not card.exists():
                title_card(cfg, f"Chapter {chapter_no}", section["title"], card)
    total = sum(1 for _ in iter_scenes(script))
    for n, (_, scene) in enumerate(iter_scenes(script), 1):
        out = out_dir / f"{scene['id']}.jpg"
        if out.exists():
            continue
        visual = scene["visual"]
        log(f"Visual {n}/{total}: {visual['kind']} {visual['query'] or visual['regions']}")
        if visual["kind"] == "image":
            try:
                result = commons.find(visual["query"])
            except requests.RequestException as exc:
                log(f"  Commons search failed: {exc}")
                result = None
            if result:
                commons.download(result, out, visual["caption"])
                credits[scene["id"]] = result
                credits_path.write_text(json.dumps(credits, indent=2, ensure_ascii=False))
                continue
            log("  no free image found; using a map of the home region")
            get_world().render(script["home_region"], visual["caption"], out)
        else:
            get_world().render(visual["regions"] or script["home_region"], visual["caption"], out)
    return list({c["page_url"]: c for c in credits.values()}.values())
