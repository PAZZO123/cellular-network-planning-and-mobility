"""Serve the three interactive web pages through Streamlit, looking exactly as they do on their own.

Run:   streamlit run web_app.py
Open:  http://localhost:8501/            -> list of the three projects
       http://localhost:8501/reuse       -> 3.1 Frequency reuse and handover
       http://localhost:8501/capacity    -> 3.2 Capacity planning
       http://localhost:8501/state       -> 3.3 Connection state machine

Each page is the project's own web/index.html, shown unchanged and full-window: Streamlit's
header, menu and margins are hidden, so it looks and behaves the same as opening the file
directly (same design, same numbers, every calculation still runs in the browser).
"""
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
PROJECTS = [  # (url path, title, folder)
    ("reuse", "3.1 Frequency reuse and handover", "frequency-reuse-and-handover"),
    ("capacity", "3.2 Capacity planning", "capacity-planning"),
    ("state", "3.3 Connection state machine", "connection-state-machine"),
]

st.set_page_config(page_title="Cellular network planning and mobility", layout="wide",
                   initial_sidebar_state="collapsed")

# Hide everything that belongs to Streamlit, and let the page fill the whole window.
st.markdown("""
<style>
  header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
  [data-testid="stStatusWidget"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
  footer, #MainMenu { display: none !important; }
  html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { overflow: hidden !important; }
  .block-container, [data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: 100% !important; }
  [data-testid="stVerticalBlock"] { gap: 0 !important; }
  iframe { position: fixed; inset: 0; width: 100vw !important; height: 100vh !important; border: 0; }
</style>
""", unsafe_allow_html=True)


def show(folder):
    def render():
        # the project's own page file, embedded unchanged (our own trusted file)
        st.iframe(ROOT / folder / "web" / "index.html", height=800)
    return render


def home():
    # drawn directly in the app (not in a frame) so the links can open the project pages
    links = "".join(f'<a class="card" href="/{path}" target="_self">{title}</a>' for path, title, _ in PROJECTS)
    st.markdown(f"""
      <style>
        .home {{ position:fixed; inset:0; overflow:auto; background:#12313f; color:#fff; padding:56px 64px;
                 font-family:Overpass,"Segoe UI",Arial,sans-serif; }}
        .home h1 {{ font-size:44px; margin:0 0 10px; color:#fff; padding:0; }}
        .home p {{ font-size:18px; margin:0 0 32px; color:#d7e3ea; }}
        .home a.card {{ display:block; max-width:560px; margin:0 0 16px; padding:20px 24px; border-radius:14px;
                        background:#183b4b; color:#fff !important; text-decoration:none; font-size:22px;
                        font-weight:700; border:1px solid #24505f; }}
        .home a.card:hover {{ background:#f0469b; border-color:#f0469b; }}
      </style>
      <div class="home">
        <h1>Cellular network planning and mobility</h1>
        <p>CE80762 Mobile Communications · Group 2 · choose a project</p>
        {links}
      </div>""", unsafe_allow_html=True)


pages = [st.Page(home, title="Projects", url_path="home", default=True)]
pages += [st.Page(show(folder), title=title, url_path=path) for path, title, folder in PROJECTS]
st.navigation(pages, position="hidden").run()
