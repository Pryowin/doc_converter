# DocConverter

A small macOS app that converts documents between common formats using [Pandoc](https://pandoc.org/). It uses native macOS dialogs for file selection and runs locally on your machine.

## Features

- Convert between **Markdown**, **DOCX**, **RTF**, **HTML**, **PDF**, and **EPUB**
- Native macOS file pickers and save dialog
- Choose source format first; output options exclude the source type
- Edit the output filename before saving
- Install as a regular app in `/Applications`

## Supported formats

| Source formats | Output formats |
|----------------|----------------|
| Markdown (.md) | DOCX, PDF, RTF, HTML, EPUB |
| DOCX | Markdown, PDF, RTF, HTML, EPUB |
| RTF | Markdown, DOCX, PDF, HTML, EPUB |
| HTML | Markdown, DOCX, PDF, RTF, EPUB |

PDF export requires a LaTeX engine (see [Requirements](#requirements)).

## Requirements

- macOS 11 or later
- Python 3 (system Python is used by the app bundle)
- [Pandoc](https://pandoc.org/installing.html)

```bash
brew install pandoc
```

For **PDF** output, also install BasicTeX:

```bash
brew install --cask basictex
```

No extra Python packages are required — the app uses the standard library only.

## Install

Clone the repository, then install to Applications:

```bash
git clone <repo-url>
cd DocConverter
./install.sh
```

`install.sh` builds `DocConverter.app` and copies it to `/Applications`.

Open the app from **Finder → Applications**, or press **Cmd+Space** and type `DocConverter`.

## Usage

When you launch the app:

1. **Select source format** — Markdown (default), DOCX, RTF, or HTML
2. **Select input file** — file dialog filters to the chosen format
3. **Select output format** — any supported format except the source type
4. **Select output folder**
5. **Save as** — confirm or edit the output filename
6. The file is converted and a success alert is shown

Cancel any dialog to exit without converting.

## Run without installing

From the project directory:

```bash
python3 docconverter.py
```

Or build and open the local app bundle:

```bash
./build_app.sh
open DocConverter.app
```

## Development

### Project structure

```
DocConverter/
├── docconverter.py      # Main application
├── app-bundle/          # macOS app template (Info.plist, launcher)
├── assets/              # Icon source image
├── build_app.sh         # Build DocConverter.app
├── build_icon.sh        # Build AppIcon.icns
├── install.sh           # Build and install to /Applications
├── run.sh               # Quick launcher script
└── sample.md            # Example input file
```

`DocConverter.app` is a build artifact and is not tracked in git. Run `./build_app.sh` after cloning to create it locally.

### Build commands

```bash
./build_app.sh    # Create DocConverter.app in the project folder
./build_icon.sh   # Rebuild icon only (also run by build_app.sh)
./install.sh      # Build and copy to /Applications
```

### Test conversion

```bash
pandoc sample.md -o /tmp/sample.docx
```

## Troubleshooting

**Pandoc not found** — Install Pandoc and ensure it is on your PATH, or reinstall with Homebrew.

**PDF conversion fails (pdflatex not found)** — Install BasicTeX:

```bash
brew install --cask basictex
```

The app adds `/Library/TeX/texbin` to PATH when launched from Finder, so PDF export works without opening a terminal first.

**App icon does not update in Finder** — Refresh the icon cache:

```bash
touch /Applications/DocConverter.app
killall Finder
```

## License

See repository license file if present.
