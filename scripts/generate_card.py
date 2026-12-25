#!/usr/bin/env python3
"""
Matrix-Hacker-Pro animated SVG profile suite generator for GitHub README.

Generates a full cohesive suite of self-contained animated SVGs in assets/:
  - assets/banner.svg                              Matrix rain + glitch neon hero banner
  - assets/btn-github.svg, btn-email.svg,
    btn-fb.svg, btn-page.svg                       Clickable Matrix HUD social buttons
  - assets/profile.svg                             Neofetch terminal with hologram-scanned
                                                   ASCII avatar, UTC+7 timezone, daily quote,
                                                   live stats, animated language bars & prompt
  - assets/stats.svg                               4 KPI streak cards + 30-day neon area chart
  - assets/stack.svg                               Categorized Matrix HUD tech stack panel
  - assets/repo-1.svg .. assets/repo-4.svg         Clickable 2x2 active/featured repo cards
  - assets/github-contribution-grid-snake-dark.svg Animated neon snake on 52-week grid
  - assets/footer.svg                              Animated multi-layer neon wave footer

Also auto-updates the clickable repo URLs between <!-- REPOS_START --> and <!-- REPOS_END -->
in README.md whenever live GitHub repository URLs are fetched.
"""

import datetime as dt
import glob
import os
import random
import re
import sys
from xml.sax.saxutils import escape as xml_escape

random.seed(42)

LOGIN = os.environ.get("GITHUB_LOGIN", "bugnhieuqua")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = os.environ.get("OUT_PATH", "assets/profile.svg")
ASSETS_DIR = os.path.dirname(OUT_PATH) or "assets"

DISPLAY_NAME = "Nguyễn Đại Thắng"
BANNER_SUBTITLE = "CS Student  •  3D Web & Interactive Design  •  Unity C# & Software Dev"
EMAIL = "daithang558@gmail.com"

DAILY_QUOTES = [
    "Talk is cheap. Show me the code. — Linus Torvalds",
    "First, solve the problem. Then, write the code. — John Johnson",
    "Simplicity is the soul of efficiency. — Austin Freeman",
    "Make it work, make it right, make it fast. — Kent Beck",
    "Code is like humor. When you have to explain it, it's bad.",
    "Programs must be written for people to read. — Harold Abelson",
    "Fix the cause, not the symptom. — Steve Maguire",
    "Clean code always looks like it was written by someone who cares.",
]

PROFILE_FIELDS = [
    ("Role", "cs student"),
    ("Focus", "web, 3d & software development"),
    ("Environment", "windows, vscode, visual studio, git"),
    ("Timezone", "UTC+7 (Vietnam)"),
    ("Contact.GitHub", f"github.com/{LOGIN}"),
    ("Contact.Email", EMAIL),
]

STACK_GROUPS = [
    ("LANGUAGES", [
        ("HTML5", "#e34f26"),
        ("CSS3", "#264de4"),
        ("JavaScript", "#f7df1e"),
        ("TypeScript", "#3178c6"),
        ("C#", "#9b4f96"),
        ("C++", "#00599c"),
        ("SQL", "#3ddc84"),
    ]),
    ("3D / GAME / WEB", [
        ("Three.js", "#00ff66"),
        ("Unity", "#d4f7e2"),
        ("WebGL", "#39e0d0"),
        ("Tailwind CSS", "#38bdf8"),
    ]),
    ("DATABASES & TOOLS", [
        ("SQL Server", "#e8384f"),
        ("PostgreSQL", "#4d8cff"),
        ("Visual Studio", "#b16cff"),
        ("VS Code", "#5dc9f2"),
        ("Git & GitHub", "#3ddc84"),
        ("Ollama", "#e8fff2"),
    ]),
]

FALLBACK_REPOS = [
    {"name": "NOVIARA", "description": "Active software & web project on GitHub", "language": "JavaScript", "stars": 0, "forks": 0, "updated": "2026-12", "html_url": ""},
    {"name": "GiangSinh", "description": "Interactive 3D Christmas web experience", "language": "HTML", "stars": 0, "forks": 0, "updated": "2026-12", "html_url": ""},
    {"name": "datahub", "description": "Data management & tooling repository", "language": "TypeScript", "stars": 0, "forks": 0, "updated": "2026-12", "html_url": ""},
    {"name": "AI_Chatbot", "description": "AI chatbot web application", "language": "JavaScript", "stars": 0, "forks": 0, "updated": "2026-12", "html_url": ""},
]

# ---- Matrix Hacker color scheme --------------------------------------------
BG_COLOR = "#070c08"
CARD_BG = "#0c140e"
TITLEBAR_COLOR = "#101a13"
TITLE_TEXT_COLOR = "#6ea880"
ACCENT = "#3ddc84"
NEON = "#00ff66"
LABEL_COLOR = "#d9ffe6"
VALUE_COLOR = "#4ef296"
MUTED_COLOR = "#5b8569"
BORDER_COLOR = "#1a3824"
PALETTE = [
    "#070c08", "#003b00", "#008f11", "#00ff41",
    "#3ddc84", "#70f5a8", "#b5f7d2", "#e8fff2",
]

PROMPT_COMMANDS = [
    "cs student @ nghe an (UTC+7)",
    "3d web & unity c# developer",
    "building interactive experiences",
]
PROMPT_TYPE_SPEED = 0.072
PROMPT_DELETE_SPEED = 0.040
PROMPT_HOLD_TIME = 1.2
PROMPT_GAP_TIME = 0.35
PROMPT_CHAR_W = 9.0

RAMP = " .:-=+*#%@"
CELL_W = 8.4
CELL_H = 15.0
ART_COLS = 40
TITLEBAR_H = 36

LANG_COLORS = {
    "HTML": "#e34f26",
    "CSS": "#563d7c",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "C#": "#178600",
    "C++": "#f34b7d",
    "Python": "#3572A5",
    "Java": "#b07219",
    "Shell": "#89e051",
    "SQL": "#e38c00",
    "ShaderLab": "#222c37",
    "HLSL": "#aace60",
}


def find_avatar():
    explicit = os.environ.get("AVATAR_PATH")
    if explicit and os.path.exists(explicit):
        return explicit
    for pattern in ("assets/Thang.*", "assets/avatar.*", "avatar.*", ".github/avatar.*"):
        matches = glob.glob(pattern)
        if matches:
            return matches[0]
    return None


def ascii_rows_from_image(path):
    from PIL import Image, ImageEnhance, ImageOps
    import numpy as np

    img = Image.open(path).convert("RGBA")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))

    arr = np.array(img).astype(np.float32)
    rgb = arr[..., :3]
    alpha = arr[..., 3]

    has_real_alpha = alpha.min() < 250
    if not has_real_alpha:
        m = max(2, int(side * 0.05))
        corners = np.concatenate([
            rgb[0:m, 0:m].reshape(-1, 3),
            rgb[0:m, -m:].reshape(-1, 3),
            rgb[-m:, 0:m].reshape(-1, 3),
            rgb[-m:, -m:].reshape(-1, 3),
        ], axis=0)
        bg_color = np.median(corners, axis=0)
        dist = np.sqrt(((rgb - bg_color) ** 2).sum(axis=-1))
        alpha = np.clip((dist - 36.0) * 6.5, 0, 255)

    rows = max(1, round(ART_COLS * (CELL_W / CELL_H)))

    mask_img = Image.fromarray(alpha.astype(np.uint8), mode="L").resize((ART_COLS, rows), Image.LANCZOS)
    gray_raw = Image.fromarray(rgb.astype(np.uint8)).convert("L")
    gray_raw = ImageOps.autocontrast(gray_raw, cutoff=2)
    gray_raw = ImageEnhance.Contrast(gray_raw).enhance(1.35)
    gray_img = gray_raw.resize((ART_COLS, rows), Image.LANCZOS)

    mask_px = mask_img.load()
    gray_px = gray_img.load()

    out_rows = []
    for y in range(rows):
        line = []
        for x in range(ART_COLS):
            fg = mask_px[x, y] / 255.0
            if fg < 0.20:
                line.append(" ")
                continue
            lum = (gray_px[x, y] / 255.0) ** 0.9
            idx = min(len(RAMP) - 1, max(1, int(lum * len(RAMP))))
            line.append(RAMP[idx])
        out_rows.append("".join(line))
    return out_rows


def ascii_rows_dragon():
    rows_n = max(1, round(ART_COLS * (CELL_W / CELL_H)))
    mid_chars = ":;.+*"

    def in_dragon(x, y):
        nx = (x - ART_COLS * 0.42) / (ART_COLS / 2)
        ny = (y - rows_n * 0.5) / (rows_n / 2)
        r = (nx ** 2 + ny ** 2) ** 0.5
        theta = (nx * 3.4 + ny * 2.1)
        spiral = abs((r * 5.0 - theta) % 2.0 - 1.0) < 0.22
        return spiral and r < 0.9

    out_rows = []
    for y in range(rows_n):
        line = []
        for x in range(ART_COLS):
            if in_dragon(x, y):
                line.append(" " if random.random() < 0.12 else random.choice(mid_chars))
            else:
                line.append(" ")
        out_rows.append("".join(line))
    return out_rows


def build_prompt_typing_svg(commands, x, y):
    if not commands:
        commands = [""]

    durations = []
    for cmd in commands:
        n = max(1, len(cmd))
        durations.append(n * PROMPT_TYPE_SPEED + PROMPT_HOLD_TIME + n * PROMPT_DELETE_SPEED + PROMPT_GAP_TIME)
    total = sum(durations)
    max_w = max(len(c) for c in commands) * PROMPT_CHAR_W

    keyframes_css = []
    cursor_stops = []
    groups_svg = []
    t = 0.0
    for i, cmd in enumerate(commands):
        n = max(1, len(cmd))
        full_w = n * PROMPT_CHAR_W
        type_dur = n * PROMPT_TYPE_SPEED
        delete_dur = n * PROMPT_DELETE_SPEED

        t_start = t
        t_type_end = t_start + type_dur
        t_hold_end = t_type_end + PROMPT_HOLD_TIME
        t_delete_end = t_hold_end + delete_dur
        t = t_delete_end + PROMPT_GAP_TIME

        def pct(sec):
            return round(max(0.0, min(100.0, sec / total * 100)), 3)

        stops = [
            (0, 0, "steps(1, jump-end)"),
            (pct(t_start), 0, f"steps({n}, jump-end)"),
            (pct(t_type_end), full_w, "steps(1, jump-end)"),
            (pct(t_hold_end), full_w, f"steps({n}, jump-end)"),
            (pct(t_delete_end), 0, "steps(1, jump-end)"),
            (100, 0, "steps(1, jump-end)"),
        ]
        seen = []
        for p, w, tf in stops:
            if seen and seen[-1][0] == p:
                seen[-1] = (p, w, tf)
            else:
                seen.append((p, w, tf))

        body = " ".join(
            f"{p}% {{ width: {w:.1f}px; animation-timing-function: {tf}; }}" for p, w, tf in seen
        )
        keyframes_css.append(f"@keyframes promptClip{i} {{ {body} }}")
        cursor_stops.extend(seen)

        groups_svg.append(f'''
      <clipPath id="promptClip{i}">
        <rect x="{x}" y="{y-14}" width="{full_w:.1f}" height="20" class="promptClipRect{i}" />
      </clipPath>''')

    text_svg = []
    for i, cmd in enumerate(commands):
        full_w = max(1, len(cmd)) * PROMPT_CHAR_W
        text_svg.append(
            f'\n      <text x="{x}" y="{y}" class="promptcmd" clip-path="url(#promptClip{i})" '
            f'textLength="{full_w:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{xml_escape(cmd)}</text>'
        )

    clip_anim_css = "\n".join(
        f".promptClipRect{i} {{ animation: promptClip{i} {total:.3f}s infinite; }}"
        for i in range(len(commands))
    )

    cursor_body = " ".join(
        f"{p}% {{ transform: translateX({w:.1f}px); animation-timing-function: {tf}; }}"
        for p, w, tf in cursor_stops
    )
    cursor_css = (
        f"@keyframes promptCursorMove {{ {cursor_body} }}\n      "
        f".promptcursor {{ animation: promptCursorMove {total:.3f}s infinite, blink 1s steps(1) infinite; }}"
    )

    cursor_svg = f'<rect x="{x:.1f}" y="{y-14:.1f}" width="8" height="16" class="promptcursor" />'
    style = "\n      ".join(keyframes_css) + "\n      " + clip_anim_css + "\n      " + cursor_css
    defs = "".join(groups_svg)
    return style, defs, "".join(text_svg), cursor_svg, max_w


def fetch_github_stats(login, token):
    stats = {
        "repos": "N/A",
        "stars": "N/A",
        "followers": "N/A",
        "contributions": "N/A",
        "top_languages": "N/A",
        "language_breakdown": [],
        "featured_repos": [],
        "contribution_grid": [],
        "daily_counts": [],        # chronological list of (date_str, count)
        "current_streak": 0,
        "longest_streak": 0,
        "active_days": 0,
    }
    try:
        import requests

        headers = {"Accept": "application/vnd.github+json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        user_resp = requests.get(f"https://api.github.com/users/{login}", headers=headers, timeout=15)
        user_resp.raise_for_status()
        user = user_resp.json()
        stats["followers"] = str(user.get("followers", "N/A"))
        stats["repos"] = str(user.get("public_repos", "N/A"))

        repos = []
        repos_url = f"https://api.github.com/users/{login}/repos?per_page=100&type=owner"
        seen_repo_urls = set()
        while repos_url:
            if repos_url in seen_repo_urls:
                raise ValueError("GitHub repository pagination returned a repeated URL")
            seen_repo_urls.add(repos_url)
            repos_resp = requests.get(repos_url, headers=headers, timeout=15)
            repos_resp.raise_for_status()
            page_repos = repos_resp.json()
            if not isinstance(page_repos, list):
                raise ValueError("GitHub repository response was not a list")
            repos.extend(page_repos)
            repos_url = repos_resp.links.get("next", {}).get("url")

        own_repos = [r for r in repos if not r.get("fork")]
        stats["stars"] = str(sum(r.get("stargazers_count", 0) for r in own_repos))

        showcase = [r for r in own_repos if r.get("name", "").lower() != login.lower()]
        showcase.sort(
            key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at") or ""),
            reverse=True,
        )
        for r in showcase[:4]:
            pushed = (r.get("pushed_at") or "")[:10]
            stats["featured_repos"].append({
                "name": r.get("name", "repo"),
                "description": (r.get("description") or "").strip(),
                "language": r.get("language") or "Code",
                "stars": r.get("stargazers_count", 0),
                "forks": r.get("forks_count", 0),
                "updated": pushed,
                "html_url": r.get("html_url", ""),
            })

        lang_bytes = {}
        for r in own_repos:
            lang_url = r.get("languages_url")
            if lang_url:
                try:
                    l_resp = requests.get(lang_url, headers=headers, timeout=10)
                    if l_resp.status_code == 200:
                        for lang, byte_count in l_resp.json().items():
                            lang_bytes[lang] = lang_bytes.get(lang, 0) + byte_count
                        continue
                except Exception:
                    pass
            lang = r.get("language")
            if lang:
                lang_bytes[lang] = lang_bytes.get(lang, 0) + 1

        if lang_bytes:
            total_bytes = sum(lang_bytes.values())
            top_items = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:5]
            breakdown = []
            for lang, cnt in top_items:
                pct_val = round(cnt / total_bytes * 100, 1) if total_bytes else 0.0
                breakdown.append((lang, pct_val))
            stats["language_breakdown"] = breakdown
            stats["top_languages"] = ", ".join(
                f"{lang} {round(pct_val)}%" for lang, pct_val in breakdown
            )

        if token:
            now_utc = dt.datetime.now(dt.timezone.utc)
            from_dt = now_utc - dt.timedelta(days=364)
            from_date = from_dt.strftime("%Y-%m-%dT00:00:00Z")
            to_date = now_utc.strftime("%Y-%m-%dT23:59:59Z")

            graphql_query = """
            query($login: String!, $from: DateTime!, $to: DateTime!) {
              user(login: $login) {
                contributionsCollection(from: $from, to: $to) {
                  contributionCalendar {
                    totalContributions
                    weeks {
                      contributionDays {
                        date
                        contributionCount
                        contributionLevel
                      }
                    }
                  }
                }
              }
            }
            """

            graphql_resp = requests.post(
                "https://api.github.com/graphql",
                headers=headers,
                json={
                    "query": graphql_query,
                    "variables": {"login": login, "from": from_date, "to": to_date},
                },
                timeout=15,
            )
            graphql_resp.raise_for_status()
            graphql_data = graphql_resp.json()

            if graphql_data.get("errors"):
                print(
                    f"warning: failed to fetch GitHub contributions: {graphql_data['errors']}",
                    file=sys.stderr,
                )
            else:
                cal = (
                    graphql_data.get("data", {})
                    .get("user", {})
                    .get("contributionsCollection", {})
                    .get("contributionCalendar", {})
                )
                if cal:
                    total_c = cal.get("totalContributions")
                    if total_c is not None:
                        stats["contributions"] = str(total_c)

                    level_map = {
                        "NONE": 0,
                        "FIRST_QUARTILE": 1,
                        "SECOND_QUARTILE": 2,
                        "THIRD_QUARTILE": 3,
                        "FOURTH_QUARTILE": 4,
                    }
                    weeks_out = []
                    daily_counts = []
                    for w in cal.get("weeks", []):
                        days = w.get("contributionDays", [])
                        col = []
                        for d in days:
                            col.append(level_map.get(d.get("contributionLevel", "NONE"), 0))
                            daily_counts.append((d.get("date", ""), int(d.get("contributionCount", 0))))
                        while len(col) < 7:
                            col.append(0)
                        weeks_out.append(col[:7])

                    if weeks_out:
                        stats["contribution_grid"] = weeks_out[-52:]
                    if daily_counts:
                        stats["daily_counts"] = daily_counts
                        stats["active_days"] = sum(1 for _, c in daily_counts if c > 0)
                        # Longest streak
                        longest = 0
                        run = 0
                        for _, c in daily_counts:
                            if c > 0:
                                run += 1
                                longest = max(longest, run)
                            else:
                                run = 0
                        stats["longest_streak"] = longest
                        # Current streak (allow today to be 0 if yesterday was active)
                        cur = 0
                        idx = len(daily_counts) - 1
                        if idx >= 0 and daily_counts[idx][1] == 0:
                            idx -= 1
                        while idx >= 0 and daily_counts[idx][1] > 0:
                            cur += 1
                            idx -= 1
                        stats["current_streak"] = cur

    except Exception as e:
        print(f"warning: failed to fetch live stats: {e}", file=sys.stderr)
    return stats


def make_matrix_rain_svg(width, height, num_cols=16, clip_id="rainClip"):
    rng = random.Random(1337 + int(width) + int(height))
    glyphs = "01{}<>/$#*+=~:;."
    col_step = width / (num_cols + 1)
    elements = []
    for i in range(num_cols):
        x = round((i + 1) * col_step + rng.uniform(-8, 8), 1)
        dur = round(rng.uniform(7.5, 14.0), 2)
        delay = round(rng.uniform(-12.0, 0.0), 2)
        length = rng.randint(8, 14)
        chars = [rng.choice(glyphs) for _ in range(length)]
        tspans = "".join(
            f'<tspan x="{x}" dy="15">{xml_escape(ch)}</tspan>' for ch in chars
        )
        elements.append(
            f'<text x="{x}" y="0" class="raincol" style="animation-duration:{dur}s;animation-delay:{delay}s">'
            f'{tspans}</text>'
        )
    return f'<g clip-path="url(#{clip_id})" opacity="0.16">{"".join(elements)}</g>'


def build_banner_svg():
    W, H = 900, 195
    rain_svg = make_matrix_rain_svg(W, H, num_cols=20, clip_id="bannerClip")

    grid_lines = []
    for gx in range(45, W, 45):
        grid_lines.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="#00ff66" stroke-opacity="0.04" />')
    for gy in range(30, H, 30):
        grid_lines.append(f'<line x1="0" y1="{gy}" x2="{W}" y2="{gy}" stroke="#00ff66" stroke-opacity="0.04" />')

    title = LOGIN.upper()
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050906" />
      <stop offset="50%" stop-color="#0b170e" />
      <stop offset="100%" stop-color="#060c08" />
    </linearGradient>
    <linearGradient id="neonLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00ff66" stop-opacity="0" />
      <stop offset="50%" stop-color="#00ff66" stop-opacity="0.9" />
      <stop offset="100%" stop-color="#00ff66" stop-opacity="0" />
    </linearGradient>
    <filter id="neonGlow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="4" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <clipPath id="bannerClip">
      <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" />
    </clipPath>
    <style>
      .hud {{ font-family: 'Courier New', monospace; font-size: 11px; fill: {MUTED_COLOR}; letter-spacing: 1.5px; }}
      .online {{ font-family: 'Courier New', monospace; font-size: 11px; font-weight: bold; fill: {NEON}; letter-spacing: 1.2px; }}
      .hero {{ font-family: 'Courier New', monospace; font-size: 46px; font-weight: bold; fill: {NEON}; letter-spacing: 8px; }}
      .hero-ghost {{ font-family: 'Courier New', monospace; font-size: 46px; font-weight: bold; fill: #39e0d0; letter-spacing: 8px; opacity: 0.25; animation: glitch 4.5s infinite; }}
      .sub {{ font-family: 'Courier New', monospace; font-size: 14px; fill: {LABEL_COLOR}; letter-spacing: 0.6px; }}
      .raincol {{ font-family: 'Courier New', monospace; font-size: 12px; fill: {ACCENT}; animation: rainFall linear infinite; }}
      .scan {{ animation: scanSweep 6s linear infinite; }}
      .pulse {{ animation: pulseDot 1.8s ease-in-out infinite; }}
      .wave1 {{ animation: waveMove 9s linear infinite; }}
      .wave2 {{ animation: waveMove 13s linear infinite reverse; }}
      @keyframes rainFall {{ from {{ transform: translateY(-210px); }} to {{ transform: translateY({H + 30}px); }} }}
      @keyframes scanSweep {{ 0% {{ transform: translateY(-20px); }} 100% {{ transform: translateY({H + 20}px); }} }}
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @keyframes glitch {{
        0%, 92%, 100% {{ transform: translate(0, 0); opacity: 0; }}
        93% {{ transform: translate(-3px, 1px); opacity: 0.5; }}
        95% {{ transform: translate(3px, -1px); opacity: 0.4; }}
        97% {{ transform: translate(-2px, 0); opacity: 0.3; }}
      }}
      @keyframes waveMove {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-450px); }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="url(#bgGrad)" stroke="{NEON}" stroke-opacity="0.38" stroke-width="1.2" />
  <g clip-path="url(#bannerClip)">
    {"".join(grid_lines)}
    {rain_svg}
    <rect x="0" y="0" width="{W}" height="18" fill="{NEON}" opacity="0.06" class="scan" />
    <g class="wave1" opacity="0.22">
      <path d="M0,170 Q112.5,148 225,170 T450,170 T675,170 T900,170 T1125,170 T1350,170 L1350,195 L0,195 Z" fill="#008f11" />
    </g>
    <g class="wave2" opacity="0.16">
      <path d="M0,176 Q112.5,158 225,176 T450,176 T675,176 T900,176 T1125,176 T1350,176 L1350,195 L0,195 Z" fill="#00ff66" />
    </g>
  </g>

  <path d="M16,28 L16,16 L28,16 M{W-28},16 L{W-16},16 L{W-16},28 M16,{H-28} L16,{H-16} L28,{H-16} M{W-28},{H-16} L{W-16},{H-16} L{W-16},{H-28}"
        fill="none" stroke="{NEON}" stroke-opacity="0.55" stroke-width="1.5" />

  <text x="34" y="34" class="hud">SYS://GITHUB.PROFILE // {xml_escape(LOGIN)}</text>
  <circle cx="{W-96}" cy="30" r="4" fill="{NEON}" class="pulse" />
  <text x="{W-84}" y="34" class="online">ONLINE</text>

  <text x="{W/2:.0f}" y="104" text-anchor="middle" class="hero-ghost">{xml_escape(title)}</text>
  <text x="{W/2:.0f}" y="104" text-anchor="middle" class="hero" filter="url(#neonGlow)">{xml_escape(title)}</text>
  <rect x="230" y="118" width="440" height="1.5" fill="url(#neonLine)" />
  <text x="{W/2:.0f}" y="144" text-anchor="middle" class="sub">{xml_escape(DISPLAY_NAME)}  //  {xml_escape(BANNER_SUBTITLE)}</text>
</svg>
'''


def build_social_button_svg(label, sublabel, accent_color):
    """Compact clickable Matrix HUD button SVG for README social bar."""
    W, H = 205, 42
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      .lbl {{ font-family: 'Courier New', monospace; font-size: 12px; font-weight: bold; fill: {LABEL_COLOR}; letter-spacing: 0.8px; }}
      .sub {{ font-family: 'Courier New', monospace; font-size: 9.5px; fill: {MUTED_COLOR}; }}
      .dot {{ animation: blinkDot 2.2s ease-in-out infinite; }}
      @keyframes blinkDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{CARD_BG}" stroke="{accent_color}" stroke-opacity="0.55" stroke-width="1.1" />
  <rect x="1" y="1" width="4" height="{H-2}" rx="2" fill="{accent_color}" opacity="0.85" />
  <circle cx="19" cy="{H/2:.0f}" r="4" fill="{accent_color}" class="dot" />
  <text x="31" y="19" class="lbl">{xml_escape(label)}</text>
  <text x="31" y="33" class="sub">{xml_escape(sublabel)}</text>
  <text x="{W-14}" y="25" text-anchor="end" class="lbl" fill="{accent_color}">↗</text>
</svg>
'''


def build_profile_svg(art_rows, fields, lang_breakdown):
    PAD = 32
    ART_W = ART_COLS * CELL_W
    ART_H = len(art_rows) * CELL_H
    GAP = 42
    FIELD_LINE_H = 22
    HEADER_H = 26
    RULE_GAP = 10
    SWATCH = 18
    SWATCH_GAP = 8
    PROMPT_H = 84

    info_x = PAD + ART_W + GAP
    header_y = TITLEBAR_H + PAD + HEADER_H
    rule_y = header_y + RULE_GAP
    fields_start_y = rule_y + 28

    fields_h = len(fields) * FIELD_LINE_H

    lang_section_y = fields_start_y + fields_h + 10
    lang_row_h = 22
    lang_block_h = (26 + len(lang_breakdown) * lang_row_h) if lang_breakdown else 0

    swatch_y = lang_section_y + lang_block_h + 12
    info_bottom = swatch_y + SWATCH + 10

    art_top = fields_start_y + 6
    art_bottom = art_top + ART_H
    content_bottom = max(info_bottom, art_bottom + 14)

    prompt_y = content_bottom + 32
    quote_y = prompt_y + 58
    H = prompt_y + PROMPT_H + 16

    header_text = f"{LOGIN}@github"
    rule_len = len(header_text) + 2
    longest_field = max((len(f"{k}: {v}") for k, v in fields), default=0)
    W = max(900, info_x + max(420, longest_field * 8.1) + PAD)

    # Daily rotating dev quote (UTC+7)
    vn_now = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
    quote = DAILY_QUOTES[vn_now.timetuple().tm_yday % len(DAILY_QUOTES)]

    art_lines = []
    for i, row in enumerate(art_rows):
        y = art_top + i * CELL_H + CELL_H * 0.8
        delay = round(i * 0.032, 3)
        art_lines.append(
            f'\n      <text x="{PAD}" y="{y:.1f}" class="art fadein" '
            f'style="animation-delay:{delay}s" textLength="{ART_W:.1f}" lengthAdjust="spacingAndGlyphs" '
            f'xml:space="preserve">{xml_escape(row)}</text>'
        )
    art_svg = "".join(art_lines)

    # Hologram frame + vertical laser scan around the ASCII portrait
    hx, hy, hw, hh = PAD - 8, art_top - 8, ART_W + 16, ART_H + 16
    holo_frame_svg = f'''
  <rect x="{hx:.1f}" y="{hy:.1f}" width="{hw:.1f}" height="{hh:.1f}" rx="8" fill="#09130b" stroke="{NEON}" stroke-opacity="0.22" stroke-width="1" />
  <path d="M{hx:.1f},{hy+14:.1f} L{hx:.1f},{hy:.1f} L{hx+14:.1f},{hy:.1f} M{hx+hw-14:.1f},{hy:.1f} L{hx+hw:.1f},{hy:.1f} L{hx+hw:.1f},{hy+14:.1f} M{hx:.1f},{hy+hh-14:.1f} L{hx:.1f},{hy+hh:.1f} L{hx+14:.1f},{hy+hh:.1f} M{hx+hw-14:.1f},{hy+hh:.1f} L{hx+hw:.1f},{hy+hh:.1f} L{hx+hw:.1f},{hy+hh-14:.1f}"
        fill="none" stroke="{NEON}" stroke-opacity="0.7" stroke-width="1.4" />
  <g clip-path="url(#holoClip)">
    <rect x="{hx:.1f}" y="{hy:.1f}" width="{hw:.1f}" height="20" fill="url(#holoBeam)" class="holoscan" />
  </g>'''

    header_svg = (
        f'<text x="{info_x}" y="{header_y}" class="header fadein" filter="url(#txtGlow)" style="animation-delay:0.25s">'
        f'{xml_escape(header_text)}</text>'
        f'\n  <line x1="{info_x}" y1="{rule_y}" x2="{info_x + rule_len * 9.8}" y2="{rule_y}" class="rule" />'
    )

    field_lines = []
    for i, (label, value) in enumerate(fields):
        y = fields_start_y + i * FIELD_LINE_H
        delay = 0.35 + i * 0.05
        field_lines.append(
            f'\n      <text x="{info_x}" y="{y}" class="fieldline fadein" style="animation-delay:{delay:.2f}s">'
            f'<tspan class="label">{xml_escape(label)}:</tspan> '
            f'<tspan class="value">{xml_escape(value)}</tspan></text>'
        )
    fields_svg = "".join(field_lines)

    lang_css_list = []
    lang_svg_parts = []
    if lang_breakdown:
        lang_svg_parts.append(
            f'\n      <text x="{info_x}" y="{lang_section_y + 12}" class="langhdr fadein" style="animation-delay:0.85s">'
            f'TOP LANGUAGES // AUTO-SYNCED</text>'
        )
        bar_x = info_x + 115
        bar_max_w = W - bar_x - PAD - 52
        for idx, (lang, pct_val) in enumerate(lang_breakdown):
            ry = lang_section_y + 32 + idx * lang_row_h
            bw = max(6.0, bar_max_w * (pct_val / 100.0))
            delay = round(0.95 + idx * 0.12, 2)
            dot_col = LANG_COLORS.get(lang, NEON)
            lang_css_list.append(
                f"@keyframes langGrow{idx} {{ from {{ width: 0px; }} to {{ width: {bw:.1f}px; }} }}\n"
                f"      .langbar{idx} {{ animation: langGrow{idx} 1.1s cubic-bezier(0.22, 1, 0.36, 1) {delay}s both; }}"
            )
            lang_svg_parts.append(
                f'\n      <circle cx="{info_x + 5}" cy="{ry - 4}" r="3.5" fill="{dot_col}" />'
                f'\n      <text x="{info_x + 15}" y="{ry}" class="langlbl">{xml_escape(lang[:12])}</text>'
                f'\n      <rect x="{bar_x:.1f}" y="{ry - 10}" width="{bar_max_w:.1f}" height="8" rx="4" fill="#132418" />'
                f'\n      <rect x="{bar_x:.1f}" y="{ry - 10}" width="{bw:.1f}" height="8" rx="4" fill="url(#barGrad)" class="langbar{idx}" />'
                f'\n      <text x="{bar_x + bar_max_w + 8:.1f}" y="{ry}" class="langpct">{pct_val:.0f}%</text>'
            )
    lang_svg = "".join(lang_svg_parts)
    lang_css = "\n      ".join(lang_css_list)

    swatch_lines = []
    for i, color in enumerate(PALETTE):
        x = info_x + i * (SWATCH + SWATCH_GAP)
        delay = 1.2 + i * 0.04
        swatch_lines.append(
            f'\n      <rect x="{x:.1f}" y="{swatch_y:.1f}" width="{SWATCH}" height="{SWATCH}" rx="3" '
            f'fill="{color}" stroke="#1f3b28" stroke-width="1" class="swatch" style="animation-delay:{delay:.2f}s" />'
        )
    swatch_svg = "".join(swatch_lines)

    prompt_line1 = f"┌──({LOGIN}@github)-[~]"
    prompt_line2 = "└─$ "
    typed_x = PAD + (len(prompt_line2) + 1) * 9.0
    typed_y = prompt_y + 24
    prompt_style, prompt_defs, prompt_cmd_svg, prompt_cursor_svg, cmd_max_w = build_prompt_typing_svg(
        PROMPT_COMMANDS, typed_x, typed_y
    )

    prompt_svg = (
        f'<text x="{PAD}" y="{prompt_y}" class="prompt">{xml_escape(prompt_line1)}</text>'
        f'\n  <text x="{PAD}" y="{typed_y}" class="prompt">{xml_escape(prompt_line2)}</text>'
        f'\n  {prompt_cmd_svg}'
        f'\n  {prompt_cursor_svg}'
        f'\n  <line x1="{PAD}" y1="{quote_y - 16}" x2="{W - PAD:.0f}" y2="{quote_y - 16}" stroke="{BORDER_COLOR}" stroke-width="1" />'
        f'\n  <text x="{PAD}" y="{quote_y + 2}" class="quote">/* {xml_escape(quote)} */</text>'
    )

    W = max(W, typed_x + cmd_max_w + PAD)
    rain_svg = make_matrix_rain_svg(W, H, num_cols=14, clip_id="termBodyClip")

    title_text = f"{LOGIN}@github: ~  (UTC+7)"
    chrome_svg = f'''
  <rect x="1" y="1" width="{W-2:.0f}" height="{H-2:.0f}" rx="12" fill="{BG_COLOR}" stroke="{NEON}" stroke-opacity="0.38" stroke-width="1.2" />
  <path d="M1,13 a12,12 0 0 1 12,-12 h{W-26:.0f} a12,12 0 0 1 12,12 v{TITLEBAR_H-13:.0f} h-{W-2:.0f} z"
        fill="{TITLEBAR_COLOR}" />
  <circle cx="24" cy="{TITLEBAR_H/2:.0f}" r="6" fill="#ff5f57" />
  <circle cx="46" cy="{TITLEBAR_H/2:.0f}" r="6" fill="#febc2e" />
  <circle cx="68" cy="{TITLEBAR_H/2:.0f}" r="6" fill="#28c840" />
  <text x="{W/2:.0f}" y="{TITLEBAR_H/2 + 5:.0f}" text-anchor="middle" class="titletext">{xml_escape(title_text)}</text>
  <rect x="{W-96:.0f}" y="9" width="76" height="18" rx="9" fill="#0d2616" stroke="{NEON}" stroke-opacity="0.45" stroke-width="0.9" />
  <circle cx="{W-82:.0f}" cy="18" r="3.5" fill="{NEON}" class="pulse" />
  <text x="{W-72:.0f}" y="22" class="statuslbl">ONLINE</text>
  <line x1="1" y1="{TITLEBAR_H}" x2="{W-1:.0f}" y2="{TITLEBAR_H}" stroke="{BORDER_COLOR}" stroke-width="1" />'''

    return f'''<svg width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="barGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#008f11" />
      <stop offset="100%" stop-color="#00ff66" />
    </linearGradient>
    <linearGradient id="holoBeam" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#00ff66" stop-opacity="0" />
      <stop offset="50%" stop-color="#00ff66" stop-opacity="0.32" />
      <stop offset="100%" stop-color="#00ff66" stop-opacity="0" />
    </linearGradient>
    <filter id="txtGlow" x="-15%" y="-30%" width="130%" height="160%">
      <feGaussianBlur stdDeviation="2.2" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <clipPath id="termBodyClip">
      <rect x="2" y="{TITLEBAR_H}" width="{W-4:.0f}" height="{H-TITLEBAR_H-2:.0f}" rx="10" />
    </clipPath>
    <clipPath id="holoClip">
      <rect x="{hx:.1f}" y="{hy:.1f}" width="{hw:.1f}" height="{hh:.1f}" rx="8" />
    </clipPath>
    <style>
      .art {{ font-family: 'Courier New', monospace; font-size: {CELL_H*0.82:.1f}px; fill: {ACCENT}; white-space: pre; }}
      .header {{ font-family: 'Courier New', monospace; font-size: 19px; font-weight: bold; fill: {NEON}; }}
      .rule {{ stroke: {NEON}; stroke-width: 1.4; opacity: 0.75; }}
      .fieldline {{ font-family: 'Courier New', monospace; font-size: 13px; }}
      .label {{ fill: {LABEL_COLOR}; font-weight: bold; }}
      .value {{ fill: {VALUE_COLOR}; }}
      .langhdr {{ font-family: 'Courier New', monospace; font-size: 11px; font-weight: bold; fill: {MUTED_COLOR}; letter-spacing: 1.2px; }}
      .langlbl {{ font-family: 'Courier New', monospace; font-size: 12px; fill: {LABEL_COLOR}; }}
      .langpct {{ font-family: 'Courier New', monospace; font-size: 12px; fill: {NEON}; font-weight: bold; }}
      .prompt {{ font-family: 'Courier New', monospace; font-size: 15px; font-weight: bold; fill: {NEON}; }}
      .quote {{ font-family: 'Courier New', monospace; font-size: 11.5px; fill: {MUTED_COLOR}; font-style: italic; }}
      .titletext {{ font-family: 'Courier New', monospace; font-size: 13px; fill: {TITLE_TEXT_COLOR}; }}
      .statuslbl {{ font-family: 'Courier New', monospace; font-size: 10px; font-weight: bold; fill: {NEON}; letter-spacing: 1px; }}
      .promptcmd {{ font-family: 'Courier New', monospace; font-size: 15px; fill: {LABEL_COLOR}; white-space: pre; }}
      .promptcursor {{ fill: {NEON}; }}
      .raincol {{ font-family: 'Courier New', monospace; font-size: 11px; fill: {ACCENT}; animation: rainFall linear infinite; }}
      .scanline {{ animation: scanDown 7.5s linear infinite; }}
      .holoscan {{ animation: holoSweep 4.2s ease-in-out infinite; }}
      .pulse {{ animation: pulseDot 1.8s ease-in-out infinite; }}
      {prompt_style}
      {lang_css}
      .fadein, .swatch {{ animation: fadeIn 0.6s cubic-bezier(0.22, 1, 0.36, 1) both; }}
      @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @keyframes rainFall {{ from {{ transform: translateY(-220px); }} to {{ transform: translateY({H + 40:.0f}px); }} }}
      @keyframes scanDown {{ 0% {{ transform: translateY(0px); }} 100% {{ transform: translateY({H:.0f}px); }} }}
      @keyframes holoSweep {{ 0% {{ transform: translateY(-20px); }} 50% {{ transform: translateY({hh:.1f}px); }} 100% {{ transform: translateY(-20px); }} }}
    </style>
    {prompt_defs}
  </defs>
  {chrome_svg}
  {rain_svg}
  <g clip-path="url(#termBodyClip)">
    <rect x="0" y="{TITLEBAR_H - 24}" width="{W:.0f}" height="24" fill="{NEON}" opacity="0.045" class="scanline" />
  </g>
  {holo_frame_svg}
  {art_svg}
  {header_svg}
  {fields_svg}
  {lang_svg}
  {swatch_svg}
  {prompt_svg}
</svg>
'''


def build_stats_svg(stats):
    """Generates a 900x228 Matrix Dashboard with 4 KPI Streak cards + 30-day neon area chart."""
    W, H = 900, 228
    PAD = 28

    daily = stats.get("daily_counts", [])
    if daily:
        last30 = [c for _, c in daily[-30:]]
        total_lbl = str(stats.get("contributions", "0"))
        cur_lbl = f"{stats.get('current_streak', 0)}d"
        long_lbl = f"{stats.get('longest_streak', 0)}d"
        act_lbl = f"{stats.get('active_days', 0)}d"
    else:
        # Clean realistic fallback when running offline locally
        last30 = [1, 3, 2, 0, 4, 6, 2, 1, 5, 3, 0, 2, 4, 7, 3, 2, 5, 1, 0, 3, 6, 4, 2, 5, 8, 3, 4, 6, 5, 7]
        total_lbl = "330+"
        cur_lbl = "LIVE"
        long_lbl = "SYNC"
        act_lbl = "30D"

    while len(last30) < 30:
        last30.insert(0, 0)
    last30 = last30[-30:]

    # Top 4 KPI tiles
    kpis = [
        ("TOTAL COMMITS (1Y)", total_lbl, NEON),
        ("CURRENT STREAK", cur_lbl, "#39e0d0"),
        ("LONGEST STREAK", long_lbl, "#70f5a8"),
        ("ACTIVE DAYS", act_lbl, "#3ddc84"),
    ]
    kpi_w = 199
    kpi_gap = 16
    kpi_y = 54
    kpi_h = 56
    kpi_parts = []
    for i, (klbl, kval, kcol) in enumerate(kpis):
        kx = PAD + i * (kpi_w + kpi_gap)
        kpi_parts.append(f'''
  <rect x="{kx}" y="{kpi_y}" width="{kpi_w}" height="{kpi_h}" rx="8" fill="{CARD_BG}" stroke="{kcol}" stroke-opacity="0.35" stroke-width="1" />
  <text x="{kx + 14}" y="{kpi_y + 20}" class="kpilbl">{xml_escape(klbl)}</text>
  <text x="{kx + 14}" y="{kpi_y + 44}" class="kpival" fill="{kcol}">{xml_escape(kval)}</text>''')

    # 30-day Neon Area Chart
    cx0, cy0 = PAD, 128
    cw, ch = W - 2 * PAD, 76
    max_v = max(max(last30), 4)

    pts = []
    for i, v in enumerate(last30):
        px = cx0 + (i / (len(last30) - 1)) * cw
        py = cy0 + ch - (v / max_v) * (ch - 14) - 6
        pts.append((round(px, 1), round(py, 1)))

    line_d = "M " + " L ".join(f"{x},{y}" for x, y in pts)
    area_d = f"M {cx0},{cy0 + ch} " + " ".join(f"L {x},{y}" for x, y in pts) + f" L {cx0 + cw},{cy0 + ch} Z"
    last_x, last_y = pts[-1]

    # Subtle horizontal guide lines
    guides = ""
    for gi in range(3):
        gy = cy0 + 10 + gi * ((ch - 16) / 2)
        guides += f'<line x1="{cx0}" y1="{gy:.1f}" x2="{cx0 + cw}" y2="{gy:.1f}" stroke="#00ff66" stroke-opacity="0.08" stroke-dasharray="3 4" />'

    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#00ff66" stop-opacity="0.36" />
      <stop offset="100%" stop-color="#00ff66" stop-opacity="0.02" />
    </linearGradient>
    <filter id="lineGlow" x="-10%" y="-30%" width="120%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <style>
      .title {{ font-family: 'Courier New', monospace; font-size: 13px; font-weight: bold; fill: {NEON}; letter-spacing: 1.5px; }}
      .subhdr {{ font-family: 'Courier New', monospace; font-size: 11px; fill: {MUTED_COLOR}; }}
      .kpilbl {{ font-family: 'Courier New', monospace; font-size: 10px; fill: {MUTED_COLOR}; letter-spacing: 0.8px; }}
      .kpival {{ font-family: 'Courier New', monospace; font-size: 20px; font-weight: bold; }}
      .axis {{ font-family: 'Courier New', monospace; font-size: 10px; fill: {MUTED_COLOR}; }}
      .linepath {{ stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: drawLine 2.2s ease-out 0.2s forwards; }}
      .pulse {{ animation: pulsePt 1.8s ease-in-out infinite; }}
      @keyframes drawLine {{ to {{ stroke-dashoffset: 0; }} }}
      @keyframes pulsePt {{ 0%, 100% {{ r: 4; opacity: 1; }} 50% {{ r: 6.5; opacity: 0.45; }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG_COLOR}" stroke="{NEON}" stroke-opacity="0.32" stroke-width="1.2" />
  <text x="{PAD}" y="32" class="title">// ACTIVITY TELEMETRY &amp; STREAK</text>
  <text x="{W - PAD}" y="32" text-anchor="end" class="subhdr">LAST 30 DAYS PULSE</text>
  <line x1="{PAD}" y1="42" x2="{W - PAD}" y2="42" stroke="{BORDER_COLOR}" stroke-width="1" />
  {"".join(kpi_parts)}
  <rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="8" fill="{CARD_BG}" stroke="{BORDER_COLOR}" stroke-width="1" />
  {guides}
  <path d="{area_d}" fill="url(#areaGrad)" />
  <path d="{line_d}" fill="none" stroke="{NEON}" stroke-width="2.2" filter="url(#lineGlow)" class="linepath" />
  <circle cx="{last_x}" cy="{last_y}" r="4" fill="{NEON}" class="pulse" />
  <text x="{cx0 + 6}" y="{cy0 + ch + 14}" class="axis">30 days ago</text>
  <text x="{cx0 + cw/2:.0f}" y="{cy0 + ch + 14}" text-anchor="middle" class="axis">Peak: {max_v} commits/day</text>
  <text x="{cx0 + cw - 6}" y="{cy0 + ch + 14}" text-anchor="end" class="axis">Today</text>
</svg>
'''


def build_stack_svg():
    W = 900
    PAD_X = 28
    TOP_Y = 58
    GROUP_GAP = 54
    H = TOP_Y + len(STACK_GROUPS) * GROUP_GAP + 14

    parts = []
    pill_idx = 0
    for g_idx, (group_name, items) in enumerate(STACK_GROUPS):
        gy = TOP_Y + g_idx * GROUP_GAP
        parts.append(
            f'<text x="{PAD_X}" y="{gy + 18}" class="cat">{xml_escape(group_name)}</text>'
        )
        cx = PAD_X + 150
        for name, dot_color in items:
            pw = max(68, len(name) * 7.8 + 30)
            delay = round(0.1 + pill_idx * 0.04, 2)
            parts.append(
                f'<g class="pill" style="animation-delay:{delay}s">'
                f'<rect x="{cx:.1f}" y="{gy}" width="{pw:.1f}" height="28" rx="6" fill="{CARD_BG}" stroke="{NEON}" stroke-opacity="0.32" stroke-width="1" />'
                f'<circle cx="{cx + 13:.1f}" cy="{gy + 14}" r="4" fill="{dot_color}" />'
                f'<text x="{cx + 24:.1f}" y="{gy + 18}" class="pilltxt">{xml_escape(name)}</text>'
                f'</g>'
            )
            cx += pw + 10
            pill_idx += 1

    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      .title {{ font-family: 'Courier New', monospace; font-size: 13px; font-weight: bold; fill: {NEON}; letter-spacing: 1.5px; }}
      .cat {{ font-family: 'Courier New', monospace; font-size: 11px; font-weight: bold; fill: {MUTED_COLOR}; letter-spacing: 1.2px; }}
      .pilltxt {{ font-family: 'Courier New', monospace; font-size: 12px; fill: {LABEL_COLOR}; }}
      .pill {{ animation: fadeUp 0.55s ease-out both; }}
      @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG_COLOR}" stroke="{NEON}" stroke-opacity="0.32" stroke-width="1.2" />
  <text x="{PAD_X}" y="32" class="title">// TECH STACK &amp; TOOLKIT</text>
  <line x1="{PAD_X}" y1="42" x2="{W - PAD_X}" y2="42" stroke="{BORDER_COLOR}" stroke-width="1" />
  {"".join(parts)}
</svg>
'''


def wrap_text(text, max_chars=46, max_lines=2):
    if not text:
        return [f"Active project on github.com/{LOGIN}"]
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines - 1:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and len(" ".join(words)) > len(" ".join(lines)):
        if len(lines[-1]) > max_chars - 3:
            lines[-1] = lines[-1][:max_chars - 3].rstrip() + "..."
        else:
            lines[-1] = lines[-1].rstrip(".") + "..."
    return lines


def build_single_repo_svg(repo, idx):
    """Generates one individual clickable Matrix HUD card (440x114) for README 2x2 grid."""
    W, H = 440, 114
    name = repo["name"]
    if len(name) > 28:
        name = name[:25] + "..."
    lang = repo["language"]
    dot_col = LANG_COLORS.get(lang, NEON)
    desc_lines = wrap_text(repo["description"], max_chars=48, max_lines=2)
    desc_svg = "".join(
        f'<text x="18" y="{52 + li * 16}" class="desc">{xml_escape(dl)}</text>'
        for li, dl in enumerate(desc_lines)
    )
    updated_txt = f"Updated {repo['updated']}" if repo["updated"] else "Active"
    delay = round(0.08 + idx * 0.1, 2)

    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <style>
      .reponame {{ font-family: 'Courier New', monospace; font-size: 14.5px; font-weight: bold; fill: {NEON}; }}
      .tag {{ font-family: 'Courier New', monospace; font-size: 9px; font-weight: bold; fill: {ACCENT}; letter-spacing: 0.8px; }}
      .desc {{ font-family: 'Courier New', monospace; font-size: 11.5px; fill: {LABEL_COLOR}; opacity: 0.88; }}
      .meta {{ font-family: 'Courier New', monospace; font-size: 11px; fill: {ACCENT}; }}
      .meta-muted {{ font-family: 'Courier New', monospace; font-size: 10.5px; fill: {MUTED_COLOR}; }}
      .wrap {{ animation: fadeUp 0.55s ease-out {delay}s both; }}
      @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    </style>
  </defs>
  <g class="wrap">
    <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="{BG_COLOR}" stroke="{NEON}" stroke-opacity="0.34" stroke-width="1.2" />
    <rect x="2" y="2" width="{W-4}" height="3" rx="1.5" fill="{NEON}" opacity="0.55" />
    <text x="18" y="30" class="reponame">&gt;_ {xml_escape(name)}</text>
    <rect x="{W-72}" y="16" width="54" height="17" rx="8.5" fill="#0d2616" stroke="{NEON}" stroke-opacity="0.4" stroke-width="0.8" />
    <text x="{W-45}" y="28" text-anchor="middle" class="tag">OPEN ↗</text>
    {desc_svg}
    <circle cx="22" cy="{H-19}" r="4" fill="{dot_col}" />
    <text x="32" y="{H-15}" class="meta">{xml_escape(lang)}</text>
    <text x="142" y="{H-15}" class="meta">★ {repo["stars"]}   ⑂ {repo["forks"]}</text>
    <text x="{W-16}" y="{H-15}" text-anchor="end" class="meta-muted">{xml_escape(updated_txt)}</text>
  </g>
</svg>
'''


def update_readme_repo_links(featured_repos):
    """If README.md has <!-- REPOS_START -->..<!-- REPOS_END --> and live html_urls exist,
    updates the clickable 2x2 repo links automatically."""
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        return
    if not any(r.get("html_url") for r in featured_repos):
        return
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    if "<!-- REPOS_START -->" not in content or "<!-- REPOS_END -->" not in content:
        return

    repos4 = (featured_repos + FALLBACK_REPOS)[:4]
    def link_for(idx):
        url = repos4[idx].get("html_url") or f"https://github.com/{LOGIN}"
        return f'<a href="{url}"><img src="./assets/repo-{idx+1}.svg" alt="{xml_escape(repos4[idx]["name"])}" width="49%" /></a>'

    block = (
        "<!-- REPOS_START -->\n"
        '<p align="center">\n'
        f"  {link_for(0)}\n"
        f"  {link_for(1)}\n"
        "  <br />\n"
        f"  {link_for(2)}\n"
        f"  {link_for(3)}\n"
        "</p>\n"
        "<!-- REPOS_END -->"
    )
    updated = re.sub(
        r"<!-- REPOS_START -->.*?<!-- REPOS_END -->",
        block,
        content,
        flags=re.DOTALL,
    )
    if updated != content:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(updated)
        print("updated clickable repo links in README.md")


def build_snake_svg(contribution_grid, total_contributions):
    W, H = 900, 186
    COLS = 52
    ROWS = 7
    CELL = 12
    GAP = 4
    STEP = CELL + GAP
    GRID_W = COLS * STEP - GAP
    GRID_X = (W - GRID_W) // 2
    GRID_Y = 58

    if not contribution_grid:
        rng = random.Random(2026)
        contribution_grid = []
        for c in range(COLS):
            col_vals = []
            for r in range(ROWS):
                p = rng.random()
                if p < 0.52:
                    col_vals.append(0)
                elif p < 0.74:
                    col_vals.append(1)
                elif p < 0.88:
                    col_vals.append(2)
                elif p < 0.96:
                    col_vals.append(3)
                else:
                    col_vals.append(4)
            contribution_grid.append(col_vals)
    else:
        while len(contribution_grid) < COLS:
            contribution_grid.insert(0, [0] * ROWS)
        contribution_grid = contribution_grid[-COLS:]

    level_colors = ["#0e1a12", "#004d1a", "#008f2a", "#1ec859", "#00ff66"]

    waypoints = []
    for r in range(ROWS):
        if r % 2 == 0:
            waypoints.append((0, r))
            waypoints.append((COLS - 1, r))
        else:
            waypoints.append((COLS - 1, r))
            waypoints.append((0, r))
    waypoints.append((0, 0))

    cum_dist = [0.0]
    for i in range(1, len(waypoints)):
        dx = abs(waypoints[i][0] - waypoints[i - 1][0])
        dy = abs(waypoints[i][1] - waypoints[i - 1][1])
        cum_dist.append(cum_dist[-1] + dx + dy)
    total_dist = cum_dist[-1]

    kf_lines = []
    for i, (cx, cy) in enumerate(waypoints):
        pct = round(cum_dist[i] / total_dist * 100.0, 3)
        px = cx * STEP
        py = cy * STEP
        kf_lines.append(f"{pct}% {{ transform: translate({px}px, {py}px); }}")
    snake_kf = "@keyframes snakeRun { " + " ".join(kf_lines) + " }"

    DUR = 22.0
    cell_rects = []
    for c in range(COLS):
        for r in range(ROWS):
            lvl = contribution_grid[c][r]
            fill = level_colors[max(0, min(4, lvl))]
            x = GRID_X + c * STEP
            y = GRID_Y + r * STEP
            if lvl > 0:
                if r % 2 == 0:
                    d_hit = r * (COLS - 1) + r + c
                else:
                    d_hit = r * (COLS - 1) + r + (COLS - 1 - c)
                delay = round((d_hit / total_dist) * DUR, 2)
                cell_rects.append(
                    f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
                    f'fill="{fill}" class="eat" style="animation-delay:{delay}s" />'
                )
            else:
                cell_rects.append(
                    f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{fill}" />'
                )

    seg_styles = [
        (0.00, 12, 1.00, "#b8ffd4", True),
        (-0.07, 11, 0.92, "#00ff66", False),
        (-0.14, 10, 0.80, "#00e65c", False),
        (-0.21, 9,  0.66, "#00b84a", False),
        (-0.28, 8,  0.50, "#008f38", False),
        (-0.35, 7,  0.34, "#006628", False),
    ]
    snake_segs = []
    for delay_off, sz, op, col, is_head in reversed(seg_styles):
        off = (CELL - sz) / 2.0
        flt = ' filter="url(#snakeGlow)"' if is_head else ""
        snake_segs.append(
            f'<rect x="{GRID_X + off:.1f}" y="{GRID_Y + off:.1f}" width="{sz}" height="{sz}" '
            f'rx="{sz/3:.1f}" fill="{col}" opacity="{op}"{flt} '
            f'class="snakeseg" style="animation-delay:{delay_off:.2f}s" />'
        )

    sub_label = (
        f"{total_contributions} CONTRIBUTIONS (1Y)"
        if total_contributions and total_contributions != "N/A"
        else "LIVE CONTRIBUTION MATRIX"
    )

    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="snakeGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="3.2" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <style>
      .title {{ font-family: 'Courier New', monospace; font-size: 13px; font-weight: bold; fill: {NEON}; letter-spacing: 1.5px; }}
      .subhdr {{ font-family: 'Courier New', monospace; font-size: 11px; fill: {MUTED_COLOR}; }}
      .snakeseg {{ animation: snakeRun {DUR:.1f}s linear infinite; }}
      .eat {{ animation: cellEat {DUR:.1f}s linear infinite; }}
      {snake_kf}
      @keyframes cellEat {{
        0%, 2% {{ opacity: 1; }}
        4%, 55% {{ opacity: 0.22; }}
        65%, 100% {{ opacity: 1; }}
      }}
    </style>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG_COLOR}" stroke="{NEON}" stroke-opacity="0.32" stroke-width="1.2" />
  <text x="28" y="32" class="title">// CONTRIBUTION MATRIX SNAKE</text>
  <text x="{W - 28}" y="32" text-anchor="end" class="subhdr">{xml_escape(sub_label)}</text>
  <line x1="28" y1="42" x2="{W - 28}" y2="42" stroke="{BORDER_COLOR}" stroke-width="1" />
  {"".join(cell_rects)}
  {"".join(snake_segs)}
</svg>
'''


def build_footer_svg():
    W, H = 900, 96
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <clipPath id="footerClip">
      <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" />
    </clipPath>
    <style>
      .eof {{ font-family: 'Courier New', monospace; font-size: 12px; fill: {LABEL_COLOR}; letter-spacing: 1.5px; }}
      .w1 {{ animation: slideWave 10s linear infinite; }}
      .w2 {{ animation: slideWave 14s linear infinite reverse; }}
      @keyframes slideWave {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-450px); }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG_COLOR}" stroke="{NEON}" stroke-opacity="0.32" stroke-width="1.2" />
  <g clip-path="url(#footerClip)">
    <g class="w1" opacity="0.28">
      <path d="M0,48 Q112.5,18 225,48 T450,48 T675,48 T900,48 T1125,48 T1350,48 L1350,96 L0,96 Z" fill="#008f11" />
    </g>
    <g class="w2" opacity="0.20">
      <path d="M0,58 Q112.5,32 225,58 T450,58 T675,58 T900,58 T1125,58 T1350,58 L1350,96 L0,96 Z" fill="#00ff66" />
    </g>
  </g>
  <text x="{W/2:.0f}" y="54" text-anchor="middle" class="eof">// EOF  •  {xml_escape(LOGIN)}@github  •  {xml_escape(EMAIL)} //</text>
</svg>
'''


def write_svg(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote {path}")


def main():
    avatar_path = find_avatar()
    if avatar_path:
        print(f"using avatar image: {avatar_path}")
        art_rows = ascii_rows_from_image(avatar_path)
    else:
        print("no avatar found, using procedural placeholder art")
        art_rows = ascii_rows_dragon()

    stats = fetch_github_stats(LOGIN, TOKEN)

    fields = list(PROFILE_FIELDS)
    fields.extend([
        ("GitHub.Repos", stats["repos"]),
        ("GitHub.Stars", stats["stars"]),
        ("GitHub.Followers", stats["followers"]),
        ("GitHub.Contributions", stats["contributions"]),
    ])

    write_svg(os.path.join(ASSETS_DIR, "banner.svg"), build_banner_svg())
    write_svg(os.path.join(ASSETS_DIR, "btn-github.svg"), build_social_button_svg("GITHUB", f"@{LOGIN}", "#00ff66"))
    write_svg(os.path.join(ASSETS_DIR, "btn-email.svg"), build_social_button_svg("EMAIL ME", EMAIL, "#39e0d0"))
    write_svg(os.path.join(ASSETS_DIR, "btn-fb.svg"), build_social_button_svg("FACEBOOK", "Personal Profile", "#4d8cff"))
    write_svg(os.path.join(ASSETS_DIR, "btn-page.svg"), build_social_button_svg("FB PAGE", "Official Page", "#b16cff"))

    write_svg(OUT_PATH, build_profile_svg(art_rows, fields, stats["language_breakdown"]))
    write_svg(os.path.join(ASSETS_DIR, "stats.svg"), build_stats_svg(stats))
    write_svg(os.path.join(ASSETS_DIR, "stack.svg"), build_stack_svg())

    repos4 = (stats["featured_repos"] or FALLBACK_REPOS)[:4]
    while len(repos4) < 4:
        repos4.append(FALLBACK_REPOS[len(repos4)])
    for i, repo in enumerate(repos4):
        write_svg(os.path.join(ASSETS_DIR, f"repo-{i+1}.svg"), build_single_repo_svg(repo, i))

    update_readme_repo_links(stats["featured_repos"])

    write_svg(
        os.path.join(ASSETS_DIR, "github-contribution-grid-snake-dark.svg"),
        build_snake_svg(stats["contribution_grid"], stats["contributions"]),
    )
    write_svg(os.path.join(ASSETS_DIR, "footer.svg"), build_footer_svg())


if __name__ == "__main__":
    main()
