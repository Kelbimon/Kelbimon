"""Render the outer islands of Moonwatch from GitHub's public commit counts."""
import json
import math
import os
import subprocess
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ASSETS = Path(__file__).parent
START = date(2026, 12, 22)


def progress(previous, today, query):
    # Split the query by calendar year. Retain past peaks if GitHub reindexes.
    totals = previous.copy()
    for year in range(START.year, today.year + 1):
        first = max(START, date(year, 1, 1))
        last = min(today, date(year, 12, 31))
        count = query(first, last)
        if type(count) is not int or count < 0:
            raise ValueError("GitHub returned an invalid count")
        totals[str(year)] = max(previous.get(str(year), 0), count)
    if not totals:
        raise ValueError("Check the runner date")
    return totals


def commits(first, last):
    query = """query($login:String!, $from:DateTime!, $to:DateTime!) {
      user(login:$login) {
        contributionsCollection(from:$from,to:$to) { totalCommitContributions }
      }
    }"""
    response = subprocess.check_output([
        "gh", "api", "graphql", "-f", "query=" + query,
        "-f", "login=" + os.environ["GITHUB_REPOSITORY_OWNER"],
        "-f", f"from={first}T00:00:00Z", "-f", f"to={last}T23:59:59Z"
    ])
    return json.loads(response)["data"]["user"]["contributionsCollection"]["totalCommitContributions"]


def districts(total):
    finished, current = divmod(total, 500)
    return [500] * finished + ([current] if current else [])


def island(atlas, count, width):
    row, col = divmod(count // 10, 8)
    x, y = col * 288, row * 264
    tile = atlas.crop((x, y, x + 288, y + 264))
    lamps = Image.new("RGBA", tile.size)
    pen = ImageDraw.Draw(lamps)
    for i in range(count % 10):
        theta = (i - 4) * 0.25
        x = 144 + 99 * math.sin(theta)
        y = 177 + 56 * math.cos(theta) - 14
        pen.ellipse((x-4, y-5, x+4, y+4), fill="#ffb835")
        pen.ellipse((x-2, y-3, x+2, y+2), fill="#fff7c9")
    tile.alpha_composite(lamps.filter(ImageFilter.GaussianBlur(4)))
    tile.alpha_composite(lamps)
    return tile.resize((width, round(width * 264 / 288)), Image.Resampling.LANCZOS)


def layout(total):
    if total == 0:
        return []
    atlas = Image.open(ASSETS / "harbor.png").convert("RGBA")
    counts = districts(total)
    rows = math.ceil(len(counts) / 6)
    width = max(4, min(106, int(130 / rows)))
    items = []
    for n, count in enumerate(counts):
        tile = island(atlas, count, width)
        center = (605, 163, 493, 275, 715, 53)[n % 6]
        y = 62 if rows == 1 else int(65 + ((rows-1)/2 - n//6) * width * .86)
        if rows == 1 and n % 6 in (2, 3):
            y += 21
        if n % 2:
            tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        shadow = tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((width, width//2))
        shadow = shadow.filter(ImageFilter.GaussianBlur(1.4))
        shadow.putalpha(shadow.getchannel("A").point(lambda a: a*.25))
        items.append((tile, shadow, center - width//2, y - tile.height//2))
    return items[::-1]


def frame_at(frame, items, index):
    img = frame.convert("RGBA")
    for tile, shadow, x, y in items:
        # Start the reflection inside the sea wall so the two edges meet.
        offset = round(1.6 * math.sin(2*math.pi*index/30 + x))
        img.alpha_composite(shadow, (x + offset, y + int(tile.height*.83)))
        img.alpha_composite(tile, (x, y))
    return img.convert("RGB")


def render(total, target):
    items = layout(total)
    avif = target.suffix == ".avif"
    source = Image.open(ASSETS / ("base" + target.suffix))
    n = 1200 if avif else 240
    assert source.n_frames == n
    frames = []
    times = []
    for i in range(n):
        source.seek(i)
        frames.append(frame_at(source, items, i * 240 / n))
        times.append(round((i+1)*20000/n) - round(i*20000/n))
    options = dict(speed=8, max_threads=4) if avif else dict(method=3, loop=0)
    for quality in ((61, 54) if avif else (69, 60, 52)):
        frames[0].save(target, save_all=True, append_images=frames[1:],
                       duration=times, quality=quality, **options)
        if target.stat().st_size < 10_000_000:
            break
    else:
        raise ValueError("Animation exceeds size budget")
    with Image.open(target) as result:
        assert result.n_frames == n and result.info.get("loop", 0) == 0
        assert result.size == (768, 432)
        result.seek(n - 1)
        result.load()
        if avif:
            assert result.info["timestamp"] + result.info["duration"] == 20000


def next_unlock(total):
    if total % 500 == 0:
        return "New island", 1
    milestone = (total % 500) // 10 + 1
    reward = {48: "Keep", 49: "Spire", 50: "Royal keep"}.get(
        milestone, ("Cottage", "Townhouse", "Mage tower", "Royal tower")[milestone % 4])
    return reward, 10 - total % 10


def stats(day, week, total):
    reward, left = next_unlock(total)
    unit = "commit" if left == 1 else "commits"
    return (ASSETS / "stats.svg.in").read_text().format(
        day=day, week=week, total=total, reward=reward, left=left, unit=unit)


if __name__ == "__main__":
    out = Path("build")
    out.mkdir(exist_ok=True)
    path = out / "counts.json"
    previous = json.loads(path.read_text()) if path.exists() else {}
    today = datetime.now(timezone.utc).date()
    counts = progress(previous, today, commits)
    total = sum(counts.values())
    print(f"Moonwatch: {total} commit contributions since {START}")
    card = stats(commits(today, today), commits(today - timedelta(days=6), today), total)
    old_card = out / "stats.svg"
    redraw = counts != previous or os.getenv("REFRESH") == "true" or not old_card.exists()
    if redraw:
        render(total, out / "kingdom.avif")
        render(total, out / "kingdom.webp")
    if redraw or card != old_card.read_text():
        old_card.write_text(card)
        path.write_text(json.dumps(counts, sort_keys=True) + "\n")
        (out / "publish").touch()
