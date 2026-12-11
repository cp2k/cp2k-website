#!/usr/bin/env python3
"""
dokuwiki_to_astro.py — Convert DokuWiki (.txt) pages to Astro Markdown (.md).

Reads `dokuwiki/pages/` and `dokuwiki/media/`, writes the Astro content
collection to `src/content/wiki/`, and copies embedded images to `public/media/`.
Non-image attachments (PDFs, tarballs, etc.) remain linked externally under
`/_media/`.

Usage:
  ./dokuwiki_to_astro.py
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import shutil
import sys
import urllib.parse
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parent
INPUT_PAGES_DIR = REPO_ROOT / "dokuwiki" / "pages"
OUTPUT_WIKI_DIR = REPO_ROOT / "src" / "content" / "wiki"
MEDIA_DIR = REPO_ROOT / "dokuwiki" / "media"
PUBLIC_MEDIA_DIR = REPO_ROOT / "public" / "media"
SITE_DOMAIN = "cp2k.org"
MEDIA_URL_PREFIX = "/media/"
ATTACHMENTS_BASE_URL = "/_media/"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp"}

DEFAULT_SKIP_EXACT = {"sidebar", "playground:playground"}
DEFAULT_SKIP_PREFIXES = ("wiki:", "playground:")

# Map DokuWiki <code> / <file> languages to Shiki-compatible language IDs
SHIKI_LANG_MAP: Dict[str, str] = {
    "": "text",
    "text": "text",
    "txt": "text",
    "plain": "text",
    "bash": "bash",
    "sh": "bash",
    "shell": "bash",
    "console": "bash",
    "zsh": "bash",
    "csh": "bash",
    "tcsh": "bash",
    "fortran": "fortran-free-form",
    "fortran90": "fortran-free-form",
    "f90": "fortran-free-form",
    "f95": "fortran-free-form",
    "f77": "fortran-fixed-form",
    "python": "python",
    "py": "python",
    "c": "c",
    "cpp": "cpp",
    "c++": "cpp",
    "cxx": "cpp",
    "cuda": "cpp",
    "cmake": "cmake",
    "make": "makefile",
    "makefile": "makefile",
    "xml": "xml",
    "html": "html",
    "html4strict": "html",
    "html5": "html",
    "css": "css",
    "javascript": "javascript",
    "js": "javascript",
    "json": "json",
    "yaml": "yaml",
    "yml": "yaml",
    "ini": "ini",
    "diff": "diff",
    "patch": "diff",
    "perl": "perl",
    "ruby": "ruby",
    "awk": "awk",
    "sed": "bash",
    "tcl": "tcl",
    "latex": "latex",
    "tex": "latex",
    "bibtex": "bibtex",
    "sql": "sql",
    "php": "php",
    "java": "java",
    "matlab": "matlab",
    "octave": "matlab",
    "r": "r",
    "gnuplot": "gnuplot",
    "dot": "dot",
    "cp2k": "ini",
    "inp": "ini",
    "dockerfile": "dockerfile",
    "docker": "dockerfile",
    "markdown": "markdown",
    "md": "markdown",
    "rst": "rst",
    "vim": "vim",
    "lisp": "lisp",
    "elisp": "lisp",
    "bat": "bat",
    "dos": "bat",
    "powershell": "powershell",
}

ALLOWED_HTML_TAGS = {
    "sub", "sup", "u", "del", "ins", "br", "hr", "kbd", "mark", "small",
    "strong", "em", "b", "i", "s", "code", "pre", "div", "span", "p",
    "a", "img", "iframe", "table", "thead", "tbody", "tr", "th", "td",
    "ul", "ol", "li", "blockquote", "figure", "figcaption", "details", "summary",
}


def slugify_anchor(text: str) -> str:
    s = text.strip().lower()
    s = re.sub(r"[^a-z0-9_\- ]+", "", s)
    return re.sub(r"[\s_]+", "-", s).strip("-")


def clean_inline_for_title(text: str) -> str:
    s = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", text)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"\*\*|//|''|__", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return s.strip()


def format_chem(formula: str) -> str:
    """Convert <chem>H2O</chem> or <chem>Fe2+</chem> into HTML sub/sup."""
    s = formula.strip()
    s = re.sub(r"(\d*[+-])$", r"<sup>\1</sup>", s)
    s = re.sub(r"([A-Za-z\)])(\d+)", r"\1<sub>\2</sub>", s)
    return s


def extract_title(raw_text: str, page_id: str) -> Tuple[str, str]:
    """
    Extract the page title from the first DokuWiki heading.
    Promotes level-6 (====== Title ======) to frontmatter title and strips it
    from the body (so the Astro layout renders a single <h1>). Only promotes
    level-5 (===== Title =====) when it is the sole level-5 heading on the page.
    """
    lines = raw_text.splitlines()
    level5_count = sum(1 for ln in lines if re.match(r"^=====\s+.+?\s+=====\s*$", ln.strip()))

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or re.fullmatch(r"~~[A-Z0-9_ :/-]+~~", stripped):
            continue
        m = re.match(r"^(={2,6})\s*(.+?)\s*={2,6}\s*$", stripped)
        if m:
            eq_len = len(m.group(1))
            title = clean_inline_for_title(m.group(2))
            if eq_len == 6 or (eq_len == 5 and level5_count == 1):
                remaining = lines[:idx] + lines[idx + 1 :]
                return title, "\n".join(remaining)
            break
        break

    for idx, line in enumerate(lines):
        m = re.match(r"^======\s*(.+?)\s*======\s*$", line.strip())
        if m:
            title = clean_inline_for_title(m.group(1))
            remaining = lines[:idx] + lines[idx + 1 :]
            return title, "\n".join(remaining)

    leaf = page_id.split(":")[-1]
    return leaf.replace("_", " ").replace("-", " ").strip().title(), raw_text


def detect_moved_to(raw_text: str) -> Optional[str]:
    """Detect short redirect stubs pointing to manual.cp2k.org (or another external URL)."""
    if len(raw_text) > 1200:
        return None
    m = re.search(
        r"moved\s+to:?\s+(?:\[\[)?(https?://[^\s\]|<>]+)",
        raw_text,
        re.IGNORECASE,
    )
    return m.group(1).rstrip(".,)") if m else None


def make_description(markdown_body: str, title: str) -> str:
    """Derive a plain-text SEO description from the first substantive paragraph."""
    s = re.sub(r"```.*?```", " ", markdown_body, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    for line in s.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "|", ">", "-", "*", "```", "$$")):
            continue
        clean = re.sub(r"\s+", " ", line).strip()
        if len(clean) >= 25:
            return (clean[:157] + "...") if len(clean) > 160 else clean
    return title


def split_dokuwiki_table_row(row: str) -> List[str]:
    """Split a DokuWiki table row on ^ or | while ignoring delimiters inside [[...]] or {{...}}."""
    s = row.strip()
    if s and s[0] in "^|":
        s = s[1:]
    if s and s[-1] in "^|":
        s = s[:-1]

    cells: List[str] = []
    buf: List[str] = []
    bracket_depth = 0
    brace_depth = 0
    i = 0
    while i < len(s):
        ch = s[i]
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if ch == "[" and nxt == "[":
            bracket_depth += 1
            buf.append("[[")
            i += 2
            continue
        if ch == "]" and nxt == "]" and bracket_depth > 0:
            bracket_depth -= 1
            buf.append("]]")
            i += 2
            continue
        if ch == "{" and nxt == "{":
            brace_depth += 1
            buf.append("{{")
            i += 2
            continue
        if ch == "}" and nxt == "}" and brace_depth > 0:
            brace_depth -= 1
            buf.append("}}")
            i += 2
            continue
        if ch in "^|" and bracket_depth == 0 and brace_depth == 0:
            cells.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf))
    return cells


class DokuWikiToAstroConverter:
    """Converts DokuWiki markup into GitHub-Flavored Markdown suitable for Astro."""

    def __init__(
        self,
        all_pages: Optional[Set[str]] = None,
        page_titles: Optional[Dict[str, str]] = None,
        home_page_ids: Tuple[str, ...] = ("about", "start"),
        site_domain: str = "cp2k.org",
        media_url_prefix: str = "/media/",
        attachments_base_url: str = "/_media/",
        copy_all_media: bool = False,
        strip_title_h1: bool = True,
    ) -> None:
        self.all_pages: Set[str] = all_pages or set()
        self.pages_lower: Dict[str, str] = {p.lower(): p for p in self.all_pages}
        self.page_titles: Dict[str, str] = page_titles or {}
        self.home_page_ids = set(home_page_ids)
        self.site_domain = site_domain.lower().lstrip("www.")
        self.media_url_prefix = "/" + media_url_prefix.strip("/") + "/"
        self.attachments_base_url = attachments_base_url.rstrip("/") + "/"
        self.copy_all_media = copy_all_media
        self.strip_title_h1 = strip_title_h1

        self.local_media_refs: Set[str] = set()
        self.external_attachment_refs: Set[str] = set()

    def pid_to_route(self, pid: str) -> str:
        if pid in self.home_page_ids:
            return "/"
        return "/" + pid.replace(":", "/")

    def normalize_id(self, raw_id: str, current_pid: str) -> str:
        target = raw_id.strip()
        if not target:
            return current_pid
        current_ns = current_pid.rsplit(":", 1)[0] if ":" in current_pid else ""

        if target.startswith(":"):
            resolved = target.lstrip(":")
        elif target.startswith(".:"):
            rest = target[2:].lstrip(":")
            resolved = f"{current_ns}:{rest}" if current_ns else rest
        elif target.startswith("..:"):
            parts = current_ns.split(":") if current_ns else []
            while target.startswith("..:"):
                target = target[3:]
                if parts:
                    parts.pop()
            rest = target.lstrip(":")
            resolved = ":".join(parts + ([rest] if rest else []))
        elif ":" not in target:
            resolved = f"{current_ns}:{target}" if current_ns else target
        else:
            resolved = target

        return re.sub(r":+", ":", resolved).strip(":")

    def canonical_media_id(self, raw_target: str, current_pid: str) -> str:
        t = raw_target.strip()
        if t.startswith(":"):
            return re.sub(r":+", ":", t.lstrip(":")).lower()
        if ":" in t:
            return re.sub(r":+", ":", t).lower()
        ns = current_pid.rsplit(":", 1)[0] if ":" in current_pid else ""
        res = f"{ns}:{t}" if ns else t
        return re.sub(r":+", ":", res).lower()

    def media_id_to_rel_path(self, media_id: str) -> Path:
        parts = [re.sub(r"[^a-zA-Z0-9._-]+", "_", seg) for seg in media_id.split(":") if seg]
        return Path(*parts)

    def resolve_page_link(self, raw_target: str, current_pid: str) -> str:
        anchor = ""
        if "#" in raw_target:
            raw_target, frag = raw_target.split("#", 1)
            anchor = "#" + slugify_anchor(frag)

        raw_target = raw_target.strip()
        if not raw_target:
            return anchor or "#"

        cleaned = re.sub(r"\s+", "_", raw_target).strip()
        candidates: List[str] = []
        if cleaned.startswith(":"):
            candidates.append(cleaned.lstrip(":"))
        elif cleaned.startswith((".:", "..:")):
            candidates.append(self.normalize_id(cleaned, current_pid))
        else:
            if ":" in current_pid and ":" not in cleaned:
                ns = current_pid.rsplit(":", 1)[0]
                candidates.append(f"{ns}:{cleaned}")
            candidates.append(cleaned)
            if ":" in current_pid:
                ns = current_pid.rsplit(":", 1)[0]
                candidates.append(f"{ns}:{cleaned}")

        expanded: List[str] = []
        for c in candidates:
            c = re.sub(r":+", ":", c).strip(":")
            expanded.extend([c, f"{c}:start", f"{c}:index"])

        for c in expanded:
            if c in self.all_pages:
                return self.pid_to_route(c) + anchor
            if c.lower() in self.pages_lower:
                return self.pid_to_route(self.pages_lower[c.lower()]) + anchor

        return "/" + cleaned.lstrip(":").replace(":", "/").lower() + anchor

    def resolve_interwiki(self, prefix: str, target: str) -> Optional[str]:
        p = prefix.lower().strip()
        t = target.strip()
        if p == "doi":
            return f"https://doi.org/{t}"
        if p == "inp":
            if "#" in t:
                path, frag = t.split("#", 1)
                return f"https://manual.cp2k.org/trunk/CP2K_INPUT/{path}.html#{frag}"
            return f"https://manual.cp2k.org/trunk/CP2K_INPUT/{t}.html"
        if p == "src":
            return f"https://github.com/cp2k/cp2k/tree/master/{t.lstrip('/')}"
        if p == "commit":
            return f"https://github.com/cp2k/cp2k/commit/{t}"
        if p in ("wp", "w"):
            return f"https://en.wikipedia.org/wiki/{urllib.parse.quote(t.replace(' ', '_'))}"
        if p == "doku":
            return f"https://www.dokuwiki.org/{t}"
        if p == "pdf":
            return t
        if p == "this":
            return "/" + t.lstrip("/")
        return None

    def convert_media_tag(self, inner: str, current_pid: str, inside_link: bool = False) -> str:
        raw = inner.strip()
        if "|" in raw:
            head, caption = raw.split("|", 1)
            caption = caption.strip()
        else:
            head, caption = raw, ""
        head = head.strip()

        # YouTube embed: {{youtube>VIDEO_ID?start=732}}
        yt = re.match(r"^youtube>([A-Za-z0-9_-]+)(?:\?(.+))?$", head, re.I)
        if yt:
            vid, params = yt.group(1), yt.group(2) or ""
            src = f"https://www.youtube-nocookie.com/embed/{vid}" + (f"?{params}" if params else "")
            return (
                '\n<div class="video-embed">\n'
                f'  <iframe src="{src}" title="Embedded Video" '
                'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
                'allowfullscreen loading="lazy"></iframe>\n'
                "</div>\n"
            )

        target, query = head.split("?", 1) if "?" in head else (head, "")
        target = target.strip()

        width_attr = ""
        size_m = re.search(r"(?:^|&)(\d+)(?:x(\d+))?(?:&|$)", query)
        if size_m:
            w = int(size_m.group(1))
            if 16 <= w <= 1600:
                width_attr = f' width="{w}"'

        # Self-domain /_media/ URL -> treat as local DokuWiki media ID
        if self.site_domain and re.match(r"^https?://", target, re.I):
            self_m = re.match(
                rf"^https?://(?:www\.)?{re.escape(self.site_domain)}/_media/(.+)$",
                target,
                re.I,
            )
            if self_m:
                target = ":" + urllib.parse.unquote(self_m.group(1)).strip("/").replace("/", ":")

        # External media URL
        if re.match(r"^https?://", target, re.I):
            ext = os.path.splitext(urllib.parse.urlparse(target).path)[1].lower()
            alt = caption or os.path.basename(urllib.parse.urlparse(target).path)
            if ext in IMAGE_EXTS:
                if width_attr and not inside_link:
                    return f'<img src="{target}" alt="{html.escape(alt)}"{width_attr} loading="lazy" />'
                return f"![{alt}]({target})"
            return f"[{alt or target}]({target})"

        media_id = self.canonical_media_id(target, current_pid)
        ext = os.path.splitext(media_id)[1].lower()
        filename = media_id.split(":")[-1]
        alt = caption or filename

        if ext in IMAGE_EXTS or self.copy_all_media:
            self.local_media_refs.add(media_id)
            local_url = self.media_url_prefix + self.media_id_to_rel_path(media_id).as_posix()
            if ext in IMAGE_EXTS:
                if width_attr and not inside_link:
                    return f'<img src="{local_url}" alt="{html.escape(alt)}"{width_attr} loading="lazy" />'
                return f"![{alt}]({local_url})"
            return f"[{alt}]({local_url})"

        # Non-image attachment (PDF, tar.gz, zip, etc.)
        self.external_attachment_refs.add(media_id)
        att_url = self.attachments_base_url + urllib.parse.quote(media_id, safe=":")
        return f"[{alt}]({att_url})"

    def convert_link(self, inner: str, current_pid: str) -> str:
        if "|" in inner:
            target, label = inner.split("|", 1)
            target, label = target.strip(), label.strip()
        else:
            target, label = inner.strip(), ""

        if "{{" in label and "}}" in label:
            label = re.sub(
                r"\{\{([^}]+)\}\}",
                lambda m: self.convert_media_tag(m.group(1), current_pid, inside_link=True),
                label,
            )

        # External URLs (with optional self-domain internal link rewriting)
        if re.match(r"^(https?://|ftp://|mailto:)", target, re.I):
            if self.site_domain:
                self_m = re.match(
                    rf"^https?://(?:www\.)?{re.escape(self.site_domain)}/([^?#]+)(#.*)?$",
                    target,
                    re.I,
                )
                if self_m:
                    path_part = self_m.group(1).strip("/")
                    frag = self_m.group(2) or ""
                    if path_part and not path_part.startswith(("_media", "static", "doku.php", "lib/", "feed.php")):
                        cand = path_part.replace("/", ":")
                        if cand in self.all_pages or cand.lower() in self.pages_lower:
                            canon = self.pages_lower.get(cand.lower(), cand)
                            return f"[{label or target}]({self.pid_to_route(canon)}{frag})"
            return f"[{label or target.replace('mailto:', '')}]({target})"

        # Interwiki links
        if ">" in target:
            prefix, rest = target.split(">", 1)
            if re.fullmatch(r"[a-zA-Z0-9_-]+", prefix.strip()):
                resolved = self.resolve_interwiki(prefix, rest)
                if resolved:
                    return f"[{label or rest.strip()}]({resolved})"

        # Bare email address
        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", target):
            return f"[{label or target}](mailto:{target})"

        # Internal wiki link
        href = self.resolve_page_link(target, current_pid)
        if not label:
            key = target.split("#")[0].lstrip(":").lower()
            if key in self.pages_lower:
                label = self.page_titles.get(self.pages_lower[key], target)
            else:
                label = target.split(":")[-1].replace("_", " ")
        return f"[{label}]({href})"

    def expand_nspages(self, attrs: str, current_pid: str) -> str:
        m = re.match(r"^\s*([a-zA-Z0-9_:-]+)", attrs.strip())
        ns = m.group(1).strip(":") if m else current_pid
        prefix = ns + ":"
        children = sorted(p for p in self.all_pages if p.startswith(prefix) and p != ns)
        if not children:
            return ""
        return "\n".join(
            f"- [{self.page_titles.get(c, c.split(':')[-1])}]({self.pid_to_route(c)})"
            for c in children
        )

    def convert_inline(self, text: str, current_pid: str) -> str:
        placeholders: List[str] = []

        def stash(val: str) -> str:
            idx = len(placeholders)
            placeholders.append(val)
            return f"@@PH_{idx}@@"

        text = re.sub(
            r"<nowiki>(.*?)</nowiki>",
            lambda m: stash(html.escape(m.group(1))),
            text,
            flags=re.S | re.I,
        )
        text = re.sub(
            r"%%(.*?)%%",
            lambda m: stash(html.escape(m.group(1))),
            text,
            flags=re.S,
        )
        text = re.sub(
            r"''(.+?)''",
            lambda m: stash("`" + m.group(1).replace("`", "\\`") + "`"),
            text,
        )
        text = re.sub(
            r"<chem>(.*?)</chem>",
            lambda m: stash(format_chem(m.group(1))),
            text,
            flags=re.I,
        )
        text = re.sub(
            r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)\$",
            lambda m: stash(m.group(0)),
            text,
        )
        text = re.sub(
            r"\[\[([^\[\]]+(?:\{\{[^}]+\}\}[^\[\]]*)*)\]\]",
            lambda m: stash(self.convert_link(m.group(1), current_pid)),
            text,
        )
        text = re.sub(
            r"\{\{([^}]+)\}\}",
            lambda m: stash(self.convert_media_tag(m.group(1), current_pid)),
            text,
        )
        text = re.sub(
            r"(https?://[^\s<>)\]]+)",
            lambda m: stash(f"<{m.group(1)}>"),
            text,
        )

        # Inline DokuWiki formatting
        text = re.sub(r"(?<!:)//([^/\n][^/\n]*?)//", r"*\1*", text)
        text = re.sub(r"__([^_\n]+?)__", r"<u>\1</u>", text)
        text = re.sub(r"<del>(.*?)</del>", r"~~\1~~", text, flags=re.I)
        text = re.sub(r"\\\\(?:\s+|$)", "<br />\n", text)
        text = re.sub(r"\(\(([^()]+)\)\)", r" *(\1)*", text)

        def escape_unknown_tag(m: re.Match) -> str:
            return m.group(0) if m.group(1).lower() in ALLOWED_HTML_TAGS else html.escape(m.group(0))

        text = re.sub(r"</?([a-zA-Z][a-zA-Z0-9_-]*)(?:\s[^>]*)?/?>", escape_unknown_tag, text)

        # Restore in reverse order to support nested tokens (e.g., ''%%--%%flag'')
        for idx in range(len(placeholders) - 1, -1, -1):
            text = text.replace(f"@@PH_{idx}@@", placeholders[idx])
        return text

    def convert_table_block(self, lines: List[str], current_pid: str) -> str:
        rows: List[Tuple[bool, List[str]]] = []
        for line in lines:
            s = line.strip()
            is_header = s.startswith("^")
            cells = split_dokuwiki_table_row(s)
            if cells:
                converted = [
                    self.convert_inline(c.strip(), current_pid).replace("|", "\\|").replace("\n", " ")
                    for c in cells
                ]
                rows.append((is_header, converted))
        if not rows:
            return ""

        ncols = max(len(r[1]) for r in rows)
        norm = [(h, c + [""] * (ncols - len(c))) for h, c in rows]

        out: List[str] = []
        if norm[0][0]:
            out.append("| " + " | ".join(norm[0][1]) + " |")
            out.append("| " + " | ".join(["---"] * ncols) + " |")
            start = 1
        else:
            out.append("| " + " | ".join([""] * ncols) + " |")
            out.append("| " + " | ".join(["---"] * ncols) + " |")
            start = 0

        for is_hdr, cells in norm[start:]:
            if is_hdr:
                cells = [f"**{c}**" if c and not c.startswith("**") else c for c in cells]
            out.append("| " + " | ".join(cells) + " |")
        return "\n".join(out)

    def convert_lines(self, lines: List[str], current_pid: str) -> str:
        out: List[str] = []
        i, n = 0, len(lines)

        while i < n:
            line = lines[i]
            stripped = line.strip()

            if re.fullmatch(r"@@BLOCK_\d+@@", stripped):
                out.extend(["", stripped, ""])
                i += 1
                continue

            if re.fullmatch(r"-{4,}", stripped):
                out.extend(["", "---", ""])
                i += 1
                continue

            hm = re.match(r"^(={2,6})\s*(.+?)\s*={2,6}\s*$", stripped)
            if hm:
                eq_count = len(hm.group(1))
                min_level = 2 if self.strip_title_h1 else 1
                md_level = max(min_level, min(6, 7 - eq_count))
                heading_text = self.convert_inline(hm.group(2).strip(), current_pid)
                out.extend(["", f"{'#' * md_level} {heading_text}", ""])
                i += 1
                continue

            if stripped.startswith(("^", "|")) and (
                stripped.endswith(("^", "|")) or stripped.count("|") + stripped.count("^") >= 2
            ):
                tbl_lines: List[str] = []
                while i < n and lines[i].strip().startswith(("^", "|")):
                    tbl_lines.append(lines[i])
                    i += 1
                out.extend(["", self.convert_table_block(tbl_lines, current_pid), ""])
                continue

            lm = re.match(r"^( {2,})([*-])\s+(.*)$", line)
            if lm:
                depth = max(0, (len(lm.group(1)) - 2) // 2)
                bullet = "1." if lm.group(2) == "-" else "-"
                content = self.convert_inline(lm.group(3), current_pid)
                out.append(f"{'  ' * depth}{bullet} {content}")
                i += 1
                continue

            if stripped.startswith(">"):
                qm = re.match(r"^(>+)\s?(.*)$", stripped)
                if qm:
                    out.append(f"{'>' * len(qm.group(1))} {self.convert_inline(qm.group(2), current_pid)}")
                    i += 1
                    continue

            out.append("" if not stripped else self.convert_inline(line.rstrip(), current_pid))
            i += 1

        return "\n".join(out)

    def convert(self, raw_text: str, page_id: str) -> Dict[str, object]:
        """Convert raw DokuWiki markup and return frontmatter fields + Markdown body."""
        hide_toc = bool(re.search(r"~~NOTOC~~", raw_text))
        moved_to = detect_moved_to(raw_text)

        text = re.sub(r"~~(?:NOTOC|NOCACHE|REFNOTES|CACHE)[^~]*~~", "", raw_text)
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        title, body_src = extract_title(text, page_id)
        if not self.strip_title_h1:
            body_src = text

        blocks: List[str] = []

        def stash_block(md_block: str) -> str:
            idx = len(blocks)
            blocks.append(md_block)
            return f"\n\n@@BLOCK_{idx}@@\n\n"

        # <code> / <file>
        def repl_code(m: re.Match) -> str:
            attr = (m.group(2) or "").strip()
            body = m.group(3)
            if body.startswith("\n"):
                body = body[1:]
            if body.endswith("\n"):
                body = body[:-1]
            parts = attr.split(None, 1) if attr else []
            raw_lang = parts[0].lower() if parts and parts[0] != "-" else ""
            filename = parts[1].strip() if len(parts) > 1 else ""
            lang = SHIKI_LANG_MAP.get(raw_lang, "text")
            fence = "````" if "```" in body else "```"
            prefix = f"**`{filename}`**\n\n" if filename else ""
            return stash_block(f"{prefix}{fence}{lang}\n{body}\n{fence}")

        body_src = re.sub(r"<(code|file)(?:\s+([^>]*))?>(.*?)</\1>", repl_code, body_src, flags=re.S | re.I)

        # <graphviz>
        body_src = re.sub(
            r"<graphviz[^>]*>(.*?)</graphviz>",
            lambda m: stash_block(f"```dot\n{m.group(1).strip()}\n```"),
            body_src,
            flags=re.S | re.I,
        )

        # <nspages>
        body_src = re.sub(
            r"<nspages\s+([^>]+)/?>",
            lambda m: stash_block(self.expand_nspages(m.group(1), page_id)),
            body_src,
            flags=re.I,
        )

        # Display LaTeX math
        body_src = re.sub(
            r"\$\$(.*?)\$\$",
            lambda m: stash_block(f"$$\n{m.group(1).strip()}\n$$"),
            body_src,
            flags=re.S,
        )
        body_src = re.sub(
            r"\\\[(.*?)\\\]",
            lambda m: stash_block(f"$$\n{m.group(1).strip()}\n$$"),
            body_src,
            flags=re.S,
        )
        body_src = re.sub(
            r"\\begin\{(equation\*?|align\*?|eqnarray\*?)\}(.*?)\\end\{\1\}",
            lambda m: stash_block(
                f"$$\n\\begin{{{m.group(1)}}}\n{m.group(2).strip()}\n\\end{{{m.group(1)}}}\n$$"
            ),
            body_src,
            flags=re.S,
        )

        # <note>
        def repl_note(m: re.Match) -> str:
            kind_raw = (m.group(1) or "").strip().lower()
            inner_md = self.convert_lines(m.group(2).strip().splitlines(), page_id)
            if "tip" in kind_raw:
                kind, label = "tip", "Tip"
            elif "warn" in kind_raw:
                kind, label = "warning", "Warning"
            elif "import" in kind_raw:
                kind, label = "important", "Important"
            else:
                kind, label = "info", "Note"
            return stash_block(
                f'<div class="callout callout-{kind}">\n'
                f'<span class="callout-label">{label}</span>\n\n'
                f"{inner_md}\n\n"
                "</div>"
            )

        body_src = re.sub(r"<note(?:\s+([^>]*))?>(.*?)</note>", repl_note, body_src, flags=re.S | re.I)

        # <WRAP>
        body_src = re.sub(
            r"<wrap[^>]*>(.*?)</wrap>",
            lambda m: stash_block(
                f'<div class="callout callout-info">\n\n'
                f"{self.convert_lines(m.group(1).strip().splitlines(), page_id)}\n\n"
                "</div>"
            ),
            body_src,
            flags=re.S | re.I,
        )

        # Strip DokuWiki block comments /* ... */ & double-brace typos
        body_src = re.sub(r"(?m)^\s*/\*.*?\*/\s*$", "", body_src, flags=re.S)
        body_src = re.sub(r"\{\{\s*:?\s*\{\{", "{{", body_src)

        md = self.convert_lines(body_src.splitlines(), page_id)

        for _ in range(3):
            changed = False
            for idx, blk in enumerate(blocks):
                token = f"@@BLOCK_{idx}@@"
                if token in md:
                    md = md.replace(token, blk)
                    changed = True
            if not changed:
                break

        md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
        return {
            "title": title,
            "description": make_description(md, title),
            "dokuwikiId": page_id,
            "section": page_id.split(":")[0] if ":" in page_id else "root",
            "movedTo": moved_to,
            "hideToc": hide_toc,
            "body": md,
        }


def discover_local_pages(input_dir: Path, skip_exact: Set[str], skip_prefixes: Tuple[str, ...]) -> Dict[str, Path]:
    """
    Walk a DokuWiki `data/pages/` directory tree (or flat `__`-separated export dir)
    and return a mapping of canonical DokuWiki page_id -> source .txt Path.
    """
    pages: Dict[str, Path] = {}
    for txt_path in sorted(input_dir.rglob("*.txt")):
        rel = txt_path.relative_to(input_dir)
        no_ext = rel.with_suffix("")
        if len(no_ext.parts) == 1 and "__" in no_ext.parts[0]:
            pid = no_ext.parts[0].replace("__", ":")
        else:
            pid = ":".join(no_ext.parts)
        if pid in skip_exact or any(pid.startswith(pref) for pref in skip_prefixes):
            continue
        pages[pid] = txt_path
    return pages


def build_frontmatter(
    meta: Dict[str, object],
    is_index: bool,
    last_modified: Optional[str],
) -> str:
    def y(val: object) -> str:
        return json.dumps(val, ensure_ascii=False)

    lines = ["---"]
    lines.append(f"title: {y(meta['title'])}")
    lines.append(f"description: {y(meta['description'])}")
    lines.append(f"dokuwikiId: {y(meta['dokuwikiId'])}")
    lines.append(f"section: {y(meta['section'])}")
    if meta.get("movedTo"):
        lines.append(f"movedTo: {y(meta['movedTo'])}")
    if meta.get("hideToc"):
        lines.append("hideToc: true")
    if is_index:
        lines.append("isIndex: true")
    if last_modified:
        lines.append(f"lastModified: {y(last_modified)}")
    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def copy_local_media(
    media_refs: Set[str],
    media_dir: Path,
    public_media_dir: Path,
    converter: DokuWikiToAstroConverter,
) -> Tuple[int, List[str]]:
    copied = 0
    missing: List[str] = []
    for media_id in sorted(media_refs):
        src_rel = Path(*media_id.split(":"))
        src_file = media_dir / src_rel
        if not src_file.exists():
            missing.append(media_id)
            continue
        dest_file = public_media_dir / converter.media_id_to_rel_path(media_id)
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dest_file)
        copied += 1
    return copied, missing


def main() -> None:
    if not INPUT_PAGES_DIR.exists():
        print(f"Error: input path does not exist: {INPUT_PAGES_DIR}", file=sys.stderr)
        sys.exit(1)

    page_files = discover_local_pages(INPUT_PAGES_DIR, DEFAULT_SKIP_EXACT, DEFAULT_SKIP_PREFIXES)
    if not page_files:
        print(f"No .txt DokuWiki pages found in {INPUT_PAGES_DIR}", file=sys.stderr)
        sys.exit(1)

    raw_texts = {pid: p.read_text(encoding="utf-8", errors="replace") for pid, p in page_files.items()}
    page_titles = {pid: extract_title(txt, pid)[0] for pid, txt in raw_texts.items()}

    # Identify pages that also serve as parent namespaces -> write as <dir>/index.md
    parent_namespaces: Set[str] = set()
    for pid in page_files:
        parts = pid.split(":")
        for k in range(1, len(parts)):
            parent_namespaces.add(":".join(parts[:k]))

    known_pages = set(page_files.keys())
    redirects_file = REPO_ROOT / "src" / "redirects.json"
    if redirects_file.exists():
        for route in json.loads(redirects_file.read_text(encoding="utf-8")):
            known_pages.add(route.strip("/").replace("/", ":"))

    conv = DokuWikiToAstroConverter(
        all_pages=known_pages,
        page_titles=page_titles,
        site_domain=SITE_DOMAIN,
        media_url_prefix=MEDIA_URL_PREFIX,
        attachments_base_url=ATTACHMENTS_BASE_URL,
        copy_all_media=False,
        strip_title_h1=True,
    )

    if OUTPUT_WIKI_DIR.exists():
        shutil.rmtree(OUTPUT_WIKI_DIR)
    OUTPUT_WIKI_DIR.mkdir(parents=True, exist_ok=True)
    converted_count = 0

    for pid, src_file in sorted(page_files.items()):
        meta = conv.convert(raw_texts[pid], pid)
        is_index = pid in parent_namespaces
        parts = pid.split(":")

        if is_index:
            dest_file = OUTPUT_WIKI_DIR.joinpath(*parts) / "index.md"
        else:
            dest_file = OUTPUT_WIKI_DIR.joinpath(*parts[:-1]) / f"{parts[-1]}.md"

        mtime = dt.datetime.fromtimestamp(src_file.stat().st_mtime, tz=dt.timezone.utc).date().isoformat()
        fm = build_frontmatter(
            meta,
            is_index=is_index,
            last_modified=mtime,
        )
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        dest_file.write_text(fm + str(meta["body"]), encoding="utf-8")
        converted_count += 1

    print(f"Converted {converted_count} DokuWiki pages -> {OUTPUT_WIKI_DIR}")
    print(f"  Local media references: {len(conv.local_media_refs)}")
    print(f"  External attachment references: {len(conv.external_attachment_refs)}")

    if MEDIA_DIR.exists():
        copied, missing = copy_local_media(conv.local_media_refs, MEDIA_DIR, PUBLIC_MEDIA_DIR, conv)
        print(f"  Copied {copied} media files -> {PUBLIC_MEDIA_DIR} (missing: {len(missing)})")
        if missing:
            for mid in missing:
                print(f"    missing: {mid.replace(':', '/')}")


if __name__ == "__main__":
    main()
