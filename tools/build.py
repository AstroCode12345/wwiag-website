"""Build every page of the WWIAG draft from one shared shell.

Page text is the old site's wording (captured in _source/html/), with
only obvious typos fixed; each fix is listed in PLAN.md. The past events
archive is rendered from data/events.json (made by extract_events.py).

What the admin page will edit (events, the Planning Group) lives in
content.json. This script writes it into the pages as it stands today, and
content.js fills the same places again on every visit, so an event moves
from Upcoming to Past events by itself once its date has passed.

Run from the project folder:  python3 tools/build.py
Edit this file, not the generated index.html files.
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = "20261219a"  # bump when styles.css, content.js or app.js change
TODAY = date.today()
CONTENT = json.loads((ROOT / "content.json").read_text())

# The one email address for everything (Taymour, 2026-12-07): it replaces
# contact@, membership@, donations@, media_inquiries@ and webmaster@.
EMAIL = "wwiagweb@gmail.com"

# Trial (2026-11-29): a light cream in the soft bands instead of grey.
# Set to "" and rebuild to go back to grey. The colours are in styles.css
# under [data-accent="cream"].
ACCENT = "cream"

OLD = "https://www.wwiag.org"
# Where the new site lives. Link previews (og:image, og:url) and the
# canonical tags need full addresses. It is the Vercel address for now
# (Taymour, 2026-12-19); change it to OLD once wwiag.org points at Vercel.
SITE = "https://wwiag-website.vercel.app"
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSdOqO47p-yDfu2wRSDZSnw6XMIa7HGrY1lY-d34ZkPhdkEosg/viewform"
# Copied from the old site on 2026-12-26; vercel.json forwards its old address.
MEMBERSHIP_PDF = "/documents/WWIAG_Membership_Form.pdf"

NAV = [
    ("Programs", "/programs/"),
    ("Past events", "/events/"),
    ("History", "/history/"),
    ("Community action", "/community-action/"),
    ("Our structure", "/structure/"),
    ("News", "/news/"),
    ("Links", "/links/"),
    ("Contact", "/contact/"),
]

# Typos fixed in the archive text. Everything else is as written.
FIXES = {
    "locak high school": "local high school",
    "role of salve": "role of slave",
    "Temple Shir Tikiva": "Temple Shir Tikva",
    "The Future of Faith\"": "The Future of Faith",
    "The Agha Khan University": "The Aga Khan University",
    "Westborough ,": "Westborough,",
    "sang'shabads'": "sang 'shabads'",
    "(divine wisdom)on": "(divine wisdom) on",
    "music,rhythmic": "music, rhythmic",
    "Sharing the Success of Camp IF”": "“Sharing the Success of Camp IF”",
    "Optimal End-of-Life Care\"": "Optimal End-of-Life Care",
    "the ‘Other’ in": "the “Other” in",
    "Christianity” ,": "Christianity”,",
    "Farah Pandith ,": "Farah Pandith,",
    "Eugene Pogany ,": "Eugene Pogany,",
    "James Carroll ,": "James Carroll,",
    "Van Dusen,,": "Van Dusen,",
    "Keynote speach": "Keynote speech",
}

ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
OUT_ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5"/></svg>'


def esc(s):
    return html.escape(s, quote=True)


def smart(s):
    """Straight quotes to curly ones, the same rule as smart() in content.js.
    The old site mixed the two, sometimes inside one title."""
    s = re.sub(r'(^|[\s(\[{\u2013\u2014\u2018])"', "\\1\u201c", s)
    s = s.replace('"', "\u201d")
    s = re.sub(r"(^|[\s(\[{\u201c\u2013\u2014])'(?=[A-Za-z0-9])", "\\1\u2018", s)
    return s.replace("'", "\u2019")


INLINE_END = re.compile(r"</(a|b|i|em|strong)>", re.I)


def smart_html(page):
    """Run smart() over the text between tags, never inside a tag, a script
    or a style. A quote right after a closing link or bold tag still sees
    the letter before that tag; after any other tag it starts fresh."""
    out, prev, skip = [], " ", False
    for part in re.split(r"(<[^>]+>)", page):
        if part.startswith("<"):
            low = part.lower()
            if low.startswith(("<script", "<style")):
                skip = True
            elif low.startswith(("</script", "</style")):
                skip = False
            if not INLINE_END.fullmatch(part):
                prev = " "
            out.append(part)
            continue
        if skip or not part:
            out.append(part)
            continue
        text = part.replace("&quot;", '"').replace("&#x27;", "'").replace("&#39;", "'")
        text = smart(prev + text)[1:]
        prev = text[-1]
        out.append(text)
    return "".join(out)


def mark():
    """The group's logo mark: five figures in a circle, traced to vectors
    from their PNG by tools/logo/trace_mark.py."""
    return f'<img class="brand__mark" src="/images/logo-mark.svg?v={V}" alt="" width="46" height="44">'


# ---------------------------------------------------------------- content.json
# Same rules and markup as content.js; keep the two in step.

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def parse_date(iso):
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(iso or "").strip())
    return date(int(m[1]), int(m[2]), int(m[3])) if m else None


def long_date(d):
    return f"{DAYS[d.weekday()]}, {MONTHS[d.month - 1]} {d.day}, {d.year}"


def short_date(d):
    return f"{MONTHS[d.month - 1]} {d.day}"


def text_lines(s):
    return [l.strip() for l in str(s or "").split("\n") if l.strip()]


def safe_url(u):
    u = str(u or "").strip()
    return esc(u) if re.match(r"(https?:|mailto:)", u, re.I) else ""


def safe_img(u):
    u = str(u or "").strip()
    return esc(u) if re.match(r"https?://", u, re.I) or re.match(r"/[^/]", u) else ""


def dated_events():
    """content.json events with a date and a title, oldest first,
    split into upcoming (today or later) and past."""
    out = []
    for ev in CONTENT.get("events", []):
        d = parse_date(ev.get("date"))
        if d and ev.get("title"):
            out.append((ev, d))
    out.sort(key=lambda e: e[1])
    return [e for e in out if e[1] >= TODAY], [e for e in out if e[1] < TODAY]


def event_card(ev, d):
    flyer, signup = safe_img(ev.get("flyer")), safe_url(ev.get("signupUrl"))
    desc = "<br>".join(esc(l) for l in text_lines(ev.get("description")))
    img = (
        f'<a class="event__flyer" href="{flyer}" target="_blank" rel="noopener" aria-label="Open the flyer full size">'
        f'<img src="{flyer}" alt="{esc(ev.get("flyerAlt") or "Flyer for " + ev["title"])}" loading="lazy"></a>'
    ) if flyer else ""
    time = f'<span>{esc(ev["time"])}</span>' if ev.get("time") else ""
    place = f'<p class="event__place">{esc(ev["place"])}</p>' if ev.get("place") else ""
    desc_html = f'<p class="event__desc">{desc}</p>' if desc else ""
    btn = (
        f'<div class="btns"><a class="btn btn--solid" href="{signup}" target="_blank" rel="noopener">'
        f'{esc(ev.get("signupLabel") or "Sign up")}</a></div>'
    ) if signup else ""
    return (
        f'<article class="event{"" if flyer else " event--text"}">{img}<div class="event__body">'
        f'<p class="event__when"><span>{long_date(d)}</span>{time}</p>'
        f'<h3>{esc(ev["title"])}</h3>{place}{desc_html}{btn}</div></article>'
    )


def upcoming_html():
    """What the Upcoming Events box shows today: the events, soonest first,
    or the placeholder with the most recent program under it."""
    upcoming, past = dated_events()
    if upcoming:
        inner = "".join(event_card(ev, d) for ev, d in upcoming)
    else:
        last = ""
        if past:
            ev, d = past[-1]
            last = (
                f'<a class="event-empty__last" href="/events/#y{d.year}"><span class="tag">Most recent program</span>'
                f'<span class="event-empty__title">{esc(ev["title"])}</span>'
                f'<span class="event-empty__date">{long_date(d)}</span></a>'
            )
        inner = (
            '<div class="event-empty"><h3>No upcoming programs right now.</h3>'
            f'<p><a href="{FORM}" target="_blank" rel="noopener">Join our email list</a> to hear about the next one.</p>'
            f"{last}</div>"
        )
    return f'<div class="upcoming" data-upcoming data-form="{FORM}">{inner}</div>'


def shell(path, title, desc, body, hero=""):
    here = ' aria-current="page"'
    nav = "".join(
        f'<a href="{href}"{here if href == path else ""}>{esc(label)}</a>'
        for label, href in [("Home", "/")] + NAV
    )
    full_title = "Weston-Wayland Interfaith Action Group" if path == "/" else f"{title} | WWIAG"
    page_path = "/404.html" if path == "/404" else path
    return f"""<!doctype html>
<html lang="en"{f' data-accent="{ACCENT}"' if ACCENT else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#990033">
<link rel="canonical" href="{SITE}{page_path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Weston-Wayland Interfaith Action Group">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{page_path}">
<meta property="og:image" content="{SITE}/og-image.png?v={V}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="WWIAG: Building Community Through Understanding">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg?v={V}" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v={V}">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=Source+Sans+3:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/styles.css?v={V}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap top__in">
    <a class="brand" href="/">{mark()}<span><span class="brand__name">WWIAG</span><span class="brand__tag">Weston-Wayland Interfaith Action Group</span></span></a>
    <button class="menu-btn" type="button" aria-expanded="false">Menu</button>
    <nav class="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
{hero}
<main id="main">
{body}
</main>
<footer class="foot-site">
  <div class="wrap">
    <p class="foot-site__big">Building Community Through Understanding</p>
    <div class="foot-site__grid">
      <div>
        <h4>Write to us</h4>
        <p>WWIAG, P.O. Box 274<br>Weston, MA 02493-0274</p>
        <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </div>
      <div>
        <h4>The group</h4>
        <ul>{"".join(f'<li><a href="{h}">{esc(l)}</a></li>' for l, h in NAV[:5])}</ul>
      </div>
      <div>
        <h4>More</h4>
        <ul>{"".join(f'<li><a href="{h}">{esc(l)}</a></li>' for l, h in NAV[5:])}<li><a href="{FORM}" target="_blank" rel="noopener">Email list</a></li></ul>
      </div>
    </div>
    <div class="foot-site__legal">
      <p>The information provided in these web pages is correct to the best of our knowledge. Please send any comments/corrections to <a href="mailto:{EMAIL}">{EMAIL}</a>. All external sites will open in a new browser. The views/material presented in external sites do not necessarily represent WWIAG view and position.</p>
      <p>Copyright &copy; 2005 - <span data-this-year>{TODAY.year}</span> Weston-Wayland Interfaith Action Group. All rights reserved.</p>
    </div>
  </div>
</footer>
<script src="/content.js?v={V}"></script>
<script src="/app.js?v={V}"></script>
</body>
</html>
"""


def page_hero(eyebrow, title, lede=""):
    lede_html = f'<p class="lede">{lede}</p>' if lede else ""
    return f"""<section class="page-head">
  <div class="wrap">
    <span class="eyebrow">{esc(eyebrow)}</span>
    <h1>{title}</h1>
    {lede_html}
  </div>
</section>"""


def write(path, html_text):
    out = ROOT / path.strip("/") / "index.html" if path != "/" else ROOT / "index.html"
    if path == "/404":
        out = ROOT / "404.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(smart_html(html_text))
    print("wrote", out.relative_to(ROOT))


# ---------------------------------------------------------------- events

def load_events():
    data = json.loads((ROOT / "data" / "events.json").read_text())
    raw = json.dumps(data, ensure_ascii=False)
    for bad, good in FIXES.items():
        bad_j, good_j = bad.replace('"', '\\"'), good.replace('"', '\\"')
        if bad_j not in raw:
            print("  note: fix not needed any more:", bad)
        raw = raw.replace(bad_j, good_j)
    return json.loads(raw)


def inline(text):
    """Escape, then turn the extractor's [text](href) into links."""
    out = esc(text)
    return re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>',
        out,
    )


def unwrap(lines):
    """The old pages broke long sentences by hand with <br>. Join a line
    to the one before when it carries on in lowercase, so text reflows."""
    out = []
    for line in lines:
        if out and line[:1].islower():
            out[-1] += " " + line
        else:
            out.append(line)
    return out


def render_year(y):
    rows = []
    for it in y["items"]:
        k = it["kind"]
        if it.get("c"):
            # From content.json: plain text, marked so content.js can replace it.
            ls = "".join(f"<span>{esc(l)}</span>" for l in it["lines"])
            ls_html = f'<p class="ev__lines">{ls}</p>' if ls else ""
            rows.append(
                f'<article class="ev" data-c><div class="ev__date">{esc(it["date"])}</div>'
                f'<div><h3 class="ev__title">{esc(it["title"])}</h3>{ls_html}</div></article>'
            )
        elif k == "series":
            rows.append(f'<div class="series">{inline(it["text"])}</div>')
        elif k == "text":
            rows.append(f'<div class="ev ev--text"><p>{inline(it["text"])}</p></div>')
        elif k == "note":
            rows.append(
                f'<div class="ev ev--note"><div class="ev__date">{esc(it["date"])}</div>'
                f'<div class="ev__body">{inline(it["text"])}</div></div>'
            )
        else:
            lines = "".join(f"<span>{inline(l)}</span>" for l in unwrap(it["lines"]))
            lines_html = f'<p class="ev__lines">{lines}</p>' if lines else ""
            rows.append(
                f'<article class="ev"><div class="ev__date">{esc(it["date"])}</div>'
                f'<div><h3 class="ev__title">{inline(it["title"])}</h3>{lines_html}</div></article>'
            )
    foot = "".join(f'<p class="foot">{inline(f)}</p>' for f in y.get("footnotes", []))
    cls = "year__num is-range" if "-" in y["year"] else "year__num"
    c = " data-c" if y.get("c") else ""
    return (
        f'<section class="year" id="y{esc(y["year"])}" data-year="{esc(y["year"])}"{c}><div class="{cls}">{esc(y["year"])}</div>'
        f'<div class="items">{"".join(rows)}{foot}</div></section>'
    )


def decade_start(y):
    return 1988 if y <= 2000 else (y - 1) // 10 * 10 + 1


def decade_label(start):
    """1988 to 2000 (the old site's first archive page), then by tens.
    The decade still running is "Since 2021"."""
    end = 2000 if start == 1988 else start + 9
    return f"Since {start}" if end >= TODAY.year else f"{start} to {end}"


def build_events():
    """The archive: data/events.json, plus every content.json event whose
    date has passed (marked data-c, so content.js can redo them)."""
    data = load_events()
    base = sum(1 for d in data for y in d["years"] for it in y["items"] if it["kind"] == "event")
    decades = {int(d["decade"][:4]): {"years": list(d["years"]), "c": False} for d in data}
    _, past = dated_events()
    for ev, d in past:
        dec = decades.setdefault(decade_start(d.year), {"years": [], "c": True})
        yr = next((y for y in dec["years"] if y["year"] == str(d.year)), None)
        if yr is None:
            yr = {"year": str(d.year), "items": [], "c": True}
            dec["years"].append(yr)
        lines = text_lines(ev.get("description")) + ([ev["place"].strip()] if ev.get("place") else [])
        yr["items"].append({"kind": "event", "c": True, "date": short_date(d), "title": ev["title"], "lines": lines})
    total = base + len(past)
    end = max([2024] + [d.year for _, d in past])

    # Newest first: that is what a visitor checking "what have they done lately" wants.
    order = sorted(decades, reverse=True)
    chips = "".join(
        f'<a href="#d{s}"{" data-c" if decades[s]["c"] else ""}>{decade_label(s)}</a>' for s in order
    )
    blocks = []
    for s in order:
        dec = decades[s]
        years = sorted(dec["years"], key=lambda y: int(y["year"][:4]), reverse=True)
        n = sum(1 for y in years for it in y["items"] if it["kind"] == "event")
        blocks.append(
            f'<section class="decade" id="d{s}" data-start="{s}"{" data-c" if dec["c"] else ""}>'
            f'<h2 class="decade__title"><span>{decade_label(s)}</span> <small>{n} program{"s" if n != 1 else ""}</small></h2>'
            f'{"".join(render_year(y) for y in years)}</section>'
        )
    hero = page_hero(
        "Programs",
        f"Past Events, 1988 to <span data-archive-end>{end}</span>",
        f"<span data-archive-total>{total}</span> programs, starting with “Facing History and Ourselves” in 1988. "
        "All of our programs are free-of-charge and open to the public.",
    )
    body = f"""<nav class="decades" aria-label="Jump to a decade"><div class="wrap decades__in">{chips}</div></nav>
<div class="wrap archive" data-archive>{"".join(blocks)}</div>"""
    write("/events/", shell("/events/", "Past events", "Every WWIAG program since 1988, year by year.", body, hero))
    return base, total


# ---------------------------------------------------------------- pages

QUOTES = [
    ("The stranger who resides with you shall be to you as one of your citizens; you shall love him as yourself, for you were a stranger in the land of Egypt.",
     "Leviticus 19:34", "Leviticus"),
    ("So in everything, do to others what you would have them do to you, for this sums up the Law and the Prophets",
     "Matthew 7:12 (NIV)", "Matthew"),
    ("O humankind! We created you from male and female, and made you into nations and tribes that you might know and cherish each other.",
     "The Holy Quran 49:13", "Quran"),
    ("...The peoples of the world, of whatever race or religion, derive their inspiration from one heavenly Source, and are the subjects of one God.",
     "Gleanings from the writings of Baha’u’llah", "Baha’u’llah"),
]

def build_home(base, total):
    # All four scriptures stay on screen together, as on the original home page.
    quotes = "".join(
        f"<figure><figcaption>{esc(src)}</figcaption><blockquote>“{esc(q)}”</blockquote></figure>"
        for q, src, _ in QUOTES
    )
    hero = f"""<section class="hero">
  <div class="wrap">
    <span class="eyebrow">Weston and Wayland, Massachusetts &middot; Since 1988</span>
    <h1>Building Community <span>Through Understanding</span></h1>
    <p class="lead">The mission of the Weston-Wayland Interfaith Action Group (WWIAG) is to build community by developing a better understanding, acceptance, and appreciation of our individual, cultural, and religious differences through education, dialogue and action.</p>
    <div class="btns">
      <a class="btn btn--solid" href="{FORM}" target="_blank" rel="noopener">Join our email list</a>
      <a class="btn btn--line" href="/programs/">Our programs</a>
    </div>
  </div>
</section>
<section class="quotes" aria-label="Scripture">
  <div class="wrap quotes__grid">{quotes}</div>
</section>"""

    explore = [
        ("Programs", "/programs/", "Presentations, discussion groups, youth programs and shared experiences."),
        ("Past Events", "/events/", f'<span data-archive-total data-base="{base}">{total}</span> programs since 1988, year by year.'),
        ("History", "/history/", "Formed by a small number of Christian and Jewish residents of Weston in 1988."),
        ("Community Action", "/community-action/", "Addressing issues concerning religious diversity in our community."),
        ("Our Structure", "/structure/", "The Planning Group and its members."),
        ("News", "/news/", "News and editorials about WWIAG."),
    ]
    rows = "".join(
        f'<a class="row-link" href="{h}"><span class="row-link__t">{esc(t)}</span><span class="row-link__d">{d if "<span" in d else esc(d)}</span></a>'
        for t, h, d in explore
    )

    body = f"""<section class="section" id="upcoming">
  <div class="wrap split">
    <div class="split__head">
      <h2>Upcoming Events</h2>
      <p>Our educational events (aka our programs) and meetings are open to the community. All of our programs are free-of-charge.</p>
    </div>
    {upcoming_html()}
  </div>
</section>

<section class="signup">
  <div class="wrap signup__in">
    <div>
      <h2>Join our email list</h2>
      <p>Please input your name, email address and other important details, and we will let you know about future events and any last minute changes.</p>
    </div>
    <a class="btn btn--white" href="{FORM}" target="_blank" rel="noopener">Open the sign-up form</a>
  </div>
</section>

<section class="section section--quiet">
  <div class="wrap contact-strip">
    <div>
      <h3>Prefer the phone?</h3>
      <p>If you are more comfortable calling in your email information, please contact Laurie Kay at <a class="nowrap" href="tel:+17812359315">781-235-9315</a> or Aijaz Baloch at <a class="nowrap" href="tel:+16173889922">617-388-9922</a>.</p>
    </div>
    <div>
      <h3>By mail</h3>
      <p>For people who have no email or prefer our announcements by “snail mail,” we will plan to continue mailing a pamphlet.</p>
    </div>
    <div>
      <h3>Our brochure</h3>
      <p>To receive our brochure or join our mailing list, please write to us at <a class="mail" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div class="split__head">
      <h2>About WWIAG</h2>
      <p>WWIAG is a not-for-profit organization and is supported solely by its members and friends.</p>
    </div>
    <div class="row-links">{rows}</div>
  </div>
</section>"""
    write("/", shell("/", "Home", "The Weston-Wayland Interfaith Action Group builds community through education, dialogue and action. Free programs, open to the public.", body, hero))


def build_programs():
    kinds = [
        ("Presentations", "Our education series have included topics such as: “Life Cycles and Traditions for Christians, Jews and Muslims,” “Spirituality and Healing: Three Faith Perspectives” and comparison topics such as “Moses, Jesus and Mohammad: Messengers of God.” Speakers and programs are often followed by small-group discussion allowing us to gather and become better acquainted with our friends' and neighbors' faiths."),
        ("Discussion Groups", "Our discussions are guided by the Rules of Dialogue adapted from Leonard Swidler's “The Dialogue Decalogue.” Often, discussions focus on selected books that facilitate interfaith dialogue. Delicious refreshments always enhance our conversations!!"),
        ("Youth Programs", "Youth (mentored by WWIAG members) have presented programs such as “Sharing the Success of Camp IF” and “Interfaith Youth Speak Out,” both of which told how faith traditions help to support young men and women as they grow up and attempt to cope with today's complex and troubled world."),
        ("Shared Experiences", "Members have shared personal experiences such as hajj (i.e. the obligation to travel to Makkah at least once in one's lifetime) of a Muslim family, the founding and remarkable achievements of a group of Catholic activists named Voice of the Faithful, planning and holding a wedding (single-faith or interfaith Baha'i, Christian, Jewish and Muslim ceremonies), and an interfaith pilgrimage to Holocaust sites."),
    ]
    cards = "".join(
        f'<div class="card"><span class="num">0{i + 1}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></div>'
        for i, (t, d) in enumerate(kinds)
    )
    hero = page_hero("Programs", "Educational Events", "Our educational events (aka our programs) and meetings are open to the community. WWIAG members are invited to help plan and participate in the programs, book discussion groups, potluck dinners and the yearly retreat. The annual meeting of the membership is held in June.")
    body = f"""<section class="section" id="upcoming">
  <div class="wrap">
    <div class="section__head"><h2>Upcoming Events</h2>
    <p>All of our programs are free-of-charge and open to the public. Our programs are announced via mailed fliers, publicly-posted notices, website and e-mail announcements.</p></div>
    {upcoming_html()}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section__head"><h2>What We Do</h2><p></p></div>
    <div class="grid-2">{cards}</div>
    <div class="btns" style="margin-top:40px"><a class="btn btn--ink" href="/events/">Every program since 1988</a></div>
  </div>
</section>"""
    write("/programs/", shell("/programs/", "Programs", "WWIAG presentations, discussion groups, youth programs and shared experiences, open to the community.", body, hero))


def build_history():
    paras = [
        "A not-for-profit organization, the Weston Interfaith Action Group was formed by a small number of Christian and Jewish residents of Weston in 1988 to encourage sensitivity to the increasing diversity of the town’s population. WIAG’s leadership committee sponsored educational programs about understanding religious and cultural differences and became available to the town as an information resource. At that time our membership was composed of Christians and Jews, who belonged to local churches and temples.",
        "In 1988, our first program was “Facing History and Ourselves,” a 10-week workshop and curriculum on understanding the Holocaust. In subsequent years, we presented lectures by well-known scholars including Dr. Krister Stendahl, Rabbi Emeritus Harold Kushner, Sister Mary Boys, Dr. Diana Eck, and Dr. James Carroll. Our forums and the small group dialogues which follow speakers are facilitated by leadership members and have been a hallmark of our programs from the beginning.",
        "In the 1990s, we extended our leadership committee to include interested members of the Muslim faith, which was well-represented in Weston's population. In 1998, WIAG pioneered a five-session program, “Learning From Each Other’s Faith Stories: Building Bridges Among Christians, Jews, and Muslims.” Discussion centered on shared historical faith figures such as our patriarch, Abraham, with regard to issues of faith, revelation, prophecy, and practice.",
        "Our leadership decided, in 2000, to include Wayland in the organization's name to reflect more accurately where our members live and worship, thus including Muslim and Jewish houses of worship. By 2005, WWIAG has welcomed members of the Baha’i faith and an expanded Christian community that includes Christian Scientists and members of the Church of Jesus Christ of Latter-day Saints (i.e. Mormons).",
        "We enjoy learning together about one another’s faith traditions through educational programs that we devise, through the public programs we create, and through community action projects. All of our programs are free-of-charge and open to the public. Our programs are announced via mailed fliers, publicly-posted notices, website and e-mail announcements.",
        "Out-of-town retreats enable us to know one another better and to work continually to become a cohesive force in collaborating with a variety of community groups. We work with such groups to create awareness and sensitivity regarding differences and to promote appreciation of diversity as well as resolution of conflicts that may occur from time to time in our towns or nearby communities.",
    ]
    marks = [("1988", "Founded in Weston by Christian and Jewish residents"), ("1990s", "Muslim members join the leadership committee"), ("2000", "Wayland added to the name"), ("2005", "Baha’i, Christian Scientist and Latter-day Saint members")]
    timeline = "".join(f'<li><strong>{esc(y)}</strong><span>{esc(t)}</span></li>' for y, t in marks)
    first = ' class="first"'
    ps = "".join(f'<p{first if i == 0 else ""}>{esc(p)}</p>' for i, p in enumerate(paras))
    hero = page_hero("History", "Historical Background", "")
    body = f"""<section class="section">
  <div class="wrap mission">
    <aside>
      <ol class="milestones">{timeline}</ol>
    </aside>
    <div class="prose prose--serif">{ps}
      <p><a class="btn btn--line" href="https://pluralism.org/weston-wayland-interfaith-action-group-0" target="_blank" rel="noopener">Harvard's Pluralism Project article about WWIAG</a></p>
    </div>
  </div>
</section>"""
    write("/history/", shell("/history/", "History", "How the Weston Interfaith Action Group began in 1988 and grew into the Weston-Wayland Interfaith Action Group.", body, hero))


def build_community():
    hero = page_hero("Community Action", "WWIAG and Community Action", "At the request of local residents, WWIAG has served as a conduit for addressing issues concerning religious diversity in our community.")
    body = """<section class="section">
  <div class="wrap">
    <div class="section__head"><h2>Examples Include</h2></div>
    <div class="grid-2">
      <div class="card"><span class="num">01</span><h3>Holidays and public events</h3><p>In Weston we have helped create community discussion about concerns that could potentially arise when publicly-scheduled local or school events conflict with religious holidays and services.</p></div>
      <div class="card"><span class="num">02</span><h3>Our schools</h3><p>Our Leadership members have helped to raise awareness and sensitivity of the local school system (including superintendent, principal and teachers) to the importance of students' religious holidays.</p></div>
    </div>
    <p class="statement" style="margin-top:64px;font-size:clamp(22px,2.8vw,34px)">Our experience has proven that these responses to residents' requests have helped to foster further understanding and appreciation of <span class="hl">Weston's increasing diversity.</span></p>
  </div>
</section>"""
    write("/community-action/", shell("/community-action/", "Community action", "How WWIAG has helped Weston and Wayland address religious diversity in town and school life.", body, hero))


def build_structure():
    """The Planning Group comes from content.json, sorted A to Z by last
    name (then first), so whoever edits the list never has to order it.
    The grid fills row by row, so it reads left to right."""
    pg = CONTENT.get("planningGroup", {})
    people = [m for m in pg.get("members", []) if m.get("first") or m.get("last")]
    people.sort(key=lambda m: (str(m.get("last", "")).casefold(), str(m.get("first", "")).casefold()))

    def name(m):
        parts = [str(m.get(k) or "").strip() for k in ("title", "first", "last")]
        return " ".join(p for p in parts if p) + ("*" if m.get("honorary") else "")

    lis = "".join(f"<li>{esc(name(m))}</li>" for m in people)
    year = pg.get("year", TODAY.year)
    honorary = "" if any(m.get("honorary") for m in people) else " hidden"
    hero = page_hero("Our Structure", "Organizational Structure and The Planning Group", "Many WWIAG meetings welcome the public as educational or community programs. In addition, we depend upon our Planning Group to create smaller-scale educational programs for the Planning Group's monthly meetings.")
    body = f"""<section class="section">
  <div class="wrap">
    <div class="grid-2">
      <div class="card"><h3>How we work</h3><p>We have established a number of sub-committees (i.e. hospitality, publicity, etc.) that enable us to plan and execute our activities as efficiently as possible.</p></div>
      <div class="card"><h3>When we meet</h3><p>The Planning Group meets throughout the year for fellowship, developing programs and serve community needs. Our meetings are held on the 3rd Monday of the month and take place in members' homes or at <a href="http://stpetersweston.org/" target="_blank" rel="noopener">St. Peter's Episcopal Church</a> in Weston. For information on joining the Planning Group, please go to our <a href="/contact/">Contact page</a>.</p></div>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section__head"><h2>The following are members of the Planning Group for <span data-planning-year>{year}</span></h2></div>
    <ul class="names" data-planning>{lis}</ul>
    <p class="names__note" data-planning-honorary{honorary}>*Honorary Members</p>
    <div class="memorial">Since June 2022, we have sadly lost two of our founding members, <strong>Polly Dickson</strong> and <strong>Joyce Pastor</strong>, who played essential and inspiring roles since we began in 1988. We will forever be grateful for their service to WWIAG and their enduring friendship.</div>
  </div>
</section>"""
    write("/structure/", shell("/structure/", "Our structure", f"How WWIAG is organized, and the members of its {year} Planning Group.", body, hero))


def build_news():
    items = [
        ("“Several alumni of Camp IF gathered at the Congregational Church of Weston to talk about this summer camp for Muslims, Jewish and Christian teens. The talk was sponsored by the Weston-Wayland Interfaith Action Group...... ‘One of the things you do is confront your own biases,’ said one of the teens. ‘We all recognize that we're friends,’ said another. ‘We learn how our faiths connect to each other.’”", "Boston Globe, West edition (April 6, 2006)"),
        ("“The Weston-Wayland Interfaith Action group is .... about the sharing of customs and life cycles, and how one lives as a Jew, how one lives as a Muslim, how one lives as a Christian,” said Rabbi Neal Gold of Temple Shir Tikva, Wayland, who is looking forward to expanding the temple's interfaith activities.", "Boston Sunday Globe (Jan. 22, 2006)"),
        ("“Weddings are not just procedures and rituals that are faith-based; they are sometimes cultural and intercultural. We thought that sharing these traditions could be a metaphor for interfaith and intercultural appreciation,” said a WWIAG co-chair, in announcing presentations about weddings in the group's families.", "Wayland Town Crier (Nov. 3, 2005)"),
        ("“The Weston School Committee voted to keep graduation at Weston High School on Friday night .... The question of moving to another day of the week was instigated by the Weston-Wayland Interfaith Action Group (WWIAG) which sent a letter to the committee noting that Friday night graduation conflicts with Jewish Shabbat family observances. The matter was first discussed with WWIAG members at a School Committee meeting. The School Committee Chairwoman said the majority of responses she received on the topic were for keeping the graduation ceremony on Friday night.”", "Weston Town Crier (Dec. 23, 2004)"),
    ]
    cards = "".join(f'<figure class="card"><blockquote>{esc(q)}</blockquote><cite>{esc(c)}</cite></figure>' for q, c in items)
    hero = page_hero("News", "News and Editorials", "")
    body = f"""<section class="section">
  <div class="wrap press">
    <figure class="card card--lead">
      <span class="tag">Annual Kerwin Lecture</span>
      <h3 style="margin-top:16px">“The Reality of Islamophobia in America Today: Challenges and Opportunities”</h3>
      <p>The Weston/Wayland Interfaith Action Group held its annual Kerwin Lecture at the Josiah Smith Tavern on March 12 with Dr. Mohamed Lazzouni speaking.</p>
      <blockquote style="margin-top:18px">Lazzouni described Islamophobia “as a dread or hatred of Islam or Muslims which has existed for seven centuries in the Western world, but in the past 20 years has become more prevalent in all sections of society.” He said that education is a critical component, because when perpetrators become educated they “move mountains” to correct their errors, and when victims become educated, they find the power to forgive.</blockquote>
      <cite>Excerpts from Weston Town Crier (March 20, 2008)</cite>
    </figure>
    {cards}
  </div>
</section>"""
    write("/news/", shell("/news/", "News", "News and editorials about the Weston-Wayland Interfaith Action Group.", body, hero))


def build_links():
    worship = [("Congregational Church of Weston", "https://westonucc.org/", "westonucc.org"),
               ("First Parish Church, Weston", "http://www.firstparishweston.org/", "firstparishweston.org"),
               ("Boston Baha'i Community", "https://www.bostonbahais.org/", "bostonbahais.org"),
               ("Islamic Center of Boston, Wayland", "http://www.icbwayland.org/", "icbwayland.org"),
               ("St. Peter's Episcopal Church, Weston", "http://www.stpetersweston.org/", "stpetersweston.org"),
               ("Temple Beth-Elohim, Wellesley", "http://www.tbewellesley.org/", "tbewellesley.org"),
               ("Temple Shir Tikva, Wayland", "http://www.shirtikva.org/", "shirtikva.org"),
               ("Congregation Or Atid, Wayland", "https://www.congregationoratid.org/", "congregationoratid.org")]
    other = [("World Council of Churches", "https://www.oikoumene.org/", "oikoumene.org"),
             ("Massachusetts Council of Churches", "http://www.masscouncilofchurches.org/", "masscouncilofchurches.org"),
             ("Harvard Pluralism Project", "http://pluralism.org/", "pluralism.org"),
             ("Baha'is of the United States", "https://www.bahai.us/", "bahai.us")]

    def ul(rows):
        return '<ul class="linklist">' + "".join(
            f'<li><a href="{h}" target="_blank" rel="noopener"><span class="name">{esc(n)}</span><span class="url">{esc(u)} &#8599;</span></a></li>'
            for n, h, u in rows) + "</ul>"

    hero = page_hero("Links", "Local Area Churches And Clergy Organizations", "All external sites open in a new browser. The views/material presented in external sites do not necessarily represent WWIAG view and position.")
    body = f"""<section class="section">
  <div class="wrap">
    <div class="section__head"><h2>Local Houses of Worship</h2></div>
    <div>{ul(worship)}</div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section__head"><h2>Other Organizations</h2></div>
    <div>{ul(other)}</div>
  </div>
</section>"""
    write("/links/", shell("/links/", "Links", "Local houses of worship and interfaith organizations near Weston and Wayland.", body, hero))


def build_contact():
    hero = page_hero("Contact", "Contacts And Membership", "We welcome new members from all faiths, all cultures, and all communities. Membership is enriched through sharing traditions and developing a sense of fellowship.")
    body = f"""<section class="section">
  <div class="wrap contact-grid">
    <div class="card card--wide">
      <span class="tag">Membership</span>
      <h3 style="margin-top:14px">Becoming a member</h3>
      <p>If you wish to join WWIAG, you may download and mail the WWIAG Membership Form, or write to us and we will be glad to mail you membership brochure and application information.</p>
      <div class="btns" style="margin-top:22px"><a class="btn btn--ink" href="{MEMBERSHIP_PDF}" target="_blank" rel="noopener">WWIAG Membership Form (PDF)</a></div>
      <p style="margin-top:22px">If you have questions and want to discuss joining WWIAG, you are welcome to <a href="#write">write to us</a>.</p>
    </div>
    <div class="card">
      <span class="tag">Donations</span>
      <h3 style="margin-top:14px">Support our programs</h3>
      <p>Your donation allows WWIAG to continue to offer educational programs that can build community and enhance understanding in the MetroWest area. Whenever making a donation, please make checks payable to Weston-Wayland Interfaith Action Group. We are a not-for-profit 501 (c) 3 organization.</p>
    </div>
    <div class="card" id="write">
      <span class="tag">Address and email</span>
      <h3 style="margin-top:14px">Write to us</h3>
      <p>If you wish to contact us via U.S. mail, our address is:</p>
      <address>WWIAG, P.O. Box 274<br>Weston, MA 02493-0274</address>
      <p style="margin-top:18px">To contact us via email, please write to:</p>
      <p><a class="mail" style="font-size:20px" href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </div>
</section>"""
    write("/contact/", shell("/contact/", "Contact", "Join WWIAG, donate, or get in touch by email or U.S. mail.", body, hero))


def build_404():
    hero = page_hero("Page not found", "This page has moved", "The site has a new layout. Try one of the pages below, or start from the home page.")
    body = f"""<section class="section"><div class="wrap"><div class="btns"><a class="btn btn--ink" href="/">Home</a><a class="btn btn--line" href="/events/">Past events</a><a class="btn btn--line" href="/contact/">Contact</a></div></div></section>"""
    write("/404", shell("/404", "Page not found", "This page could not be found.", body, hero))


if __name__ == "__main__":
    base, total = build_events()
    build_home(base, total)
    build_programs()
    build_history()
    build_community()
    build_structure()
    build_news()
    build_links()
    build_contact()
    build_404()
