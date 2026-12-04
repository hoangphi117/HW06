import html
import re
import subprocess
from pathlib import Path

EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def inline_md(text: str, base_dir: Path) -> str:
    tokens: list[str] = []

    def stash(html_str: str) -> str:
        idx = len(tokens)
        tokens.append(html_str)
        return f"@@MDTOK_{idx}@@"

    # Images ![alt](src)
    def repl_img(m: re.Match) -> str:
        alt = html.escape(m.group(1))
        src = m.group(2).strip()
        p = (base_dir / src).resolve()
        if p.exists():
            uri = p.as_uri()
            return stash(
                f'<div class="img-wrap"><img src="{uri}" alt="{alt}" /><div class="img-cap">{alt}</div></div>'
            )
        return stash(f"<p><em>[Image: {alt} ({html.escape(src)})]</em></p>")

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, text)

    # Inline code
    text = re.sub(
        r"`([^`]+)`",
        lambda m: stash(f"<code>{html.escape(m.group(1))}</code>"),
        text,
    )

    # Links [label](url)
    def repl_link(m: re.Match) -> str:
        lbl = m.group(1)
        url = m.group(2).strip()
        return stash(f'<a href="{html.escape(url)}">{html.escape(lbl)}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    # Autolinks <https://...>
    text = re.sub(
        r"<(https?://[^>]+)>",
        lambda m: stash(
            f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(1))}</a>'
        ),
        text,
    )

    text = html.escape(text)
    # Clean LaTeX inline symbols
    text = (
        text.replace("$\\ge 35$", "&ge; 35")
        .replace("$\\ge 12$", "&ge; 12")
        .replace("$\\ge 10$", "&ge; 10")
        .replace("$\\ge 7$", "&ge; 7")
        .replace("$\\ge 6$", "&ge; 6")
        .replace("$\\ge 5$", "&ge; 5")
        .replace("$&lt; 35$", "&lt; 35")
        .replace("$< 35$", "&lt; 35")
        .replace("$\\rightarrow$", "&rarr;")
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    text = text.replace("&lt;br&gt;", "<br/>")

    # Resolve nested tokens in reverse order (and restore any escaped inner tokens cleanly)
    for idx in reversed(range(len(tokens))):
        text = text.replace(f"@@MDTOK_{idx}@@", tokens[idx])
    return text


def md_to_html(md_text: str, title: str, base_dir: Path) -> str:
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    in_ul = False
    in_ol = False
    in_bq = False

    def close_lists():
        nonlocal in_ul, in_ol, in_bq
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False
        if in_bq:
            out.append("</blockquote>")
            in_bq = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            close_lists()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(html.escape(lines[i]))
                i += 1
            out.append("<pre><code>" + "\n".join(code_lines) + "</code></pre>")
            i += 1
            continue

        if stripped in ("---", "***", "___"):
            close_lists()
            out.append("<hr/>")
            i += 1
            continue

        m_h = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m_h:
            close_lists()
            lvl = len(m_h.group(1))
            out.append(f"<h{lvl}>{inline_md(m_h.group(2), base_dir)}</h{lvl}>")
            i += 1
            continue

        if (
            "|" in line
            and i + 1 < len(lines)
            and re.match(r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1])
        ):
            close_lists()
            hdr_cells = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            out.append("<table><thead><tr>")
            for h in hdr_cells:
                out.append(f"<th>{inline_md(h, base_dir)}</th>")
            out.append("</tr></thead><tbody>")
            while (
                i < len(lines) and "|" in lines[i] and lines[i].strip().startswith("|")
            ):
                row_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>")
                for c in row_cells:
                    out.append(f"<td>{inline_md(c, base_dir)}</td>")
                out.append("</tr>")
                i += 1
            out.append("</tbody></table>")
            continue

        if stripped.startswith(">"):
            if in_ul or in_ol:
                close_lists()
            if not in_bq:
                out.append("<blockquote>")
                in_bq = True
            inner = stripped.lstrip(">").strip()
            if inner.startswith("- "):
                out.append(
                    f"<div class='bq-li'>&bull; {inline_md(inner[2:], base_dir)}</div>"
                )
            elif inner:
                out.append(f"<p>{inline_md(inner, base_dir)}</p>")
            i += 1
            continue
        elif in_bq and not stripped:
            out.append("</blockquote>")
            in_bq = False
            i += 1
            continue

        m_ul = re.match(r"^\s*[-*]\s+(.*)$", line)
        if m_ul:
            if in_ol or in_bq:
                close_lists()
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(m_ul.group(1), base_dir)}</li>")
            i += 1
            continue

        m_ol = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if m_ol:
            if in_ul or in_bq:
                close_lists()
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(1), base_dir)}</li>")
            i += 1
            continue

        if not stripped:
            close_lists()
            i += 1
            continue

        close_lists()
        out.append(f"<p>{inline_md(stripped, base_dir)}</p>")
        i += 1

    close_lists()

    css = """
    @page { size: A4; margin: 16mm 15mm 16mm 15mm; }
    body {
      font-family: 'Segoe UI', Arial, sans-serif;
      font-size: 10.2pt;
      line-height: 1.5;
      color: #1e293b;
      max-width: 960px;
      margin: 0 auto;
    }
    h1 { color: #1e3a8a; font-size: 18pt; border-bottom: 2px solid #1e3a8a; padding-bottom: 6px; margin-top: 0; }
    h2 { color: #1d4ed8; font-size: 13.5pt; border-bottom: 1px solid #cbd5e1; padding-bottom: 3px; margin-top: 18px; page-break-after: avoid; }
    h3 { color: #0f172a; font-size: 11.2pt; margin-top: 14px; page-break-after: avoid; }
    p { margin: 6px 0; text-align: justify; }
    ul, ol { margin: 6px 0 8px 20px; padding-left: 8px; }
    li { margin-bottom: 3px; }
    code { font-family: Consolas, monospace; font-size: 9pt; background: #f1f5f9; padding: 1px 4px; border-radius: 3px; color: #0f172a; }
    pre { background: #0f172a; color: #f8fafc; padding: 10px 12px; border-radius: 6px; overflow-x: auto; font-size: 8.2pt; line-height: 1.4; page-break-inside: avoid; }
    pre code { background: transparent; color: inherit; padding: 0; }
    blockquote { border-left: 4px solid #2563eb; background: #eff6ff; margin: 10px 0; padding: 8px 12px; border-radius: 0 6px 6px 0; }
    .bq-li { margin: 2px 0 2px 10px; }
    table { width: 100%; border-collapse: collapse; margin: 10px 0 14px 0; font-size: 8.6pt; page-break-inside: auto; }
    tr { page-break-inside: avoid; }
    th, td { border: 1px solid #cbd5e1; padding: 5px 7px; text-align: left; vertical-align: top; }
    th { background: #1e3a8a; color: #ffffff; font-weight: 600; }
    tbody tr:nth-child(even) { background: #f8fafc; }
    hr { border: none; border-top: 1px solid #e2e8f0; margin: 14px 0; }
    a { color: #2563eb; text-decoration: none; word-break: break-all; }
    .img-wrap { text-align: center; margin: 12px 0; page-break-inside: avoid; }
    .img-wrap img { max-width: 100%; max-height: 440px; border: 1px solid #cbd5e1; border-radius: 6px; }
    .img-cap { font-size: 8.5pt; color: #475569; margin-top: 4px; font-style: italic; }
    """
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{css}</style></head><body>{''.join(out)}</body></html>"


def find_browser() -> str:
    for p in EDGE_PATHS:
        if Path(p).exists():
            return p
    raise FileNotFoundError("No headless Chromium/Edge browser found.")


def render_pdf(md_path: Path, pdf_path: Path) -> None:
    browser = find_browser()
    html_str = md_to_html(
        md_path.read_text(encoding="utf-8"), md_path.stem, md_path.parent
    )
    tmp_html = pdf_path.with_suffix(".tmp.html")
    tmp_html.write_text(html_str, encoding="utf-8")
    try:
        cmd = [
            browser,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={pdf_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    finally:
        if tmp_html.exists():
            tmp_html.unlink()
    print(f"Rendered {pdf_path} ({pdf_path.stat().st_size} bytes)")


if __name__ == "__main__":
    render_pdf(
        Path("reports/ai_critique_audit.md"), Path("reports/ai_critique_audit.pdf")
    )
    render_pdf(Path("reports/main_report.md"), Path("reports/main_report.pdf"))
