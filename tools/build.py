"""Build every page of the WWIAG draft from one shared shell.

Page text is the old site's wording (captured in _source/html/), with
only obvious typos fixed; each fix is listed in PLAN.md. The past events
archive is rendered from data/events.json (made by extract_events.py).

Run from the project folder:  python3 tools/build.py
Edit this file, not the generated index.html files.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = "20261129l"  # bump when styles.css or app.js change

# Trial (2026-11-29): a light cream in the soft bands instead of grey.
# Set to "" and rebuild to go back to grey. The colours are in styles.css
# under [data-accent="cream"].
ACCENT = "cream"

OLD = "https://www.wwiag.org"
# Where the new site will live. Link previews (og:image, og:url) need full
# addresses, so change this if the site is served from somewhere else.
SITE = "https://www.wwiag.org"
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSdOqO47p-yDfu2wRSDZSnw6XMIa7HGrY1lY-d34ZkPhdkEosg/viewform"
POSTER = OLD + "/include/WinterPotluckdinner.png"
MEMBERSHIP_PDF = OLD + "/include/WWIAG_Membership_Form.pdf"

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
}

ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
OUT_ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5"/></svg>'


def esc(s):
    return html.escape(s, quote=True)


def mark(size=34):
    """An eight-point star: two squares, one turned 45 degrees."""
    return (
        f'<svg class="brand__mark" viewBox="0 0 40 40" width="{size}" height="{size}" fill="none" '
        'stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
        '<rect x="9" y="9" width="22" height="22" rx="1.5"/>'
        '<rect x="9" y="9" width="22" height="22" rx="1.5" transform="rotate(45 20 20)"/>'
        '<circle cx="20" cy="20" r="4.2"/></svg>'
    )


def rosette():
    """A thin-line compass rose, echoing the emblem on the group's flyers."""
    parts = ['<svg viewBox="-100 -100 200 200" fill="none" stroke="currentColor" stroke-width=".35" aria-hidden="true">']
    for r in (98, 82, 60, 36, 14):
        parts.append(f'<circle r="{r}"/>')
    for k in range(32):
        parts.append(f'<line x1="0" y1="-14" x2="0" y2="-98" transform="rotate({k * 11.25})"/>')
    for a in (0, 22.5, 45, 67.5):
        parts.append(f'<rect x="-58" y="-58" width="116" height="116" transform="rotate({a})"/>')
    parts.append("</svg>")
    return "".join(parts)


def shell(path, title, desc, body, hero=""):
    here = ' aria-current="page"'
    nav = "".join(
        f'<a href="{href}"{here if href == path else ""}>{esc(label)}</a>'
        for label, href in NAV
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
        <p><a href="mailto:contact@wwiag.org">contact@wwiag.org</a></p>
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
      <p>The information provided in these web pages is correct to the best of our knowledge. Please send any comments/corrections to <a href="mailto:webmaster@wwiag.org">webmaster@wwiag.org</a>. All external sites will open in a new browser. The views/material presented in external sites do not necessarily represent WWIAG view and position.</p>
      <p>Copyright &copy; 2005 - 2024 Weston-Wayland Interfaith Action Group. All rights reserved.</p>
    </div>
  </div>
</footer>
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
    out.write_text(html_text)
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
        if k == "series":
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
    return (
        f'<section class="year"><div class="{cls}">{esc(y["year"])}</div>'
        f'<div class="items">{"".join(rows)}{foot}</div></section>'
    )


def build_events():
    data = load_events()
    total = sum(1 for d in data for y in d["years"] for it in y["items"] if it["kind"] == "event")
    # Newest first: that is what a visitor checking "what have they done lately" wants.
    decades = list(reversed(data))
    chips = "".join(f'<a href="#d{d["decade"][:4]}">{esc(d["decade"])}</a>' for d in decades)
    blocks = []
    for d in decades:
        n = sum(1 for y in d["years"] for it in y["items"] if it["kind"] == "event")
        years = "".join(render_year(y) for y in reversed(d["years"]))
        blocks.append(
            f'<section class="decade" id="d{d["decade"][:4]}">'
            f'<h2 class="decade__title">{esc(d["decade"])} <small>{n} program{"s" if n != 1 else ""}</small></h2>'
            f"{years}</section>"
        )
    hero = page_hero(
        "Programs",
        "Past Events, 1988 to 2024",
        f"{total} programs, from “Facing History and Ourselves” in 1988 to the 2024 youth panel. "
        "All of our programs are free-of-charge and open to the public.",
    )
    body = f"""<nav class="decades" aria-label="Jump to a decade"><div class="wrap decades__in">{chips}</div></nav>
<div class="wrap" style="padding-bottom:56px">{"".join(blocks)}</div>"""
    write("/events/", shell("/events/", "Past events", "Every WWIAG program since 1988, year by year.", body, hero))
    return total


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

# The only event on the old site is this flyer, and its date has passed,
# so it is shown as the most recent program, not as upcoming.
UPCOMING = f"""<article class="recent">
  <a class="recent__img" href="{POSTER}" target="_blank" rel="noopener" aria-label="Open the flyer full size"><img src="{POSTER}" alt="Flyer for the Winter Potluck Dinner and Interfaith Concert" width="516" height="647" loading="lazy"></a>
  <div class="recent__body">
    <span class="tag">Most recent program</span>
    <h3>Winter Potluck Dinner &amp; Interfaith Concert</h3>
    <p class="recent__when">Sunday Feb. 23rd, 5:30 PM</p>
    <p>The Church of Jesus Christ of Latter-day Saints, 150 Brown St., Weston, MA</p>
    <p>Vegetarian dishes only please: salads, entrees, desserts. Jewish - Christian - Muslim - Baha’i music, and more.</p>
    <p class="recent__next">We plan to use email to announce future events. <a href="{FORM}" target="_blank" rel="noopener">Join our email list</a></p>
  </div>
</article>"""


def build_home(total):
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
        ("Past Events", "/events/", f"{total} programs since 1988, year by year."),
        ("History", "/history/", "Formed by a small number of Christian and Jewish residents of Weston in 1988."),
        ("Community Action", "/community-action/", "Addressing issues concerning religious diversity in our community."),
        ("Our Structure", "/structure/", "The Planning Group and its members."),
        ("News", "/news/", "News and editorials about WWIAG."),
    ]
    rows = "".join(
        f'<a class="row-link" href="{h}"><span class="row-link__t">{esc(t)}</span><span class="row-link__d">{esc(d)}</span></a>'
        for t, h, d in explore
    )

    body = f"""<section class="section" id="upcoming">
  <div class="wrap split">
    <div class="split__head">
      <h2>Events</h2>
      <p>Our educational events (aka our programs) and meetings are open to the community. All of our programs are free-of-charge.</p>
    </div>
    {UPCOMING}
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
      <p>To receive our brochure or join our mailing list, please contact Rukhsana Ahmed at <a href="mailto:Rukhsadiq@hotmail.com">Rukhsadiq@hotmail.com</a>.</p>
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
        ("Presentations", "Our education series have included topics such as: ‘Life Cycles and Traditions for Christians, Jews and Muslims,’ ‘Spirituality and Healing: Three Faith Perspectives’ and comparison topics such as ‘Moses, Jesus and Mohammad: Messengers of God.’ Speakers and programs are often followed by small-group discussion allowing us to gather and become better acquainted with our friends' and neighbors' faiths."),
        ("Discussion Groups", "Our discussions are guided by the Rules of Dialogue adapted from Leonard Swidler's ‘The Dialogue Decalogue.’ Often, discussions focus on selected books that facilitate interfaith dialogue. Delicious refreshments always enhance our conversations!!"),
        ("Youth Programs", "Youth (mentored by WWIAG members) have presented programs such as ‘Sharing the Success of Camp IF’ and ‘Interfaith Youth Speak Out’, both of which told how faith traditions help to support young men and women as they grow up and attempt to cope with today's complex and troubled world."),
        ("Shared Experiences", "Members have shared personal experiences such as hajj (i.e. the obligation to travel to Makkah at least once in one's lifetime) of a Muslim family, the founding and remarkable achievements of a group of Catholic activists named Voice of the Faithful, planning and holding a wedding (single-faith or interfaith Baha'i, Christian, Jewish and Muslim ceremonies), and an interfaith pilgrimage to Holocaust sites."),
    ]
    cards = "".join(
        f'<div class="card"><span class="num">0{i + 1}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></div>'
        for i, (t, d) in enumerate(kinds)
    )
    hero = page_hero("Programs", "Educational Events", "Our educational events (aka our programs) and meetings are open to the community. WWIAG members are invited to help plan and participate in the programs, book discussion groups, potluck dinners and the yearly retreat. The annual meeting of the membership is held in June.")
    body = f"""<section class="section" id="upcoming">
  <div class="wrap">
    <div class="section__head"><h2>Events</h2>
    <p>All of our programs are free-of-charge and open to the public. Our programs are announced via mailed fliers, publicly-posted notices, website and e-mail announcements.</p></div>
    {UPCOMING}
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
        "In the 1990's, we extended our leadership committee to include interested members of the Muslim faith, which was well-represented in Weston's population. In 1998, WIAG pioneered a five-session program, “Learning From Each Other’s Faith Stories: Building Bridges Among Christians, Jews, and Muslims.” Discussion centered on shared historical faith figures such as our patriarch, Abraham, with regard to issues of faith, revelation, prophecy, and practice.",
        "Our leadership decided, in 2000, to include Wayland in the organization's name to reflect more accurately where our members live and worship, thus including Muslim and Jewish houses of worship. By 2005, WWIAG has welcomed members of the Baha’i faith and an expanded Christian community that includes Christian Scientists and members of the Church of Jesus Christ of Latter-day Saints (i.e. Mormons).",
        "We enjoy learning together about one another’s faith traditions through educational programs that we devise, through the public programs we create, and through community action projects. All of our programs are free-of-charge and open to the public. Our programs are announced via mailed fliers, publicly-posted notices, website and e-mail announcements.",
        "Out-of-town “retreats” enable us to know one another better and to work continually to become a cohesive force in collaborating with a variety of community groups. We work with such groups to create awareness and sensitivity regarding differences and to promote appreciation of diversity as well as resolution of conflicts that may occur from time to time in our towns or nearby communities.",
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
    names = ["Rukhsana Ahmed", "Pamela Banks", "Judy Campos", "Barbara Holtz", "Laurie Kay", "Asma Khan",
             "Rebecca Lloyd", "Rev. Philip J. Mayher*", "Farhana Mirza", "Farooq Mirza", "Cathy Nicholson", "Frances Pollitt",
             "Asif Razvi", "Tahera Razvi", "Zachary Roe", "Shirley Small-Rougeau", "Janot Mendler de Suarez", "Raphael (Rob) Woods"]
    lis = "".join(f"<li>{esc(n)}</li>" for n in names)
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
    <div class="section__head"><h2>The following are members of the Planning Group for 2025</h2><p>*Honorary Members</p></div>
    <ul class="names">{lis}</ul>
    <div class="memorial">Since June 2022, we have sadly lost two of our founding members, <strong>Polly Dickson</strong> and <strong>Joyce Pastor</strong>, who played essential and inspiring roles since we began in 1988. We will forever be grateful for their service to WWIAG and their enduring friendship.</div>
  </div>
</section>"""
    write("/structure/", shell("/structure/", "Our structure", "How WWIAG is organized, and the members of its 2025 Planning Group.", body, hero))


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
               ("Temple Beth-Elohim, Wellesley", "http://www.tbewellesley.org/", "TBEwellesley.org"),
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
      <p>If you have questions and want to discuss joining WWIAG, you are welcome to write to us at <a class="mail" href="mailto:contact@wwiag.org">contact@wwiag.org</a></p>
      <p>If you wish to join WWIAG, you may download and mail the WWIAG Membership Form or call us and we will be glad to mail you membership brochure and application information. Or you may send email to <a class="mail" href="mailto:membership@wwiag.org">membership@wwiag.org</a>.</p>
      <div class="btns" style="margin-top:22px"><a class="btn btn--ink" href="{MEMBERSHIP_PDF}" target="_blank" rel="noopener">WWIAG Membership Form (PDF)</a></div>
      <p style="font-size:15px;margin-top:20px">If you wish to un-subscribe from our membership list, kindly send email to <a class="mail" href="mailto:membership@wwiag.org">membership@wwiag.org</a></p>
    </div>
    <div class="card">
      <span class="tag">Donations</span>
      <h3 style="margin-top:14px">Support our programs</h3>
      <p>Your donation allows WWIAG to continue to offer educational programs that can build community and enhance understanding in the MetroWest area. Whenever making a donation, please make checks payable to Weston-Wayland Interfaith Action Group. We are a not-for-profit 501 (c) 3 organization. Please email your inquiries and suggestions to <a class="mail" href="mailto:donations@wwiag.org">donations@wwiag.org</a>.</p>
    </div>
    <div class="card">
      <span class="tag">Address</span>
      <h3 style="margin-top:14px">By U.S. mail</h3>
      <p>If you wish to contact us via “U.S. mail”, our address is:</p>
      <address>WWIAG, P.O. Box 274<br>Weston, MA 02493-0274</address>
    </div>
    <div class="card">
      <span class="tag">Email</span>
      <h3 style="margin-top:14px">Write to us</h3>
      <p>To contact us via email, please write to:</p>
      <p><a class="mail" style="font-size:20px" href="mailto:contact@wwiag.org">contact@wwiag.org</a></p>
    </div>
    <div class="card">
      <span class="tag">Public relations</span>
      <h3 style="margin-top:14px">Media</h3>
      <p>Members of the news media may contact us by writing to:</p>
      <p><a class="mail" style="font-size:20px" href="mailto:media_inquiries@wwiag.org">media_inquiries@wwiag.org</a></p>
    </div>
  </div>
</section>"""
    write("/contact/", shell("/contact/", "Contact", "Join WWIAG, donate, or get in touch by email or U.S. mail.", body, hero))


def build_404():
    hero = page_hero("Page not found", "This page has moved", "The site has a new layout. Try one of the pages below, or start from the home page.")
    body = f"""<section class="section"><div class="wrap"><div class="btns"><a class="btn btn--ink" href="/">Home</a><a class="btn btn--line" href="/events/">Past events</a><a class="btn btn--line" href="/contact/">Contact</a></div></div></section>"""
    write("/404", shell("/404", "Page not found", "This page could not be found.", body, hero))


if __name__ == "__main__":
    total = build_events()
    build_home(total)
    build_programs()
    build_history()
    build_community()
    build_structure()
    build_news()
    build_links()
    build_contact()
    build_404()
