import base64, html, io
from pathlib import Path

import pandas as pd
import streamlit as st

from conflict_checker import detect_conflicts
from message_generator import generate_swap_message

LOGO = Path(__file__).parent / "logo.gif"
st.set_page_config(page_title="CLASH", page_icon=str(LOGO) if LOGO.exists() else None, layout="wide")

TONES = {t: t for t in ["friendly and polite", "casual and quick", "warm and appreciative"]}
IMG = f'<img src="data:image/gif;base64,{base64.b64encode(LOGO.read_bytes()).decode()}">' if LOGO.exists() else ""
esc = lambda v: html.escape(str(v or ""))


def clock(v):
    t = pd.to_datetime(v, errors="coerce")
    return esc(v) if pd.isna(t) else t.strftime("%I.%M%p").lstrip("0").lower()


def show(html_str):
    st.markdown(html_str, unsafe_allow_html=True)


@st.cache_data(show_spinner="Reading your schedule…")
def load(data, buf):
    return detect_conflicts(file_path=io.BytesIO(data), buffer_minutes=buf)


show("""<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@600;800;900&display=swap');
html, body, p, div, label, button, input, textarea, h1, h2 { font-family:'Nunito',system-ui,sans-serif; }
#MainMenu, footer, [data-testid='stHeaderActionElements'], [data-testid='stSidebarCollapsedControl'] { display:none !important; }
header[data-testid='stHeader'] { background:transparent; }
[data-testid='stAppViewContainer'] { background:linear-gradient(135deg,#f3efff,#fbfaff 40%,#eef4ff); }
.block-container { max-width:1300px; padding-top:1.4rem !important; }
.hero { text-align:center; margin-top:6vh; }
.hero img { width:170px; height:170px; border-radius:44px; box-shadow:0 14px 40px #6d28d933; }
.hero h1 { font-size:3rem; font-weight:900; margin:14px 0 0; padding:0; line-height:1; color:transparent;
  background:linear-gradient(90deg,#6d28d9,#3b82f6); -webkit-background-clip:text; background-clip:text; }
.hero p { color:#6b7280; font-weight:800; margin:6px 0 22px; }
.speech { position:relative; display:inline-block; max-width:440px; background:#fff; border:1px solid #e9e4fb;
  border-radius:22px; padding:14px 20px; margin-bottom:22px; font-size:1.1rem; font-weight:700; color:#1f2937;
  box-shadow:0 6px 20px #4c1d9512; }
.speech:after { content:""; position:absolute; left:50%; bottom:-10px; width:18px; height:18px; background:#fff;
  border-right:1px solid #e9e4fb; border-bottom:1px solid #e9e4fb; transform:translateX(-50%) rotate(45deg); }
[data-testid='stFileUploaderDropzone'] { background:#fff; border:2px dashed #c4b5fd; border-radius:18px; }
div[data-testid='stExpander'] { margin-top:14px; }
div[data-testid='stExpander'] details { background:#fff; border:1px solid #e9e4fb; border-radius:16px; }
div[data-testid='stExpander'] summary { border-left:5px solid #8b5cf6; border-radius:16px; padding:.9rem 1.1rem; }
div[data-testid='stExpander'] summary p { font-size:1.1rem; font-weight:800; color:#1e1b4b; }
.stButton button { border-radius:99px !important; font-weight:800 !important; }

/* sorted bubbles on the right */
[class*="st-key-bub"] { display:flex; justify-content:center; }
[class*="st-key-bub"] button {
  width:120px; height:120px; border-radius:50% !important; padding:12px !important;
  background:radial-gradient(circle at 30% 25%, #ffffff, #dcfce7 55%, #86efac) !important;
  border:2px solid #4ade80 !important; color:#14532d !important; box-shadow:0 8px 22px #16a34a33;
  transition:transform .2s; animation:float 4s ease-in-out infinite;
}
[class*="st-key-bub"] button p { font-size:.85rem !important; line-height:1.2; white-space:normal; }
[class*="st-key-bub"] button:hover { transform:scale(1.08); }
/* the one you just sorted flies in from the left and pops into place */
[class*="st-key-bubnew"] button { animation:fly-in .9s cubic-bezier(.2,.8,.3,1.2), float 4s ease-in-out .9s infinite; }
@keyframes fly-in {
  0%   { transform:translateX(-70vw) scale(.4); opacity:0; border-radius:16px; }
  60%  { transform:translateX(12px) scale(1.12); opacity:1; }
  100% { transform:translateX(0) scale(1); }
}
@keyframes float { 0%,100% { translate:0 0; } 50% { translate:0 -6px; } }

/* banner: Clash + his speech bubble + progress */
.banner { display:flex; align-items:center; gap:28px; padding:26px 32px; margin-bottom:10px; border-radius:28px;
  background:linear-gradient(120deg,#5b21b6,#7c3aed 45%,#3b82f6); box-shadow:0 18px 40px #5b21b640;
  position:relative; overflow:hidden; }
.banner:before, .banner:after { content:""; position:absolute; border-radius:50%; background:#ffffff14; }
.banner:before { width:260px; height:260px; right:-60px; top:-120px; }
.banner:after { width:160px; height:160px; right:180px; bottom:-90px; }
.blob img { width:120px; height:120px; border-radius:34px; box-shadow:0 12px 30px #0003;
  animation:bob 3s ease-in-out infinite; }
@keyframes bob { 0%,100% { transform:translateY(0) rotate(-3deg); } 50% { transform:translateY(-8px) rotate(3deg); } }
.banner .right { flex:1; min-width:0; position:relative; z-index:1; }
.word { font-size:1.9rem; font-weight:900; color:#fff; letter-spacing:.04em; line-height:1; }
.word span { font-size:.95rem; font-weight:700; letter-spacing:0; color:#ddd6fe; margin-left:10px; }
.speech-r { position:relative; display:inline-block; margin-top:14px; background:#fff; color:#1f2937;
  font-size:1.15rem; font-weight:700; padding:12px 18px; border-radius:18px; box-shadow:0 6px 18px #0002; }
.speech-r:before { content:""; position:absolute; left:-8px; top:18px; width:16px; height:16px; background:#fff;
  transform:rotate(45deg); }
.speech-r b { color:#6d28d9; }
.track { height:10px; background:#ffffff33; border-radius:99px; overflow:hidden; margin-top:16px; }
.track div { height:100%; background:#86efac; border-radius:99px; transition:width .6s; }
.pct { color:#ede9fe; font-weight:800; font-size:.85rem; margin-top:6px; }
</style>""")

GREETING = ("Hi, I'm Clash! Drop your work schedule below and I'll find every shift that clashes "
            "with your plans, then help you ask someone to cover it.")

if "schedule" not in st.session_state:
    # ---------- welcome screen: CLASH in the middle, speech bubble, drop zone ----------
    _, mid, _ = st.columns([1, 2, 1])
    mid.markdown(f'<div class="hero"><div class="speech">{GREETING}</div>{IMG}'
                 f'<h1>CLASH</h1><p>I live in your schedule; I know your life</p></div>',
                 unsafe_allow_html=True)
    file = mid.file_uploader("Your schedule (.xlsx)", type=["xlsx"], label_visibility="collapsed")
    if file:
        st.session_state["schedule"] = file.getvalue()  # keep the file once, then switch screens
        st.rerun()
    st.stop()

# ---------- after upload ----------
top = st.container()  # banner goes here; filled in once we know what Clash should say


def banner(text, pct=None):
    progress = (f'<div class="track"><div style="width:{pct}%"></div></div>'
                f'<div class="pct">{pct}% sorted</div>') if pct is not None else ""
    top.markdown(
        f'<div class="banner"><div class="blob">{IMG}</div><div class="right">'
        f'<div class="word">CLASH <span>I live in your schedule; I know your life</span></div>'
        f'<div class="speech-r">{text}</div>{progress}</div></div>',
        unsafe_allow_html=True,
    )


slide, _, new = st.columns([2, 2, 1], vertical_alignment="bottom")
buf = slide.slider("Travel buffer (mins)", 0, 60, 15, step=5)
if new.button("New schedule", use_container_width=True):
    st.session_state.clear()  # back to the welcome screen with a clean slate
    st.rerun()

try:
    conflicts = load(st.session_state["schedule"], buf)
except Exception as e:
    banner("Hmm, I couldn't make sense of that file. Is it the right one?")
    st.error(e)
    st.stop()

if not conflicts:
    banner("Good news, you're totally in the clear. Nothing clashes!")
    st.stop()

# ---------- summary ----------
keys = [f"{c.get('shift_start')}|{c.get('swim_title')}" for c in conflicts]
sorted_keys = st.session_state.setdefault("sorted", set())
total, done = len(keys), sum(k in sorted_keys for k in keys)
no_cover = sum(not c.get("available_coworkers") for c in conflicts)


def set_sorted(key, value):
    # Kept in our own set (not a widget) so it survives when the row disappears.
    (sorted_keys.add if value else sorted_keys.discard)(key)
    st.session_state["just_sorted"] = key if value else None


if done == total:
    msg = "You did it! Every clash is sorted. Enjoy your plans."
elif done:
    msg = f"Nice, <b>{done}</b> down, <b>{total - done}</b> to go. Keep it up!"
else:
    msg = (f"Okay, I found <b>{total}</b> clash{'es' * (total != 1)} between work and your plans. "
           + (f"Heads up: <b>{no_cover}</b> {'has' if no_cover == 1 else 'have'} nobody free to cover."
              if no_cover else "Someone's free to cover every one."))
banner(msg, 100 * done // total)

todo_col, sorted_col = st.columns([4, 1], gap="large")
just = st.session_state.pop("just_sorted", None)

# ---------- sorted bubbles (right side) ----------
with sorted_col:
    for i, (c, key) in enumerate(zip(conflicts, keys)):
        if key not in sorted_keys:
            continue
        d = pd.to_datetime(c.get("shift_start"), errors="coerce")
        meet = str(c.get("swim_title") or "").split("(")[0].split(" - ")[0].strip()
        label = ("" if pd.isna(d) else f"{d:%b %d} · ") + (meet[:22] + "…" if len(meet) > 22 else meet)
        st.button(label, key=f"{'bubnew' if key == just else 'bub'}_{i}", help="Click to put it back",
                  on_click=set_sorted, args=(key, False))

# ---------- clashes still to sort (left side) ----------
with todo_col:
    for c, key in zip(conflicts, keys):
        if key in sorted_keys:
            continue
        people = c.get("available_coworkers") or []
        d = pd.to_datetime(c.get("shift_start"), errors="coerce")
        day = "" if pd.isna(d) else f"{d:%a, %b %d}"
        s1, s2, dep = clock(c.get("shift_start")), clock(c.get("shift_end")), clock(c.get("travel_departure"))
        avail = (f"**{', '.join(people)}** {'is' if len(people) == 1 else 'are'} available"
                 if people else "**no one** is available")

        with st.expander(f"{day} · Shift {s1} – {s2} conflicts with {c.get('swim_title')}"):
            l, r = st.columns(2)
            l.markdown(f"You're leaving for {c.get('swim_title')} at **{dep}**, so {avail} to take over.")
            to = r.selectbox("Send to", people or ["Team"], key=f"to_{key}")
            tone = r.selectbox("Tone", list(TONES), key=f"tone_{key}")
            if r.button("Generate Message", key=f"btn_{key}", type="primary"):
                try:
                    with st.spinner("Writing your message…"):
                        msg = generate_swap_message(c, recipient=to, tone=TONES[tone])
                    st.session_state[f"msg_{key}"] = msg.replace("\n- ", "\n").removeprefix("- ")
                except Exception as e:
                    r.error(f"Couldn't generate a message ({e})")
            if f"msg_{key}" in st.session_state:
                l.text_area("Message", key=f"msg_{key}", height=200, label_visibility="collapsed")
            l.button("Done", key=f"done_{key}", on_click=set_sorted, args=(key, True))