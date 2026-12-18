"""Ride-along v3b: baby robot student in the driver's seat (viewer's left, the only steering wheel), tutor in the
passenger seat with a clipboard. No roof sign, no L badge. Story: the baby does a manoeuvre (wheel left, then right,
the car leans with it), the tutor watches and jots a note, then reaches over and places the graduation cap on the
baby's head, and the baby keeps it.

python3 gen_baby2.py -> baby2_grad.svg, baby2_handoff.svg, baby2_grad_animated.svg, baby2_favicon.svg
"""
from _helpers import OUT, DEFS
import gen
from gen import EXTRA_DEFS, robot2
from gen_baby import baby, cap, BABY_DEFS

VB = "2 8.5 124 124"                  # no roof sign: re-centre the car in the square
BX, BTOP, BS = 45.0, 45.5, .92        # baby, driver's seat (viewer's left)
TX, TTOP, TS = 83.0, 36.0, 1.06       # tutor, passenger seat
CAP_Y = BTOP + 2.2
TW = 15.5 * TS
TY0 = TTOP + 16 * TS + 1.0 * TS
SH = (TX - TW + 3.2 * TS, TY0 + 4.5 * TS)   # tutor's inboard shoulder (toward the baby)
HAND = (57.0, 45.0)
WHEEL_C = (45.0, 73.5)                # steering wheel pivot

CLIP_DEFS = """
  <linearGradient id="board" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#C98A4B"/><stop offset="1" stop-color="#8F5A2B"/></linearGradient>
"""


def clipboard(fav=False):
    """held in front of the tutor's chest, slightly tilted; three note lines that get 'written' in the animation"""
    x, y, w, h = 80.5, 55.5, 15.5, 17.5
    p = [f'<g class="clipboard" transform="rotate(-9 {x+w/2} {y+h/2})">']
    p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.8" fill="url(#board)" stroke="#5E3A1A" stroke-width=".6"/>')
    p.append(f'<rect x="{x+1.6}" y="{y+2.6}" width="{w-3.2}" height="{h-3.8}" rx=".6" fill="#FBFCFD"/>')
    if not fav:
        for i, ln in enumerate((9.2, 7.4, 8.4)):
            yy = y + 6.6 + i * 2.9
            p.append(f'<path class="note n{i}" d="M{x+3.4} {yy:.2f} q{ln/4:.2f} -.9 {ln/2:.2f} 0 t{ln/2:.2f} 0" fill="none" '
                     f'stroke="#64748B" stroke-width=".85" stroke-linecap="round" pathLength="10" stroke-dasharray="10 10"/>')
    p.append(f'<rect x="{x+w/2-3.6}" y="{y-1.3}" width="7.2" height="3.6" rx="1.2" fill="url(#ch)"/>'
             f'<rect x="{x+w/2-2.4}" y="{y-.8}" width="4.8" height=".9" rx=".45" fill="#fff" opacity=".3"/>')
    p.append('</g>')
    # hands: outboard grips the right edge, inboard rests at the bottom-left (it leaves to hand over the cap)
    p.append('<rect x="93.2" y="58.6" width="6.2" height="6.4" rx="2.6" fill="#2F3235"/>')
    p.append('<rect class="ihand" x="77.6" y="66.2" width="6.6" height="5.8" rx="2.5" fill="#2F3235"/>')
    return "".join(p)


def arm(visible):
    sx, sy = SH
    hx, hy = HAND
    d = f"M{sx:.2f} {sy:.2f} Q{(sx+hx)/2+1.5:.2f} {hy+8.5:.2f} {hx:.2f} {hy+1.5:.2f}"
    op = "" if visible else ' opacity="0"'
    return (f'<g class="arm"{op}>'
            f'<path d="{d}" fill="none" stroke="#7A1222" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="url(#rd)" stroke-width="3.8" stroke-linecap="round"/>'
            + cap(BX, CAP_Y, 1.0, cls="hatHand", tassel_cls="tasselH") +
            f'<rect x="{hx-3.2:.2f}" y="{hy-2.6:.2f}" width="6.2" height="5.8" rx="2.4" fill="#2F3235"/>'
            f'<rect x="{hx-2.4:.2f}" y="{hy-2:.2f}" width="3" height="1.2" rx=".6" fill="#fff" opacity=".2"/>'
            f'</g>')


def car_v3(mode="end", fav=False):
    s = ['<g class="car">']
    s.append('<rect x="13" y="96" width="23" height="21" rx="7" fill="url(#ty)"/><rect x="92" y="96" width="23" height="21" rx="7" fill="url(#ty)"/>')
    s.append('<path d="M6 61.5 Q6 55.5 12 55.5 H22 V67.5 H12 Q6 67.5 6 61.5 Z" fill="url(#nvs)" stroke="#1E3142" stroke-width=".7"/>')
    s.append('<path d="M122 61.5 Q122 55.5 116 55.5 H106 V67.5 H116 Q122 67.5 122 61.5 Z" fill="url(#nvs)" stroke="#1E3142" stroke-width=".7"/>')
    s.append('<path d="M8.5 58.5 Q9.5 57 12 57 H18" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/>')
    s.append('<path d="M119.5 58.5 Q118.5 57 116 57 H110" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/>')
    cab = "M29 30 Q31 19.5 41 19.5 H87 Q97 19.5 99 30 L109 70 H19 Z"
    s.append(f'<path d="{cab}" fill="url(#nv)" stroke="#1E3142" stroke-width=".8"/><path d="{cab}" fill="url(#nvh)"/>')
    ws = "M33.8 31 Q35 25.3 40.8 25.3 H87.2 Q93 25.3 94.2 31 L103 70 H25 Z"
    s.append(f'<clipPath id="wsc"><path d="{ws}"/></clipPath><path d="{ws}" fill="url(#glass2)"/>')
    s.append('<g clip-path="url(#wsc)">')
    s.append('<g class="glare"><path d="M58 27 H68 L54 70 H44 Z" fill="#fff" opacity=".3"/><path d="M71 27 H74 L60 70 H57 Z" fill="#fff" opacity=".25"/></g>')
    s.append(robot2(TX, TTOP, TS, fav=fav))
    s.append(clipboard(fav=fav))
    s.append(baby(BX, BTOP, BS, fav=fav))
    # the only steering wheel, with the baby's hands on it; turns during the manoeuvre
    wx, wy = WHEEL_C
    import math
    r = 10.5
    hands = "".join(
        f'<rect x="{wx + r*math.cos(math.radians(a)) - 2.8:.2f}" y="{wy + r*math.sin(math.radians(a)) - 2.6:.2f}" width="5.6" height="5.2" rx="2.2" fill="#2F3235"/>'
        for a in (-145, -35))
    s.append(f'<g class="wheel"><circle cx="{wx}" cy="{wy}" r="{r}" fill="none" stroke="#2F3235" stroke-width="3.2"/>'
             f'<circle cx="{wx}" cy="{wy}" r="{r}" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width=".8" stroke-dasharray="6 60" transform="rotate(-120 {wx} {wy})"/>'
             f'<line x1="{wx}" y1="{wy}" x2="{wx}" y2="{wy-r}" stroke="#2F3235" stroke-width="1.6"/>'
             f'{hands}</g>')
    if mode in ("end", "anim"):
        s.append(f'<g class="hatOn"><g class="hatOnIn">{cap(BX, CAP_Y, 1.0)}</g></g>')
    if mode in ("handoff", "anim"):
        s.append(arm(visible=(mode == "handoff")))
    s.append('</g>')
    s.append(f'<path d="{ws}" fill="none" stroke="#1E3142" stroke-width=".9"/>')
    s.append('<path d="M38 22.7 Q40.5 21.3 45 21.3 H83 Q87.5 21.3 90 22.7" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.4" stroke-linecap="round"/>')
    body = "M4 85 Q4 68.5 20 68.5 H108 Q124 68.5 124 85 V95 Q124 106 113 106 H15 Q4 106 4 95 Z"
    s.append(f'<path d="{body}" fill="url(#nv)" stroke="#1E3142" stroke-width=".9"/><path d="{body}" fill="url(#nvh)"/>')
    s.append('<path d="M11 75.5 Q14 71 21 71 H107 Q114 71 117 75.5 Z" fill="url(#hi)"/>')
    s.append('<rect x="7" y="98.5" width="114" height="9.5" rx="4.75" fill="url(#ch)"/>')
    s.append('<rect x="12" y="99.6" width="104" height="1.3" rx=".65" fill="#fff" opacity=".14"/>')
    for x in (21.5, 106.5):
        s.append(f'<circle cx="{x}" cy="85" r="9.6" fill="#22374A"/>'
                 f'<circle cx="{x}" cy="85" r="8" fill="url(#lamp2)" stroke="#1E3142" stroke-width=".8"/>'
                 f'<ellipse cx="{x-2.6}" cy="81.8" rx="2.9" ry="2" fill="#fff" transform="rotate(-25 {x-2.6} 81.8)"/>')
    # indicators (they blink on the side the baby turns to)
    s.append('<rect class="indL" x="34" y="92" width="7.5" height="4" rx="2" fill="#F59E0B"/><rect class="indR" x="86.5" y="92" width="7.5" height="4" rx="2" fill="#F59E0B"/>')
    s.append('<rect x="38" y="77.5" width="52" height="7" rx="3.5" fill="#22374A"/><rect x="41" y="78.6" width="46" height="1.5" rx=".75" fill="#fff" opacity=".12"/>')
    s.append('</g>')
    return "".join(s)


SHADOW = '<ellipse class="shadow" cx="64" cy="116.5" rx="56" ry="5" fill="url(#shad)"/>'

# ---- timeline (s)
M0, M1 = 1.35, 3.35          # manoeuvre
NOTE = 3.3                   # tutor jots a note
T_ARM, D_ARM = 3.95, 1.5     # reach with the cap
T_PLACE = T_ARM + D_ARM * .55

ANIM = f"""<style>
  .car {{ transform-box: view-box; transform-origin: 64px 117px; animation: carpop .55s cubic-bezier(.3,1.5,.5,1) .05s both, sway {M1-M0}s ease-in-out {M0}s forwards; }}
  @keyframes carpop {{ from {{ transform: scale(.55); opacity: 0; }} 60% {{ opacity: 1; }} to {{ transform: none; opacity: 1; }} }}
  /* the manoeuvre: the car leans and drifts with the wheel, left then right */
  @keyframes sway {{
    0% {{ transform: none; }}
    22%,36% {{ transform: translateX(-2px) rotate(-1.6deg); }}
    62%,76% {{ transform: translateX(2px) rotate(1.6deg); }}
    100% {{ transform: none; }} }}
  .shadow {{ transform-box: view-box; transform-origin: 64px 116.5px; animation: shsway {M1-M0}s ease-in-out {M0}s forwards; }}
  @keyframes shsway {{ 0%,100% {{ transform: none; }} 22%,36% {{ transform: translateX(-2px); }} 62%,76% {{ transform: translateX(2px); }} }}
  .wheel {{ transform-box: view-box; transform-origin: {WHEEL_C[0]}px {WHEEL_C[1]}px; animation: steer {M1-M0}s ease-in-out {M0}s both; }}
  @keyframes steer {{
    0% {{ transform: none; }}
    18%,36% {{ transform: rotate(-70deg); }}
    58%,76% {{ transform: rotate(70deg); }}
    94%,100% {{ transform: none; }} }}
  .indL {{ animation: blinkind .4s step-end {M0}s 2; }}
  .indR {{ animation: blinkind .4s step-end {M0+(M1-M0)*.5:.2f}s 2; }}
  @keyframes blinkind {{ 0% {{ fill: #FDE68A; }} 50% {{ fill: #B45309; }} }}

  .spark {{ transform-box: fill-box; transform-origin: center; animation: pop .5s cubic-bezier(.3,1.9,.5,1) .6s both, pulse .7s ease-in-out {T_PLACE+.75:.2f}s forwards; }}
  @keyframes pop {{ from {{ transform: scale(0) rotate(-90deg); }} to {{ transform: none; }} }}
  @keyframes pulse {{ 0%,100% {{ transform: none; }} 45% {{ transform: scale(1.35) rotate(45deg); }} }}

  /* tutor: watches the baby through the manoeuvre, looks down to jot a note, then back */
  .look {{ animation: look {T_ARM+.4-0.9:.2f}s ease-in-out .9s both; }}
  @keyframes look {{
    0% {{ transform: none; }}
    8%,68% {{ transform: translate(-2.6px,.5px); }}
    74%,86% {{ transform: translate(.6px,2.2px); }}
    94%,100% {{ transform: translate(-2.6px,.5px); }} }}
  .head {{ transform-box: view-box; transform-origin: {TX}px 58px; animation: turn {T_ARM+.4-0.9:.2f}s ease-in-out .9s both, nod .6s ease-in-out {T_PLACE+.7:.2f}s forwards; }}
  @keyframes turn {{ 0% {{ transform: none; }} 8%,68% {{ transform: rotate(-4.5deg); }} 74%,86% {{ transform: rotate(2deg) translateY(.6px); }} 94%,100% {{ transform: rotate(-3deg); }} }}
  @keyframes nod {{ 0%,100% {{ transform: rotate(-3deg); }} 25% {{ transform: translateY(1.6px) rotate(-1.5deg); }} 50% {{ transform: rotate(-3deg); }} 75% {{ transform: translateY(1.1px) rotate(-3deg); }} }}
  .eyes {{ transform-box: fill-box; transform-origin: center; animation: blink .22s ease-in-out {T_PLACE+.55:.2f}s both; }}
  @keyframes blink {{ 0%,100% {{ transform: none; }} 50% {{ transform: scaleY(.08); }} }}
  .note {{ stroke-dashoffset: 10; animation: write .35s linear both; }}
  .n0 {{ animation-delay: {NOTE:.2f}s; }} .n1 {{ animation-delay: {NOTE+.35:.2f}s; }} .n2 {{ animation-delay: {NOTE+.7:.2f}s; }}
  @keyframes write {{ from {{ stroke-dashoffset: 10; }} to {{ stroke-dashoffset: 0; }} }}

  /* baby: peeks at the tutor, concentrates through the manoeuvre (eyes follow the turn), looks up at the cap */
  .blook {{ animation: blook {T_PLACE+.8-0.8:.2f}s ease-in-out .8s both; }}
  @keyframes blook {{
    0% {{ transform: none; }}
    5%,12% {{ transform: translate(2.3px,.3px); }}
    18% {{ transform: none; }}
    24%,32% {{ transform: translate(-2px,0); }}
    44%,52% {{ transform: translate(2px,0); }}
    60%,82% {{ transform: none; }}
    90%,100% {{ transform: translate(0,-1.9px); }} }}
  .bhead {{ transform-box: view-box; transform-origin: {BX}px 58px; animation: btilt {T_PLACE+.8-0.8:.2f}s ease-in-out .8s both; }}
  @keyframes btilt {{ 0%,100% {{ transform: none; }} 5%,12% {{ transform: rotate(4deg); }} 18%,82% {{ transform: none; }} }}
  .beyes {{ transform-box: fill-box; transform-origin: center; animation: bblink .28s ease-in-out {T_PLACE+.35:.2f}s both; }}
  @keyframes bblink {{ 0%,100% {{ transform: none; }} 50% {{ transform: scaleY(.1); }} }}
  .baby {{ transform-box: view-box; transform-origin: {BX}px 72px; animation: bounce .55s cubic-bezier(.3,1.6,.5,1) {T_PLACE+.05:.2f}s both; }}
  .hatOn {{ transform-box: view-box; transform-origin: {BX}px 72px; animation: hatshow .08s linear {T_PLACE:.2f}s both, bounce .55s cubic-bezier(.3,1.6,.5,1) {T_PLACE+.05:.2f}s both; }}
  @keyframes bounce {{ 0% {{ transform: none; }} 40% {{ transform: translateY(-2.2px) scale(1.02); }} 100% {{ transform: none; }} }}
  @keyframes hatshow {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  .bulb {{ animation: bulb .8s ease-out {T_PLACE+.15:.2f}s both; }}
  @keyframes bulb {{ 0%,100% {{ fill-opacity: 1; }} 30% {{ fill: #FFF7D6; }} }}

  /* hand-over */
  .arm {{ transform-box: view-box; transform-origin: {SH[0]:.2f}px {SH[1]:.2f}px; animation: give {D_ARM}s cubic-bezier(.45,0,.3,1) {T_ARM}s both; }}
  @keyframes give {{
    0%   {{ transform: rotate(-105deg) scale(.5); opacity: 0; }}
    8%   {{ opacity: 1; }}
    42%  {{ transform: translateY(-3px); opacity: 1; }}
    55%,70% {{ transform: none; opacity: 1; }}
    92%  {{ transform: rotate(-105deg) scale(.5); opacity: 1; }}
    100% {{ transform: rotate(-105deg) scale(.5); opacity: 0; }} }}
  .ihand {{ animation: ihand {D_ARM}s step-end {T_ARM}s both; }}
  @keyframes ihand {{ 0% {{ opacity: 1; }} 4% {{ opacity: 0; }} 94% {{ opacity: 1; }} }}
  .hatHand {{ animation: hide .08s linear {T_PLACE:.2f}s both; }}
  @keyframes hide {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}
  .hatOnIn {{ transform-box: view-box; transform-origin: {BX}px {CAP_Y}px; animation: squash .45s ease-out {T_PLACE:.2f}s both; }}
  @keyframes squash {{ 0% {{ transform: scale(1.12,.82); }} 45% {{ transform: scale(.96,1.05); }} 100% {{ transform: none; }} }}
  .hatOn .tassel {{ transform-box: view-box; transform-origin: {BX+8.6}px {CAP_Y-4}px; animation: tassel 1.4s ease-out {T_PLACE:.2f}s both; }}
  .tasselH {{ transform-box: view-box; transform-origin: {BX+8.6}px {CAP_Y-4}px; animation: tassel 1.2s ease-out {T_ARM+.2:.2f}s both; }}
  @keyframes tassel {{ 0% {{ transform: rotate(0); }} 18% {{ transform: rotate(-24deg); }} 40% {{ transform: rotate(13deg); }} 62% {{ transform: rotate(-6deg); }} 82% {{ transform: rotate(2deg); }} 100% {{ transform: rotate(0); }} }}

  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .note {{ stroke-dashoffset: 0; }} }}
</style>
"""


def svg(body, style="", vb=VB):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">\n{style}<defs>{DEFS}{EXTRA_DEFS}{BABY_DEFS}{CLIP_DEFS}</defs>\n'
            f'{body}\n</svg>\n')


if __name__ == "__main__":
    # static files show the notes already written
    static_note = '<style>.note { stroke-dashoffset: 0; }</style>\n'
    open(f"{OUT}/baby2_grad.svg", "w").write(svg(SHADOW + car_v3("end"), static_note))
    open(f"{OUT}/baby2_handoff.svg", "w").write(svg(SHADOW + car_v3("handoff"), static_note))
    open(f"{OUT}/baby2_grad_animated.svg", "w").write(svg(SHADOW + car_v3("anim"), ANIM))
    open(f"{OUT}/baby2_favicon.svg", "w").write(svg(SHADOW + car_v3("end", fav=True), vb="4 12 120 120"))
