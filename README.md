# thumbnail-generator

A thumbnail is read before anything is played, and on a phone it is read small. This script builds one that still reads at that size: a real artist photo on the right, the song titles numbered down the left, and a short bottom line stating how many songs the album holds. The finished image is a 1280x720 JPG, flat and clean, with nothing on it that was not asked for.

The photo is the one you supply. It is never generated, never replaced, and never used as anything other than the photo on the right of the frame.

## What you hand it

Three things are required, and one file ties them together:

- A photo of the artist, JPG or PNG. It is centre-cropped to fill the right-hand panel, 460 pixels wide, without distortion.
- A song list, as a plain text file with one song per line. Blank lines are ignored. `songs-ajeng.txt` in this repository is an example, with 14 songs.
- A title, and a subtitle if you want one under it. The bottom bar text is optional, for example `14 LAGU • FULL ALBUM 2026`.

No badge is added, and no extra text is added, unless you ask for it in the arguments. There is no "SLOW MO" label and no trending label in the layout.

## The finished frame

The canvas is 1280x720. The right 460 pixels hold the photo, filling the full height above the bottom bar. The left area holds the title at the top, an accent rule under it, the subtitle, and then the numbered song list. A 64-pixel bar across the bottom holds the bottom text, centred.

Long lists are handled inside the frame rather than by cutting text off. The list font shrinks first, and if it would get too small the list splits into two columns. Long titles and bottom text shrink until they fit on one line. The subtitle wraps to at most two lines.

Fonts are DejaVu Sans and DejaVu Sans Bold when available, with a fallback to the Pillow default font. The accent colour, used for the bottom bar, the song numbers, and the rule under the title, defaults to `#E63946`.

## Flags

| Flag | Default | Description |
| --- | --- | --- |
| `--photo` | — (required) | Artist photo file (JPG or PNG). The photo is cropped to fill the right panel without distortion. |
| `--title` | — (required) | Main title, for example AJENG FEBRIA |
| `--subtitle` | — | Subtitle line under the title |
| `--songs` | — (required) | Text file with one song per line |
| `--output` | — (required) | Output JPG file |
| `--bottom-text` | — | Text for the bottom bar, for example 14 LAGU • FULL ALBUM 2026 |
| `--accent-color` | `#E63946` | Accent colour as #RRGGBB, used for the bottom bar, the song numbers, and the rule under the title |
| `--overwrite` | off | Overwrite the output file if it already exists |

## Two examples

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

The same layout with a different artist, subtitle, and accent colour:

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

The basic form, with the arguments in one line:

```sh
python3 thumbnail.py --photo photo.jpg --title "AJENG FEBRIA" --subtitle "DAHLIA • TAK SANGGUP LAGI • 100% CINTAKU" --songs songs-ajeng.txt --output out.jpg --bottom-text "14 LAGU • FULL ALBUM 2026"
```

## Getting started

Python 3.9 or later, and Pillow:

```sh
pip install -r requirements.txt
```

Then confirm the script runs:

```sh
git clone https://github.com/kelapskelip/thumbnail-generator.git
cd thumbnail-generator
python3 thumbnail.py --help
```

The output is always a 1280x720 JPG. The script renders a single local image; it does not upload, stream, or host images, and it does not download photos.

License: MIT. See [LICENSE](LICENSE).
