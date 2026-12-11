"""Copy new "Bio & Photo Submission" form responses into data/people.json.

Reads the response sheet as CSV from the SHEET_CSV_URL environment variable.
Only responses newer than the timestamp in data/form-sync.json are applied.
A response from someone already on the site updates their role, bio, links and
photo; anyone else is added as a new member. Research interests and the line
under the name are left for a reviewer to fill in. Writes a summary of the
changes to the file named by SUMMARY_FILE, if set, for the pull request.
"""
from datetime import datetime
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen
import csv
import io
import json
import os
import re
import sys

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from people import ROOT, load_people, save_people  # noqa: E402

STATE_FILE = ROOT / "data/form-sync.json"
MEDIA_DIR = ROOT / "docs/assets/media"
TIME_FORMAT = "%d/%m/%Y %H:%M:%S"  # the form records day/month/year
MAX_PHOTO_SIZE = 1600


def fetch(url):
    request = Request(url, headers={"User-Agent": "lab-website-sync"})
    with urlopen(request, timeout=60) as response:
        return response.read()


def column(row, start):
    """The value of the first column whose header starts with `start`."""
    for key, value in row.items():
        if key and key.strip().lower().startswith(start):
            return (value or "").strip()
    return ""


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def drive_file_id(url):
    parts = urlsplit(url)
    if "id" in parse_qs(parts.query):
        return parse_qs(parts.query)["id"][0]
    match = re.search(r"/d/([\w-]+)", parts.path)
    return match.group(1) if match else None


def save_photo(url, slug):
    file_id = drive_file_id(url)
    if not file_id:
        raise ValueError(f"Cannot read the photo link {url!r}")
    data = fetch(f"https://drive.google.com/uc?export=download&id={file_id}")
    image = ImageOps.exif_transpose(Image.open(BytesIO(data))).convert("RGB")
    image.thumbnail((MAX_PHOTO_SIZE, MAX_PHOTO_SIZE))
    name = f"{slug}.webp"
    image.save(MEDIA_DIR / name, quality=88)
    return name


def read_bio(text):
    """The bio as paragraphs. A bio given as a link is fetched from that link."""
    if re.fullmatch(r"https?://\S+", text):
        text = fetch(text).decode("utf-8")
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def read_links(text):
    links = []
    for url in re.findall(r"https?://[^\s,;]+", text):
        host = urlsplit(url).netloc.lower()
        if "linkedin." in host:
            label = "LinkedIn"
        elif "scholar.google." in host:
            label = "Google Scholar"
        else:
            label = "Personal Website"
        links.append({"label": label, "url": url})
    return links


def main():
    url = os.environ.get("SHEET_CSV_URL")
    if not url:
        sys.exit("Set SHEET_CSV_URL to the published CSV link of the form response sheet.")
    state = json.loads(STATE_FILE.read_text())
    last = datetime.fromisoformat(state["last_timestamp"])
    rows = list(csv.DictReader(io.StringIO(fetch(url).decode("utf-8-sig"))))

    people = load_people()
    by_slug = {p["slug"]: p for p in people}
    notes = []
    newest = last
    for row in rows:
        stamp = column(row, "timestamp")
        if not stamp:
            continue
        when = datetime.strptime(stamp, TIME_FORMAT)
        if when <= last:
            continue
        newest = max(newest, when)
        name = column(row, "full name")
        role = column(row, "role")
        slug = slugify(name)
        person = by_slug.get(slug)
        if person is None:
            first = name.split()[0]
            person = {
                "slug": slug, "name": name, "role": role,
                "affiliation": "Vanderbilt University",
                "bio": [], "interests": [], "links": [],
                "photo": "", "photo_alt": f"{name}, LAPS {role}",
                "card": {"role": role, "alt": f"{name}, {role}",
                         "button": f"Meet {first}", "class": f"lp-team-{slugify(first)}"},
            }
            people.append(person)
            by_slug[slug] = person
            notes.append(f"- **Added {name}** ({role}). Please fill in `interests` and `affiliation` in `data/people.json`.")
        else:
            notes.append(f"- **Updated {name}** ({role}).")
        person["role"] = role
        person["card"]["role"] = role
        person["photo_alt"] = f"{name}, LAPS {role}"
        person["card"]["alt"] = f"{name}, {role}"
        bio = column(row, "short bio")
        if bio:
            person["bio"] = read_bio(bio)
        links = read_links(column(row, "website"))
        if links:
            person["links"] = links
        photo = column(row, "portrait")
        if photo:
            person["photo"] = save_photo(photo, slug)

    if newest == last:
        print("No new form responses.")
        return
    save_people(people)
    state["last_timestamp"] = newest.isoformat()
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
    summary = "\n".join(notes)
    print(summary)
    if os.environ.get("SUMMARY_FILE"):
        Path(os.environ["SUMMARY_FILE"]).write_text(summary + "\n")


if __name__ == "__main__":
    main()
