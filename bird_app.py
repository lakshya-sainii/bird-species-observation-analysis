from __future__ import annotations

import base64
import io
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components


# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="AVIAN | Biodiversity Intelligence",
    page_icon="🦅",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ASSET_DIR = BASE_DIR / "assets"
FOREST_PATH = DATA_DIR / "forest.xlsx"
GRASSLAND_PATH = DATA_DIR / "grassland.xlsx"
HERO_IMAGE = ASSET_DIR / "sunset_birds.jpeg"
HERO_VIDEO = ASSET_DIR / "sunset_birds.mp4"
VOICE_PATH = ASSET_DIR / "forest_voice.mpeg"

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTH_NUM = {m: i + 1 for i, m in enumerate(MONTH_ORDER)}
MONTH_SHORT = [m[:3] for m in MONTH_ORDER]
SEASON_MAP = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Autumn", 10: "Autumn", 11: "Autumn",
}

# Unique visual system: forest-black + sunset amber + moss + mist.
INK = "#050907"
INK_2 = "#0A120E"
PANEL = "rgba(12, 22, 16, .78)"
MOSS = "#7BC47F"
FERN = "#A9D89D"
SUN = "#F1B85B"
EMBER = "#D86D38"
MIST = "#DCE8DE"
TEXT = "#F3F8F2"
MUTED = "#91A899"
DANGER = "#F07F6C"
FOREST_COLOR = "#70C98A"
GRASS_COLOR = "#E5B85A"


# ============================================================
# SMALL FILE HELPERS
# ============================================================
def b64(path: Path) -> str:
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("ascii")

VIDEO_B64 = b64(HERO_VIDEO)
IMAGE_B64 = b64(HERO_IMAGE)
VOICE_B64 = b64(VOICE_PATH)


# ============================================================
# CINEMATIC INTRO + FEATHER / FIREFLY CURSOR + LOOPING AUDIO
# ============================================================
def inject_cinematic_layer() -> None:
    """
    Full-screen intro is injected into the parent Streamlit document.

    Important design choice:
    - the real Streamlit sidebar/main app are hidden underneath the intro;
    - wheel/touch movement controls a virtual zoom progress instead of normal page scroll;
    - after the zoom journey finishes, navigation and dashboard are revealed;
    - voice audio loops continuously and retries on the first user gesture if the browser blocks autoplay.
    """
    components.html(
        f"""
        <script>
        (() => {{
            const win = window.parent;
            const doc = win.document;

            // ---------------- CLEANUP FROM STREAMLIT RERUNS ----------------
            if (win.__avianCleanup) {{
                try {{ win.__avianCleanup(); }} catch (e) {{}}
            }}

            // ---------------- AUDIO ----------------
            let audio = doc.getElementById('avian-ambient-audio');
            if (!audio) {{
                audio = doc.createElement('audio');
                audio.id = 'avian-ambient-audio';
                audio.src = 'data:audio/mpeg;base64,{VOICE_B64}';
                audio.loop = true;
                audio.preload = 'auto';
                audio.volume = 0.34;
                doc.body.appendChild(audio);
            }}

            const tryPlayAudio = () => {{
                if (!audio) return;
                const p = audio.play();
                if (p && p.catch) p.catch(() => {{}});
            }};
            tryPlayAudio();

            // ---------------- SOUND BUTTON ----------------
            let sound = doc.getElementById('avian-sound-toggle');
            if (!sound) {{
                sound = doc.createElement('button');
                sound.id = 'avian-sound-toggle';
                sound.innerHTML = '<span class="sound-dot"></span><span class="sound-label">FOREST SOUND</span>';
                doc.body.appendChild(sound);
            }}
            const syncSound = () => {{
                if (!sound || !audio) return;
                sound.classList.toggle('muted', audio.muted || audio.paused);
                const label = sound.querySelector('.sound-label');
                if (label) label.textContent = (audio.muted || audio.paused) ? 'SOUND OFF' : 'FOREST SOUND';
            }};
            const soundClick = (e) => {{
                e.preventDefault();
                e.stopPropagation();
                if (audio.paused) {{ audio.muted = false; tryPlayAudio(); }}
                else {{ audio.muted = !audio.muted; }}
                syncSound();
            }};
            sound.addEventListener('click', soundClick);
            syncSound();

            // ---------------- CUSTOM FEATHER CURSOR ----------------
            let fx = doc.getElementById('avian-fx-root');
            if (fx) fx.remove();
            fx = doc.createElement('div');
            fx.id = 'avian-fx-root';
            doc.body.appendChild(fx);

            const fine = win.matchMedia && win.matchMedia('(pointer:fine)').matches;
            let cursor = null;
            let raf = null;
            let mx = -80, my = -80, cx = -80, cy = -80;
            const sparks = [];
            let sparkIndex = 0;
            let lastSpark = 0;

            if (fine) {{
                doc.body.classList.add('avian-cursor');
                cursor = doc.createElement('div');
                cursor.id = 'avian-feather-cursor';
                cursor.innerHTML = '<div class="feather-core"></div><div class="cursor-ring"></div>';
                fx.appendChild(cursor);

                for (let i = 0; i < 18; i++) {{
                    const s = doc.createElement('i');
                    s.className = 'avian-firefly';
                    fx.appendChild(s);
                    sparks.push(s);
                }}

                const move = (e) => {{
                    mx = e.clientX; my = e.clientY;
                    cursor.style.opacity = '1';
                    const interactive = e.target.closest && e.target.closest('button,a,input,select,textarea,[role="button"],[data-baseweb="tab"],label');
                    cursor.classList.toggle('hovered', !!interactive);
                    const now = performance.now();
                    if (now - lastSpark > 48) {{
                        lastSpark = now;
                        const s = sparks[sparkIndex++ % sparks.length];
                        const dx = (Math.random() - .5) * 42;
                        const dy = (Math.random() - .5) * 32;
                        s.getAnimations().forEach(a => a.cancel());
                        s.animate([
                            {{transform:`translate3d(${{mx}}px,${{my}}px,0) scale(.35)`,opacity:.95}},
                            {{transform:`translate3d(${{mx+dx}}px,${{my+dy-20}}px,0) scale(1.5)`,opacity:0}}
                        ],{{duration:900,easing:'cubic-bezier(.2,.75,.3,1)'}});
                    }}
                }};
                doc.addEventListener('mousemove', move, {{passive:true}});
                win.__avianCursorMove = move;

                const animate = () => {{
                    cx += (mx - cx) * .24;
                    cy += (my - cy) * .24;
                    if (cursor) cursor.style.transform = `translate3d(${{cx}}px,${{cy}}px,0) translate(-7px,-5px) rotate(-18deg)`;
                    raf = win.requestAnimationFrame(animate);
                }};
                animate();
            }}

            // ---------------- INTRO ----------------
            const oldIntro = doc.getElementById('avian-cinematic-intro');
            if (oldIntro) oldIntro.remove();

            const intro = doc.createElement('div');
            intro.id = 'avian-cinematic-intro';
            intro.innerHTML = `
              <div class="avian-visual-stage">
                <video class="avian-intro-video" autoplay muted loop playsinline poster="data:image/jpeg;base64,{IMAGE_B64}">
                    <source src="data:video/mp4;base64,{VIDEO_B64}" type="video/mp4">
                </video>
                <img class="avian-intro-fallback" src="data:image/jpeg;base64,{IMAGE_B64}" alt="Bird sunset" />
                <div class="avian-vignette"></div>
                <div class="avian-sun-bloom"></div>
                <div class="avian-mist mist-a"></div>
                <div class="avian-mist mist-b"></div>
              </div>
              <div class="avian-intro-copy">
                <div class="avian-kicker">BIRD SPECIES OBSERVATION ANALYSIS</div>
                <h1>Enter the<br><span>Living Sky</span></h1>
                <p>Scroll to fly through the habitat.</p>
              </div>
              <div class="avian-chapter chapter-one">FOREST</div>
              <div class="avian-chapter chapter-two">GRASSLAND</div>
              <div class="avian-final-mark">
                <div class="final-overline">AVIAN INTELLIGENCE</div>
                <div class="final-title">Two habitats.<br>One living system.</div>
                <div class="final-sub">Biodiversity • Climate • Behaviour • Conservation</div>
              </div>
              <div class="avian-scroll-meter"><span></span></div>
              <div class="avian-scroll-hint">SCROLL TO ENTER <b>↓</b></div>
            `;
            doc.body.appendChild(intro);

            doc.body.classList.add('avian-intro-active');
            let progress = 0;
            let finished = false;
            let touchY = null;

            const video = intro.querySelector('.avian-intro-video');
            if (video) {{
                const p = video.play();
                if (p && p.catch) p.catch(() => {{}});
            }}

            const update = () => {{
                progress = Math.max(0, Math.min(1, progress));
                intro.style.setProperty('--p', progress.toFixed(4));
                const scale = 1 + progress * 2.25;
                const y = progress * -4;
                const blur = Math.max(0, (progress - .72) * 10);
                intro.querySelector('.avian-visual-stage').style.transform = `scale(${{scale}}) translate3d(0,${{y}}vh,0)`;
                intro.querySelector('.avian-visual-stage').style.filter = `saturate(${{1 + progress*.28}}) contrast(${{1 + progress*.1}}) blur(${{blur}}px)`;
                intro.querySelector('.avian-scroll-meter span').style.transform = `scaleX(${{progress}})`;

                intro.classList.toggle('phase-2', progress > .24);
                intro.classList.toggle('phase-3', progress > .48);
                intro.classList.toggle('phase-4', progress > .72);
                intro.classList.toggle('phase-5', progress > .88);

                if (progress >= 1 && !finished) finish();
            }};

            const consume = (delta) => {{
                if (finished) return;
                tryPlayAudio();
                progress += delta;
                update();
            }};

            const wheel = (e) => {{
                if (finished) return;
                e.preventDefault();
                e.stopPropagation();
                consume(Math.sign(e.deltaY) * Math.min(.105, Math.max(.035, Math.abs(e.deltaY)/1200)));
            }};

            const key = (e) => {{
                if (finished) return;
                if (['ArrowDown','PageDown',' ','Enter'].includes(e.key)) {{ e.preventDefault(); consume(.12); }}
                if (['ArrowUp','PageUp'].includes(e.key)) {{ e.preventDefault(); consume(-.10); }}
            }};

            const touchStart = (e) => {{ touchY = e.touches && e.touches[0] ? e.touches[0].clientY : null; tryPlayAudio(); }};
            const touchMove = (e) => {{
                if (finished || touchY === null || !e.touches[0]) return;
                const y = e.touches[0].clientY;
                const dy = touchY - y;
                if (Math.abs(dy) > 8) {{ e.preventDefault(); consume(dy > 0 ? .06 : -.05); touchY = y; }}
            }};

            function finish() {{
                finished = true;
                progress = 1;
                update();
                intro.classList.add('avian-intro-exit');
                doc.body.classList.remove('avian-intro-active');
                doc.body.classList.add('avian-dashboard-ready');
                setTimeout(() => intro.remove(), 1200);
            }}

            doc.addEventListener('wheel', wheel, {{passive:false, capture:true}});
            doc.addEventListener('keydown', key, {{capture:true}});
            doc.addEventListener('touchstart', touchStart, {{passive:true, capture:true}});
            doc.addEventListener('touchmove', touchMove, {{passive:false, capture:true}});

            win.__avianCleanup = () => {{
                doc.removeEventListener('wheel', wheel, {{capture:true}});
                doc.removeEventListener('keydown', key, {{capture:true}});
                doc.removeEventListener('touchstart', touchStart, {{capture:true}});
                doc.removeEventListener('touchmove', touchMove, {{capture:true}});
                if (win.__avianCursorMove) doc.removeEventListener('mousemove', win.__avianCursorMove);
                if (raf) win.cancelAnimationFrame(raf);
                try {{ sound.removeEventListener('click', soundClick); }} catch(e){{}}
            }};
        }})();
        </script>
        """,
        height=0,
        width=0,
    )


# ============================================================
# GLOBAL CSS — COMPLETELY DIFFERENT FROM PREVIOUS PROJECTS
# ============================================================
st.markdown(
    f"""
    <style>
    :root {{
        --ink: {INK};
        --ink2: {INK_2};
        --panel: {PANEL};
        --moss: {MOSS};
        --fern: {FERN};
        --sun: {SUN};
        --ember: {EMBER};
        --mist: {MIST};
        --text: {TEXT};
        --muted: {MUTED};
        --danger: {DANGER};
        --border: rgba(185, 220, 190, .13);
        --shadow: 0 24px 70px rgba(0,0,0,.38);
    }}

    html {{
        scroll-behavior: smooth;
    }}

    body,
    [data-testid="stAppViewContainer"],
    .stApp {{
        background:
            radial-gradient(circle at 12% 0%, rgba(87,145,95,.12), transparent 28%),
            radial-gradient(circle at 85% 8%, rgba(226,169,74,.08), transparent 26%),
            linear-gradient(180deg,#06100A 0%,#07110C 46%,#050906 100%) !important;
        color: var(--text);
    }}

    .block-container {{
        max-width: 1540px;
        padding-top: 1.2rem;
        padding-bottom: 4rem;
    }}

    #MainMenu,
    footer {{
        visibility: hidden !important;
    }}

    header[data-testid="stHeader"] {{
        background: rgba(5,9,7,.60) !important;
        backdrop-filter: blur(14px);
    }}

    /* --------------------------------------------------------
       INTRO MUST COVER EVERYTHING. NAVIGATION IS NOT VISIBLE
       UNTIL THE USER COMPLETES THE ZOOM JOURNEY.
       -------------------------------------------------------- */
    body.avian-intro-active {{
        overflow: hidden !important;
    }}

    body.avian-intro-active [data-testid="stSidebar"],
    body.avian-intro-active [data-testid="stAppViewContainer"],
    body.avian-intro-active header[data-testid="stHeader"] {{
        visibility: hidden !important;
    }}

    #avian-cinematic-intro {{
        --p: 0;
        position: fixed;
        inset: 0;
        z-index: 2147483000;
        overflow: hidden;
        background: #020403;
        color: white;
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif;
        opacity: 1;
        transition: opacity .9s ease, filter .9s ease;
    }}

    #avian-cinematic-intro.avian-intro-exit {{
        opacity: 0;
        filter: blur(8px);
        pointer-events: none;
    }}

    .avian-visual-stage {{
        position: absolute;
        inset: -2%;
        transform-origin: 54% 58%;
        will-change: transform, filter;
        transition: transform .11s linear, filter .12s linear;
        background: #070b08;
    }}

    .avian-intro-video,
    .avian-intro-fallback {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
    }}

    .avian-intro-video {{
        z-index: 2;
        filter: saturate(1.05) contrast(1.04);
    }}

    .avian-intro-fallback {{
        z-index: 1;
    }}

    .avian-vignette {{
        position: absolute;
        inset: 0;
        z-index: 4;
        pointer-events: none;
        background:
            radial-gradient(circle at center, transparent 38%, rgba(0,0,0,.22) 68%, rgba(0,0,0,.70) 100%),
            linear-gradient(180deg,rgba(0,0,0,.14),transparent 35%,rgba(0,0,0,.40));
    }}

    .avian-sun-bloom {{
        position: absolute;
        z-index: 5;
        left: 38%;
        top: 43%;
        width: 32vw;
        height: 32vw;
        border-radius: 50%;
        background: radial-gradient(circle,rgba(255,219,125,.16),rgba(230,120,39,.05) 45%,transparent 72%);
        filter: blur(22px);
        opacity: calc(.25 + var(--p) * .55);
        transform: scale(calc(.8 + var(--p)*.7));
        pointer-events: none;
    }}

    .avian-mist {{
        position: absolute;
        z-index: 6;
        left: -15%;
        width: 130%;
        height: 24%;
        opacity: calc(var(--p) * .55);
        filter: blur(24px);
        background: linear-gradient(90deg,transparent,rgba(224,238,224,.12),rgba(224,238,224,.20),transparent);
        pointer-events: none;
    }}

    .mist-a {{
        bottom: 12%;
        transform: translateX(calc(var(--p) * 8%));
    }}

    .mist-b {{
        bottom: 32%;
        transform: translateX(calc(var(--p) * -10%));
        opacity: calc(var(--p) * .26);
    }}

    .avian-intro-copy {{
        position: absolute;
        z-index: 12;
        left: clamp(28px,7vw,110px);
        bottom: clamp(80px,12vh,140px);
        max-width: min(850px,78vw);
        opacity: calc(1 - min(1, var(--p) * 2.6));
        transform: translateY(calc(var(--p) * -35px));
        transition: opacity .12s linear, transform .12s linear;
    }}

    .avian-kicker {{
        display: inline-flex;
        align-items: center;
        padding: .50rem .78rem;
        border: 1px solid rgba(255,255,255,.36);
        border-radius: 999px;
        background: rgba(0,0,0,.20);
        backdrop-filter: blur(10px);
        color: #FFF4D9;
        font-size: 11px;
        font-weight: 850;
        letter-spacing: .16em;
        text-transform: uppercase;
    }}

    .avian-intro-copy h1 {{
        margin: 1rem 0 .5rem;
        font-size: clamp(4rem,9.3vw,9.3rem);
        line-height: .82;
        letter-spacing: -.075em;
        font-weight: 950;
        color: #FFFDF4;
        text-shadow: 0 20px 60px rgba(0,0,0,.30);
    }}

    .avian-intro-copy h1 span {{
        color: #FFC96D;
    }}

    .avian-intro-copy p {{
        font-size: clamp(1rem,1.5vw,1.25rem);
        color: rgba(255,255,255,.82);
        margin: 1rem 0 0;
    }}

    .avian-chapter {{
        position: absolute;
        z-index: 13;
        inset: 0;
        display: grid;
        place-items: center;
        font-size: clamp(4rem,12vw,11rem);
        font-weight: 950;
        letter-spacing: .22em;
        color: rgba(255,247,225,.93);
        text-shadow: 0 20px 70px rgba(0,0,0,.55);
        pointer-events: none;
        opacity: 0;
        transform: scale(.86);
        transition: opacity .42s ease, transform .62s cubic-bezier(.2,.8,.2,1);
    }}

    #avian-cinematic-intro.phase-2:not(.phase-3) .chapter-one {{
        opacity: .82;
        transform: scale(1);
    }}

    #avian-cinematic-intro.phase-3:not(.phase-4) .chapter-two {{
        opacity: .82;
        transform: scale(1.04);
    }}

    .avian-final-mark {{
        position: absolute;
        inset: 0;
        z-index: 15;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 2rem;
        background: radial-gradient(circle at center,rgba(2,7,4,.20),rgba(2,7,4,.74) 58%,rgba(2,7,4,.90));
        opacity: 0;
        transform: scale(1.08);
        transition: opacity .55s ease, transform .7s cubic-bezier(.2,.8,.2,1);
        pointer-events: none;
    }}

    #avian-cinematic-intro.phase-4 .avian-final-mark {{
        opacity: 1;
        transform: scale(1);
    }}

    .final-overline {{
        color: #F4C56B;
        font-size: 11px;
        font-weight: 900;
        letter-spacing: .24em;
        text-transform: uppercase;
    }}

    .final-title {{
        margin-top: .8rem;
        font-size: clamp(3.3rem,7vw,7rem);
        line-height: .92;
        letter-spacing: -.06em;
        font-weight: 950;
        color: #F8FFF7;
    }}

    .final-sub {{
        margin-top: 1rem;
        color: rgba(233,242,233,.72);
        font-size: 13px;
        letter-spacing: .06em;
    }}

    .avian-scroll-meter {{
        position: absolute;
        z-index: 20;
        left: 6vw;
        right: 6vw;
        bottom: 42px;
        height: 2px;
        background: rgba(255,255,255,.22);
        overflow: hidden;
    }}

    .avian-scroll-meter span {{
        display: block;
        width: 100%;
        height: 100%;
        transform-origin: left center;
        transform: scaleX(0);
        background: linear-gradient(90deg,#85C98E,#F4C56B,#E8793D);
        box-shadow: 0 0 18px rgba(244,197,107,.65);
    }}

    .avian-scroll-hint {{
        position: absolute;
        z-index: 20;
        right: 6vw;
        bottom: 55px;
        color: rgba(255,255,255,.72);
        font-size: 10px;
        font-weight: 850;
        letter-spacing: .18em;
    }}

    .avian-scroll-hint b {{
        color: #F3C366;
        font-size: 18px;
        margin-left: 8px;
    }}

    /* --------------------------------------------------------
       LOOPING SOUND CONTROL
       -------------------------------------------------------- */
    #avian-sound-toggle {{
        position: fixed;
        z-index: 2147483200;
        right: 18px;
        top: 18px;
        display: inline-flex;
        align-items: center;
        gap: 9px;
        height: 38px;
        padding: 0 13px;
        border-radius: 999px;
        border: 1px solid rgba(255,255,255,.18);
        background: rgba(6,12,8,.54);
        color: #EAF4E9;
        backdrop-filter: blur(16px);
        font-size: 9px;
        font-weight: 850;
        letter-spacing: .12em;
        cursor: pointer;
        box-shadow: 0 10px 28px rgba(0,0,0,.28);
    }}

    #avian-sound-toggle .sound-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #8DDA90;
        box-shadow: 0 0 0 5px rgba(141,218,144,.07),0 0 16px rgba(141,218,144,.62);
        animation: soundPulse 1.7s ease-in-out infinite;
    }}

    #avian-sound-toggle.muted .sound-dot {{
        background: #BE7B69;
        box-shadow: none;
        animation: none;
    }}

    @keyframes soundPulse {{
        0%,100% {{ transform: scale(.85); }}
        50% {{ transform: scale(1.12); }}
    }}

    /* --------------------------------------------------------
       FEATHER + FIREFLY CURSOR
       -------------------------------------------------------- */
    body.avian-cursor * {{
        cursor: none !important;
    }}

    #avian-fx-root {{
        position: fixed;
        inset: 0;
        z-index: 2147483500;
        pointer-events: none;
    }}

    #avian-feather-cursor {{
        position: fixed;
        left: 0;
        top: 0;
        width: 34px;
        height: 34px;
        opacity: 0;
        pointer-events: none;
        will-change: transform;
        transition: opacity .18s ease;
    }}

    .feather-core {{
        position: absolute;
        left: 7px;
        top: 2px;
        width: 13px;
        height: 28px;
        border-radius: 75% 15% 75% 18%;
        background:
            linear-gradient(90deg,transparent 46%,rgba(255,255,255,.8) 49% 53%,transparent 56%),
            linear-gradient(145deg,#F6E4AF 0%,#A9D89D 44%,#3B7D56 100%);
        transform: rotate(13deg);
        filter: drop-shadow(0 0 7px rgba(169,216,157,.8));
    }}

    .feather-core:before,
    .feather-core:after {{
        content: '';
        position: absolute;
        left: 5px;
        width: 11px;
        height: 1px;
        background: rgba(255,255,255,.62);
        transform-origin: left center;
    }}

    .feather-core:before {{
        top: 10px;
        transform: rotate(-34deg);
    }}

    .feather-core:after {{
        top: 17px;
        transform: rotate(-30deg);
    }}

    .cursor-ring {{
        position: absolute;
        inset: -3px;
        border-radius: 50%;
        border: 1px solid rgba(244,197,107,.32);
        box-shadow: 0 0 15px rgba(141,218,144,.18);
        transition: transform .2s ease,border-color .2s ease;
    }}

    #avian-feather-cursor.hovered .cursor-ring {{
        transform: scale(1.35) rotate(20deg);
        border-color: rgba(244,197,107,.72);
    }}

    .avian-firefly {{
        position: fixed;
        left: 0;
        top: 0;
        width: 5px;
        height: 5px;
        border-radius: 50%;
        background: #E8D574;
        box-shadow: 0 0 8px #E8D574,0 0 18px rgba(232,213,116,.75);
        opacity: 0;
        pointer-events: none;
    }}

    /* --------------------------------------------------------
       SIDEBAR: ONLY FIVE DESTINATIONS, TRAIL-MARKER STYLE
       -------------------------------------------------------- */
    section[data-testid="stSidebar"] {{
        background:
            radial-gradient(circle at 30% 4%,rgba(104,170,112,.11),transparent 28%),
            linear-gradient(180deg,rgba(4,10,6,.98),rgba(5,9,7,.995)) !important;
        border-right: 1px solid rgba(145,184,150,.12);
    }}

    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.1rem;
    }}

    .avian-brand {{
        padding: 1.25rem 1.05rem 1.15rem;
        margin: .2rem 0 1rem;
        border-radius: 22px;
        background:
            radial-gradient(circle at 88% 8%,rgba(225,173,81,.12),transparent 28%),
            linear-gradient(145deg,rgba(255,255,255,.045),rgba(255,255,255,.012));
        border: 1px solid rgba(170,205,174,.12);
        box-shadow: 0 18px 44px rgba(0,0,0,.28);
    }}

    .avian-brand .brand-symbol {{
        width: 46px;
        height: 46px;
        border-radius: 15px;
        display: grid;
        place-items: center;
        background: linear-gradient(145deg,rgba(112,201,138,.17),rgba(229,184,90,.11));
        border: 1px solid rgba(188,221,188,.15);
        font-size: 22px;
        margin-bottom: .85rem;
    }}

    .avian-brand h2 {{
        margin: 0;
        color: #F4F8F2;
        font-size: 1.35rem;
        letter-spacing: -.025em;
    }}

    .avian-brand h2 span {{
        color: #E7BE69;
    }}

    .avian-brand p {{
        margin: .45rem 0 0;
        color: #819586;
        font-size: .72rem;
        line-height: 1.55;
    }}

    .trail-caption {{
        margin: .6rem .4rem .75rem;
        color: #64776A;
        font-size: 9px;
        font-weight: 900;
        letter-spacing: .17em;
        text-transform: uppercase;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] {{
        gap: .62rem;
        position: relative;
        padding-left: 8px;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"]:before {{
        content: '';
        position: absolute;
        left: 24px;
        top: 26px;
        bottom: 26px;
        width: 1px;
        background: linear-gradient(180deg,rgba(118,184,127,.05),rgba(118,184,127,.34),rgba(229,184,90,.28),rgba(118,184,127,.05));
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
        min-height: 52px;
        padding: .76rem .75rem .76rem 2.9rem !important;
        border-radius: 17px;
        border: 1px solid rgba(255,255,255,.055);
        background: rgba(255,255,255,.018);
        color: #86998B !important;
        transition: .24s ease;
        position: relative;
        overflow: hidden;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] > label:before {{
        content: '';
        position: absolute;
        left: 10px;
        top: 50%;
        width: 13px;
        height: 13px;
        transform: translateY(-50%) rotate(45deg);
        border-radius: 3px 9px 3px 9px;
        background: #0A120D;
        border: 1px solid rgba(133,196,140,.35);
        box-shadow: 0 0 0 5px rgba(116,184,124,.03);
        transition: .24s ease;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
        transform: translateX(5px);
        border-color: rgba(131,197,139,.22);
        color: #EAF2E8 !important;
        background: linear-gradient(90deg,rgba(104,175,115,.10),rgba(255,255,255,.015));
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
        transform: translateX(7px);
        color: #F6F9F4 !important;
        border-color: rgba(226,184,91,.30);
        background: linear-gradient(90deg,rgba(94,160,103,.14),rgba(229,184,90,.065));
        box-shadow: -3px 0 0 #E5B85A,0 12px 28px rgba(0,0,0,.25);
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked):before {{
        background: linear-gradient(145deg,#9CD497,#E7BC64);
        border-color: rgba(255,244,210,.75);
        box-shadow: 0 0 0 5px rgba(224,183,90,.07),0 0 22px rgba(130,200,139,.32);
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] input {{
        position: absolute !important;
        opacity: 0 !important;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] p {{
        margin: 0;
        font-size: .83rem;
        font-weight: 760;
        letter-spacing: .005em;
    }}

    /* --------------------------------------------------------
       DASHBOARD LANDING
       -------------------------------------------------------- */
    .dashboard-hero {{
        position: relative;
        min-height: 405px;
        padding: 3.05rem 3.1rem;
        border-radius: 30px;
        overflow: hidden;
        display: flex;
        align-items: flex-end;
        background:
            linear-gradient(90deg,rgba(4,11,7,.90) 0%,rgba(4,11,7,.61) 45%,rgba(4,11,7,.22) 78%),
            url("data:image/jpeg;base64,{IMAGE_B64}") center 58% / cover no-repeat;
        border: 1px solid rgba(196,219,191,.14);
        box-shadow: 0 30px 85px rgba(0,0,0,.42);
        margin-bottom: 1.35rem;
    }}

    .dashboard-hero:after {{
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg,transparent 48%,rgba(4,10,6,.46));
        pointer-events: none;
    }}

    .dashboard-hero-copy {{
        position: relative;
        z-index: 2;
        max-width: 900px;
    }}

    .hero-overline {{
        color: #EFC36C;
        font-size: 10px;
        font-weight: 900;
        letter-spacing: .18em;
        text-transform: uppercase;
    }}

    .dashboard-hero h1 {{
        margin: .75rem 0 .65rem;
        max-width: 950px;
        font-size: clamp(3.1rem,6vw,6.4rem);
        line-height: .90;
        letter-spacing: -.065em;
        color: #FAFEF8;
        font-weight: 950;
    }}

    .dashboard-hero h1 span {{
        color: #E9BC62;
    }}

    .dashboard-hero p {{
        margin: 0;
        max-width: 760px;
        color: rgba(237,245,236,.76);
        font-size: .98rem;
        line-height: 1.7;
    }}

    .hero-meta {{
        display: flex;
        gap: .55rem;
        flex-wrap: wrap;
        margin-top: 1.25rem;
    }}

    .hero-meta span {{
        padding: .48rem .72rem;
        border-radius: 999px;
        border: 1px solid rgba(255,255,255,.14);
        background: rgba(0,0,0,.24);
        color: #E6EFE5;
        font-size: .69rem;
        backdrop-filter: blur(10px);
    }}

    /* --------------------------------------------------------
       SECTION TITLES / KPI / PANELS
       -------------------------------------------------------- */
    .section-head {{
        margin: 1.55rem 0 .9rem;
    }}

    .section-eyebrow {{
        color: #C9A457;
        font-size: 9px;
        font-weight: 900;
        letter-spacing: .18em;
        text-transform: uppercase;
    }}

    .section-head h2 {{
        margin: .38rem 0 .25rem;
        color: #F1F7EF;
        font-size: 1.75rem;
        letter-spacing: -.025em;
    }}

    .section-head p {{
        margin: 0;
        color: #829687;
        font-size: .88rem;
        line-height: 1.6;
    }}

    .metric-card {{
        position: relative;
        min-height: 148px;
        padding: 1.2rem 1.22rem;
        border-radius: 22px;
        overflow: hidden;
        background:
            radial-gradient(circle at 90% 5%,rgba(229,184,90,.08),transparent 32%),
            linear-gradient(145deg,rgba(255,255,255,.045),rgba(255,255,255,.012));
        border: 1px solid rgba(181,213,183,.11);
        box-shadow: 0 16px 44px rgba(0,0,0,.27);
        backdrop-filter: blur(16px);
        transition: transform .26s ease,border-color .26s ease,box-shadow .26s ease;
    }}

    .metric-card:hover {{
        transform: translateY(-5px);
        border-color: rgba(146,207,153,.24);
        box-shadow: 0 24px 52px rgba(0,0,0,.32),0 0 28px rgba(115,183,124,.06);
    }}

    .metric-icon {{
        width: 40px;
        height: 40px;
        display: grid;
        place-items: center;
        border-radius: 13px;
        background: linear-gradient(145deg,rgba(109,185,120,.14),rgba(231,187,98,.10));
        border: 1px solid rgba(170,213,176,.13);
        font-size: 18px;
    }}

    .metric-label {{
        margin-top: .82rem;
        color: #829487;
        font-size: .66rem;
        text-transform: uppercase;
        font-weight: 900;
        letter-spacing: .09em;
    }}

    .metric-value {{
        margin-top: .14rem;
        color: #F5FAF3;
        font-size: 1.85rem;
        font-weight: 930;
    }}

    .metric-note {{
        color: #607367;
        font-size: .67rem;
        margin-top: .18rem;
    }}

    .chart-frame {{
        padding: .85rem .85rem .15rem;
        margin: .55rem 0 1rem;
        border-radius: 24px;
        background:
            linear-gradient(145deg,rgba(255,255,255,.038),rgba(255,255,255,.010));
        border: 1px solid rgba(180,212,182,.10);
        box-shadow: 0 20px 50px rgba(0,0,0,.26);
        backdrop-filter: blur(16px);
    }}

    .chart-frame.premium {{
        position: relative;
        overflow: hidden;
    }}

    .chart-frame.premium:before {{
        content: '';
        position: absolute;
        left: 0;
        right: 0;
        top: 0;
        height: 2px;
        background: linear-gradient(90deg,transparent,#6FBC7B,#E1B65C,#D8703A,transparent);
        opacity: .72;
    }}

    .chart-note {{
        padding: .9rem 1rem;
        border-radius: 17px;
        background: rgba(103,165,111,.055);
        border-left: 3px solid #81C68A;
        color: #A9BBAE;
        line-height: 1.6;
        font-size: .79rem;
        margin: .55rem 0 1rem;
    }}

    .chart-note strong {{
        color: #EAF2E8;
    }}

    .field-card {{
        min-height: 210px;
        padding: 1.2rem 1.25rem;
        border-radius: 22px;
        background:
            linear-gradient(145deg,rgba(255,255,255,.035),rgba(255,255,255,.008));
        border: 1px solid rgba(174,205,176,.10);
        box-shadow: 0 16px 42px rgba(0,0,0,.22);
    }}

    .field-card h3 {{
        margin: 0 0 .55rem;
        color: #F0F6EE;
        font-size: 1.03rem;
    }}

    .field-card p {{
        color: #819485;
        line-height: 1.65;
        font-size: .82rem;
    }}

    .field-tag {{
        display: inline-block;
        margin-bottom: .8rem;
        padding: .34rem .55rem;
        border-radius: 999px;
        background: rgba(228,183,89,.08);
        border: 1px solid rgba(228,183,89,.18);
        color: #D6B065;
        font-size: .62rem;
        font-weight: 900;
        letter-spacing: .08em;
        text-transform: uppercase;
    }}

    .stButton > button,
    .stDownloadButton > button {{
        min-height: 2.7rem;
        border-radius: 14px !important;
        border: 1px solid rgba(145,201,151,.24) !important;
        color: #EDF6EC !important;
        background: linear-gradient(135deg,rgba(94,160,103,.18),rgba(224,181,89,.08)) !important;
        font-weight: 780 !important;
    }}

    [data-testid="stSelectbox"] > div > div,
    [data-testid="stMultiSelect"] > div > div,
    [data-testid="stNumberInput"] > div > div {{
        border-radius: 14px !important;
        border-color: rgba(145,201,151,.16) !important;
        background: rgba(255,255,255,.028) !important;
    }}

    div[data-testid="stDataFrame"] {{
        border: 1px solid rgba(150,195,155,.12);
        border-radius: 18px;
        overflow: hidden;
    }}

    /* True 3D lab styling */
    .lab-banner {{
        position: relative;
        overflow: hidden;
        padding: 1.5rem 1.6rem;
        border-radius: 22px;
        background:
            radial-gradient(circle at 80% 10%,rgba(229,184,90,.12),transparent 30%),
            linear-gradient(130deg,rgba(91,156,99,.13),rgba(255,255,255,.015));
        border: 1px solid rgba(174,210,178,.13);
        margin-bottom: 1rem;
    }}

    .lab-banner h3 {{
        margin: 0;
        color: #F4F8F2;
        font-size: 1.25rem;
    }}

    .lab-banner p {{
        margin: .45rem 0 0;
        color: #869A8B;
        font-size: .82rem;
    }}

    .lab-badge {{
        display: inline-flex;
        align-items: center;
        gap: .45rem;
        padding: .34rem .58rem;
        border-radius: 999px;
        background: linear-gradient(90deg,#77B880,#D9AD59);
        color: #071008;
        font-size: .62rem;
        font-weight: 950;
        letter-spacing: .08em;
        text-transform: uppercase;
        margin-bottom: .65rem;
    }}

    @media (max-width: 900px) {{
        body.avian-cursor * {{ cursor: auto !important; }}
        #avian-feather-cursor,.avian-firefly {{ display:none !important; }}
        .dashboard-hero {{ padding:2.1rem 1.4rem; min-height:350px; }}
        .dashboard-hero h1 {{ font-size:3.2rem; }}
        .avian-scroll-hint {{ display:none; }}
    }}

    @media (prefers-reduced-motion: reduce) {{
        * {{
            animation-duration: .001ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: .001ms !important;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

inject_cinematic_layer()


# ============================================================
# DATA INGESTION / CLEANING
# ============================================================
def _safe_text(s: pd.Series, fill: str = "Unknown") -> pd.Series:
    # Critical: cast first, so all-NA float columns do not fail when strings are assigned.
    out = s.astype("object").copy()
    out = out.where(out.notna(), fill)
    out = out.astype(str).str.strip()
    out = out.replace({"": fill, "nan": fill, "None": fill, "<NA>": fill})
    return out


def read_workbook(path: Path, habitat: str) -> pd.DataFrame:
    xls = pd.ExcelFile(path)
    frames = []
    for sheet in xls.sheet_names:
        frame = pd.read_excel(path, sheet_name=sheet)
        frame["_Sheet"] = sheet
        frames.append(frame)
    df = pd.concat(frames, ignore_index=True, sort=False)
    df["Habitat"] = habitat
    if "Admin_Unit_Code" not in df.columns:
        df["Admin_Unit_Code"] = df["_Sheet"]
    return df


@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    if not FOREST_PATH.exists() or not GRASSLAND_PATH.exists():
        missing = [str(p) for p in [FOREST_PATH, GRASSLAND_PATH] if not p.exists()]
        raise FileNotFoundError("Missing packaged dataset(s): " + ", ".join(missing))

    forest = read_workbook(FOREST_PATH, "Forest")
    grass = read_workbook(GRASSLAND_PATH, "Grassland")
    df = pd.concat([forest, grass], ignore_index=True, sort=False)

    # Harmonize columns that differ across workbooks.
    if "NPSTaxonCode" not in df.columns:
        df["NPSTaxonCode"] = np.nan
    if "TaxonCode" in df.columns:
        df["NPSTaxonCode"] = df["NPSTaxonCode"].where(df["NPSTaxonCode"].notna(), df["TaxonCode"])

    text_cols = [
        "Admin_Unit_Code", "Sub_Unit_Code", "Site_Name", "Plot_Name", "Location_Type",
        "Observer", "Interval_Length", "ID_Method", "Distance", "Sex", "Common_Name",
        "Scientific_Name", "AOU_Code", "Sky", "Wind", "Disturbance", "Habitat",
    ]
    for c in text_cols:
        if c not in df.columns:
            df[c] = "Unknown"
        df[c] = _safe_text(df[c])

    for c in ["Temperature", "Humidity", "Year", "Visit"]:
        if c not in df.columns:
            df[c] = np.nan
        df[c] = pd.to_numeric(df[c], errors="coerce")

    for c in ["PIF_Watchlist_Status", "Regional_Stewardship_Status", "Flyover_Observed", "Initial_Three_Min_Cnt"]:
        if c not in df.columns:
            df[c] = False
        df[c] = df[c].fillna(False).astype(bool)

    df["Date"] = pd.to_datetime(df.get("Date"), errors="coerce")
    df["Month_Num"] = df["Date"].dt.month
    df["Month"] = df["Month_Num"].map(lambda x: MONTH_ORDER[int(x)-1] if pd.notna(x) and 1 <= int(x) <= 12 else "Unknown")
    df["Month_Short"] = df["Month_Num"].map(lambda x: MONTH_SHORT[int(x)-1] if pd.notna(x) and 1 <= int(x) <= 12 else "?")
    df["Season"] = df["Month_Num"].map(SEASON_MAP).fillna("Unknown")
    df["Watchlist"] = np.where(df["PIF_Watchlist_Status"], "Watchlist", "Not Watchlist")
    df["Stewardship"] = np.where(df["Regional_Stewardship_Status"], "Regional Priority", "Other")

    # Deduplicate exact duplicate observations without deleting legitimate repeated records.
    df = df.drop_duplicates().reset_index(drop=True)
    return df


try:
    DATA = load_data()
except Exception as exc:
    st.error(f"Unable to load packaged data: {exc}")
    st.stop()


# ============================================================
# CHART / UI HELPERS
# ============================================================
def section(title: str, subtitle: str, eyebrow: str = "FIELD INTELLIGENCE") -> None:
    st.markdown(
        f'<div class="section-head"><div class="section-eyebrow">{eyebrow}</div><h2>{title}</h2><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def metric(icon: str, label: str, value: str, note: str = "") -> str:
    return f"""
    <div class="metric-card">
      <div class="metric-icon">{icon}</div>
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-note">{note}</div>
    </div>
    """


def style_2d(fig: go.Figure, height: int = 450, legend: bool = True) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#B6C5B7", family="Arial"),
        margin=dict(l=42, r=28, t=64, b=46),
        showlegend=legend,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#91A899")),
        title=dict(font=dict(size=19, color="#F2F7F0"), x=.02, xanchor="left"),
        hoverlabel=dict(bgcolor="#0D1710", bordercolor="#91C597", font=dict(color="#F4F8F2")),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="rgba(180,210,182,.11)",
        tickfont=dict(color="#839687"),
        title_font=dict(color="#A6B7AA"),
    )
    fig.update_yaxes(
        gridcolor="rgba(180,210,182,.065)",
        zeroline=False,
        linecolor="rgba(180,210,182,.11)",
        tickfont=dict(color="#839687"),
        title_font=dict(color="#A6B7AA"),
    )
    return fig


def style_3d(fig: go.Figure, height: int = 610, camera: dict | None = None) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#B6C5B7", family="Arial"),
        margin=dict(l=0, r=0, t=60, b=0),
        title=dict(font=dict(size=19, color="#F2F7F0"), x=.02, xanchor="left"),
        scene=dict(
            bgcolor="rgba(0,0,0,0)",
            camera=camera or dict(eye=dict(x=1.48, y=1.48, z=1.12)),
            xaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(108,180,118,.12)", color="#9AAE9E"),
            yaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(228,181,88,.11)", color="#9AAE9E"),
            zaxis=dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="rgba(218,111,59,.10)", color="#9AAE9E"),
        ),
        hoverlabel=dict(bgcolor="#0D1710", bordercolor="#91C597", font=dict(color="#F4F8F2")),
    )
    return fig


def chart(fig: go.Figure, premium: bool = True, config: dict | None = None) -> None:
    cls = "chart-frame premium" if premium else "chart-frame"
    st.markdown(f'<div class="{cls}">', unsafe_allow_html=True)
    st.plotly_chart(
        fig,
        use_container_width=True,
        config=config or {"displayModeBar": False, "responsive": True},
    )
    st.markdown('</div>', unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<div class="chart-note">{text}</div>', unsafe_allow_html=True)


def richness(group: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    return (
        group.groupby(by, observed=True)
        .agg(Observations=("Common_Name", "size"), Species=("Common_Name", "nunique"))
        .reset_index()
    )


def top_species_table(group: pd.DataFrame, n: int = 16) -> pd.DataFrame:
    counts = (
        group.groupby(["Habitat", "Common_Name"], observed=True)
        .size().rename("Observations").reset_index()
    )
    totals = group.groupby("Habitat").size().rename("HabitatTotal")
    counts = counts.join(totals, on="Habitat")
    counts["Share"] = counts["Observations"] / counts["HabitatTotal"] * 100
    names = (
        counts.groupby("Common_Name")["Observations"].sum()
        .nlargest(n).index
    )
    return counts[counts["Common_Name"].isin(names)].copy()


# ============================================================
# SIDEBAR FILTERS + ONLY FIVE NAVIGATION DESTINATIONS
# ============================================================
st.sidebar.markdown(
    """
    <div class="avian-brand">
      <div class="brand-symbol">🪶</div>
      <h2>AVIAN <span>ATLAS</span></h2>
      <p>A field intelligence interface for bird diversity across Forest and Grassland ecosystems.</p>
    </div>
    <div class="trail-caption">Five trail stations</div>
    """,
    unsafe_allow_html=True,
)

PAGES = [
    "01  Overview",
    "02  Species & Habitat",
    "03  Seasons & Climate",
    "04  Conservation",
    "05  3D Ecology Lab",
]
page = st.sidebar.radio("Navigation", PAGES, label_visibility="collapsed")

st.sidebar.markdown('<div class="trail-caption">Live filters</div>', unsafe_allow_html=True)

habitat_options = ["Forest", "Grassland"]
selected_habitats = st.sidebar.multiselect("Habitat", habitat_options, default=habitat_options)

admin_options = sorted(x for x in DATA["Admin_Unit_Code"].dropna().unique() if x != "Unknown")
selected_admin = st.sidebar.multiselect("Admin unit", admin_options, default=[])

years = sorted(int(y) for y in DATA["Year"].dropna().unique())
if years:
    year_range = st.sidebar.slider("Year range", min(years), max(years), (min(years), max(years)))
else:
    year_range = (0, 9999)

species_options = sorted(x for x in DATA["Common_Name"].dropna().unique() if x != "Unknown")
selected_species = st.sidebar.multiselect("Species focus", species_options, default=[])

filtered = DATA.copy()
if selected_habitats:
    filtered = filtered[filtered["Habitat"].isin(selected_habitats)]
if selected_admin:
    filtered = filtered[filtered["Admin_Unit_Code"].isin(selected_admin)]
filtered = filtered[filtered["Year"].between(year_range[0], year_range[1], inclusive="both")]
if selected_species:
    filtered = filtered[filtered["Common_Name"].isin(selected_species)]

if filtered.empty:
    st.warning("The current filter combination has no observations. Change the sidebar filters.")
    st.stop()


# ============================================================
# SHARED LANDING HERO
# ============================================================
def landing(title: str, accent: str, copy: str) -> None:
    st.markdown(
        f"""
        <div class="dashboard-hero">
          <div class="dashboard-hero-copy">
            <div class="hero-overline">BIRD SPECIES OBSERVATION ANALYSIS</div>
            <h1>{title}<br><span>{accent}</span></h1>
            <p>{copy}</p>
            <div class="hero-meta">
              <span>{len(filtered):,} filtered observations</span>
              <span>{filtered['Common_Name'].nunique():,} species</span>
              <span>{filtered['Admin_Unit_Code'].nunique():,} admin units</span>
              <span>{filtered['Year'].min():.0f}–{filtered['Year'].max():.0f}</span>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 01 OVERVIEW
# ============================================================
if page.startswith("01"):
    landing(
        "Biodiversity,",
        "seen as a living system.",
        "A compact command view of abundance, richness, survey footprint and the strongest ecological signals in the selected habitat window.",
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(metric("🦅", "Observations", f"{len(filtered):,}", "individual observation records"), unsafe_allow_html=True)
    with c2:
        st.markdown(metric("🪶", "Unique species", f"{filtered['Common_Name'].nunique():,}", "community richness"), unsafe_allow_html=True)
    with c3:
        st.markdown(metric("🧭", "Survey plots", f"{filtered['Plot_Name'].nunique():,}", "distinct field plots"), unsafe_allow_html=True)
    with c4:
        risk_species = filtered.loc[filtered["PIF_Watchlist_Status"], "Common_Name"].nunique()
        st.markdown(metric("⚠", "Watchlist species", f"{risk_species:,}", "species needing attention"), unsafe_allow_html=True)

    section("Habitat signature", "Compare observation volume and species richness together instead of reading two disconnected charts.", "OVERVIEW")

    h = richness(filtered, ["Habitat"])
    fig = go.Figure()
    colors = {"Forest": FOREST_COLOR, "Grassland": GRASS_COLOR}
    for _, row in h.iterrows():
        fig.add_trace(go.Bar(
            x=[row["Habitat"]],
            y=[row["Observations"]],
            name=f"{row['Habitat']} observations",
            marker=dict(color=colors.get(row["Habitat"], MOSS), line=dict(color="rgba(255,255,255,.12)", width=1)),
            text=[f"{int(row['Observations']):,}"],
            textposition="outside",
            hovertemplate=f"<b>{row['Habitat']}</b><br>Observations: {int(row['Observations']):,}<br>Species: {int(row['Species'])}<extra></extra>",
        ))
        fig.add_annotation(
            x=row["Habitat"], y=row["Observations"] * .52,
            text=f"{int(row['Species'])} species",
            showarrow=False,
            font=dict(color="#071008", size=15),
            bgcolor="rgba(244,248,242,.72)",
            borderpad=7,
        )
    fig.update_layout(title="Habitat abundance + richness", barmode="group", yaxis_title="Observation records", xaxis_title="")
    chart(style_2d(fig, 430, False))

    section("Where diversity concentrates", "This matrix combines site breadth and species richness by administrative unit and habitat.")
    adm = richness(filtered, ["Admin_Unit_Code", "Habitat"])
    fig = px.scatter(
        adm,
        x="Observations", y="Species", size="Species", color="Habitat",
        text="Admin_Unit_Code",
        color_discrete_map=colors,
        size_max=52,
        title="Administrative-unit biodiversity portfolio",
        hover_data={"Observations": ":,", "Species": True, "Admin_Unit_Code": True},
    )
    fig.update_traces(textposition="top center", marker=dict(line=dict(width=1,color="rgba(255,255,255,.16)")))
    chart(style_2d(fig, 510, True))
    note("<strong>How to read it:</strong> points toward the upper-right combine greater sampling volume with greater species richness. Large separation between Forest and Grassland points for the same admin code signals habitat-specific community structure.")

    section("Field pulse", "Three compact signals replace decorative charts with immediately useful indicators.")
    a, b, c = st.columns(3)
    top_sp = filtered["Common_Name"].value_counts().head(1)
    top_name = top_sp.index[0] if len(top_sp) else "—"
    top_count = int(top_sp.iloc[0]) if len(top_sp) else 0
    watch_pct = 100 * filtered["PIF_Watchlist_Status"].mean()
    initial_pct = 100 * filtered["Initial_Three_Min_Cnt"].mean()
    with a:
        st.markdown(f'<div class="field-card"><span class="field-tag">Dominant species</span><h3>{top_name}</h3><p>{top_count:,} records in the current filter window. This highlights which species contributes most strongly to observed abundance.</p></div>', unsafe_allow_html=True)
    with b:
        st.markdown(f'<div class="field-card"><span class="field-tag">Conservation signal</span><h3>{watch_pct:.1f}% watchlist records</h3><p>Share of observation records belonging to PIF Watchlist species, useful for spotting higher-priority windows quickly.</p></div>', unsafe_allow_html=True)
    with c:
        st.markdown(f'<div class="field-card"><span class="field-tag">Detection pulse</span><h3>{initial_pct:.1f}% early detections</h3><p>Records detected within the initial three-minute interval, a compact indicator of encounter immediacy during surveys.</p></div>', unsafe_allow_html=True)


# ============================================================
# 02 SPECIES & HABITAT
# ============================================================
elif page.startswith("02"):
    landing(
        "Species communities,",
        "not just counts.",
        "Discover which birds dominate, which prefer one habitat, and how detection pathways differ between Forest and Grassland.",
    )

    section("Habitat preference lens", "A mirrored composition view shows which common species lean toward Forest or Grassland after normalizing by habitat survey volume.", "SPECIES")
    comp = top_species_table(filtered, 18)
    pivot = comp.pivot_table(index="Common_Name", columns="Habitat", values="Share", fill_value=0)
    for hcol in ["Forest", "Grassland"]:
        if hcol not in pivot.columns:
            pivot[hcol] = 0.0
    pivot["Total"] = pivot["Forest"] + pivot["Grassland"]
    pivot = pivot.sort_values("Total").tail(18)
    fig = go.Figure()
    fig.add_bar(y=pivot.index, x=-pivot["Forest"], orientation="h", name="Forest", marker_color=FOREST_COLOR,
                customdata=pivot["Forest"], hovertemplate="<b>%{y}</b><br>Forest share: %{customdata:.2f}%<extra></extra>")
    fig.add_bar(y=pivot.index, x=pivot["Grassland"], orientation="h", name="Grassland", marker_color=GRASS_COLOR,
                customdata=pivot["Grassland"], hovertemplate="<b>%{y}</b><br>Grassland share: %{customdata:.2f}%<extra></extra>")
    fig.update_layout(title="Mirrored habitat-composition profile", barmode="relative", xaxis_title="Share of habitat observations (%)")
    fig.update_xaxes(tickformat=".1f", ticktext=None)
    chart(style_2d(fig, 650, True))
    note("<strong>Why this is useful:</strong> raw counts can be biased by unequal survey volume. Normalizing each species by total observations in its habitat gives a cleaner habitat-composition signal.")

    section("Detection pathway", "Follow observations from habitat to identification method and then to conservation status.")
    sank = filtered.copy()
    method_keep = sank["ID_Method"].value_counts().head(6).index
    sank["Method2"] = np.where(sank["ID_Method"].isin(method_keep), sank["ID_Method"], "Other method")
    grouped = sank.groupby(["Habitat", "Method2", "Watchlist"]).size().reset_index(name="value")
    left = sorted(grouped["Habitat"].unique())
    mid = sorted(grouped["Method2"].unique())
    right = sorted(grouped["Watchlist"].unique())
    nodes = left + mid + right
    node_index = {n:i for i,n in enumerate(nodes)}
    links1 = grouped.groupby(["Habitat","Method2"])["value"].sum().reset_index()
    links2 = grouped.groupby(["Method2","Watchlist"])["value"].sum().reset_index()
    src = [node_index[a] for a in links1["Habitat"]] + [node_index[a] for a in links2["Method2"]]
    tgt = [node_index[b] for b in links1["Method2"]] + [node_index[b] for b in links2["Watchlist"]]
    val = links1["value"].tolist() + links2["value"].tolist()
    node_colors = [FOREST_COLOR if n=="Forest" else GRASS_COLOR if n=="Grassland" else DANGER if n=="Watchlist" else "#829987" for n in nodes]
    fig = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(label=nodes, color=node_colors, pad=18, thickness=18, line=dict(color="rgba(255,255,255,.14)", width=.5)),
        link=dict(source=src, target=tgt, value=val, color="rgba(132,174,136,.18)"),
    ))
    fig.update_layout(title="Habitat → detection method → conservation signal")
    chart(style_2d(fig, 560, False))

    section("Species × habitat heatmap", "Top species are compared by observation share, revealing clusters that simple top-10 bars hide.")
    top_names = filtered["Common_Name"].value_counts().head(24).index
    heat = filtered[filtered["Common_Name"].isin(top_names)].groupby(["Common_Name","Habitat"]).size().unstack(fill_value=0)
    heat = heat.div(heat.sum(axis=1), axis=0) * 100
    heat = heat.sort_values(by=list(heat.columns), ascending=False)
    fig = go.Figure(go.Heatmap(
        z=heat.values,
        x=heat.columns,
        y=heat.index,
        colorscale=[[0,"#0B1510"],[.35,"#3A7450"],[.72,"#9BCB87"],[1,"#F0C169"]],
        colorbar=dict(title="Share %"),
        hovertemplate="<b>%{y}</b><br>%{x}: %{z:.1f}%<extra></extra>",
    ))
    fig.update_layout(title="Habitat affinity of frequently observed species")
    chart(style_2d(fig, 680, False))


# ============================================================
# 03 SEASONS & CLIMATE
# ============================================================
elif page.startswith("03"):
    landing(
        "Seasonal movement,",
        "through climate space.",
        "Connect time, temperature and humidity to species richness so seasonal activity is interpreted in ecological context rather than as a standalone timeline.",
    )

    section("Year × month observation calendar", "A survey-activity calendar exposes temporal gaps, peaks and changes in effort.", "TEMPORAL")
    temp = filtered.dropna(subset=["Year","Month_Num"]).copy()
    calendar = temp.groupby(["Year","Month_Num"]).size().unstack(fill_value=0)
    calendar = calendar.reindex(columns=range(1,13), fill_value=0)
    fig = go.Figure(go.Heatmap(
        z=calendar.values,
        x=MONTH_SHORT,
        y=[str(int(y)) for y in calendar.index],
        colorscale=[[0,"#08100B"],[.25,"#234A32"],[.55,"#6DAF75"],[.78,"#D0AC58"],[1,"#E97A3D"]],
        colorbar=dict(title="Records"),
        hovertemplate="Year %{y}<br>%{x}: %{z:,} observations<extra></extra>",
    ))
    fig.update_layout(title="Temporal survey intensity")
    chart(style_2d(fig, 470, False))

    section("Climate niche bubbles", "Each bubble aggregates observations into temperature–humidity bins; size is species richness and color is observation intensity.")
    climate = filtered.dropna(subset=["Temperature","Humidity"]).copy()
    if not climate.empty:
        climate["TempBin"] = (climate["Temperature"] / 2).round() * 2
        climate["HumBin"] = (climate["Humidity"] / 5).round() * 5
        agg = climate.groupby(["Habitat","TempBin","HumBin"]).agg(
            Observations=("Common_Name","size"),
            Species=("Common_Name","nunique"),
        ).reset_index()
        agg = agg[agg["Observations"] >= max(2, int(agg["Observations"].quantile(.10)))]
        fig = px.scatter(
            agg,
            x="TempBin", y="HumBin", size="Species", color="Observations",
            facet_col="Habitat" if agg["Habitat"].nunique()>1 else None,
            color_continuous_scale=[[0,"#2D5B3E"],[.55,"#8DC98C"],[1,"#E8B95B"]],
            size_max=44,
            title="Ecological climate niche",
            labels={"TempBin":"Temperature (°)","HumBin":"Humidity (%)"},
            hover_data={"Species":True,"Observations":":,"},
        )
        chart(style_2d(fig, 520, False))
    else:
        st.info("Temperature/humidity data are not available in the current filter.")

    section("Seasonal richness wheel", "A polar profile highlights how richness and observations rotate through the four seasons.")
    seas = richness(filtered[filtered["Season"] != "Unknown"], ["Habitat","Season"])
    order = ["Spring","Summer","Autumn","Winter"]
    fig = go.Figure()
    for habitat in seas["Habitat"].unique():
        q = seas[seas["Habitat"]==habitat].set_index("Season").reindex(order).fillna(0)
        fig.add_trace(go.Scatterpolar(
            r=q["Species"].tolist()+[q["Species"].iloc[0]],
            theta=order+[order[0]],
            fill="toself",
            name=habitat,
            line=dict(color=FOREST_COLOR if habitat=="Forest" else GRASS_COLOR, width=2),
            opacity=.68,
        ))
    fig.update_layout(
        title="Seasonal species-richness profile",
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(gridcolor="rgba(175,205,176,.10)",tickfont=dict(color="#819486")),
            angularaxis=dict(gridcolor="rgba(175,205,176,.10)",tickfont=dict(color="#AABCAA")),
        )
    )
    chart(style_2d(fig, 520, True))


# ============================================================
# 04 CONSERVATION
# ============================================================
elif page.startswith("04"):
    landing(
        "Conservation signals,",
        "made actionable.",
        "Move from general biodiversity counts to the species, places and habitat contexts carrying the strongest watchlist or regional stewardship signal.",
    )

    section("Priority landscape", "Treemap area represents record volume; color intensity represents the proportion of watchlist observations.", "CONSERVATION")
    risk = filtered.groupby(["Habitat","Admin_Unit_Code"]).agg(
        Observations=("Common_Name","size"),
        WatchlistRecords=("PIF_Watchlist_Status","sum"),
        WatchlistSpecies=("Common_Name", lambda s: s[filtered.loc[s.index,"PIF_Watchlist_Status"]].nunique()),
    ).reset_index()
    risk["WatchlistRate"] = np.where(risk["Observations"]>0, risk["WatchlistRecords"]/risk["Observations"]*100,0)
    fig = px.treemap(
        risk,
        path=[px.Constant("Survey Landscape"),"Habitat","Admin_Unit_Code"],
        values="Observations",
        color="WatchlistRate",
        color_continuous_scale=[[0,"#244632"],[.55,"#D2AE59"],[1,"#DE6B50"]],
        title="Conservation-priority landscape",
        hover_data={"WatchlistRate":":.1f","WatchlistSpecies":True,"Observations":":,"},
    )
    fig.update_traces(marker=dict(line=dict(width=1,color="rgba(255,255,255,.12)")))
    chart(style_2d(fig, 580, False))

    section("Species priority matrix", "Species in the upper-right combine more observations with stronger conservation flags, making them useful review candidates.")
    sp = filtered.groupby("Common_Name").agg(
        Observations=("Common_Name","size"),
        Watchlist=("PIF_Watchlist_Status","max"),
        Stewardship=("Regional_Stewardship_Status","max"),
        Habitats=("Habitat","nunique"),
    ).reset_index()
    sp["PriorityScore"] = sp["Watchlist"].astype(int)*2 + sp["Stewardship"].astype(int)
    sp["Priority"] = sp["PriorityScore"].map({0:"Standard",1:"Stewardship",2:"Watchlist",3:"Watchlist + Stewardship"})
    sp = sp.sort_values("Observations", ascending=False).head(70)
    color_map = {"Standard":"#63806A","Stewardship":"#D4AC55","Watchlist":"#DD775D","Watchlist + Stewardship":"#F05252"}
    fig = px.scatter(
        sp,
        x="Observations", y="PriorityScore", size="Observations", color="Priority",
        hover_name="Common_Name", color_discrete_map=color_map,
        labels={"PriorityScore":"Conservation priority score"},
        title="Species conservation priority matrix",
        size_max=34,
    )
    fig.update_yaxes(tickvals=[0,1,2,3],ticktext=["Standard","Stewardship","Watchlist","Both"])
    chart(style_2d(fig, 520, True))

    section("Priority species table", "A focused table for field review and stakeholder discussion.")
    priority_species = filtered.groupby("Common_Name").agg(
        Observations=("Common_Name","size"),
        Habitats=("Habitat",lambda x:", ".join(sorted(set(x)))),
        AdminUnits=("Admin_Unit_Code","nunique"),
        Watchlist=("PIF_Watchlist_Status","max"),
        RegionalStewardship=("Regional_Stewardship_Status","max"),
    ).reset_index()
    priority_species = priority_species[(priority_species["Watchlist"]) | (priority_species["RegionalStewardship"])]
    priority_species = priority_species.sort_values(["Watchlist","RegionalStewardship","Observations"], ascending=[False,False,False]).head(40)
    st.dataframe(priority_species, use_container_width=True, hide_index=True, height=520)


# ============================================================
# 05 TRUE 3D ECOLOGY LAB
# ============================================================
else:
    landing(
        "Ecology in",
        "three dimensions.",
        "Use true Plotly 3D views to inspect richness across time and climate. Drag, rotate and zoom — these charts are analytical, not decorative.",
    )

    st.markdown(
        '<div class="lab-banner"><span class="lab-badge">Live 3D • drag to rotate</span><h3>Ecological Landscape Lab</h3><p>Three complementary views: temporal richness terrain, climate-richness cloud and admin-unit biodiversity towers.</p></div>',
        unsafe_allow_html=True,
    )

    section("3D temporal richness terrain", "The surface height is species richness for each year × month cell. Peaks show periods where community richness was highest.", "3D LAB")
    tt = filtered.dropna(subset=["Year","Month_Num"]).groupby(["Year","Month_Num"])["Common_Name"].nunique().reset_index(name="Species")
    if not tt.empty:
        years3 = sorted(tt["Year"].astype(int).unique())
        months3 = list(range(1,13))
        z = np.zeros((len(years3),12),dtype=float)
        lookup={(int(r.Year),int(r.Month_Num)):r.Species for r in tt.itertuples()}
        for yi,y in enumerate(years3):
            for mi,m in enumerate(months3):
                z[yi,mi]=lookup.get((y,m),0)
        fig = go.Figure(go.Surface(
            x=np.array(months3), y=np.array(years3), z=z,
            colorscale=[[0,"#0B1710"],[.28,"#2D6841"],[.56,"#79B97C"],[.78,"#E0B55B"],[1,"#E36E39"]],
            contours=dict(z=dict(show=True,usecolormap=True,highlightcolor="#FFF0C2",project_z=True)),
            colorbar=dict(title="Species"),
            hovertemplate="Month %{x}<br>Year %{y}<br>Species %{z:.0f}<extra></extra>",
        ))
        fig.update_layout(title="Species richness terrain", scene=dict(xaxis_title="Month",yaxis_title="Year",zaxis_title="Unique species"))
        chart(style_3d(fig, 650), config={"displayModeBar":True,"scrollZoom":True})

    section("3D climate-richness cloud", "Each point is a temperature–humidity bin. Height represents species richness, while color separates habitats.")
    clim = filtered.dropna(subset=["Temperature","Humidity"]).copy()
    if not clim.empty:
        clim["TempBin"]=(clim["Temperature"]/2).round()*2
        clim["HumBin"]=(clim["Humidity"]/5).round()*5
        g=clim.groupby(["Habitat","TempBin","HumBin"]).agg(Observations=("Common_Name","size"),Species=("Common_Name","nunique")).reset_index()
        g=g[g["Observations"]>=max(2,int(g["Observations"].quantile(.10)))]
        fig=go.Figure()
        for habitat,color in [("Forest",FOREST_COLOR),("Grassland",GRASS_COLOR)]:
            q=g[g["Habitat"]==habitat]
            if q.empty: continue
            sizes=np.clip(np.sqrt(q["Observations"])*2.0,5,24)
            fig.add_trace(go.Scatter3d(
                x=q["TempBin"],y=q["HumBin"],z=q["Species"],
                mode="markers",name=habitat,
                marker=dict(size=sizes,color=color,opacity=.72,line=dict(width=.6,color="rgba(255,255,255,.25)")),
                customdata=np.stack([q["Observations"]],axis=-1),
                hovertemplate=f"<b>{habitat}</b><br>Temp %{{x}}<br>Humidity %{{y}}<br>Species %{{z}}<br>Records %{{customdata[0]:,}}<extra></extra>",
            ))
        fig.update_layout(title="Climate niche in 3D",scene=dict(xaxis_title="Temperature",yaxis_title="Humidity",zaxis_title="Species richness"))
        chart(style_3d(fig, 640), config={"displayModeBar":True,"scrollZoom":True})

    section("3D biodiversity towers", "Each tower is an administrative unit × habitat combination. Tower height is unique species richness and footprint reflects observation volume.")
    towers=richness(filtered,["Admin_Unit_Code","Habitat"]).sort_values("Species",ascending=False).head(24).reset_index(drop=True)
    fig=go.Figure()
    for i,row in towers.iterrows():
        x0=i-.32; x1=i+.32
        y0=0; y1=max(.35,np.sqrt(row["Observations"])/20)
        z0=0; z1=float(row["Species"])
        x=[x0,x0,x1,x1,x0,x0,x1,x1]
        y=[y0,y1,y1,y0,y0,y1,y1,y0]
        zc=[z0,z0,z0,z0,z1,z1,z1,z1]
        color=FOREST_COLOR if row["Habitat"]=="Forest" else GRASS_COLOR
        fig.add_trace(go.Mesh3d(
            x=x,y=y,z=zc,
            i=[0,0,0,1,1,2,3,4,4,5,6,6],
            j=[1,2,4,2,5,3,7,5,6,6,7,2],
            k=[2,4,5,5,6,7,2,6,7,1,3,7],
            color=color,opacity=.90,flatshading=True,showscale=False,
            lighting=dict(ambient=.55,diffuse=.80,specular=.45,roughness=.35),
            hovertemplate=f"<b>{row['Admin_Unit_Code']} • {row['Habitat']}</b><br>Species: {int(row['Species'])}<br>Observations: {int(row['Observations']):,}<extra></extra>",
            name=f"{row['Admin_Unit_Code']} {row['Habitat']}",
        ))
    fig.update_layout(
        title="Administrative biodiversity towers",
        showlegend=False,
        scene=dict(
            xaxis=dict(title="Admin unit / habitat index",tickvals=list(range(len(towers))),ticktext=[f"{r.Admin_Unit_Code}-{r.Habitat[0]}" for r in towers.itertuples()]),
            yaxis_title="Sampling footprint",
            zaxis_title="Unique species",
        )
    )
    chart(style_3d(fig, 690, camera=dict(eye=dict(x=1.65,y=1.55,z=1.18))), config={"displayModeBar":True,"scrollZoom":True})

    note("<strong>3D interpretation:</strong> use the terrain for temporal biodiversity peaks, the climate cloud for environmental niches, and the towers for spatial prioritization. Each view answers a different ecological question, so none is included only for visual effect.")


# ============================================================
# FOOTER / DATA ACCESS
# ============================================================
st.markdown("<hr>", unsafe_allow_html=True)
with st.expander("Field data explorer"):
    st.caption("Filtered records used by the current dashboard state.")
    cols = [
        "Habitat","Admin_Unit_Code","Plot_Name","Year","Date","Common_Name","Scientific_Name",
        "ID_Method","Distance","Sex","Temperature","Humidity","PIF_Watchlist_Status","Regional_Stewardship_Status"
    ]
    show_cols=[c for c in cols if c in filtered.columns]
    st.dataframe(filtered[show_cols].head(2500), use_container_width=True, hide_index=True, height=520)
    csv=filtered[show_cols].to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered CSV", csv, "avian_filtered_data.csv", "text/csv")

st.markdown(
    """
    <div style="margin-top:2.3rem;padding:1.1rem 1.2rem;border-top:1px solid rgba(170,205,174,.09);display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;color:#607367;font-size:.72rem;">
      <span>AVIAN ATLAS • Bird Species Observation Analysis</span>
      <span>Streamlit • Plotly • Biodiversity Intelligence</span>
    </div>
    """,
    unsafe_allow_html=True,
)