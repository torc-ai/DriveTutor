import os

OUT = os.path.dirname(os.path.abspath(__file__))

DEFS = """
  <linearGradient id="nv" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#7393B0"/><stop offset=".42" stop-color="#4E6D89"/><stop offset="1" stop-color="#2C4356"/></linearGradient>
  <linearGradient id="nvs" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#5D7D99"/><stop offset=".5" stop-color="#3F5C76"/><stop offset="1" stop-color="#25394B"/></linearGradient>
  <linearGradient id="nvh" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#0B1A28" stop-opacity=".38"/><stop offset=".16" stop-color="#0B1A28" stop-opacity="0"/><stop offset=".84" stop-color="#0B1A28" stop-opacity="0"/><stop offset="1" stop-color="#0B1A28" stop-opacity=".38"/></linearGradient>
  <linearGradient id="rd" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#E8627A"/><stop offset=".45" stop-color="#CC3650"/><stop offset="1" stop-color="#8C1727"/></linearGradient>
  <linearGradient id="glass" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#E9F0F6"/><stop offset=".55" stop-color="#C3D3E0"/><stop offset="1" stop-color="#93AABD"/></linearGradient>
  <linearGradient id="visor" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#4A5057"/><stop offset="1" stop-color="#1C1F22"/></linearGradient>
  <linearGradient id="am" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#FCD34D"/><stop offset=".55" stop-color="#F59E0B"/><stop offset="1" stop-color="#D97706"/></linearGradient>
  <linearGradient id="ty" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#43484D"/><stop offset="1" stop-color="#1C1F22"/></linearGradient>
  <linearGradient id="ch" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#4A4F55"/><stop offset="1" stop-color="#25282B"/></linearGradient>
  <linearGradient id="hi" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="lamp" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".6" stop-color="#EEF3F7"/><stop offset="1" stop-color="#B9C7D3"/></radialGradient>
  <radialGradient id="eye" cx=".38" cy=".35" r=".7"><stop offset="0" stop-color="#FEF3C7"/><stop offset=".45" stop-color="#FBBF24"/><stop offset="1" stop-color="#D97706"/></radialGradient>
  <radialGradient id="hub" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#F4F6F8"/><stop offset="1" stop-color="#9AA3AC"/></radialGradient>
  <radialGradient id="spk" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFFBEB"/><stop offset=".45" stop-color="#FCD34D"/><stop offset="1" stop-color="#E08A06"/></radialGradient>
  <filter id="blur" x="-30%" y="-200%" width="160%" height="500%"><feGaussianBlur stdDeviation="2.2"/></filter>
  <filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2"/></filter>
"""


def spark(cx, cy, s, glow=True, cls="spark", stroke="#fff", sw=1.1):
    k = s * .22
    d = (f"M{cx} {cy-s} Q{cx+k} {cy-k} {cx+s} {cy} Q{cx+k} {cy+k} {cx} {cy+s} "
         f"Q{cx-k} {cy+k} {cx-s} {cy} Q{cx-k} {cy-k} {cx} {cy-s} Z")
    g = f'<path d="{d}" fill="#FBBF24" opacity=".55" filter="url(#glow)"/>' if glow else ""
    return (f'<g class="{cls}">{g}<path d="{d}" fill="url(#spk)" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linejoin="round" paint-order="stroke"/></g>')


def code_glyph(cx, cy, h, sw, color="#fff"):
    """</> centred at cx,cy with total height h."""
    a, w = h / 2, h * .42
    g = h * .62  # gap between brackets
    return (f'<g fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
            f'<polyline points="{cx-g/2:.2f},{cy-a:.2f} {cx-g/2-w:.2f},{cy:.2f} {cx-g/2:.2f},{cy+a:.2f}"/>'
            f'<line x1="{cx+h*.16:.2f}" y1="{cy-a-.6:.2f}" x2="{cx-h*.16:.2f}" y2="{cy+a+.6:.2f}"/>'
            f'<polyline points="{cx+g/2:.2f},{cy-a:.2f} {cx+g/2+w:.2f},{cy:.2f} {cx+g/2:.2f},{cy+a:.2f}"/></g>')


def roof_sign(cx, top, w, h, glyph=True, cls="sign"):
    x0, x1 = cx - w / 2, cx + w / 2
    b = h  # body height
    s = [f'<g class="{cls}">']
    s.append(f'<rect x="{cx-w*.28:.2f}" y="{top+b-1:.2f}" width="{w*.56:.2f}" height="4" rx="1.5" fill="url(#ch)"/>')
    s.append(f'<path d="M{x0+3:.2f} {top+4:.2f} Q{x0+3:.2f} {top:.2f} {x0+7:.2f} {top:.2f} H{x1-7:.2f} Q{x1-3:.2f} {top:.2f} {x1-3:.2f} {top+4:.2f} '
             f'L{x1:.2f} {top+b-3:.2f} Q{x1:.2f} {top+b:.2f} {x1-3:.2f} {top+b:.2f} H{x0+3:.2f} Q{x0:.2f} {top+b:.2f} {x0:.2f} {top+b-3:.2f} Z" '
             f'fill="url(#rd)" stroke="#7A1222" stroke-width=".8"/>')
    s.append(f'<path d="M{x0+5:.2f} {top+2.2:.2f} H{x1-5:.2f} L{x1-4.4:.2f} {top+b*.36:.2f} H{x0+4.4:.2f} Z" fill="url(#hi)" opacity=".8"/>')
    if glyph:
        s.append(code_glyph(cx, top + b * .55, b * .52, b * .13))
    s.append('</g>')
    return "".join(s)


def l_badge(cx, cy, s, rot=-6, cls="badge"):
    """Original learner badge: tilted amber rounded square, white rim, rounded white L."""
    h = s / 2
    return (f'<g class="{cls}" transform="rotate({rot} {cx} {cy})">'
            f'<rect x="{cx-h:.2f}" y="{cy-h:.2f}" width="{s:.2f}" height="{s:.2f}" rx="{s*.24:.2f}" fill="url(#am)" stroke="#fff" stroke-width="{s*.08:.2f}"/>'
            f'<path d="M{cx-s*.2:.2f} {cy-s*.26:.2f} V{cy+s*.22:.2f} H{cx+s*.24:.2f}" fill="none" stroke="#fff" stroke-width="{s*.17:.2f}" stroke-linecap="round" stroke-linejoin="round"/></g>')


def qbez(p0, p1, p2, t):
    u = 1 - t
    return (u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0], u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1])


def persp_ribbon(p0, p1, p2, w0, w1, t0, t1, n=40, cap=False):
    """Polygon of a ribbon along a quadratic centreline whose width grows w0->w1 (perspective)."""
    L, R = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        x, y = qbez(p0, p1, p2, t)
        x2, y2 = qbez(p0, p1, p2, min(1, t + 1e-3)) if t < 1 else qbez(p0, p1, p2, t)
        if t >= 1:
            xa, ya = qbez(p0, p1, p2, t - 1e-3); dx, dy = x - xa, y - ya
        else:
            dx, dy = x2 - x, y2 - y
        m = (dx*dx + dy*dy) ** .5
        nx, ny = -dy / m, dx / m
        w = (w0 + (w1 - w0) * t) / 2
        L.append((x + nx*w, y + ny*w)); R.append((x - nx*w, y - ny*w))
    if cap:  # rounded end
        w = (w0 + (w1 - w0) * t1) / 2
        return ("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in L) +
                f" A{w:.2f} {w:.2f} 0 0 0 {R[-1][0]:.2f} {R[-1][1]:.2f} L" + " L".join(f"{x:.2f} {y:.2f}" for x, y in R[::-1]) + " Z")
    pts = L + R[::-1]
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + " Z"


