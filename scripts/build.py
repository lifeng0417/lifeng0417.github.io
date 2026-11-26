#!/usr/bin/env python3
"""Generate crawlable static pages from data.json, using only the standard library."""

import argparse
import datetime
import hashlib
import html
import json
from pathlib import Path
import shutil
from string import Template
from urllib.parse import urljoin, urlsplit


ROOT = Path(__file__).resolve().parents[1]


def escape(value):
    return html.escape(str(value), quote=True)


def build(output):
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    site_url = data["siteUrl"].rstrip("/") + "/"
    if urlsplit(site_url).scheme != "https" or not urlsplit(site_url).netloc:
        raise ValueError("siteUrl must be an absolute HTTPS URL")
    datetime.datetime.strptime(data["lastUpdated"], "%Y-%m-%d")
    organization = data["affiliation"].splitlines()[0].split(" · ")[0]
    page_title = "{} | {} | Academic Homepage".format(data["name"], organization)
    description = "{}, {} at {}. {}".format(
        data["name"], data["title"], organization, data["summary"]
    )
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": site_url + "#person",
        "name": data["name"],
        "jobTitle": data["title"],
        "affiliation": {
            "@type": "Organization",
            "name": data["affiliation"].splitlines()[0],
        },
        "description": data["summary"],
        "url": site_url,
        "sameAs": [link["url"] for link in data["links"]],
    }
    photo = ""
    image_meta = ""
    if data.get("photo"):
        person["image"] = urljoin(site_url, data["photo"])
        photo = '<img id="profile-photo" class="profile-photo" src="{}" alt="{} profile photo" width="220" />'.format(
            escape(data["photo"]), escape(data["name"])
        )
        image_meta = '<meta property="og:image" content="{}" />'.format(
            escape(person["image"])
        )

    values = {key: escape(data[key]) for key in (
        "name", "title", "affiliation", "summary"
    )}
    values.update(
        page_title=escape(page_title),
        description=escape(description),
        site_url=escape(site_url),
        last_updated=escape(data["lastUpdated"]),
        styles_version=hashlib.sha256((ROOT / "styles.css").read_bytes()).hexdigest()[:12],
        photo=photo,
        image_meta=image_meta,
        # Prevent a literal </script> in profile text from ending the JSON-LD block.
        structured_data=json.dumps(person, ensure_ascii=False).replace("<", "\\u003c"),
        links="\n".join(
            '<a href="{}" rel="me noopener">{}</a>'.format(
                escape(link["url"]), escape(link["label"])
            ) for link in data["links"]
        ),
        research="\n".join(
            '          <article class="timeline-item"><h3>{}</h3></article>'.format(escape(item))
            for item in data["researchExperiences"]
        ),
        publications="\n".join(
            '          <article class="publication"><p>[{}] {}</p></article>'.format(index, escape(item))
            for index, item in enumerate(data["publications"], 1)
        ),
    )
    template = Template((ROOT / "templates" / "index.html").read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(template.substitute(values), encoding="utf-8")
    (output / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: {}sitemap.xml\n".format(site_url),
        encoding="utf-8",
    )
    (output / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        '  <url><loc>{}</loc><lastmod>{}</lastmod></url>\n'
        '</urlset>\n'.format(escape(site_url), escape(data["lastUpdated"])),
        encoding="utf-8",
    )
    (output / ".nojekyll").touch()
    if output.resolve() != ROOT:
        # Keep old script/data URLs available for visitors with cached older HTML.
        files = [ROOT / name for name in ("styles.css", "data.json", "script.js")]
        files.extend(ROOT.glob("google*.html"))
        for source in files:
            shutil.copy2(str(source), str(output / source.name))
        for source in (ROOT / "assets").rglob("*"):
            if source.is_file():
                destination = output / source.relative_to(ROOT)
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(source), str(destination))
    print("Built static homepage in {}".format(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    build(parser.parse_args().output_dir)
