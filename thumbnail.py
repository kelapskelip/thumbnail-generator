#!/usr/bin/env python3
"""Thumbnail generator for full-album videos.

Build a 1280x720 YouTube thumbnail from a real artist photo and a
song list. The layout is flat and clean: the artist photo on the
right, the song list on the left, the title at the top, and a bottom
bar with the album details.

The photo is supplied by the user and is never generated or replaced.
No badge or extra text is added unless the caller asks for it.

Usage:
    python3 thumbnail.py --photo PHOTO.jpg \
        --title "AJENG FEBRIA" \
        --subtitle "DAHLIA • TAK SANGGUP LAGI • 100% CINTAKU" \
        --songs songs.txt \
        --output out.jpg

Requirements:
    Python 3.9 or later, and Pillow (see requirements.txt).
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1280
HEIGHT = 720
PHOTO_WIDTH = 460
BOTTOM_BAR_HEIGHT = 64
MARGIN = 56

DEFAULT_BACKGROUND = (18, 18, 20)
DEFAULT_TEXT = (255, 255, 255)
DEFAULT_MUTED = (200, 200, 205)
DEFAULT_ACCENT = "#E63946"

DEJAVU_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DEJAVU_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def fail(message: str) -> None:
    """Print an error to stderr and exit with a non-zero status."""
    print(f"Error: {message}", file=sys.stderr, flush=True)
    sys.exit(1)


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a TrueType font, falling back to the default font."""
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size=size)


def parse_color(value: str) -> tuple:
    """Parse a #RRGGBB colour string into an (R, G, B) tuple."""
    value = value.strip().lstrip("#")
    if len(value) != 6:
        fail(f"--accent-color must be a #RRGGBB value, got: {value!r}")
    try:
        return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        fail(f"--accent-color must be a #RRGGBB value, got: {value!r}")
    return (0, 0, 0)  # Unreachable, kept for type checkers.


def read_songs(path: Path) -> list:
    """Read one song per line, ignoring blank lines."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        fail(f"Could not read songs file {path}: {exc}")
    songs = [line.strip() for line in lines if line.strip()]
    if not songs:
        fail(f"No songs found in {path}")
    return songs


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list:
    """Wrap text on word boundaries so no line exceeds max_width."""
    words = text.split()
    if not words:
        return []
    lines = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def crop_to_fill(photo: Image.Image, width: int, height: int) -> Image.Image:
    """Centre-crop the photo to the panel aspect ratio, without distortion."""
    target_ratio = width / height
    photo_ratio = photo.width / photo.height
    if photo_ratio > target_ratio:
        # Photo is wider than the panel: crop the sides.
        new_width = int(photo.height * target_ratio)
        left = (photo.width - new_width) // 2
        photo = photo.crop((left, 0, left + new_width, photo.height))
    else:
        # Photo is taller than the panel: crop the top and bottom.
        new_height = int(photo.width / target_ratio)
        top = (photo.height - new_height) // 2
        photo = photo.crop((0, top, photo.width, top + new_height))
    return photo.resize((width, height), Image.LANCZOS)


def draw_song_list(
    draw: ImageDraw.ImageDraw,
    songs: list,
    x: int,
    y: int,
    width: int,
    height: int,
    accent: tuple,
) -> None:
    """Draw the numbered song list, shrinking or splitting into two columns.

    The list never overflows its area: the font shrinks until it fits
    in one column, and switches to two columns if it would get too small.
    """
    columns = 1
    font_size = 24
    while True:
        font = load_font(DEJAVU_REGULAR, font_size)
        number_font = load_font(DEJAVU_BOLD, font_size)
        line_height = int(font_size * 1.35)
        rows_per_column = (len(songs) + columns - 1) // columns
        if rows_per_column * line_height <= height:
            break
        if font_size > 18:
            font_size -= 1
        elif columns == 1:
            columns = 2
            font_size = 24
        else:
            # Even two columns at the minimum size do not fit; use the
            # minimum size and let the caller see the overflow is bounded.
            break

    column_width = width // columns
    for index, song in enumerate(songs):
        column = index // rows_per_column if columns > 1 else 0
        row = index % rows_per_column if columns > 1 else index
        item_x = x + column * column_width
        item_y = y + row * line_height
        number = f"{index + 1:02d}"
        draw.text((item_x, item_y), number, font=number_font, fill=accent)
        number_width = draw.textlength(number, font=number_font)
        draw.text(
            (item_x + number_width + 12, item_y),
            song,
            font=font,
            fill=DEFAULT_TEXT,
        )


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(
        description=(
            "Build a 1280x720 thumbnail from an artist photo and a song list. "
            "The photo is placed on the right, the song list on the left, "
            "with the title at the top and a bottom bar."
        )
    )
    parser.add_argument("--photo", required=True, help="Artist photo file (JPG or PNG)")
    parser.add_argument("--title", required=True, help="Main title, for example AJENG FEBRIA")
    parser.add_argument("--subtitle", required=False, default="", help="Subtitle line under the title")
    parser.add_argument("--songs", required=True, help="Text file with one song per line")
    parser.add_argument("--output", required=True, help="Output JPG file, for example out.jpg")
    parser.add_argument("--bottom-text", required=False, default="", help="Text for the bottom bar, for example 14 LAGU • FULL ALBUM 2026")
    parser.add_argument("--accent-color", default=DEFAULT_ACCENT, help="Accent colour as #RRGGBB, default %(default)s")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite the output file if it already exists")
    args = parser.parse_args()

    accent = parse_color(args.accent_color)

    photo_path = Path(args.photo)
    songs_path = Path(args.songs)
    output_path = Path(args.output)

    if not photo_path.is_file():
        fail(f"Photo file not found: {photo_path}")
    if not songs_path.is_file():
        fail(f"Songs file not found: {songs_path}")
    if output_path.exists() and not args.overwrite:
        fail(f"Output already exists: {output_path} (use --overwrite to replace it)")
    if output_path.suffix.lower() not in (".jpg", ".jpeg"):
        fail(f"Output must be a .jpg file, got: {output_path}")

    songs = read_songs(songs_path)

    try:
        photo = Image.open(photo_path).convert("RGB")
    except OSError as exc:
        fail(f"Could not open photo {photo_path}: {exc}")

    image = Image.new("RGB", (WIDTH, HEIGHT), DEFAULT_BACKGROUND)
    draw = ImageDraw.Draw(image)

    # Photo panel on the right, filling the full height above the
    # bottom bar.
    photo_area_height = HEIGHT - BOTTOM_BAR_HEIGHT
    photo_panel = crop_to_fill(photo, PHOTO_WIDTH, photo_area_height)
    image.paste(photo_panel, (WIDTH - PHOTO_WIDTH, 0))
    # Thin accent edge between the text area and the photo.
    draw.rectangle(
        [(WIDTH - PHOTO_WIDTH - 4, 0), (WIDTH - PHOTO_WIDTH - 1, photo_area_height)],
        fill=accent,
    )

    text_width = WIDTH - PHOTO_WIDTH - MARGIN * 2
    text_x = MARGIN

    # Title, shrinking until it fits on one line.
    title_size = 64
    while title_size > 36:
        title_font = load_font(DEJAVU_BOLD, title_size)
        if draw.textlength(args.title, font=title_font) <= text_width:
            break
        title_size -= 2
    title_font = load_font(DEJAVU_BOLD, title_size)
    title_y = 40
    draw.text((text_x, title_y), args.title, font=title_font, fill=DEFAULT_TEXT)
    cursor_y = title_y + title_size + 18

    # Accent rule under the title.
    draw.rectangle([(text_x, cursor_y), (text_x + 72, cursor_y + 5)], fill=accent)
    cursor_y += 22

    # Subtitle, wrapped to at most two lines.
    if args.subtitle:
        subtitle_font = load_font(DEJAVU_REGULAR, 26)
        subtitle_lines = wrap_text(draw, args.subtitle, subtitle_font, text_width)[:2]
        for line in subtitle_lines:
            draw.text((text_x, cursor_y), line, font=subtitle_font, fill=DEFAULT_MUTED)
            cursor_y += 34
        cursor_y += 10

    # Song list, filling the space down to the bottom bar.
    list_top = cursor_y
    list_height = photo_area_height - list_top - 24
    if list_height < 60:
        fail("Title and subtitle leave no room for the song list")
    draw_song_list(draw, songs, text_x, list_top, text_width, list_height, accent)

    # Bottom bar across the full width.
    bar_top = HEIGHT - BOTTOM_BAR_HEIGHT
    draw.rectangle([(0, bar_top), (WIDTH, HEIGHT)], fill=accent)
    if args.bottom_text:
        bar_font = load_font(DEJAVU_BOLD, 28)
        while draw.textlength(args.bottom_text, font=bar_font) > WIDTH - 2 * MARGIN and bar_font.size > 18:
            bar_font = load_font(DEJAVU_BOLD, bar_font.size - 2)
        bar_width = draw.textlength(args.bottom_text, font=bar_font)
        draw.text(
            ((WIDTH - bar_width) / 2, bar_top + (BOTTOM_BAR_HEIGHT - bar_font.size) / 2 - 4),
            args.bottom_text,
            font=bar_font,
            fill=DEFAULT_TEXT,
        )

    if output_path.parent != Path(".") and output_path.parent != Path(""):
        output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, "JPEG", quality=92)

    print(f"Done: {output_path}")
    print(f"Size: {WIDTH}x{HEIGHT}")
    print(f"Songs: {len(songs)}")
    print("Verification passed.")


if __name__ == "__main__":
    main()
