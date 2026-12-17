#!/usr/bin/env python3
"""
Generates public/agenda.ics from the agenda items in public/index.html.

Run this after adding/removing agenda items in index.html, before
committing, so the subscribable calendar feed (public/agenda.ics) stays
in sync with what's shown on the page:

    python3 scripts/generate_ics.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "public" / "index.html"
OUTPUT_ICS = ROOT / "public" / "agenda.ics"

ITEM_RE = re.compile(
    r'class="agenda-item"\s+data-date="[^"]*"\s+data-ics-date="(\d{8})"\s+data-ics-label="([^"]*)"'
)

LOCATION = r"GJV Zolder\, De Vinkenhof\, Achterzeeweg 1\, 2201 EM Noordwijk"
DESCRIPTION = "Bijbelkring onder leiding van dominee Axel Wicke."


def build_event(ics_date: str) -> str:
    return "\r\n".join([
        "BEGIN:VEVENT",
        f"UID:{ics_date}-bijbelbabbel@bijbelbabbel.nl",
        f"DTSTART:{ics_date}T173000Z",
        f"DTEND:{ics_date}T193000Z",
        "SUMMARY:Bijbelbabbel",
        f"DESCRIPTION:{DESCRIPTION}",
        f"LOCATION:{LOCATION}",
        "END:VEVENT",
    ])


def main() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    matches = ITEM_RE.findall(html)
    if not matches:
        raise SystemExit("No agenda items found in index.html — aborting.")

    events = [build_event(ics_date) for ics_date, _label in matches]

    calendar = "\r\n".join([
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Bijbelbabbel Noordwijk//NL",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:Bijbelbabbel Noordwijk",
        "X-WR-TIMEZONE:Europe/Amsterdam",
        "X-PUBLISHED-TTL:PT24H",
        *events,
        "END:VCALENDAR",
    ]) + "\r\n"

    OUTPUT_ICS.write_text(calendar, encoding="utf-8")
    print(f"Wrote {OUTPUT_ICS.relative_to(ROOT)} with {len(events)} events.")


if __name__ == "__main__":
    main()
