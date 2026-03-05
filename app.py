"""
The Two Month Exhibition
An interactive birthday experience — step-by-step gallery walk.

Run with:  streamlit run app.py
"""

import json
import random
import pathlib
import streamlit as st

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR   = pathlib.Path(__file__).parent
DATA_DIR   = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

# ── Password gate ─────────────────────────────────────────────────────────────

def check_password() -> bool:
    """
    Returns True if the visitor has entered the correct password.
    The password is read from .streamlit/secrets.toml so it never
    lives in source code.
    """
    if st.session_state.get("authenticated"):
        return True

    # Centre the login form
    _, col, _ = st.columns([1, 1.4, 1])
    with col:
        st.markdown(
            '<h2 class="section-header" style="text-align:center; margin-bottom:0.2rem;">'
            "The Exhibition</h2>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<p class="gallery-subtitle" style="text-align:center; margin-bottom:1.6rem;">'
            "Private showing &nbsp;·&nbsp; entry by invitation</p>",
            unsafe_allow_html=True,
        )

        pwd = st.text_input("Password", type="password", placeholder="enter to open the doors")

        if st.button("Open the doors  →", use_container_width=True):
            if pwd == st.secrets["password"]:
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("That's not quite right. Try again.")

    return False


# ── Page / step registry ──────────────────────────────────────────────────────
# Each step is a (key, room_label) pair. The renderer is looked up by key.
STEPS = [
    ("intro",        None),               # no room label for the entrance
    ("moments",      "Gallery Room I"),
    ("overshare",    "Gallery Room II"),
    ("evenings",     "Gallery Room III"),
    ("future",       "Gallery Room IV"),
    ("canvas",       "Gallery Room V"),
    ("finale",       "The Exit"),
]
TOTAL_STEPS = len(STEPS)


# ── Data loaders ──────────────────────────────────────────────────────────────

@st.cache_data
def load_messages() -> dict:
    with open(DATA_DIR / "messages.json", encoding="utf-8") as f:
        return json.load(f)

@st.cache_data
def load_wishes() -> dict:
    with open(DATA_DIR / "wishes.json", encoding="utf-8") as f:
        return json.load(f)


# ── CSS injection ─────────────────────────────────────────────────────────────

def inject_css() -> None:
    css_path = ASSETS_DIR / "styles.css"
    with open(css_path, encoding="utf-8") as f:
        css = f.read()

    # Extra styles specific to step-navigation layout
    nav_css = """
    /* ── Step progress bar ── */
    .progress-wrap {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 2.2rem;
    }
    .progress-dot {
        width: 8px; height: 8px;
        border-radius: 50%;
        background: #e0d8cf;
        transition: background 0.25s;
        flex-shrink: 0;
    }
    .progress-dot.active  { background: #2c2c2c; }
    .progress-dot.visited { background: #b5a898; }

    .progress-label {
        font-size: 0.75rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #bbb;
        margin-left: 6px;
    }

    /* ── Navigation buttons ── */
    .nav-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 2.8rem;
        padding-top: 1.4rem;
        border-top: 1px solid #e8e0d5;
    }
    .nav-step-counter {
        font-size: 0.8rem;
        color: #bbb;
        letter-spacing: 0.07em;
    }

    /* ── Page fade-in ── */
    .page-wrap {
        animation: fadeIn 0.45s ease;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(6px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    /* Make nav buttons look lighter / secondary */
    div[data-testid="stHorizontalBlock"] .stButton > button {
        background: transparent;
        color: #4a4340;
        border: 1px solid #d0c8be;
        font-size: 0.85rem;
        padding: 0.5rem 1.3rem;
    }
    div[data-testid="stHorizontalBlock"] .stButton > button:hover {
        background: #f0ebe4;
        color: #1a1a1a;
        border-color: #b5a898;
    }

    /* Keep the primary "Enter" button dark */
    div[data-testid="element-container"]:has(> div > button[kind="primary"]) > div > button,
    .primary-btn .stButton > button {
        background-color: #2c2c2c !important;
        color: #f5f0e8 !important;
        border: none !important;
    }
    """

    st.markdown(f"<style>{css}{nav_css}</style>", unsafe_allow_html=True)


# ── Navigation helpers ────────────────────────────────────────────────────────

def go_to(step: int) -> None:
    """Navigate to a step index and trigger a rerun."""
    st.session_state["step"] = max(0, min(step, TOTAL_STEPS - 1))
    st.rerun()


def render_progress(current: int) -> None:
    """Draw the dot-based progress indicator."""
    _, room_label = STEPS[current]

    dots_html = ""
    for i in range(TOTAL_STEPS):
        if i == current:
            cls = "active"
        elif i < current:
            cls = "visited"
        else:
            cls = ""
        dots_html += f'<div class="progress-dot {cls}"></div>'

    label = f'<span class="progress-label">{room_label}</span>' if room_label else ""
    st.markdown(
        f'<div class="progress-wrap">{dots_html}{label}</div>',
        unsafe_allow_html=True,
    )


def render_nav(current: int) -> None:
    """Prev / Next navigation row."""
    is_first = current == 0
    is_last  = current == TOTAL_STEPS - 1

    col_prev, col_mid, col_next = st.columns([1, 2, 1])

    with col_prev:
        if not is_first:
            if st.button("← Back", key="nav_prev"):
                go_to(current - 1)

    with col_mid:
        st.markdown(
            f'<div class="nav-step-counter" style="text-align:center;">'
            f'{current} / {TOTAL_STEPS - 1}</div>',
            unsafe_allow_html=True,
        )

    with col_next:
        if not is_last:
            label = "Continue →" if current > 0 else "Enter →"
            if st.button(label, key="nav_next"):
                go_to(current + 1)


# ── Page renderers ────────────────────────────────────────────────────────────

def page_intro() -> None:
    st.markdown(
        '<p class="exhibit-number">Exhibition No. 1 &nbsp;·&nbsp; 2026</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<h1 class="gallery-title">Welcome to<br>the Exhibition</h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="gallery-subtitle">The First Two Months</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="gallery-intro-text">'
        "This is a small digital gallery dedicated to the first two months "
        "of living together. It is not a museum. There are no velvet ropes. "
        "Walk through at your own pace."
        "</p>",
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    # Centred enter button
    _, col, _ = st.columns([1, 1, 1])
    with col:
        if st.button("Enter the gallery  →", use_container_width=True):
            go_to(1)


def page_moments(messages: dict) -> None:
    st.markdown(
        '<h2 class="section-header">Two Month Moments</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="section-subtext">Click a card to open the memory</p>',
        unsafe_allow_html=True,
    )

    week_data = [
        ("week_1", "Week 1",  "The first kitchen conversation"),
        ("week_2", "Week 2",  "Getting used to living together"),
        ("week_3", "Week 3",  "The first bad day"),
        ("week_4", "Week 4",  "Late night life discussions"),
        ("week_5", "Week 5",  "The long week"),
        ("week_6", "Week 6",  "The oversharing sessions"),
        ("week_7", "Week 7",  "Job applications season"),
        ("week_8", "Week 8",  "Two months in"),
    ]

    week_messages = messages.get("week_messages", {})

    if "open_card" not in st.session_state:
        st.session_state["open_card"] = None

    cols = st.columns(2)
    for i, (key, week_label, title) in enumerate(week_data):
        col = cols[i % 2]
        with col:
            clicked = st.button(
                f"**{week_label}** — {title}",
                key=f"card_{key}",
                use_container_width=True,
            )
            if clicked:
                st.session_state["open_card"] = (
                    None if st.session_state["open_card"] == key else key
                )
            if st.session_state["open_card"] == key:
                msg = week_messages.get(key, "")
                st.markdown(
                    f'<div class="week-card-reveal">{msg}</div>',
                    unsafe_allow_html=True,
                )


def page_overshare(messages: dict) -> None:
    st.markdown(
        '<h2 class="section-header">The Overshare Generator ✨</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="gallery-intro-text" style="margin-bottom:1.4rem;">'
        "In celebration of every story that started with "
        "<em>\"I probably shouldn't tell you this, but…\"</em>"
        "</p>",
        unsafe_allow_html=True,
    )

    overshare_pool = messages.get("overshare_messages", [])

    # Centred button
    _, col, _ = st.columns([1, 1.5, 1])
    with col:
        if st.button("Generate an Overshare", use_container_width=True):
            st.session_state["overshare_text"] = random.choice(overshare_pool)

    if "overshare_text" in st.session_state:
        st.markdown(
            f'<div class="overshare-box">'
            f'&ldquo;{st.session_state["overshare_text"]}&rdquo;'
            f'</div>',
            unsafe_allow_html=True,
        )


def page_evenings(messages: dict) -> None:
    st.markdown(
        '<h2 class="section-header">🌙 Our Evening Talks</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="gallery-intro-text" style="margin-bottom:1.5rem;">'
        "A small collection of things I've thought but maybe not said out loud."
        "</p>",
        unsafe_allow_html=True,
    )

    for msg in messages.get("evening_talk_messages", []):
        st.markdown(
            f'<div class="talk-message">{msg}</div>',
            unsafe_allow_html=True,
        )


def page_future(wishes: dict) -> None:
    st.markdown(
        '<h2 class="section-header">🎨 Your Future Gallery</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="gallery-intro-text" style="margin-bottom:1.5rem;">'
        "You're in the middle of something hard right now. "
        "These are a few things worth keeping in mind "
        "while you wait for the right door to open."
        "</p>",
        unsafe_allow_html=True,
    )

    for i, wish in enumerate(wishes.get("career_wishes", []), start=1):
        st.markdown(
            f'<div class="future-card">'
            f'<span class="future-card-number">{i:02d}</span>'
            f'{wish}'
            f'</div>',
            unsafe_allow_html=True,
        )


def page_canvas() -> None:
    st.markdown(
        '<h2 class="section-header">Leave Your Mark</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="gallery-intro-text" style="margin-bottom:1.3rem;">'
        "Every good exhibition ends with an artist's contribution. "
        "This wall is yours."
        "</p>",
        unsafe_allow_html=True,
    )

    try:
        from streamlit_drawable_canvas import st_canvas  # type: ignore

        tool_col, canvas_col = st.columns([1, 3])
        with tool_col:
            st.markdown("**Tools**")
            stroke_color  = st.color_picker("Colour", "#2c2c2c")
            stroke_width  = st.slider("Brush", 1, 20, 4)
            bg_color      = st.color_picker("Background", "#faf8f5")
            drawing_mode  = st.selectbox("Mode", ["freedraw", "line", "rect", "circle"])

        with canvas_col:
            st_canvas(
                fill_color="rgba(255,165,0,0.1)",
                stroke_width=stroke_width,
                stroke_color=stroke_color,
                background_color=bg_color,
                height=340,
                drawing_mode=drawing_mode,
                key="canvas",
            )

    except ImportError:
        st.info(
            "Install **streamlit-drawable-canvas** to unlock this room:  \n"
            "`pip install streamlit-drawable-canvas`"
        )
        st.markdown(
            '<div style="background:#f7f4f0; border-radius:6px; padding:2rem; '
            'text-align:center; color:#bbb; font-style:italic;">'
            "[ This wall is reserved for you ]"
            "</div>",
            unsafe_allow_html=True,
        )


def page_finale(wishes: dict) -> None:
    # No room label here — just the message
    st.markdown("<br>", unsafe_allow_html=True)

    lines = wishes.get("birthday_final_messages", [])
    inner = "".join(
        f'<p class="final-message-line">{line}</p>' for line in lines
    )
    st.markdown(
        f'<div class="final-message">'
        f'{inner}'
        f'<p class="final-message-small">— Your flatmate &nbsp;·&nbsp; March 2026</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    # Restart link
    _, col, _ = st.columns([1, 1, 1])
    with col:
        if st.button("← Back to the start", use_container_width=True):
            # Clear transient state so the gallery feels fresh
            for k in ["overshare_text", "open_card"]:
                st.session_state.pop(k, None)
            go_to(0)


# ── Step → renderer map ───────────────────────────────────────────────────────

def render_step(step_key: str, messages: dict, wishes: dict) -> None:
    dispatch = {
        "intro":     lambda: page_intro(),
        "moments":   lambda: page_moments(messages),
        "overshare": lambda: page_overshare(messages),
        "evenings":  lambda: page_evenings(messages),
        "future":    lambda: page_future(wishes),
        "canvas":    lambda: page_canvas(),
        "finale":    lambda: page_finale(wishes),
    }
    dispatch[step_key]()


# ── App entry point ───────────────────────────────────────────────────────────

def main() -> None:
    st.set_page_config(
        page_title="The Two Month Exhibition",
        page_icon="🎨",
        layout="centered",
        initial_sidebar_state="collapsed",
    )

    inject_css()

    # Block the entire app until the correct password is entered
    if not check_password():
        st.stop()

    messages = load_messages()
    wishes   = load_wishes()

    # Initialise navigation state
    if "step" not in st.session_state:
        st.session_state["step"] = 0

    current = st.session_state["step"]
    step_key, _ = STEPS[current]

    # Wrap everything in a fade-in container
    st.markdown('<div class="page-wrap">', unsafe_allow_html=True)

    # Progress dots (hidden on intro for a cleaner entrance)
    if current > 0:
        render_progress(current)

    # Page content
    render_step(step_key, messages, wishes)

    # Navigation row (not shown on finale — it has its own back button)
    if step_key != "finale":
        render_nav(current)

    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
