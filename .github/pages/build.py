"""Build the GitHub Pages site from the tracked documentation."""

import csv
import os
import re
import shutil
import subprocess
from collections import defaultdict
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import quote, unquote, urlsplit

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
SITE = Path("site")
REPO = "https://github.com/avwohl/uc80"
PROGRAMS = Path("docs/test_programs.md")
MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])

TOPICS = {
    "Compiler and language": """
        compiler_options calling_convention configurable_int_sizes types_and_conversions
        ANSI_C_COMPLIANCE FLOAT_STATUS implementation_plan compile_time debug_info_g
        inline_assembly optnone volatile shared_ast z88dk_um80_syntax_spec""",
    "Libraries and hardware": """
        libraries cpm_library console_output exit_and_files libc_c_sources libm libm_vm
        printf scanf rom rom_hardware rom_interop rom_target romrun images neogeo_driver""",
    "Tests and benchmarks": """
        test_programs corpus adoption benchmarks benchmarks_speed compiler_survey early_unix
        bench_harness bench_big_games bench_games_curses bench_games_stdio
        benchmark_behavior benchmark_proposal benchmark_recheck corpus_changes
        corpus_peers corpus_trials speed_review peer_diagnosis peer_gaps peer_improvements
        peer_passes codegen_gap size_analysis_0053_0456""",
    "Optimization policy and reviews": """
        optimization_policy optimization_switches optimization_survey optimization_followup
        optimization_next optimization_plan cumulative preset_retention reconsider
        retention_0106 retention_1000""",
}


def topic(path):
    if path.parent.name == "early_unix":
        return "Early Unix reports"
    if path.stem.endswith("_results"):
        return "Measurement tables"
    for name, files in TOPICS.items():
        if path.stem in files.split():
            return name
    return "Optimization techniques"


def template(name, **values):
    return Template((HERE / name).read_text()).substitute(values)


def output(path):
    return SITE / path.relative_to("docs").with_suffix(".html")


def write_page(dest, title, body):
    root = "../" * len(dest.parent.relative_to(SITE).parts)
    page = template("layout.html", root=root, title=escape(title), body=body)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page)


def build_index(titles):
    sections = {name: [] for name in TOPICS}
    for path, title in titles.items():
        href = quote(str(output(path).relative_to(SITE)))
        sections.setdefault(topic(path), []).append(
            f'<li><a href="{href}">{escape(title)}<small>{escape(str(path.relative_to("docs")))}</small></a></li>'
        )
    groups = []
    for heading, links in sections.items():
        groups.append(f"<section><h2>{heading}</h2><ul>{''.join(links)}</ul></section>")
    return template("index.html", count=len(titles), groups="\n".join(groups))


def program_rows(doc):
    """Read the same source links and descriptions that GitHub displays."""
    sections = doc.select("h2")
    nav = doc.select_one("#sources").find_next("table")
    for summary, section in zip(nav.select("tbody tr"), sections[1:], strict=True):
        source, count, group, _ = (cell.get_text() for cell in summary.select("td"))
        entries = section.find_next("table").select("tbody tr")
        if source != section.get_text() or int(count) != len(entries):
            raise ValueError(f"Incorrect section or count for {source}")
        for i, entry in enumerate(entries):
            key, link, description = entry.select("td")
            url = link.a["href"]
            parsed = urlsplit(url)
            owner, repo, blob, revision, path = (
                unquote(parsed.path).lstrip("/").split("/", 4)
            )
            if (
                parsed.netloc != "github.com"
                or parsed.scheme != "https"
                or blob != "blob"
                or not re.fullmatch("[a-f0-9]{40}", revision)
                or Path(path).name != Path(link.a.get_text()).name
                or not description.get_text()
            ):
                raise ValueError(f"Invalid entry for {key.get_text()}")
            yield (
                section["id"] if i == 0 else "",
                {
                    "test_id": key.get_text(),
                    "source": source,
                    "repository": f"{owner}/{repo}",
                    "filename": Path(path).name,
                    "source_url": url,
                    "description": description.get_text(),
                    "repository_path": path,
                    "test_file": key.get_text() + ".c",
                    "group": group,
                },
            )


def build_programs(doc):
    anchors, records = zip(*program_rows(doc))
    if len(records) != 1000 or len({r["test_id"] for r in records}) != 1000:
        raise ValueError("Expected 1,000 distinct test IDs")
    with (SITE / "test_programs.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    rows = []
    for anchor, record in zip(anchors, records):
        r = {k: escape(v) for k, v in record.items()}
        section = f' id="{anchor}"' if anchor else ""
        rows.append(
            f'<tr{section} data-group="{r["group"]}">'
            f"<td><code>{r['test_id']}</code></td>"
            f"<td>{r['source']}<small>{r['repository']}</small></td>"
            f'<td><a href="{r["source_url"]}" title="{r["repository_path"]}" '
            f'target="_blank" rel="noopener">{r["filename"]}</a></td>'
            f"<td>{r['description']}</td></tr>"
        )
    intro = "".join(
        str(p) for p in doc.select_one("#sources").find_previous_siblings("p")[::-1]
    )
    return template("programs.html", rows="\n".join(rows), intro=intro)


def rewrite_links(doc, path, pages, fragments):
    for link in doc.select("a[href]"):
        url = urlsplit(link["href"])
        if url.netloc or url.scheme:
            continue
        target = (
            Path(os.path.normpath(path.parent / unquote(url.path)))
            if url.path
            else path
        )
        if target in pages:
            href = (
                os.path.relpath(output(target), output(path).parent) if url.path else ""
            )
            if url.fragment:
                fragments.append((path, target, unquote(url.fragment)))
        else:
            if not target.exists() or ".." in target.parts or target.is_absolute():
                raise ValueError(f"{path} links to missing file {target}")
            view = "tree" if target.is_dir() else "blob"
            href = f"{REPO}/{view}/main/{quote(str(target))}"
        link["href"] = href + ("#" + url.fragment if url.fragment else "")


def build_article(doc, path):
    index = os.path.relpath(SITE / "index.html", output(path).parent)
    links = "".join(
        f'<a href="#{h["id"]}">{escape(h.get_text())}</a>' for h in doc.select("h2")
    )
    for table in doc.select("table"):
        table.wrap(doc.new_tag("div", attrs={"class": "scroll"}))
    return (
        f'<div class="reading"><aside><a href="{index}">'
        f'← All documents</a><nav aria-label="On this page">{links}</nav>'
        f'<a href="{REPO}/blob/main/{quote(str(path))}">Markdown on GitHub ↗</a></aside>'
        f"<article>{doc}</article></div>"
    )


def main():
    SITE.mkdir(exist_ok=True)
    for name in ("site.css", "index.js", "programs.js"):
        shutil.copyfile(HERE / name, SITE / name)
    pages = {
        Path(p)
        for p in subprocess.check_output(
            ["git", "ls-files", "docs/*.md"], text=True
        ).splitlines()
    }
    titles, ids, fragments = {}, defaultdict(set), []
    for path in sorted(pages):
        doc = BeautifulSoup(MARKDOWN.render(path.read_text()), "html.parser")
        titles[path] = doc.h1.get_text()
        for heading in doc.select("h1,h2,h3,h4,h5,h6"):
            slug = re.sub(r"[^\w -]", "", heading.get_text().lower()).replace(" ", "-")
            name, n = slug, 0
            while name in ids[path]:
                n += 1
                name = f"{slug}-{n}"
            heading["id"] = name
            ids[path].add(name)
        rewrite_links(doc, path, pages, fragments)
        body = build_programs(doc) if path == PROGRAMS else build_article(doc, path)
        write_page(output(path), titles[path], body)
    if PROGRAMS not in pages:
        raise ValueError(f"Missing program index {PROGRAMS}")
    for path, target, fragment in fragments:
        if fragment not in ids[target]:
            raise ValueError(f"Missing section from {path} to {target}#{fragment}")
    write_page(SITE / "index.html", "Documentation", build_index(titles))
    print(
        f"Built {len(pages)} documents in {SITE}. Checked {len(fragments)} section links."
    )


if __name__ == "__main__":
    main()
