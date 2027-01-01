"""Kahaani Kinara: love stories, shayari and picture cards.

Run:   pip install streamlit
       streamlit run stories_app.py

Edit your name and writing in PART 1. Everything else can stay as it is.
"""
import html
import math
import sqlite3
from datetime import date
from pathlib import Path

import streamlit as st

# ═════════════════════ PART 1 : YOUR CONTENT ═════════════════════
SITE = "Kahaani Kinara"
TAGLINE = "Dil ki baatein, apne alfaaz mein."
EMAIL = "avinashsharma.official3@gmail.com"

# section: "hindi", "short", "english" or "shayari". Newest first.
STORIES = [
    {"id": "last-local", "section": "hindi", "title": "Aakhri local", "date": "2027-01-01",
     "body": "Raat ki aakhri local mein woh roz saamne waali seat par baithti thi.\n\n"
             "Teen mahine tak humne sirf khidki share ki. Ek din woh nahi aayi, aur mujhe pata chala "
             "ki safar lamba kise kehte hain.\n\nAgle hafte usne poocha, 'Meri seat rakhi thi?' Maine haan kaha."},
    {"id": "blue-cup", "section": "short", "title": "Neela cup", "date": "2026-12-30",
     "body": "Ghar mein do cup the. Neela uska tha.\n\nWoh shehar badal gayi, cup yahin reh gaya. "
             "Aaj uska message aaya: 'Chai banana, main raaste mein hoon.'"},
    {"id": "borrowed-umbrella", "section": "english", "title": "The borrowed umbrella", "date": "2026-12-28",
     "body": "She lent me an umbrella outside the library and refused to give her name.\n\n"
             "I carried it for nine rainy days. On the tenth she tapped my shoulder and said it looked "
             "better on me, but she would like to share it."},
    {"id": "khamoshi", "section": "shayari", "title": "Khamoshi", "date": "2026-12-27",
     "body": "Tum bole nahi, maine poocha nahi,\nphir bhi baat poori ho gayi.\n"
             "Ek nazar ka hisaab rakha tha,\numr saari usi mein kho gayi."},
    {"id": "intezaar", "section": "shayari", "title": "Intezaar", "date": "2026-12-26",
     "body": "Darwaza khula rakhte hain hum aaj bhi,\nhawa aati hai toh naam tera lagta hai."},
]

# words shown on the picture cards, and their two colours
CARDS = [
    ("Thoda sa intezaar", "#6d2e46", "#d98f89"),
    ("Baarish aur tum", "#1f3a5f", "#78a6c8"),
    ("Khud se mohabbat", "#3f5e4b", "#c9b458"),
]

SECTIONS = {"home": "Home", "hindi": "Hindi", "short": "Short", "english": "English",
            "shayari": "Shayari", "cards": "Picture cards", "submit": "Submit"}
PER_PAGE = 4

# ═════════════════════ PART 2 : STORAGE ═════════════════════
DB = Path(__file__).parent / "stories.db"


def run(sql: str, values: tuple = ()) -> list:
    db = sqlite3.connect(DB, timeout=10)
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS submissions (id INTEGER PRIMARY KEY, name TEXT,"
                       " section TEXT, title TEXT, body TEXT, day TEXT, approved INTEGER DEFAULT 0)")
            db.execute("CREATE TABLE IF NOT EXISTS comments (story TEXT, name TEXT, message TEXT)")
            return db.execute(sql, values).fetchall()
    finally:
        db.close()


def all_stories() -> list:
    rows = run("SELECT id, section, title, day, body, name FROM submissions WHERE approved = 1 ORDER BY id DESC")
    sent = [{"id": f"user-{i}", "section": s, "title": t, "date": d, "body": b, "by": n}
            for i, s, t, d, b, n in rows]
    return sent + STORIES


# ═════════════════════ PART 3 : DESIGN AND ANIMATION ═════════════════════
BASE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:wght@500;700&display=swap');
.stApp { background: #fbf5ee; color: #33222b; }
header[data-testid="stHeader"] { background: transparent; }
.stApp h1, .stApp h2, .stApp h3 { font-family: 'Lora', Georgia, serif; color: #5b2140; }
.stApp p, .stApp label { color: #33222b; }
.banner { text-align: center; padding: 22px 10px; border-bottom: 3px double #b76e79; margin-bottom: 14px; }
.banner b { font: 700 clamp(2rem, 7vw, 3.2rem) 'Lora', Georgia, serif; color: #5b2140; }
.banner div { color: #8a5a6b; font-style: italic; }
.stApp button, .stApp a[data-testid] { background: #fffaf5; color: #5b2140; border: 1px solid #c9959d; }
.stApp button p { color: inherit; }
.stApp button[kind^="primary"] { background: #5b2140; color: #fff; }
.stApp input, .stApp textarea { background: #fff !important; color: #33222b !important; }
[class*="st-key-story-"], [class*="st-key-pic-"] { background: #fffdf9; border-radius: 6px 22px 6px 22px; }
.poem { white-space: pre-wrap; font: 500 1.15rem/1.8 'Lora', Georgia, serif; }

/* round animation switch, top left */
.st-key-anim { position: fixed; top: 10px; left: 10px; z-index: 1000001; width: auto; }
.st-key-anim button { width: 42px; height: 42px; min-height: 42px; border-radius: 50%; padding: 0;
                      box-shadow: 0 3px 10px rgba(91,33,64,.25); }
</style>
"""

# Only reactions to the visitor: pointing, leaving, pressing and typing. Nothing moves by itself.
MOTION = """
<style>
.stApp button, .stApp input, .stApp textarea, [class*="st-key-story-"], [class*="st-key-pic-"],
.banner b { transition: transform .35s ease, box-shadow .35s ease, background-color .35s ease,
            border-color .35s ease, letter-spacing .35s ease !important; }
.stApp button:hover { transform: translateY(-2px); box-shadow: 0 6px 14px rgba(91,33,64,.20); }
.stApp button:active { transform: scale(.92); transition-duration: .08s !important; }
[class*="st-key-story-"]:hover { transform: translateY(-5px) rotate(-.3deg);
            box-shadow: 0 16px 30px rgba(91,33,64,.16); }
[class*="st-key-pic-"]:hover { transform: scale(1.04) rotate(1deg); box-shadow: 0 16px 30px rgba(91,33,64,.22); }
.stApp input:focus, .stApp textarea:focus { box-shadow: 0 0 0 3px rgba(183,110,121,.35); }
.banner b:hover { letter-spacing: .03em; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; transform: none !important; } }
</style>
"""
STILL = "<style>.stApp * { transition: none !important; animation: none !important; }</style>"


# ═════════════════════ PART 4 : PAGES ═════════════════════
def go(**query) -> None:
    st.query_params.clear()
    st.query_params.update(query)


def flip_motion() -> None:
    st.session_state.motion = not st.session_state.motion


def header(current: str) -> None:
    with st.container(key="anim"):
        on = st.session_state.motion
        st.button("✨" if on else "⏸️", key="motion-button", on_click=flip_motion,
                  help="Animation is " + ("on. Click to turn off." if on else "off. Click to turn on."))
    st.html(f'<div class="banner"><b>{html.escape(SITE)}</b><div>{html.escape(TAGLINE)}</div></div>')
    names = list(SECTIONS.items())
    for row in (names[:4], names[4:]):
        for column, (key, label) in zip(st.columns(4), row):
            column.button(label, key=f"nav-{key}", on_click=go, kwargs={"page": key},
                          type="primary" if key == current else "secondary", width="stretch")


def story_list(section: str) -> None:
    words = st.text_input("Search", placeholder="Search stories and shayari", key=f"search-{section}").lower()
    found = [s for s in all_stories()
             if section in ("home", s["section"]) and words in (s["title"] + " " + s["body"]).lower()]
    if not found:
        st.info("Nothing found yet.")
        return
    pages = math.ceil(len(found) / PER_PAGE)
    number = 1
    if pages > 1:
        number = st.selectbox("Page", range(1, pages + 1), key=f"page-{section}-{words}")
    for story in found[(number - 1) * PER_PAGE:number * PER_PAGE]:
        with st.container(border=True, key=f"story-{story['id']}"):
            st.subheader(story["title"], anchor=False)
            st.caption(f"{SECTIONS[story['section']]} · {story['date']} · {story.get('by', SITE)}")
            st.text(story["body"][:130] + ("…" if len(story["body"]) > 130 else ""))
            st.button("Read", key=f"read-{story['id']}", on_click=go, kwargs={"story": story["id"]})


def story_page(story: dict) -> None:
    st.button("← Back", on_click=go, kwargs={"page": story["section"]})
    st.title(story["title"], anchor=False)
    st.caption(f"{story['date']} · {story.get('by', SITE)}")
    st.html(f'<div class="poem">{html.escape(story["body"])}</div>')
    st.subheader("Comments", anchor=False)
    for name, message in run("SELECT name, message FROM comments WHERE story = ? ORDER BY rowid DESC LIMIT 50",
                             (story["id"],)):
        st.text(f"{name}: {message}")
    with st.form("comment", clear_on_submit=True):
        name = st.text_input("Your name", max_chars=40)
        message = st.text_area("Comment (public)", max_chars=400)
        if st.form_submit_button("Post comment"):
            if name.strip() and message.strip():
                run("INSERT INTO comments VALUES (?, ?, ?)", (story["id"], name.strip(), message.strip()))
                st.rerun()
            else:
                st.error("Please write your name and a comment.")


def card_svg(words: str, top: str, bottom: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080">'
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
            f'<rect width="1080" height="1080" fill="url(#g)"/>'
            f'<text x="540" y="560" text-anchor="middle" font-family="Georgia" font-size="76" fill="#fff">'
            f'{html.escape(words)}</text></svg>')


def cards_page() -> None:
    st.header("Picture cards", anchor=False)
    columns = st.columns(3)
    for number, (words, top, bottom) in enumerate(CARDS):
        with columns[number % 3].container(border=True, key=f"pic-{number}"):
            picture = card_svg(words, top, bottom)
            st.image(picture, width="stretch")
            st.download_button("Download", picture, f"card-{number + 1}.svg", "image/svg+xml", key=f"dl-{number}")


def submit_page() -> None:
    st.header("Send your story", anchor=False)
    st.write("Send only your own writing and change real names. It appears after we read it.")
    with st.form("submit", clear_on_submit=True):
        name = st.text_input("Pen name", max_chars=40)
        section = st.selectbox("Section", ["hindi", "short", "english", "shayari"], format_func=SECTIONS.get)
        title = st.text_input("Title", max_chars=80)
        body = st.text_area("Your story", max_chars=8000, height=260)
        mine = st.checkbox("I wrote this and it may be published")
        if st.form_submit_button("Send", type="primary"):
            if name.strip() and title.strip() and body.strip() and mine:
                run("INSERT INTO submissions (name, section, title, body, day) VALUES (?, ?, ?, ?, ?)",
                    (name.strip(), section, title.strip(), body.strip(), date.today().isoformat()))
                st.success("Thank you. Your story is waiting for review.")
            else:
                st.error("Please fill in everything and tick the box.")


def review_page() -> None:
    """Owner only. Open yoursite/?page=review. Set ADMIN_KEY in Streamlit secrets."""
    st.header("Review submissions", anchor=False)
    try:
        secret = st.secrets["ADMIN_KEY"]
    except (KeyError, FileNotFoundError):
        st.info("Add ADMIN_KEY to your secrets to use this page.")
        return
    if st.text_input("Password", type="password") != secret:
        return
    for number, name, title, body in run("SELECT id, name, title, body FROM submissions WHERE approved = 0"):
        with st.container(border=True):
            st.text(f"{title} by {name}\n\n{body}")
            st.button("Publish", key=f"ok-{number}", on_click=run,
                      args=("UPDATE submissions SET approved = 1 WHERE id = ?", (number,)))
            st.button("Delete", key=f"no-{number}", on_click=run,
                      args=("DELETE FROM submissions WHERE id = ?", (number,)))


def info_page(page: str) -> None:
    title, text = {
        "contact": ("Contact", f"Write to {EMAIL}."),
        "write": ("Write for us", f"Share original stories through Submit, or write to {EMAIL}."),
        "removal": ("Content removal", f"To ask for a story or comment to be removed, write to {EMAIL} "
                                       "with its title and your reason."),
    }[page]
    st.header(title, anchor=False)
    st.write(text)


def footer() -> None:
    st.divider()
    for column, (key, label) in zip(st.columns(3), [("contact", "Contact"), ("write", "Write for us"),
                                                    ("removal", "Content removal")]):
        column.button(label, key=f"foot-{key}", on_click=go, kwargs={"page": key}, width="stretch")
    st.caption(f"© {date.today().year} {SITE}")


# ═════════════════════ PART 5 : BUILD THE SITE ═════════════════════
def main() -> None:
    st.set_page_config(page_title=f"{SITE} | Love stories and shayari", page_icon="🌸", layout="centered")
    st.session_state.setdefault("motion", True)
    st.html(BASE)
    st.html(MOTION if st.session_state.motion else STILL)

    page = st.query_params.get("page", "home")
    story = next((s for s in all_stories() if s["id"] == st.query_params.get("story")), None)
    header(story["section"] if story else page)

    if story:
        story_page(story)
    elif page == "cards":
        cards_page()
    elif page == "submit":
        submit_page()
    elif page == "review":
        review_page()
    elif page in ("contact", "write", "removal"):
        info_page(page)
    else:
        story_list(page if page in SECTIONS else "home")
    footer()


main()
