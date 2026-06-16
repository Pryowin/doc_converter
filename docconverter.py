#!/usr/bin/env python3
"""Document converter using Pandoc and native macOS dialogs."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

SOURCE_FORMATS = ("markdown", "docx", "rtf", "html")
OUTPUT_FORMATS = ("markdown", "docx", "pdf", "rtf", "html", "epub")

TOOL_PATHS = (
    "/Library/TeX/texbin",
    "/opt/homebrew/bin",
    "/usr/local/bin",
)

FORMAT_INFO = {
    "markdown": {
        "label": "Markdown",
        "file_types": ("md", "public.plain-text"),
        "pandoc_input": "markdown",
        "pandoc_output": "markdown",
        "extension": "md",
    },
    "docx": {
        "label": "DOCX",
        "file_types": ("docx", "com.microsoft.word.doc"),
        "pandoc_input": "docx",
        "pandoc_output": "docx",
        "extension": "docx",
    },
    "rtf": {
        "label": "RTF",
        "file_types": ("rtf", "public.rtf"),
        "pandoc_input": "rtf",
        "pandoc_output": "rtf",
        "extension": "rtf",
    },
    "html": {
        "label": "HTML",
        "file_types": ("html", "htm", "public.html"),
        "pandoc_input": "html",
        "pandoc_output": "html",
        "extension": "html",
    },
    "pdf": {
        "label": "PDF",
        "pandoc_input": None,
        "pandoc_output": "pdf",
        "extension": "pdf",
    },
    "epub": {
        "label": "EPUB",
        "pandoc_input": None,
        "pandoc_output": "epub",
        "extension": "epub",
    },
}


def subprocess_env() -> dict[str, str]:
    env = os.environ.copy()
    path_parts = env.get("PATH", "").split(":")
    for tool_path in TOOL_PATHS:
        if tool_path not in path_parts:
            path_parts.insert(0, tool_path)
    env["PATH"] = ":".join(path_parts)
    return env


def run_applescript(script: str) -> Optional[str]:
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def choose_from_list(
    items: tuple[str, ...],
    prompt: str,
    default: Optional[str] = None,
) -> Optional[str]:
    if not items:
        return None

    item_list = ", ".join(f'"{item}"' for item in items)
    default_clause = ""
    if default and default in items:
        default_clause = f' default items {{"{default}"}}'

    choice = run_applescript(
        f"set chosen to choose from list {{{item_list}}} "
        f'with prompt "{prompt}"{default_clause}\n'
        "if chosen is false then\n"
        '  return ""\n'
        "else\n"
        "  return item 1 of chosen\n"
        "end if"
    )
    if not choice or choice not in items:
        return None
    return choice


def choose_source_format() -> Optional[str]:
    return choose_from_list(
        SOURCE_FORMATS,
        "Select source format",
        default="markdown",
    )


def choose_input_file(source_format: str) -> Optional[Path]:
    info = FORMAT_INFO[source_format]
    type_list = ", ".join(f'"{t}"' for t in info["file_types"])
    path = run_applescript(
        f'POSIX path of (choose file with prompt "Select a {info["label"]} file" '
        f"of type {{{type_list}}})"
    )
    return Path(path) if path else None


def choose_output_format(source_format: str) -> Optional[str]:
    options = tuple(fmt for fmt in OUTPUT_FORMATS if fmt != source_format)
    default = "docx" if source_format == "markdown" else options[0]
    return choose_from_list(options, "Select output format", default=default)


def escape_applescript(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def choose_output_folder() -> Optional[Path]:
    path = run_applescript(
        'POSIX path of (choose folder with prompt "Select output folder")'
    )
    return Path(path).resolve() if path else None


def normalize_output_filename(name: str, output_ext: str) -> Optional[str]:
    cleaned = name.strip().replace("/", "_").replace("\\", "_")
    if not cleaned:
        return None

    if not cleaned.lower().endswith(f".{output_ext}"):
        cleaned = f"{cleaned}.{output_ext}"
    return cleaned


def choose_output_filename(default_stem: str, output_ext: str) -> Optional[str]:
    default_name = f"{default_stem}.{output_ext}"
    escaped_default = escape_applescript(default_name)
    result = run_applescript(
        f'display dialog "Save as:" default answer "{escaped_default}"\n'
        "if the button returned of the result is \"OK\" then\n"
        "  return text returned of the result\n"
        "else\n"
        '  return ""\n'
        "end if"
    )
    if not result:
        return None
    return normalize_output_filename(result, output_ext)


def show_alert(title: str, message: str) -> None:
    escaped_message = escape_applescript(message)
    run_applescript(f'display alert "{title}" message "{escaped_message}"')


def convert_with_pandoc(
    input_path: Path,
    output_path: Path,
    input_format: str,
    output_format: str,
) -> None:
    input_info = FORMAT_INFO[input_format]
    output_info = FORMAT_INFO[output_format]

    cmd = [
        "pandoc",
        "-f",
        input_info["pandoc_input"],
        str(input_path),
        "-o",
        str(output_path),
        "-t",
        output_info["pandoc_output"],
    ]

    if output_format == "pdf":
        cmd.extend(["--pdf-engine", "pdflatex"])

    result = subprocess.run(cmd, capture_output=True, text=True, env=subprocess_env())
    if result.returncode != 0:
        stderr = result.stderr.strip() or "Unknown Pandoc error"
        raise RuntimeError(stderr)


def main() -> None:
    source_format = choose_source_format()
    if not source_format:
        sys.exit(0)

    input_path = choose_input_file(source_format)
    if not input_path:
        sys.exit(0)

    output_format = choose_output_format(source_format)
    if not output_format:
        sys.exit(0)

    output_dir = choose_output_folder()
    if not output_dir:
        sys.exit(0)

    output_ext = FORMAT_INFO[output_format]["extension"]
    output_name = choose_output_filename(input_path.stem, output_ext)
    if not output_name:
        sys.exit(0)

    output_path = output_dir / output_name

    try:
        convert_with_pandoc(input_path, output_path, source_format, output_format)
    except FileNotFoundError:
        show_alert(
            "Pandoc not found",
            "Pandoc is not installed or not on your PATH.\n\nInstall it with: brew install pandoc",
        )
        sys.exit(1)
    except RuntimeError as exc:
        message = str(exc)
        if output_format == "pdf" and "pdflatex" in message.lower():
            message += (
                "\n\nPDF export requires a LaTeX engine.\n"
                "Install with: brew install --cask basictex"
            )
        show_alert("Conversion failed", message)
        sys.exit(1)

    show_alert("Conversion complete", f"Saved to:\n{output_path}")


if __name__ == "__main__":
    main()
