"""Build script to bundle documentation and Python model directly into index.html.

Keeps index.html as a 100% singular, self-contained file with ZERO external file dependencies
(aside from public CDNs for Pyodide, Chart.js, KaTeX, and Marked).
Reads docs/explanations/*.md and rent_vs_buy.py, injecting JSON payloads into index.html.

Usage:
    python3 build.py
"""

import glob
import json
import os
import re

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(ROOT_DIR, "docs", "explanations")
MODEL_PY = os.path.join(ROOT_DIR, "rent_vs_buy.py")
INDEX_HTML = os.path.join(ROOT_DIR, "index.html")


def extract_title(markdown_text: str, default_name: str) -> str:
    """Extracts first H1 title from markdown."""
    match = re.search(r"^#\s+(.+)$", markdown_text, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return default_name.replace("_", " ").replace(".md", "").title()


def replace_script_json(html: str, script_id: str, payload: object) -> tuple[str, int]:
    """Replaces the JSON body inside <script id='...' type='application/json'>...</script>."""
    # Escape '</' as '<\/' so embedded Python/Markdown strings can never close the <script> tag.
    json_str = json.dumps(payload, indent=2).replace("</", "<\\/")
    pattern = rf'(<script id="{re.escape(script_id)}" type="application/json">)(.*?)(</script>)'
    # Using a callable replacement preserves all LaTeX and Python backslashes verbatim.
    return re.subn(
        pattern,
        lambda m: f"{m.group(1)}\n{json_str}\n{m.group(3)}",
        html,
        flags=re.DOTALL,
    )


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

    if not os.path.exists(MODEL_PY):
        print(f"Error: {MODEL_PY} not found.")
        return

    with open(MODEL_PY, "r", encoding="utf-8") as f:
        python_source = f.read()

    if not os.path.exists(INDEX_HTML):
        print(f"Error: {INDEX_HTML} not found.")
        return

    with open(INDEX_HTML, "r", encoding="utf-8") as f:
        html = f.read()

    new_html, docs_count = replace_script_json(html, "docs-data", catalog)
    if docs_count == 0:
        print('Warning: <script id="docs-data"> tag not found in index.html to update.')
        return

    new_html, py_count = replace_script_json(
        new_html,
        "python-model",
        {"filename": "rent_vs_buy.py", "path": "rent_vs_buy.py", "source": python_source},
    )
    if py_count == 0:
        print('Warning: <script id="python-model"> tag not found in index.html to update.')
        return

    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(new_html)

    print(
        f"Successfully embedded {len(catalog)} document(s) and rent_vs_buy.py "
        f"({len(python_source)} chars) into {os.path.basename(INDEX_HTML)}."
    )


if __name__ == "__main__":
    build()
