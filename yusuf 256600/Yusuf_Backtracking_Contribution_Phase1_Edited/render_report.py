"""Render the Yusuf contribution Markdown report to HTML, DOCX, and PDF."""
from __future__ import annotations
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
lines = (ROOT / "Yusuf_Backtracking_Report.md").read_text(encoding="utf-8").splitlines()
out: list[str] = []
paragraph: list[str] = []
def inline(text: str) -> str:
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    return text
def flush() -> None:
    if paragraph:
        out.append("<p>" + inline(" ".join(paragraph)) + "</p>")
        paragraph.clear()
i = 0
while i < len(lines):
    line = lines[i]
    if line.startswith("```"):
        flush(); i += 1; code = []
        while i < len(lines) and not lines[i].startswith("```"):
            code.append(escape(lines[i])); i += 1
        out.append("<pre><code>" + "\n".join(code) + "</code></pre>"); i += 1; continue
    if line.startswith("|"):
        flush(); rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells): rows.append(cells)
            i += 1
        if rows:
            out.append("<table><thead><tr>" + "".join("<th>" + inline(c) + "</th>" for c in rows[0]) + "</tr></thead><tbody>")
            for row in rows[1:]: out.append("<tr>" + "".join("<td>" + inline(c) + "</td>" for c in row) + "</tr>")
            out.append("</tbody></table>")
        continue
    if line.startswith("#"):
        flush(); level = len(line) - len(line.lstrip("#")); out.append(f"<h{level}>{inline(line[level:].strip())}</h{level}>"); i += 1; continue
    if re.match(r"^\d+\. ", line):
        flush(); out.append('<p class="numbered">' + inline(line) + "</p>"); i += 1; continue
    if not line.strip(): flush(); i += 1; continue
    paragraph.append(line.strip()); i += 1
flush()
css = """@page{size:A4;margin:14mm;}body{font-family:Arial,sans-serif;font-size:9.5pt;line-height:1.2;color:#202124;}h1{font-size:21pt;color:#17365d;}h2{font-size:14pt;color:#17365d;margin:14pt 0 6pt;page-break-after:avoid;}h3{font-size:11pt;color:#24476b;margin:10pt 0 5pt;page-break-after:avoid;}p{margin:3pt 0 5pt;text-align:justify;}p.numbered{margin-left:14pt;text-align:left;}table{border-collapse:collapse;width:100%;font-size:8pt;margin:5pt 0 7pt;page-break-inside:avoid;}th{background:#d9eaf7;text-align:left;}th,td{border:0.5pt solid #9ba9b5;padding:3pt;vertical-align:top;}pre{white-space:pre-wrap;background:#f2f4f7;padding:7pt;font-family:Consolas,monospace;font-size:8.5pt;}code{font-family:Consolas,monospace;background:#f2f4f7;}"""
(ROOT / "Yusuf_Backtracking_Report.html").write_text("<!doctype html><html><head><meta charset='utf-8'><style>" + css + "</style></head><body>" + "".join(out) + "</body></html>", encoding="utf-8")
