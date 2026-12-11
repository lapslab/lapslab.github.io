"""Build the GitHub Pages version from the preserved WordPress page blocks."""
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
from lxml import etree, html
from people import load_people, profile_section, team_card

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs"
PAGES = {"home": "Home", "projects": "Research", "people": "People", "news": "News", "contact": "Contact"}
MEDIA = json.loads((ROOT / "wordpress/media-map.json").read_text())

RESEARCH_ART = {
    "adaptive-learning": "adaptive-learning.webp",
    "student-persistence": "student-persistence.webp",
    "higher-education": "higher-education-pathways.webp",
}

def add_people(main, slug):
    """Insert the member profiles or homepage cards generated from data/people.json."""
    people = load_people()
    if slug == "people":
        placeholder = main.xpath('.//*[@id="lab-members"]')[0]
        parent = placeholder.getparent()
        position = parent.index(placeholder)
        parent.remove(placeholder)
        for i, person in enumerate(people):
            parent.insert(position + i, html.fragment_fromstring(profile_section(person, i)))
    else:
        marquee = main.xpath('.//div[contains(@class,"lp-team-marquee")]')[0]
        marquee.set("style", f"--n:{len(people)}")
        for i, person in enumerate(people):
            marquee.append(html.fragment_fromstring(team_card(person, i)))

def build(slug, label):
    prefix = "./" if slug == "home" else "../"
    content = html.fromstring((ROOT / f"wordpress/pages/{slug}.html").read_text())
    main = content if content.tag == "main" else content.xpath(".//main")[0]
    for comment in main.xpath(".//comment()"):
        comment.drop_tree()
    if slug in ("people", "home"):
        add_people(main, slug)
    for a in main.xpath(".//a[starts-with(@href,'/')]"):
        a.set("href", prefix + a.get("href").lstrip("/"))
    for img in main.xpath(".//img[@src]"):
        original = img.get("src")
        filename = unquote(urlsplit(original).path.rsplit("/", 1)[-1])
        name = MEDIA.get(filename, filename)
        if not (DEST / "assets/media" / name).is_file():
            raise FileNotFoundError(f"Missing website image: {name}")
        img.set("src", prefix + "assets/media/" + name)
        img.set("decoding", "async")
    if slug == "people":
        for figure in main.xpath('.//figure[contains(concat(" ", @class, " "), " lp-portrait ")]'):
            picture = figure.find("img")
            if picture is not None:
                frame = etree.Element("span", attrib={"class": "portrait-frame"})
                image_path = Path(picture.get("src"))
                credit_name = image_path.stem + "-credit.txt"
                if (DEST / "assets/media" / credit_name).is_file():
                    frame.tag = "a"
                    frame.set("href", prefix + "assets/media/" + credit_name)
                    frame.set("aria-label", "Image attribution: " + picture.get("alt", "portrait"))
                figure.replace(picture, frame)
                frame.append(picture)
    if slug == "home":
        hero = main.xpath("./section")[0]
        slides = hero.xpath(".//*[contains(concat(' ',@class,' '),' lr-carousel-panel ')]")
        assert len(slides) == 3
        for child in list(hero):
            hero.remove(child)
        hero.set("aria-label", "Discover LAPS Lab")
        for i, slide in enumerate(slides):
            hero.append(slide)
            if i:
                slide.set("hidden", "")
        controls = html.fragment_fromstring('<div class="slide-controls"><button type="button" aria-label="Previous slide">‹</button><button type="button" aria-label="Next slide">›</button></div>')
        for i in range(len(slides)):
            etree.SubElement(controls, "button", type="button", attrib={"class":"slide-dot","aria-label":f"Show slide {i+1}","aria-current":str(i==0).lower()})
        hero.append(controls)
    if slug == "projects":
        for row in main.xpath('.//section[contains(@class,"lr-research-row")]'):
            topic = row.get("id")
            art = RESEARCH_ART[topic]
            img = etree.Element("img", src=prefix + "assets/media/" + art, alt="",
                                loading="lazy", decoding="async", attrib={"class": "research-art"})
            row.insert(0, img)
    if slug == "contact":
        contact = main.xpath('.//div[contains(@class,"lr-contact-status")]')
        if contact:
            link = etree.SubElement(contact[0], "a", href=prefix + "people/#conrad-borchers")
            link.text = "Meet the Principal Investigator"
    for node in main.iter():
        for attr in list(node.attrib):
            if attr.startswith("data-wp-"):
                del node.attrib[attr]
    nav = []
    for key, title in PAGES.items():
        path = prefix if key == "home" else prefix + key + "/"
        active = ' aria-current="page"' if key == slug else ""
        nav.append(f'<a href="{path}"{active}>{title}</a>')
    options = [
        ("font", "Aa", "Dyslexia font", "Read with OpenDyslexic."),
        ("contrast", "◐", "High contrast", "Use stronger text and borders."),
        ("dim", "☼", "Lower brightness", "Soften the screen."),
        ("soft", "◒", "Warm background", "Use warmer reading surfaces."),
        ("size", "A+", "Larger text", "Increase reading size."),
        ("space", "↔", "Text spacing", "Add space between letters and words."),
        ("motion", "≈", "Reduce motion", "Stop automatic movement."),
    ]
    settings = "".join(
        f'<label><span class="option-icon" aria-hidden="true">{icon}</span>'
        f'<span><b>{title}</b><small>{description}</small></span>'
        f'<input type="checkbox" data-option="{key}"></label>'
        for key, icon, title, description in options
    )
    markup = html.tostring(main,encoding="unicode",method="html",with_tail=False)
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(label)} | LAPS Lab</title><link rel="icon" href="{prefix}assets/media/laps-mark.webp">
<link rel="stylesheet" href="{prefix}assets/wordpress-base.css"><link rel="stylesheet" href="{prefix}assets/site.css"><script defer src="{prefix}assets/site.js"></script></head>
<body class="page-{slug}"><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="header-inner"><a href="{prefix}" aria-label="LAPS Lab home"><img src="{prefix}assets/media/laps-wordmark.webp" width="479" height="115" alt="LAPS Lab · Learning, AI &amp; Pathway Systems"></a><nav aria-label="Main menu">{''.join(nav)}</nav></div></header>
{markup}
<footer class="site-footer"><div class="footer-inner">
<img src="{prefix}assets/media/laps-mark.webp" alt="" width="36" height="36">
<p><strong>LAPS Lab</strong><span>Learning, AI &amp; Pathway Systems</span></p>
</div></footer>
<details class="access"><summary aria-label="Accessibility settings"><svg aria-hidden="true" viewBox="0 0 24 24" width="25" height="25" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="4" r="1.6" fill="currentColor"></circle><path d="M3 8l9 2 9-2M12 10v5m0-1-5 8m5-8 5 8"></path></svg></summary><div class="access-panel"><strong>Accessibility</strong>{settings}<button type="button" id="reset-options">Reset settings</button></div></details>
</body></html>'''
    directory = DEST if slug == "home" else DEST / slug
    directory.mkdir(exist_ok=True,parents=True)
    (directory/"index.html").write_text(page+"\n")

if __name__ == "__main__":
    for slug,label in PAGES.items(): build(slug,label)
