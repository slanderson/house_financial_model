"""Build script to bundle documentation directly into index.html.

Keeps index.html as a 100% singular, self-contained file with ZERO external file dependencies.
Reads docs/explanations/*.md and safely injects the JSON catalog into the <script id="docs-data"> tag.

Usage:
    python3 build.py
"""

import glob
import json
import os
import re

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(ROOT_DIR, "docs", "explanations")
INDEX_HTML = os.path.join(ROOT_DIR, "index.html")


def extract_title(markdown_text: str, default_name: str) -> str:
    """Extracts first H1 title from markdown."""
    match = re.search(r"^#\s+(.+)$", markdown_text, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return default_name.replace("_", " ").replace(".md", "").title()


def build() -> None:
    catalog = {}
    md_files = sorted(glob.glob(os.path.join(DOCS_DIR, "*.md")))

    for filepath in md_files:
        filename = os.path.basename(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        title = extract_title(content, filename)
        catalog[filename] = {
            "title": title,
            "filename": filename,
            "path": f"docs/explanations/{filename}",
            "content": content,
        }

    if not os.path.exists(INDEX_HTML):
        print(f"Error: {INDEX_HTML} not found.")
        return

    with open(INDEX_HTML, "r", encoding="utf-8") as f:
        html = f.read()

    # Safely replace contents of <script id="docs-data" type="application/json">...</script>
    # Note: Using a callable replacement preserves all LaTeX backslashes without regex escape interpretation.
    json_str = json.dumps(catalog, indent=2)
    pattern = r'(<script id="docs-data" type="application/json">)(.*?)(</script>)'

    new_html, count = re.subn(
        pattern,
        lambda m: f"{m.group(1)}\n{json_str}\n{m.group(3)}",
        html,
        flags=re.DOTALL
    )

    if count == 0:
        print("Warning: <script id=\"docs-data\"> tag not found in index.html to update.")
        return

    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(new_html)

    print(f"Successfully embedded {len(catalog)} document(s) directly into {os.path.basename(INDEX_HTML)}.")


if __name__ == "__main__":
    build()
