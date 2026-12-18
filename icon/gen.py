"""DriveTutor round 5, direction 'ridealong_v2': refinements of r4/ridealong/c1_front.

python3 gen.py -> c1_polish.svg, c2_teach.svg, c3_path.svg, c4_lockup.svg, favicon.svg,
                  c2_teach_animated.svg, c1_polish_animated.svg
Front view of a navy learner car; red roof sign with </>; red robot instructor (amber eyes,
sparkle antenna = frontier model) in an amber harness, hands on the dual-control wheel; amber L badge.
North-American LHD: seen from the front the instructor sits on the viewer's left.
"""
import math
from _helpers import *  # DEFS, spark, code_glyph, roof_sign, l_badge, qbez, persp_ribbon, OUT

EXTRA_DEFS = """
  <linearGradient id="amd" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#F7B733"/><stop offset=".5" stop-color="#F59E0B"/><stop offset="1" stop-color="#D97706"/></linearGradient>
  <linearGradient id="glass2" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#EEF4F9"/><stop offset=".5" stop-color="#C9D8E4"/><stop offset="1" stop-color="#8FA7BB"/></linearGradient>
  <radialGradient id="lamp2" cx=".38" cy=".34" r=".72"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#F1F5F9"/><stop offset="1" stop-color="#B4C3D0"/></radialGradient>
  <radialGradient id="shad" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#0B1220" stop-opacity=".42"/><stop offset=".6" stop-color="#0B1220" stop-opacity=".18"/><stop offset="1" stop-color="#0B1220" stop-opacity="0"/></radialGradient>
  <linearGradient id="road" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#9AA5B1" stop-opacity="0"/><stop offset=".12" stop-color="#9AA5B1"/><stop offset=".88" stop-color="#9AA5B1"/><stop offset="1" stop-color="#9AA5B1" stop-opacity="0"/></linearGradient>
  <linearGradient id="pathfade" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
"""


def wrap(vb, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">\n{style}<defs>{DEFS}{EXTRA_DEFS}</defs>\n'
            f'{body}\n</svg>\n')


def strap(d, w):
    """Harness webbing: darker edge under a lighter strap so it reads as a belt, not a stripe."""
    return (f'<path d="{d}" fill="none" stroke="#B45309" stroke-width="{w+1.1:.2f}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="url(#am)" stroke-width="{w:.2f}" stroke-linecap="round"/>')


def robot2(cx, top, s=1.0, ant=2.0, point=False, fav=False):
    """Robot instructor bust. Groups: .torso, .arm (optional), .head (> .look > .eyes), .spark."""
    hw, hh = 12.5 * s, 16 * s
    tw = 15.5 * s
    ty0 = top + hh + 1.0 * s
    p = ['<g class="robot">']
    # torso
    p.append('<g class="torso">')
    p.append(f'<path d="M{cx-tw:.2f} {ty0+22*s:.2f} V{ty0+6.5*s:.2f} Q{cx-tw:.2f} {ty0:.2f} {cx-tw+6.5*s:.2f} {ty0:.2f} '
             f'H{cx+tw-6.5*s:.2f} Q{cx+tw:.2f} {ty0:.2f} {cx+tw:.2f} {ty0+6.5*s:.2f} V{ty0+22*s:.2f} Z" '
             f'fill="url(#rd)" stroke="#7A1222" stroke-width="{.7*s:.2f}"/>')
    # harness: two shoulder straps + chest strap + buckle (H-harness)
    sw = 3.4 * s
    lx, rx = cx - 7.2 * s, cx + 7.2 * s
    p.append(strap(f"M{lx:.2f} {ty0-.2:.2f} L{lx+1.2*s:.2f} {ty0+22*s:.2f}", sw))
    p.append(strap(f"M{rx:.2f} {ty0-.2:.2f} L{rx-1.2*s:.2f} {ty0+22*s:.2f}", sw))
    cy = ty0 + 5.2 * s
    p.append(strap(f"M{lx+.4*s:.2f} {cy:.2f} H{rx-.4*s:.2f}", sw * .8))
    if not fav:
        p.append(f'<rect x="{cx-3.6*s:.2f}" y="{cy-2.6*s:.2f}" width="{7.2*s:.2f}" height="{5.2*s:.2f}" rx="{1.5*s:.2f}" '
                 f'fill="#EEF2F6" stroke="#6B7785" stroke-width="{.65*s:.2f}"/>'
                 f'<rect x="{cx-1.8*s:.2f}" y="{cy-1*s:.2f}" width="{3.6*s:.2f}" height="{2*s:.2f}" rx="{.6*s:.2f}" fill="#9AA6B2"/>')
    p.append('</g>')
    # head (nods as one piece with antenna)
    p.append('<g class="head">')
    p.append(f'<rect x="{cx-4*s:.2f}" y="{top+hh-2*s:.2f}" width="{8*s:.2f}" height="{4*s:.2f}" fill="#2F3235"/>')
    p.append(f'<line x1="{cx}" y1="{top+.5:.2f}" x2="{cx}" y2="{top-ant*s:.2f}" stroke="#2F3235" stroke-width="{1.7*s:.2f}" stroke-linecap="round"/>')
    p.append(f'<rect x="{cx-hw:.2f}" y="{top:.2f}" width="{2*hw:.2f}" height="{hh:.2f}" rx="{6*s:.2f}" fill="url(#rd)" stroke="#7A1222" stroke-width="{.7*s:.2f}"/>')
    p.append(f'<rect x="{cx-hw+2.6*s:.2f}" y="{top+1.3*s:.2f}" width="{2*hw-5.2*s:.2f}" height="{3.8*s:.2f}" rx="{1.9*s:.2f}" fill="url(#hi)"/>')
    vx, vy, vw, vh = cx - hw + 2.3 * s, top + 4.4 * s, 2 * hw - 4.6 * s, 9.2 * s
    p.append(f'<rect x="{vx:.2f}" y="{vy:.2f}" width="{vw:.2f}" height="{vh:.2f}" rx="{3.8*s:.2f}" fill="url(#visor)"/>')
    p.append(f'<clipPath id="vc{int(cx*10)}"><rect x="{vx:.2f}" y="{vy:.2f}" width="{vw:.2f}" height="{vh:.2f}" rx="{3.8*s:.2f}"/></clipPath>')
    p.append(f'<g clip-path="url(#vc{int(cx*10)})"><g class="look"><g class="eyes">')
    ecy = vy + vh / 2
    for ex in (cx - 4.6 * s, cx + 4.6 * s):
        p.append(f'<ellipse cx="{ex:.2f}" cy="{ecy:.2f}" rx="{2.75*s:.2f}" ry="{3.05*s:.2f}" fill="url(#eye)"/>'
                 f'<circle cx="{ex-.85*s:.2f}" cy="{ecy-1.05*s:.2f}" r="{.85*s:.2f}" fill="#fff"/>')
    p.append('</g></g></g>')
    p.append(spark(cx, top - (ant + 3.3) * s, 4.6 * s, cls="spark", sw=.9 * s))
    p.append('</g>')
    # pointing arm: from the inboard shoulder up toward the road ahead
    if point:
        sx, sy = cx + tw - 3.2 * s, ty0 + 4.5 * s
        ex_, ey_ = cx + tw + 1.8 * s, ty0 + 2.5 * s
        hx, hy = cx + tw + 3.2 * s, ty0 - 8.5 * s
        arm = f"M{sx:.2f} {sy:.2f} L{ex_:.2f} {ey_:.2f} L{hx:.2f} {hy+2*s:.2f}"
        p.append(f'<g class="arm"><path d="{arm}" fill="none" stroke="#7A1222" stroke-width="{5*s:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<path d="{arm}" fill="none" stroke="url(#rd)" stroke-width="{3.6*s:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
                 + open_hand(hx, hy, s) + '</g>')
    p.append('</g>')
    return "".join(p)


def open_hand(hx, hy, s):
    """open waving palm: four even fingers fanned up plus a thumb (a single raised finger read as rude)"""
    fingers = "".join(
        f'<line x1="{hx+dx*s:.2f}" y1="{hy+.4*s:.2f}" x2="{hx+(dx*1.35)*s:.2f}" y2="{hy-ln*s:.2f}"/>'
        for dx, ln in ((-2.2, 3.6), (-.75, 4.4), (.75, 4.4), (2.2, 3.6)))
    return (f'<g class="palm"><g stroke="#2F3235" stroke-width="{1.45*s:.2f}" stroke-linecap="round">{fingers}'
            f'<line x1="{hx-2.6*s:.2f}" y1="{hy+2.6*s:.2f}" x2="{hx-5*s:.2f}" y2="{hy+.6*s:.2f}"/></g>'
            f'<rect x="{hx-3.2*s:.2f}" y="{hy-.6*s:.2f}" width="{6.4*s:.2f}" height="{5.6*s:.2f}" rx="{2.4*s:.2f}" fill="#2F3235"/>'
            f'<rect x="{hx-2.2*s:.2f}" y="{hy+.1*s:.2f}" width="{3*s:.2f}" height="{1.1*s:.2f}" rx="{.55*s:.2f}" fill="#fff" opacity=".2"/></g>')


def mortarboard(x, y, s=1.0):
    """Tiny graduation cap hanging from the rear-view mirror on a string (x,y = mirror bottom)."""
    L = 4.2 * s
    cy = y + L
    return (f'<g class="swing"><line x1="{x}" y1="{y}" x2="{x}" y2="{cy:.2f}" stroke="#2F3235" stroke-width=".8"/>'
            f'<path d="M{x-4*s:.2f} {cy+1.6*s:.2f} V{cy+4.6*s:.2f} Q{x:.2f} {cy+6.4*s:.2f} {x+4*s:.2f} {cy+4.6*s:.2f} V{cy+1.6*s:.2f} Z" fill="#22374A"/>'
            f'<path d="M{x:.2f} {cy-1.6*s:.2f} L{x+8*s:.2f} {cy+1.2*s:.2f} L{x:.2f} {cy+4*s:.2f} L{x-8*s:.2f} {cy+1.2*s:.2f} Z" fill="#2C4356" stroke="#16222E" stroke-width=".6" stroke-linejoin="round"/>'
            f'<path d="M{x:.2f} {cy+1.2*s:.2f} L{x+5.6*s:.2f} {cy+2.2*s:.2f} V{cy+6*s:.2f}" fill="none" stroke="#F59E0B" stroke-width="{1*s:.2f}" stroke-linecap="round"/>'
            f'<rect x="{x+4.7*s:.2f}" y="{cy+5.4*s:.2f}" width="{1.8*s:.2f}" height="{2.6*s:.2f}" rx=".6" fill="#F59E0B"/></g>')


def car(variant="polish", fav=False):
    """Front-view learner car on a 128x128 grid. variant: polish | teach."""
    teach = variant == "teach"
    s = []
    s.append('<g class="car">')
    # tyres (wider stance)
    s.append('<rect x="13" y="96" width="23" height="21" rx="7" fill="url(#ty)"/><rect x="92" y="96" width="23" height="21" rx="7" fill="url(#ty)"/>')
    # side mirrors
    s.append('<path d="M6 61.5 Q6 55.5 12 55.5 H22 V67.5 H12 Q6 67.5 6 61.5 Z" fill="url(#nvs)" stroke="#1E3142" stroke-width=".7"/>')
    s.append('<path d="M122 61.5 Q122 55.5 116 55.5 H106 V67.5 H116 Q122 67.5 122 61.5 Z" fill="url(#nvs)" stroke="#1E3142" stroke-width=".7"/>')
    s.append('<path d="M8.5 58.5 Q9.5 57 12 57 H18" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/>')
    s.append('<path d="M119.5 58.5 Q118.5 57 116 57 H110" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/>')
    # cab
    cab = "M29 30 Q31 19.5 41 19.5 H87 Q97 19.5 99 30 L109 70 H19 Z"
    s.append(f'<path d="{cab}" fill="url(#nv)" stroke="#1E3142" stroke-width=".8"/><path d="{cab}" fill="url(#nvh)"/>')
    ws = "M33.8 31 Q35 25.3 40.8 25.3 H87.2 Q93 25.3 94.2 31 L103 70 H25 Z"
    s.append(f'<clipPath id="wsc"><path d="{ws}"/></clipPath>')
    s.append(f'<path d="{ws}" fill="url(#glass2)"/>')
    s.append('<g clip-path="url(#wsc)">')
    # windscreen reflection on the student (right) side: one wide + one thin band
    s.append('<g class="glare"><path d="M76 27 H88 L72 70 H60 Z" fill="#fff" opacity=".42"/><path d="M91 27 H95 L79 70 H75 Z" fill="#fff" opacity=".35"/></g>')
    if teach:
        s.append('<rect x="60" y="25" width="14" height="5" rx="2.2" fill="#2F3235"/><rect x="61.5" y="25.8" width="9" height="1.4" rx=".7" fill="#fff" opacity=".25"/>')
    s.append(robot2(45, 36, 1.06, point=teach, fav=fav))
    for wx in (45, 83):
        s.append(f'<path d="M{wx-12} 72.5 Q{wx-12} 67 {wx} 67 Q{wx+12} 67 {wx+12} 72.5" fill="none" stroke="#2F3235" stroke-width="3.4" stroke-linecap="round"/>')
    hands = '<rect x="30.4" y="65.6" width="6.8" height="6" rx="2.6" fill="#2F3235"/>'
    if not teach:
        hands += '<rect x="52.8" y="65.6" width="6.8" height="6" rx="2.6" fill="#2F3235"/>'
    s.append(f'<g class="hands">{hands}</g>')
    if teach:
        s.append(mortarboard(71, 30, .95))
    s.append('</g>')
    s.append(f'<path d="{ws}" fill="none" stroke="#1E3142" stroke-width=".9"/>')
    s.append('<path d="M38 22.7 Q40.5 21.3 45 21.3 H83 Q87.5 21.3 90 22.7" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.4" stroke-linecap="round"/>')
    # body: chunkier, rounder
    body = "M4 85 Q4 68.5 20 68.5 H108 Q124 68.5 124 85 V95 Q124 106 113 106 H15 Q4 106 4 95 Z"
    s.append(f'<path d="{body}" fill="url(#nv)" stroke="#1E3142" stroke-width=".9"/><path d="{body}" fill="url(#nvh)"/>')
    s.append('<path d="M11 75.5 Q14 71 21 71 H107 Q114 71 117 75.5 Z" fill="url(#hi)"/>')
    s.append('<rect x="7" y="98.5" width="114" height="9.5" rx="4.75" fill="url(#ch)"/>')
    s.append('<rect x="12" y="99.6" width="104" height="1.3" rx=".65" fill="#fff" opacity=".14"/>')
    # big round headlights
    for x in (21.5, 106.5):
        s.append(f'<circle cx="{x}" cy="85" r="9.6" fill="#22374A"/>'
                 f'<circle cx="{x}" cy="85" r="8" fill="url(#lamp2)" stroke="#1E3142" stroke-width=".8"/>'
                 f'<ellipse cx="{x-2.6}" cy="81.8" rx="2.9" ry="2" fill="#fff" transform="rotate(-25 {x-2.6} 81.8)"/>')
    if not fav:
        s.append('<rect x="34" y="92" width="7.5" height="4" rx="2" fill="#F59E0B"/><rect x="86.5" y="92" width="7.5" height="4" rx="2" fill="#F59E0B"/>')
    s.append('<rect x="38" y="77.5" width="52" height="7" rx="3.5" fill="#22374A"/><rect x="41" y="78.6" width="46" height="1.5" rx=".75" fill="#fff" opacity=".12"/>')
    s.append(l_badge(64, 94.5, 19) if not fav else l_badge(64, 93.5, 23))
    s.append('</g>')
    s.append(roof_sign(64, .4, 46, 16) if not fav else roof_sign(64, -.6, 54, 18.4))
    return "".join(s)


SHADOW = '<ellipse cx="64" cy="116.5" rx="56" ry="5" fill="url(#shad)"/>'


def c1():
    return wrap("0 0 128 128", SHADOW + car("polish"))


def c2():
    return wrap("0 0 128 128", SHADOW + car("teach"))


def c3():
    """Planned path: solid amber under the car, an outlined stretch ahead (toward the viewer)."""
    sc, ty = .8, 2.5
    P0, P1, P2 = (64, 88), (63, 110), (86, 130)
    b = []
    b.append(f'<mask id="pf" maskUnits="userSpaceOnUse" x="0" y="0" width="128" height="128"><rect x="0" y="0" width="128" height="128" fill="url(#pathfade)"/></mask>')
    ts = .42
    b.append('<g class="plan" mask="url(#pf)">')
    b.append(f'<path class="ghost" d="{persp_ribbon(P0, P1, P2, 24, 36, ts - .03, 1.0)}" fill="#FEF3DC" stroke="#F59E0B" stroke-width="2.2" stroke-linejoin="round" stroke-dasharray="5 3.2"/>')
    b.append(f'<path class="solid" d="{persp_ribbon(P0, P1, P2, 24, 36, 0, ts)}" fill="url(#am)" stroke="#D97706" stroke-width=".9" stroke-linejoin="round"/>')
    ch = []
    for t in ():
        x, y = qbez(P0, P1, P2, t); xa, ya = qbez(P0, P1, P2, t - .01)
        ang = math.degrees(math.atan2(y - ya, x - xa)); w = 30 + 16 * t
        ch.append(f'<path transform="translate({x:.2f},{y:.2f}) rotate({ang:.2f})" d="M{-w*.12:.2f} {-w*.22:.2f} L{w*.08:.2f} 0 L{-w*.12:.2f} {w*.22:.2f}" '
                  f'fill="none" stroke="#E08A06" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    b.append('<g class="chev">' + "".join(ch) + '</g></g>')
    b.append(f'<ellipse cx="64" cy="{116.5*sc+ty:.2f}" rx="48" ry="4.2" fill="url(#shad)"/>')
    b.append(f'<g transform="translate({64-64*sc:.2f},{ty}) scale({sc})">{car("polish")}</g>')
    return wrap("0 0 128 128", "".join(b))


def c4():
    """Lockup: wider canvas (152x128), ground shadow and a short road line that leads into the word."""
    b = ['<rect x="-8" y="117.2" width="160" height="1.6" rx=".8" fill="url(#road)"/>',
         '<ellipse cx="64" cy="117" rx="62" ry="5.5" fill="url(#shad)"/>',
         car("polish")]
    return wrap("-12 0 152 128", "".join(b))


def favicon():
    return wrap("1 -1 126 126", '<ellipse cx="64" cy="117" rx="54" ry="4" fill="url(#shad)"/>' + car("polish", fav=True))


# --------------------------------------------------------------- animation: the robot is the star
# ~3.6 s, plays once, ends on the static frame. Reduced motion -> static frame.
ANIM = """<style>
  .car { transform-box: view-box; transform-origin: 64px 117px; animation: carpop .55s cubic-bezier(.3,1.5,.5,1) .05s both; }
  @keyframes carpop { from { transform: scale(.55); opacity: 0; } 60% { opacity: 1; } to { transform: none; opacity: 1; } }
  .sign { transform-box: fill-box; transform-origin: 50% 100%; animation: sign .5s cubic-bezier(.3,1.7,.5,1) .5s both; }
  @keyframes sign { from { transform: translateY(-14px) scale(.7); opacity: 0; } 50% { opacity: 1; } to { transform: none; opacity: 1; } }
  .spark { transform-box: fill-box; transform-origin: center; animation: pop .5s cubic-bezier(.3,1.9,.5,1) .75s both, pulse .7s ease-in-out 3.0s forwards; }
  @keyframes pop { from { transform: scale(0) rotate(-90deg); } to { transform: none; } }
  @keyframes pulse { 0%,100% { transform: none; } 45% { transform: scale(1.35) rotate(45deg); } }
  /* gaze: road -> student wheel -> mirror -> road */
  .look { animation: look 2.0s ease-in-out 1.0s both; }
  @keyframes look {
    0%   { transform: none; }
    14%  { transform: translate(2.6px, .6px); }
    36%  { transform: translate(2.6px, .6px); }
    48%  { transform: translate(1.8px, -1.6px); }
    66%  { transform: translate(1.8px, -1.6px); }
    80%,100% { transform: none; } }
  .eyes { transform-box: fill-box; transform-origin: center; animation: blink .22s ease-in-out 2.75s both; }
  @keyframes blink { 0%,100% { transform: none; } 50% { transform: scaleY(.08); } }
  /* head follows the gaze a little, then nods approvingly */
  .head { transform-box: view-box; transform-origin: 45px 58px; animation: turn 2.0s ease-in-out 1.0s both, nod .6s ease-in-out 3.0s forwards; }
  @keyframes turn { 0%,100% { transform: none; } 14%,36% { transform: rotate(4deg); } 48%,66% { transform: rotate(3deg) translateY(-.5px); } }
  @keyframes nod { 0%,100% { transform: none; } 25% { transform: translateY(1.6px) rotate(-1.5deg); } 50% { transform: none; } 75% { transform: translateY(1.1px); } }
  %ARM%
  @media (prefers-reduced-motion: reduce) { .car,.sign,.spark,.look,.eyes,.head,.arm,.swing,.palm { animation: none !important; } }
</style>
"""
ARM_TEACH = """.arm { transform-box: view-box; transform-origin: 58.2px 64.1px; animation: arm .55s cubic-bezier(.3,1.6,.5,1) 2.55s both; }
  @keyframes arm { from { transform: rotate(110deg) scale(.6); opacity: 0; } 30% { opacity: 1; } to { transform: none; opacity: 1; } }
.palm { transform-box: view-box; transform-origin: 64.8px 49.5px; animation: wave .9s ease-in-out 3.1s both; }
  @keyframes wave { 0%,100% { transform: none; } 20% { transform: rotate(-14deg); } 45% { transform: rotate(12deg); } 70% { transform: rotate(-8deg); } }
  .swing { transform-box: view-box; transform-origin: 64px 32px; animation: swing 1.4s ease-out .5s both; }
  @keyframes swing { 0% { transform: rotate(0); } 20% { transform: rotate(18deg); } 45% { transform: rotate(-11deg); } 70% { transform: rotate(5deg); } 100% { transform: rotate(0); } }"""


if __name__ == "__main__":
    open(f"{OUT}/c1_polish.svg", "w").write(c1())
    open(f"{OUT}/c2_teach.svg", "w").write(c2())
    open(f"{OUT}/c3_path.svg", "w").write(c3())
    open(f"{OUT}/c4_lockup.svg", "w").write(c4())
    open(f"{OUT}/favicon.svg", "w").write(favicon())
    open(f"{OUT}/c2_teach_animated.svg", "w").write(wrap("0 0 128 128", SHADOW + car("teach"), ANIM.replace("%ARM%", ARM_TEACH)))
    open(f"{OUT}/c1_polish_animated.svg", "w").write(wrap("0 0 128 128", SHADOW + car("polish"), ANIM.replace("%ARM%", "")))
