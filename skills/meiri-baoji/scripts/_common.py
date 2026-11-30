"""Shared helpers for the 每日薄肌 image scripts: JSON input and drawing an HTML page with the toolbox renderer."""
import html
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# The font list for every page: takumi has Noto Sans SC (400/700) and Noto Color Emoji on the Cloud Computer.
FONTS = "'Noto Sans SC', 'Noto Color Emoji', sans-serif"
NO_LINE_START = "，。、！？；：,.!?;:）)】」』”’…%"


def require_pillow():
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        sys.exit("Pillow is not installed. Install it with: python3 -m pip install --user pillow")


def esc(text):
    return html.escape(str(text if text is not None else ""))


def render_html(page, out, width, height=None):
    """Draws an HTML page (inline CSS, flexbox) to a PNG `width` px wide with takumi (render_card.cjs). Where there is
    no toolbox renderer (it comes with the Cloud Computer) the script exits NO_RENDERER, and the Agent replies in
    text."""
    try:
        done = subprocess.run(["node", os.path.join(HERE, "render_card.cjs"), out, str(width), str(height or 0)],
                              input=page.encode(), capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        done = None
    if done is None or done.returncode == 3:
        sys.exit("NO_RENDERER: this computer has no card renderer (the Cloud Computer toolbox); reply in text")
    if done.returncode != 0:
        sys.exit("Card renderer failed: " + done.stderr.decode(errors="replace")[-400:])


def read_spec(argv, usage):
    """Read the JSON spec from the file named in argv[2], or from stdin when it is '-' or absent."""
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.exit(usage)
    source = argv[2] if len(argv) > 2 else "-"
    text = sys.stdin.read() if source == "-" else open(source, encoding="utf-8").read()
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        sys.exit("Invalid JSON spec: %s" % error)
