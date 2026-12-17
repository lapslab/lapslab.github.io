"""Render lab member profiles and homepage cards from data/people.json."""
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
PEOPLE_FILE = ROOT / "data/people.json"

# Members are listed in this order on the site. Roles are matched by keyword,
# and members with the same rank keep the order they have in people.json.
ROLE_ORDER = [
    ("principal investigator", 0),
    ("postdoc", 1),
    ("research associate", 1),
    ("phd", 2),
    ("ph.d", 2),
    ("graduate", 3),
    ("master", 3),
]


# Shown until a member's own photo is added.
PLACEHOLDER_PHOTO = "laps-mark.webp"


def photo(person):
    return person.get("photo") or PLACEHOLDER_PHOTO


def role_rank(role):
    role = role.lower()
    if "undergraduate" in role:
        return 4
    for keyword, rank in ROLE_ORDER:
        if keyword in role:
            return rank
    return len(ROLE_ORDER)


def load_people():
    people = json.loads(PEOPLE_FILE.read_text())
    return sorted(people, key=lambda p: role_rank(p["role"]))


def save_people(people):
    people = sorted(people, key=lambda p: role_rank(p["role"]))
    PEOPLE_FILE.write_text(json.dumps(people, indent=2, ensure_ascii=False) + "\n")


def profile_section(person, index):
    """One member section for the People page, in the original WordPress markup."""
    classes = ["wp-block-group", "lr-section"]
    if index % 2:
        classes.append("lr-light")
    classes.append("lp-director-section")
    if index:
        classes.append("lp-member-section")
    figure_classes = "wp-block-image size-large lp-portrait"
    if person.get("square_photo"):
        figure_classes += " lp-square-portrait"
    style = f' style="{escape(person["portrait_style"])}"' if person.get("portrait_style") else ""
    bio = "".join(f"<p>{escape(paragraph)}</p>" for paragraph in person["bio"])
    interests = ""
    if person.get("interests"):
        interests = ('<div class="wp-block-group lp-interests"><p class="lr-eyebrow">Research Interests</p>'
                     + "".join(f'<p class="lp-interest">{escape(i)}</p>' for i in person["interests"])
                     + "</div>")
    links = ""
    if person.get("links"):
        links = ('<div class="wp-block-buttons">'
                 + "".join(f'<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" '
                           f'href="{escape(link["url"])}">{escape(link["label"])}</a></div>'
                           for link in person["links"])
                 + "</div>")
    return (
        f'<section id="{escape(person["slug"])}" class="{" ".join(classes)}"{style}>'
        '<div class="wp-block-group lr-wrap"><div class="wp-block-group lp-director-grid">'
        f'<div class="wp-block-group lp-director-portrait"><figure class="{figure_classes}">'
        f'<img src="{escape(photo(person))}" alt="{escape(person["photo_alt"])}"></figure></div>'
        '<div class="wp-block-group lp-director-copy">'
        f'<p class="lr-eyebrow">{escape(person["role"])}</p>'
        f'<h2 class="wp-block-heading">{escape(person["name"])}</h2>'
        f'<p class="lp-role">{escape(person["affiliation"])}</p>'
        f"{bio}{interests}{links}"
        "</div></div></div></section>"
    )


def team_card(person, index):
    """One card in the moving "Meet Our People" row on the homepage."""
    card = person["card"]
    return (
        f'<article class="wp-block-group lp-team-card {escape(card["class"])}" style="--i:{index}">'
        '<figure class="wp-block-image size-large lp-team-portrait">'
        f'<img src="{escape(photo(person))}" alt="{escape(card["alt"])}"></figure>'
        f'<h3 class="wp-block-heading lp-team-name">{escape(person["name"])}</h3>'
        f'<p class="lp-team-role">{escape(card["role"])}</p>'
        '<div class="wp-block-buttons"><div class="wp-block-button">'
        f'<a class="wp-block-button__link wp-element-button" href="/people/#{escape(person["slug"])}">'
        f'{escape(card["button"])}</a></div></div></article>'
    )
