"""Draw WarmCafé's street from the public GitHub contribution calendar."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

OWNER = "MrNine-Jiu"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
WINDOWS = ("#304747", "#827453", "#bf9054", "#efaf63", "#ffda91")


class ContributionDays(HTMLParser):
    def __init__(self):
        super().__init__()
        self.levels = {}

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag != "td" or "data-date" not in fields or "data-level" not in fields:
            return
        day = date.fromisoformat(fields["data-date"])
        level = int(fields["data-level"])
        if not 0 <= level < len(WINDOWS) or day in self.levels:
            raise ValueError("Invalid contribution cell")
        self.levels[day] = level


def public_calendar():
    url = f"https://github.com/users/{OWNER}/contributions"
    req = Request(url, headers={"User-Agent": "WarmCafe-profile-calendar", "Accept": "text/html"})
    with urlopen(req, timeout=30) as page:
        parser = ContributionDays()
        parser.feed(page.read().decode("utf-8"))
        parser.close()
    if not parser.levels:
        raise ValueError("GitHub returned no contribution data")
    return parser.levels


def street(levels, mobile):
    last = max(levels)
    sunday = last - timedelta(days=(last.weekday() + 1) % 7)
    first = sunday - timedelta(weeks=11)
    # Reject incomplete responses instead of painting missing history as inactivity.
    known = [levels[first + timedelta(days=n)] for n in range((last - first).days + 1)]
    active = sum(level > 0 for level in known)
    width, height = (450, 254) if mobile else (840, 286)
    left, step, roof = (14, 35, 86) if mobile else (26, 65, 96)
    house_width = step - (3 if mobile else 6)
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
             '<title id="title">最近十二周的贡献街景</title>',
             f'<desc id="desc">{first} 至 {last}，有活动的天数为 {active}。每栋表示一周，七行窗户从周日排到周六。</desc>',
             '<style>text{font-family:system-ui,sans-serif}.date{font-family:ui-monospace,monospace;letter-spacing:.5px}.tail{transform-box:fill-box;transform-origin:bottom left;animation:sway 4s ease-in-out infinite alternate}@keyframes sway{to{transform:rotate(-13deg)}}@media(prefers-reduced-motion:reduce){.tail{animation:none}}</style>',
             '<defs><linearGradient id="sky" x2="1" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#112c32"/><stop offset="1" stop-color="#223a3a"/></linearGradient></defs>',
             f'<rect width="{width}" height="{height}" rx="9" fill="url(#sky)"/>',
             f'<text x="{left}" y="32" fill="#ffedca" font-size="{19 if mobile else 22}" font-weight="600">贡献街景</text>',
             f'<text class="date" x="{width-left}" y="32" text-anchor="end" fill="#e4cba3" font-size="{13 if mobile else 16}">{first:%Y.%m.%d} – {last:%Y.%m.%d}</text>']
    for col in range(12):
        x = left + step * col
        y = roof + (0, -3, 4, -1)[col % 4]
        spacing = 14 if mobile else 16
        sill = roof + spacing * 7 + 8
        wall = ("#25474a", "#2b4949", "#294345")[col % 3]
        lines += [f'<path d="M{x} {sill}V{y}l{house_width/2} -8 {house_width/2} 8V{sill}Z" fill="{wall}"/>',
                  f'<path d="M{x-1} {y}l{1+house_width/2} -8.5 {1+house_width/2} 8.5" fill="none" stroke="#b89367" stroke-width="1.4"/>']
        for row in range(7):
            day = first + timedelta(days=col * 7 + row)
            inset = 5 if mobile else 10
            wx, wy = x + inset, roof + 8 + row * spacing
            ww, wh = house_width - 2 * inset, spacing - 4
            color = WINDOWS[levels[day]] if day <= last else "#213739"
            lines.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="1.2" fill="{color}"><title>{day} · {str(levels[day]) + "/4" if day <= last else "尚未到来"}</title></rect>')
            lines.append(f'<path d="M{wx+ww*.52:.1f} {wy}v{wh}" stroke="{wall}" stroke-width="1.5"/>')
    # A cat on a roof ties the graphic to the cat on the header's windowsill.
    cx = left + step * 8 + house_width // 2
    lines.append(f'<g transform="translate({cx-9} {roof-10})" fill="#edc69b"><path d="M0 0c0-7 3-11 8-11l1-7 4 4 5-2-1 6c1 3-1 5-4 6l-1 4Z"/><path class="tail" d="M1-1c-9 1-12-2-11-6 .4-3 4-2 3 .5-1 2 2 3 8 2" fill="none" stroke="#edc69b" stroke-width="2.7" stroke-linecap="round"/></g>')
    curb = roof + (14 if mobile else 16) * 7 + 9
    lines += [f'<path d="M{left} {curb}H{width-left}" stroke="#9b876d"/>',
              f'<text x="{left}" y="{height-24}" fill="#edd9bc" font-size="{14 if mobile else 16}">{active} 天有活动</text>']
    key_x = width - left - 121
    lines.append(f'<text x="{key_x}" y="{height-25}" fill="#ddd0b4" font-size="13">少</text>')
    for level, color in enumerate(WINDOWS):
        lines.append(f'<rect x="{key_x+22+level*15}" y="{height-35}" width="12" height="12" rx="2" fill="{color}"/>')
    lines += [f'<text x="{width-left}" y="{height-25}" text-anchor="end" fill="#ddd0b4" font-size="13">多</text>', '</svg>']
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    days = public_calendar()
    charts = {name: street(days, small) for name, small in (("windows.svg", False), ("windows-mobile.svg", True))}
    for name, svg in charts.items():
        (ASSETS / name).write_bytes(svg.encode("utf-8"))
