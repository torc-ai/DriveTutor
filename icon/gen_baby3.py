"""Ride-along v3c: v3b (gen_baby2.py) with a more prominent 'AI sparkle' on the tutor's antenna: one large pinched
four-point star (taller than wide) plus three small satellite stars above it (left, right, top), like the common
"AI sparkles" glyph. The main star keeps v3b's pop + end pulse; the satellites pop in one after another and twinkle
with the end pulse.

python3 gen_baby3.py -> baby3_grad.svg, baby3_handoff.svg, baby3_grad_animated.svg, baby3_favicon.svg
"""
from _helpers import OUT
import gen
import gen_baby2 as g2

# satellites relative to the main star centre (mx, my) and its half-height S: (dx, dy, size), all in units of S
SATS = [(-1.1, -1.1, .44), (1.08, -1.0, .34), (.05, -1.8, .26)]
MAIN_S = 7.0       # was 4.6 * 1.06 = 4.9
LIFT = 3.4         # main centre raised so the star sits on the antenna tip and pokes up past the roof line


def star(cx, cy, s, w=.86, pinch=.13):
    """four-point star with concave sides; half-height s, half-width w*s; smaller pinch = thinner arms"""
    sx, k = s * w, s * pinch
    return (f"M{cx:.2f} {cy-s:.2f} Q{cx+k:.2f} {cy-k:.2f} {cx+sx:.2f} {cy:.2f} Q{cx+k:.2f} {cy+k:.2f} {cx:.2f} {cy+s:.2f} "
            f"Q{cx-k:.2f} {cy+k:.2f} {cx-sx:.2f} {cy:.2f} Q{cx-k:.2f} {cy-k:.2f} {cx:.2f} {cy-s:.2f} Z")


_SPOT = {}


def sparkle_cluster(cx, cy, s, glow=True, cls="spark", stroke="#fff", sw=1.1):
    """robot2 draws its spark inside the windshield clip; the cluster is too tall for that, so record where it goes
    and draw it on top of the car (car_v3 below), still inside .car so it sways with it."""
    if cls != "spark":
        return _orig_spark(cx, cy, s, glow=glow, cls=cls, stroke=stroke, sw=sw)
    _SPOT.update(cx=cx, cy=cy, sw=sw, stroke=stroke)
    return ''


def cluster_svg():
    cx, cy, sw, stroke = _SPOT['cx'], _SPOT['cy'], _SPOT['sw'], _SPOT['stroke']
    S, my = MAIN_S, cy - LIFT
    d = star(cx, my, S)
    out = ['<g class="sparkc">']
    out.append(f'<g class="spark"><path d="{d}" fill="#FBBF24" opacity=".6" filter="url(#glow)"/>'
               f'<path d="{d}" fill="url(#spk)" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round" paint-order="stroke"/></g>')
    for i, (dx, dy, k) in enumerate(SATS):
        ds = star(cx + dx * S, my + dy * S, k * S, w=.8, pinch=.16)
        out.append(f'<g class="twk tw{i}"><path d="{ds}" fill="#FBBF24" opacity=".5" filter="url(#glow)"/>'
                   f'<path d="{ds}" fill="url(#spk)" stroke="{stroke}" stroke-width="{sw*.6:.2f}" '
                   f'stroke-linejoin="round" paint-order="stroke"/></g>')
    out.append('</g>')
    return ''.join(out)


def car_v3(mode="end", fav=False):
    body = g2.car_v3(mode, fav=fav)
    anchor = '<path d="M38 22.7'
    assert body.count(anchor) == 1
    return body.replace(anchor, cluster_svg() + anchor)


_orig_spark = gen.spark
gen.spark = sparkle_cluster

TW_END = g2.T_PLACE + .75
EXTRA = f"""
  /* v3c: satellite sparkles pop in one after another, then twinkle with the main star's end pulse */
  .twk {{ transform-box: fill-box; transform-origin: center; }}
  .tw0 {{ animation: tpop .45s cubic-bezier(.3,1.9,.5,1) .85s both, twinkle .7s ease-in-out {TW_END:.2f}s forwards; }}
  .tw1 {{ animation: tpop .45s cubic-bezier(.3,1.9,.5,1) 1.0s both, twinkle .7s ease-in-out {TW_END+.1:.2f}s forwards; }}
  .tw2 {{ animation: tpop .45s cubic-bezier(.3,1.9,.5,1) 1.15s both, twinkle .7s ease-in-out {TW_END+.2:.2f}s forwards; }}
  @keyframes tpop {{ from {{ transform: scale(0); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}
  @keyframes twinkle {{ 0%,100% {{ transform: none; }} 40% {{ transform: scale(1.5) rotate(45deg); }} 70% {{ transform: scale(.8); }} }}
"""
assert g2.ANIM.count("  @media (prefers-reduced-motion") == 1
ANIM = g2.ANIM.replace("  @media (prefers-reduced-motion", EXTRA + "  @media (prefers-reduced-motion")

if __name__ == "__main__":
    static_note = '<style>.note { stroke-dashoffset: 0; }</style>\n'
    open(f"{OUT}/baby3_grad.svg", "w").write(g2.svg(g2.SHADOW + car_v3("end"), static_note))
    open(f"{OUT}/baby3_handoff.svg", "w").write(g2.svg(g2.SHADOW + car_v3("handoff"), static_note))
    open(f"{OUT}/baby3_grad_animated.svg", "w").write(g2.svg(g2.SHADOW + car_v3("anim"), ANIM))
    open(f"{OUT}/baby3_favicon.svg", "w").write(g2.svg(g2.SHADOW + car_v3("end", fav=True), vb="4 12 120 120"))
