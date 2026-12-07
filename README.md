# thumbnail-generator

A command-line tool that builds a 1280x720 YouTube thumbnail from a real artist photo and a song list.

The layout is flat and clean: the artist photo on the right, the song list on the left, the title at the top, and a bottom bar with the album details. The photo is supplied by the user and is never generated or replaced. No badge or extra text is added unless the caller asks for it.

## What it does

- Renders a 1280x720 JPG thumbnail.
- Places the artist photo on the right, cropped to fill its panel without distortion.
- Lists the songs on the left, numbered, shrinking the font or splitting into two columns when the list is long, so the text never overflows the frame.
- Puts the title at the top and an optional subtitle under it.
- Adds a bottom bar with configurable text, for example `14 LAGU • FULL ALBUM 2026`.

## Requirements

- Python 3.9 or later
- Pillow (see `requirements.txt`)

Install Pillow:

```sh
pip install -r requirements.txt
```

## Usage

```sh
python3 thumbnail.py \
  --photo photo.jpg \
  --title "AJENG FEBRIA" \
  --subtitle "DAHLIA • TAK SANGGUP LAGI • 100% CINTAKU" \
  --songs songs-ajeng.txt \
  --output out.jpg \
  --bottom-text "14 LAGU • FULL ALBUM 2026"
```

### Examples

Build the Ajeng Febria thumbnail from the included example song list:

```sh
python3 thumbnail.py \
  --photo ajeng-photo.jpg \
  --title "AJENG FEBRIA" \
  --subtitle "DAHLIA • TAK SANGGUP LAGI • 100% CINTAKU" \
  --songs songs-ajeng.txt \
  --output ajeng-thumbnail.jpg \
  --bottom-text "14 LAGU • FULL ALBUM 2026"
```

Use a different accent colour:

```sh
python3 thumbnail.py \
  --photo artist-photo.jpg \
  --title "DENNY CAKNAN" \
  --subtitle "PUNDHUTNA REMBULAN • DAHLIA • PULUNG" \
  --songs songs-denny.txt \
  --output denny-thumbnail.jpg \
  --bottom-text "11 LAGU • FULL ALBUM 2026" \
  --accent-color "#1D6FB8"
```

The songs file is a plain text file with one song per line. Blank lines are ignored. See `songs-ajeng.txt` for an example.

## Options

| Option | Default | Description |
| --- | --- | --- |
| `--photo` | — (required) | Artist photo file (JPG or PNG). The photo is cropped to fill the right panel without distortion. |
| `--title` | — (required) | Main title, for example AJENG FEBRIA |
| `--subtitle` | — | Subtitle line under the title |
| `--songs` | — (required) | Text file with one song per line |
| `--output` | — (required) | Output JPG file |
| `--bottom-text` | — | Text for the bottom bar, for example 14 LAGU • FULL ALBUM 2026 |
| `--accent-color` | `#E63946` | Accent colour as #RRGGBB, used for the bottom bar, the song numbers, and the rule under the title |
| `--overwrite` | off | Overwrite the output file if it already exists |

## How the layout works

The canvas is 1280x720. The right 460 pixels hold the photo, centre-cropped to the panel aspect ratio and scaled to fill it. The left area holds the title, the subtitle, and the numbered song list. A 64-pixel bar across the bottom holds the bottom text.

Long song lists are handled by reducing the list font size, and by splitting into two columns if the font would otherwise get too small. Long titles and bottom text are shrunk until they fit.

## Notes and limits

- The tool uses only the photo the user supplies. It does not generate images, and it does not download photos.
- The output is always a 1280x720 JPG.
- Fonts are DejaVu Sans and DejaVu Sans Bold when available, with a fallback to the Pillow default font.
- This tool is for local, single-image rendering. It does not upload, stream, or host images.

## License

MIT. See [LICENSE](LICENSE).
