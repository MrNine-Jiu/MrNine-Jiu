"""Draw the desktop and mobile editions of WarmCafé's night atlas; Python 3."""
from math import exp, sin
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
MOTTO = ("专注探寻世间趣味，", "生存只是底色，并非目的。")


def height(x, z):
    def peak(cx, cz, width, depth, size):
        return size * exp(-abs((x-cx)/width)**1.35 - abs((z-cz)/depth)**1.5)
    ridge = peak(.39,.48,.27,.31,118) + peak(.72,.66,.21,.24,76) + peak(.17,.44,.17,.2,37)
    return ridge * (1 + .055*sin(21*x-12*z) + .045*sin(29*z+13*x)) + 2


def point(x, z):
    return f"{(238*x + 100*z):.1f},{(178 + 46*x - 83*z - height(x,z)):.1f}"


def terrain():
    rows = []
    # Distant slices are drawn first, so nearer ridges naturally occlude them.
    for i in range(32, -1, -1):
        z = i/32
        edge = " ".join(point(j/64,z) for j in range(65))
        bottom = f" {238+100*z:.1f},{230-83*z:.1f} {100*z:.1f},{184-83*z:.1f}"
        rows.append(f'<polygon points="{edge}{bottom}" fill="#18353e"/>')
        rows.append(f'<polyline points="{edge}" fill="none" stroke="#91c9bb" stroke-opacity="{.23+.46*z:.2f}" stroke-width="1.2"/>')
    # A single trail climbs from the near corner to the main summit.
    trail = []
    for n in range(61):
        t = n/60
        x = .07 + .32*t + .08*sin(13*t)*(1-t)
        z = .03 + .45*t
        trail.append(point(x,z))
    rows.append(f'<polyline class="trail" pathLength="100" points="{" ".join(trail)}" fill="none" stroke="#f6c18a" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>')
    px,py = point(.39,.48).split(",")
    rows.append(f'<circle cx="{px}" cy="{py}" r="2.5" fill="#ffddb4"/>')
    return "\n".join(rows)


ANIMATION = """
.name{animation:ink 1.4s ease-out both}.trail{animation:walk 10s linear infinite}
.stars{animation:glow 5s ease-in-out infinite alternate}
.type-a,.type-b{transform-origin:0 0;animation-duration:10s;animation-iteration-count:infinite}
.type-a{animation-name:first}.type-b{animation-name:second}
@keyframes ink{0%{fill:transparent;stroke-dasharray:4 16}48%{fill:transparent;stroke-dasharray:30 4}100%{fill:#f8f0df;stroke-dasharray:450 0}}
@keyframes walk{0%{stroke-dasharray:0 100}70%,95%{stroke-dasharray:100 0}100%{stroke-dasharray:0 100}}
@keyframes glow{from{opacity:.45}to{opacity:1}}
@keyframes first{0%,7%{transform:scaleX(0);animation-timing-function:steps(9,end)}29%,100%{transform:scaleX(1)}}
@keyframes second{0%,31%{transform:scaleX(0);animation-timing-function:steps(12,end)}67%,100%{transform:scaleX(1)}}
@media(prefers-reduced-motion:reduce){.name,.trail,.type-a,.type-b,.stars{animation:none}}
"""


def header(mobile, still):
    w,h = (480,292) if mobile else (960,308)
    left = 24 if mobile else 47
    meta,title,sub = (33,104,138) if mobile else (46,153,193)
    size = 78 if mobile else 114
    topo = "translate(240 78) scale(.66)" if mobile else "translate(537 19) scale(1.16)"
    mx,my = (415,59) if mobile else (833,54)
    font = 17 if mobile else 21
    lines = []
    clips = []
    for i, words in enumerate(MOTTO):
        length = font*len(words)
        y = (208 if mobile else 239) + i*(26 if mobile else 30)
        cls = ("type-a","type-b")[i]
        clips.append(f'<clipPath id="t{i}"><rect x="0" y="-24" width="{length+1}" height="32" class="{cls}"/></clipPath>')
        lines.append(f'<g transform="translate({left+13} {y})"><text clip-path="url(#t{i})" font-size="{font}" fill="#f0dcc0" textLength="{length}" lengthAdjust="spacingAndGlyphs">{words}</text></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">WarmCafé · 暖咖的个人手记</title>
<desc id="desc">月光下的等高线山脊，一条金色小径绕向峰顶。{"".join(MOTTO)}</desc>
<style>text{{font-family:'Segoe UI','Microsoft YaHei',Helvetica,Arial,sans-serif}}.mono{{font-family:Consolas,monospace}}{'' if still else ANIMATION}</style>
<defs>
 <linearGradient id="sky" x1="0" x2="1" y1=".2" y2=".7"><stop stop-color="#101d2b"/><stop offset=".56" stop-color="#152e39"/><stop offset="1" stop-color="#214541"/></linearGradient>
 <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M0 24V0H24" fill="none" stroke="#a0c8c0" opacity=".12" stroke-width=".8"/></pattern>
 <linearGradient id="wash"><stop stop-color="#000"/><stop offset=".45" stop-color="#fff"/></linearGradient>
 <mask id="fade"><rect x="{w*.45}" width="{w*.55}" height="{h}" fill="url(#wash)"/></mask>
 {''.join(clips)}
</defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/><rect width="{w}" height="{h}" fill="url(#grid)" mask="url(#fade)"/>
<path d="M0 1H{w}" stroke="#95c8bd" stroke-width="2"/>
<g transform="translate({mx} {my}) scale({.68 if mobile else 1})">
 <circle r="30" fill="none" stroke="#aac5b6" stroke-opacity=".28" stroke-dasharray="1 5"/>
 <path d="M-3-19A20 20 0 1 1-19 8A18 18 0 0 0-3-19Z" fill="#ecc394"/>
 <g class="stars" fill="#cee2d3"><path d="M-60 5l1.5 4.5L-54 11l-4.5 1.5L-60 17l-1.5-4.5L-66 11l4.5-1.5Z"/><circle cx="43" cy="13" r="1.9"/><circle cx="57" cy="-9" r="1.2"/><circle cx="-35" cy="-13" r="1.4"/></g>
</g>
<g transform="{topo}">{terrain()}</g>
<g transform="translate({left} {meta})"><rect y="-8" width="7" height="7" fill="#e8b783"/><text x="18" class="mono" fill="#afcfc3" font-size="{13 if mobile else 15}" letter-spacing="1.4">MRNINE-JIU / PERSONAL JOURNAL</text></g>
<text class="name" x="{left-3}" y="{title}" font-size="{size}" font-weight="700" letter-spacing="-5" fill="#f8f0df" stroke="#acded3" stroke-width="1" paint-order="stroke">WarmCafé</text>
<text x="{left}" y="{sub}" fill="#c5dcd3" font-size="{17 if mobile else 22}" letter-spacing="2">暖咖的个人手记</text>
<path d="M{left} {193 if mobile else 222}v{47 if mobile else 54}" stroke="#d8aa7d" stroke-width="2"/>
{''.join(lines)}
</svg>
"""


def window_seat(still):
    chinese = "我把靠窗的位置，留给好奇心。"
    english = "I save the window seat for curiosity."
    title = f"{chinese} / {english}"
    resting = f"""<g text-anchor="middle">
    <text x="208" y="29" class="chinese">{chinese}</text>
    <text x="208" y="54" class="translation">{english}</text>
  </g>"""
    styles = """
    text, .caret { fill: #38675f }
    .chinese { font: 23px 'Songti SC','Noto Serif CJK SC',SimSun,serif }
    .english { font: 18px 'Courier New',monospace }
    .translation { font: italic 17px Georgia,serif }
    @media (prefers-color-scheme: dark) { text, .caret { fill: #b3d9ce } }"""
    layers = []
    if not still:
        styles += """
    .rest { display: none }
    .caret { animation: blink 1s steps(1,end) infinite }
    @keyframes blink { 0%,55% { opacity: 1 } 65%,100% { opacity: 0 } }
    @keyframes zh-active { 0%,46% { visibility: visible } 47%,100% { visibility: hidden } }
    @keyframes en-active { 0%,46% { visibility: hidden } 47%,100% { visibility: visible } }
    @media (prefers-reduced-motion: reduce) { .motion { display: none } .rest { display: inline } }"""
        # Both masks and carets follow the same character grid on a shared 12-second clock.
        for tag, family, words, advance, phases in (
            ("zh", "chinese", chinese, 23, (3, 22, 37, 44)),
            ("en", "english", english, 10.5, (49, 72, 89, 97)),
        ):
            start, typed, erase, empty = phases
            width = len(words) * advance
            left = (416 - width) / 2
            styles += f"""
    .{tag}-travel {{ animation: {tag}-type 12s linear infinite }}
    .{tag}-layer {{ animation: {tag}-active 12s steps(1,end) infinite }}
    @keyframes {tag}-type {{
      0%,{start}% {{ transform: translateX(0); animation-timing-function: steps({len(words)},end) }}
      {typed}%,{erase}% {{ transform: translateX({width}px); animation-timing-function: steps({len(words)},end) }}
      {empty}%,100% {{ transform: translateX(0) }}
    }}"""
            layers.append(f"""<g transform="translate({left} 0)" class="{tag}-layer">
    <defs><clipPath id="{tag}-ink"><rect class="{tag}-travel" x="-{width}" width="{width}" height="68"/></clipPath></defs>
    <text class="{family}" x="0" y="41" textLength="{width}" lengthAdjust="spacingAndGlyphs" clip-path="url(#{tag}-ink)">{words}</text>
    <g class="{tag}-travel"><rect class="caret" x="1" y="21" width="1.5" height="24"/></g>
  </g>""")
    drawing = resting if still else f'<g class="motion">{"".join(layers)}</g><g class="rest">{resting}</g>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="416" height="68" viewBox="0 0 416 68" role="img" aria-labelledby="title">
  <title id="title">{title}</title>
  <style>{styles}
  </style>
  {drawing}
</svg>
"""


if __name__ == "__main__":
    for mobile in (False, True):
        for still in (False, True):
            name = "profile-header" + ("-mobile" if mobile else "") + ("-still" if still else "")
            (ASSETS / f"{name}.svg").write_bytes(header(mobile, still).encode("utf-8"))
    for still in (False, True):
        name = "window-seat-still" if still else "window-seat"
        (ASSETS / f"{name}.svg").write_bytes(window_seat(still).encode("utf-8"))
