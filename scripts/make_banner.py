"""Generate the animated profile header (assets/header-light.svg, header-dark.svg).

A basketball dribbles under the name, then takes a shot and swishes through a hoop.
Pure CSS animation inside the SVG, so it plays when loaded through <img> on GitHub.
Run: python3 scripts/make_banner.py
"""
import json
from pathlib import Path

# Name outlines from Lilita One (SIL OFL), pre-converted to paths so GitHub needs no webfont.
NAME = json.loads((Path(__file__).parent / "name_path.json").read_text())
NAME_SCALE = 650 / NAME["width"]

THEMES = {
    "light": dict(ink="#0969DA", ball="#E8751A", seam="#3A1A06", rim="#E04A1A", board="#0969DA", net="#6E8CB0", shadow="#0A3069"),
    "dark": dict(ink="#58A6FF", ball="#F08A24", seam="#2B1608", rim="#F26A3A", board="#58A6FF", net="#8FA6C4", shadow="#58A6FF"),
}

W, H = 900, 250
FLOOR_Y = 232          # shadow line
REST_Y = 210           # ball centre when it touches the floor (radius 22)
PEAK_Y = 172           # dribble apex
X0, X_SHOT, X_HOOP = 70, 640, 800
RIM_Y = 112
SHOT_PEAK = (730, 44)

RISE = "cubic-bezier(.33,1,.68,1)"   # decelerate going up
FALL = "cubic-bezier(.32,0,.67,0)"   # accelerate coming down


def keyframes(name, frames):
    """frames: list of (pct, css_declarations, timing_or_None)."""
    out = [f"@keyframes {name}{{"]
    for pct, decl, timing in frames:
        t = f"animation-timing-function:{timing};" if timing else ""
        out.append(f"{pct}%{{{decl}{t}}}")
    out.append("}")
    return "".join(out)


def build(theme):
    c = THEMES[theme]
    dur = "6.6s"

    # horizontal travel (linear between keyframes), hidden jump back at the end
    x = keyframes("bx", [
        (0, f"transform:translateX({X0}px);", "linear"),
        (60, f"transform:translateX({X_SHOT}px);", "linear"),
        (68, f"transform:translateX({SHOT_PEAK[0]}px);", "linear"),
        (76, f"transform:translateX({X_HOOP}px);", "linear"),
        (84, f"transform:translateX({X_HOOP}px);", "linear"),
        (92, f"transform:translateX({X_HOOP + 30}px);", "linear"),
        (98, f"transform:translateX({X_HOOP + 30}px);", "linear"),
        (98.01, f"transform:translateX({X0}px);", "linear"),
        (100, f"transform:translateX({X0}px);", None),
    ])

    # vertical: five dribbles, the shot, the drop through the net, a small bounce
    yf = []
    for i in range(5):
        base = i * 12
        yf.append((base, f"transform:translateY({REST_Y}px);", RISE))
        yf.append((base + 6, f"transform:translateY({PEAK_Y}px);", FALL))
    yf += [
        (60, f"transform:translateY({REST_Y}px);", RISE),
        (68, f"transform:translateY({SHOT_PEAK[1]}px);", FALL),
        (76, f"transform:translateY({RIM_Y}px);", FALL),
        (84, f"transform:translateY({REST_Y}px);", RISE),
        (88, f"transform:translateY({REST_Y - 36}px);", FALL),
        (92, f"transform:translateY({REST_Y}px);", "linear"),
        (100, f"transform:translateY({REST_Y}px);", None),
    ]
    y = keyframes("by", yf)

    # squash on every floor contact
    sq = []
    for t in (0, 12, 24, 36, 48, 60, 84, 92):
        sq.append((t, "transform:scale(1.14,.86);", "ease-out"))
        sq.append((t + 1.6, "transform:scale(1,1);", "linear"))
    sq.sort(key=lambda f: f[0])
    squash = keyframes("bs", sq)

    spin = keyframes("bspin", [(0, "transform:rotate(0);", "linear"), (100, "transform:rotate(1260deg);", None)])
    fade = keyframes("bfade", [
        (0, "opacity:0;", "linear"), (2, "opacity:1;", "linear"),
        (94, "opacity:1;", "linear"), (98, "opacity:0;", "linear"), (100, "opacity:0;", None),
    ])

    # shadow breathes with the ball's height
    sh = []
    for i in range(5):
        base = i * 12
        sh.append((base, "transform:scale(1);opacity:.22;", "ease-out"))
        sh.append((base + 6, "transform:scale(.62);opacity:.1;", "ease-in"))
    sh += [
        (60, "transform:scale(1);opacity:.22;", "ease-out"),
        (68, "transform:scale(.3);opacity:.06;", "ease-in"),
        (76, "transform:scale(.5);opacity:.1;", "ease-in"),
        (84, "transform:scale(1);opacity:.22;", "ease-out"),
        (88, "transform:scale(.8);opacity:.15;", "ease-in"),
        (92, "transform:scale(1);opacity:.22;", "linear"),
        (100, "transform:scale(1);opacity:.22;", None),
    ]
    shadow = keyframes("bsh", sh)

    net = keyframes("netw", [
        (0, "transform:none;", "linear"), (76, "transform:none;", "ease-out"),
        (79, "transform:scale(1.08,1.22) skewX(-7deg);", "ease-in-out"),
        (82, "transform:scale(.96,.94) skewX(5deg);", "ease-in-out"),
        (85, "transform:none;", "linear"), (100, "transform:none;", None),
    ])
    name_in = keyframes("namein", [
        (0, "opacity:0;transform:translateY(14px);", None), (100, "opacity:1;transform:none;", None),
    ])

    css = f"""
    .name{{animation:namein .7s cubic-bezier(.22,1,.36,1) both}}
    .bx{{animation:bx {dur} infinite}}
    .by{{animation:by {dur} infinite}}
    .bs{{animation:bs {dur} infinite;transform-box:fill-box;transform-origin:50% 100%}}
    .bf{{animation:bfade {dur} infinite}}
    .spin{{animation:bspin {dur} linear infinite;transform-box:fill-box;transform-origin:50% 50%}}
    .sh{{animation:bsh {dur} infinite;transform-box:fill-box;transform-origin:50% 50%;fill:{c['shadow']}}}
    .netw{{animation:netw {dur} infinite;transform-box:fill-box;transform-origin:50% 0}}
    {x}{y}{squash}{spin}{fade}{shadow}{net}{name_in}
    @media (prefers-reduced-motion:reduce){{
      .name,.bx,.by,.bs,.bf,.spin,.sh,.netw{{animation:none!important}}
      .bx{{transform:translateX({X_HOOP - 60}px)}} .by{{transform:translateY({REST_Y}px)}}
      .sh{{opacity:.22}}
    }}
    """

    rx, ry = 31, 7
    hx = X_HOOP
    net_lines = "".join(
        f'<path d="M{hx - 28 + i * 14} {RIM_Y + 4} L{hx - 15 + i * 7.5} {RIM_Y + 40}" />' for i in range(5)
    ) + (
        f'<path d="M{hx - 24} {RIM_Y + 15} Q{hx} {RIM_Y + 22} {hx + 24} {RIM_Y + 15}" />'
        f'<path d="M{hx - 19} {RIM_Y + 28} Q{hx} {RIM_Y + 34} {hx + 19} {RIM_Y + 28}" />'
    )

    ball = f"""
      <g class="bx"><g class="by"><g class="bf"><g class="bs"><g class="spin">
        <circle r="22" fill="{c['ball']}"/>
        <g fill="none" stroke="{c['seam']}" stroke-width="1.8" stroke-linecap="round">
          <path d="M-22 0H22M0 -22V22"/>
          <path d="M-15.5 -15.5Q-5 0 -15.5 15.5M15.5 -15.5Q5 0 15.5 15.5"/>
        </g>
      </g></g></g></g></g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
  <title id="t">Andre Phan</title>
  <style>{css}</style>
  <g class="name"><path fill="{c['ink']}" transform="translate(24 156) scale({NAME_SCALE:.5f} -{NAME_SCALE:.5f})" d="{NAME['d']}"/></g>
  <g>
    <rect x="{hx + 38}" y="{RIM_Y - 56}" width="9" height="76" rx="2" fill="{c['board']}"/>
    <rect x="{hx + 26}" y="{RIM_Y - 3}" width="14" height="6" fill="{c['rim']}"/>
    <path d="M{hx - rx} {RIM_Y} A{rx} {ry} 0 0 1 {hx + rx} {RIM_Y}" fill="none" stroke="{c['rim']}" stroke-width="4" stroke-linecap="round"/>
  </g>
  <g class="bx"><ellipse class="sh" cx="0" cy="{FLOOR_Y}" rx="24" ry="4.5"/></g>
  {ball}
  <g>
    <path d="M{hx - rx} {RIM_Y} A{rx} {ry} 0 0 0 {hx + rx} {RIM_Y}" fill="none" stroke="{c['rim']}" stroke-width="4" stroke-linecap="round"/>
    <g class="netw" fill="none" stroke="{c['net']}" stroke-width="1.4" stroke-linecap="round" opacity=".9">{net_lines}</g>
  </g>
</svg>
"""


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(exist_ok=True)
    for theme in THEMES:
        (out / f"header-{theme}.svg").write_text(build(theme))
        print("wrote", out / f"header-{theme}.svg")
