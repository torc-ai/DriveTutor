"""Ride-along v2 + baby robot student: the tutor (red, sparkle) rides along; a small baby robot drives;
at the end the tutor reaches over and places the graduation cap on the baby's head.

python3 gen_baby.py -> baby_grad.svg (end state), baby_handoff.svg (the hand-over moment),
                       baby_grad_animated.svg, baby_favicon.svg
"""
from _helpers import OUT, l_badge
import gen
from gen import wrap, car, SHADOW

BX, BTOP, BS = 83.0, 45.5, .92        # baby robot: centre x, head top, scale
SH = (58.4, 58.8)                      # tutor's inboard shoulder (robot2 at cx=45, top=36, s=1.06)

BABY_DEFS = """
  <linearGradient id="slv" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".45" stop-color="#DCE3EA"/><stop offset="1" stop-color="#A3B1BF"/></linearGradient>
"""


def baby(cx=BX, top=BTOP, s=BS, fav=False):
    hw, hh = 10.5 * s, 12.6 * s
    ty0 = top + hh + .4 * s
    tw = 9.2 * s
    p = ['<g class="baby">']
    # torso + a small seat-belt strap
    p.append(f'<path d="M{cx-tw:.2f} {ty0+16*s:.2f} V{ty0+4.5*s:.2f} Q{cx-tw:.2f} {ty0:.2f} {cx-tw+4.5*s:.2f} {ty0:.2f} '
             f'H{cx+tw-4.5*s:.2f} Q{cx+tw:.2f} {ty0:.2f} {cx+tw:.2f} {ty0+4.5*s:.2f} V{ty0+16*s:.2f} Z" '
             f'fill="url(#slv)" stroke="#4B5B6B" stroke-width="{.65*s:.2f}"/>')
    if not fav:
        p.append(gen.strap(f"M{cx+tw-2.2*s:.2f} {ty0+.4*s:.2f} L{cx-tw+2.6*s:.2f} {ty0+13*s:.2f}", 2.6 * s))
    p.append('<g class="bhead">')
    p.append(f'<rect x="{cx-2.8*s:.2f}" y="{top+hh-1.6*s:.2f}" width="{5.6*s:.2f}" height="{2.6*s:.2f}" fill="#2F3235"/>')
    # antenna with a little amber bulb (no sparkle: that belongs to the frontier-model tutor)
    p.append(f'<line x1="{cx}" y1="{top+.4:.2f}" x2="{cx}" y2="{top-3.4*s:.2f}" stroke="#2F3235" stroke-width="{1.4*s:.2f}" stroke-linecap="round"/>'
             f'<circle class="bulb" cx="{cx}" cy="{top-4.6*s:.2f}" r="{1.9*s:.2f}" fill="url(#eye)" stroke="#B45309" stroke-width="{.4*s:.2f}"/>')
    p.append(f'<rect x="{cx-hw:.2f}" y="{top:.2f}" width="{2*hw:.2f}" height="{hh:.2f}" rx="{5.8*s:.2f}" fill="url(#slv)" stroke="#4B5B6B" stroke-width="{.65*s:.2f}"/>')
    p.append(f'<rect x="{cx-hw+2.4*s:.2f}" y="{top+1.1*s:.2f}" width="{2*hw-4.8*s:.2f}" height="{2.8*s:.2f}" rx="{1.4*s:.2f}" fill="#fff" opacity=".8"/>')
    vx, vy, vw, vh = cx - hw + 1.9 * s, top + 3.3 * s, 2 * hw - 3.8 * s, 7.6 * s
    p.append(f'<rect x="{vx:.2f}" y="{vy:.2f}" width="{vw:.2f}" height="{vh:.2f}" rx="{3.6*s:.2f}" fill="url(#visor)"/>')
    p.append(f'<clipPath id="bvc"><rect x="{vx:.2f}" y="{vy:.2f}" width="{vw:.2f}" height="{vh:.2f}" rx="{3.6*s:.2f}"/></clipPath>')
    p.append('<g clip-path="url(#bvc)"><g class="blook"><g class="beyes">')
    ecy = vy + vh / 2
    for ex in (cx - 3.7 * s, cx + 3.7 * s):   # big baby eyes
        p.append(f'<ellipse cx="{ex:.2f}" cy="{ecy:.2f}" rx="{2.55*s:.2f}" ry="{2.95*s:.2f}" fill="url(#eye)"/>'
                 f'<circle cx="{ex-.8*s:.2f}" cy="{ecy-1*s:.2f}" r="{.95*s:.2f}" fill="#fff"/>')
    p.append('</g></g></g>')
    if not fav:  # rosy cheeks
        for ex in (cx - 7.3 * s, cx + 7.3 * s):
            p.append(f'<ellipse cx="{ex:.2f}" cy="{top+hh-2.1*s:.2f}" rx="{1.6*s:.2f}" ry="{.95*s:.2f}" fill="#F08AA0" opacity=".75"/>')
    p.append('</g></g>')
    return "".join(p)


def cap(cx, yb, s=1.0, cls="", tassel_cls="tassel"):
    """front-view mortarboard sitting with its band bottom at yb"""
    c = f' class="{cls}"' if cls else ""
    by = yb - 4.6 * s           # board centre height
    return (f'<g{c}>'
            f'<path d="M{cx-6*s:.2f} {by:.2f} V{yb-1*s:.2f} Q{cx:.2f} {yb+1.2*s:.2f} {cx+6*s:.2f} {yb-1*s:.2f} V{by:.2f} Z" fill="url(#ch)"/>'
            f'<path d="M{cx:.2f} {by-2.6*s:.2f} L{cx+11.5*s:.2f} {by:.2f} L{cx:.2f} {by+2.6*s:.2f} L{cx-11.5*s:.2f} {by:.2f} Z" fill="#2F3337" stroke="#16181A" stroke-width=".6" stroke-linejoin="round"/>'
            f'<path d="M{cx:.2f} {by-2.1*s:.2f} L{cx+8*s:.2f} {by-.3*s:.2f} L{cx:.2f} {by-.9*s:.2f} L{cx-8*s:.2f} {by-.3*s:.2f} Z" fill="#fff" opacity=".14"/>'
            f'<circle cx="{cx:.2f}" cy="{by:.2f}" r="{1*s:.2f}" fill="url(#am)"/>'
            f'<g class="{tassel_cls}"><path d="M{cx:.2f} {by:.2f} L{cx+8.6*s:.2f} {by+.6*s:.2f} V{by+5*s:.2f}" fill="none" stroke="#F59E0B" stroke-width="{1.05*s:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{cx+7.7*s:.2f} {by+4.6*s:.2f} H{cx+9.5*s:.2f} L{cx+10.1*s:.2f} {by+8.4*s:.2f} Q{cx+8.6*s:.2f} {by+9*s:.2f} {cx+7.1*s:.2f} {by+8.4*s:.2f} Z" fill="url(#am)"/></g>'
            f'</g>')


CAP_Y = BTOP + 2.2      # band bottom sits a little into the head
HAND = (71.4, 45.0)


def arm(visible):
    sx, sy = SH
    ex, ey = 63.6, 52.2
    hx, hy = HAND
    d = f"M{sx:.2f} {sy:.2f} Q{ex:.2f} {ey+1.5:.2f} {hx:.2f} {hy+1.5:.2f}"
    op = "" if visible else ' opacity="0"'
    return (f'<g class="arm"{op}>'
            f'<path d="{d}" fill="none" stroke="#7A1222" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="url(#rd)" stroke-width="3.8" stroke-linecap="round"/>'
            + cap(BX, CAP_Y, 1.0, cls="hatHand", tassel_cls="tasselH") +
            f'<rect x="{hx-3:.2f}" y="{hy-2.6:.2f}" width="6.2" height="5.8" rx="2.4" fill="#2F3235"/>'
            f'<rect x="{hx-2.2:.2f}" y="{hy-2:.2f}" width="3" height="1.2" rx=".6" fill="#fff" opacity=".2"/>'
            f'</g>')


def scene(mode="end", fav=False):
    """mode: end (cap on the baby), handoff (tutor holding the cap over the baby), anim (both, animated)"""
    s = car("polish", fav=fav)
    # no learner 'L' badge in this iteration
    badge = l_badge(64, 94.5, 19) if not fav else l_badge(64, 93.5, 23)
    assert s.count(badge) == 1
    s = s.replace(badge, "", 1)
    # baby robot sits in the driver's seat, in front of the glare, behind its wheel
    s = s.replace('<path d="M33 72.5', baby(fav=fav) + '<path d="M33 72.5', 1)
    # baby's little hands on the student wheel
    s = s.replace('<g class="hands">', '<g class="hands"><rect x="74.4" y="66" width="5.6" height="5.2" rx="2.2" fill="#2F3235"/>'
                  '<rect x="86" y="66" width="5.6" height="5.2" rx="2.2" fill="#2F3235"/>', 1)
    # the tutor's inboard hand leaves the wheel while that arm reaches over
    ih = '<rect x="52.8" y="65.6" width="6.8" height="6" rx="2.6" fill="#2F3235"/>'
    assert s.count(ih) == 1
    s = s.replace(ih, '' if mode == "handoff" else ih.replace('<rect ', '<rect class="ihand" '), 1)
    extra = ""
    if mode in ("end", "anim"):
        extra += f'<g class="hatOn"><g class="hatOnIn">{cap(BX, CAP_Y, 1.0)}</g></g>'
    if mode in ("handoff", "anim"):
        extra += arm(visible=(mode == "handoff"))
    # place cap + arm inside the windscreen clip, after the hands
    anchor = '</g><path d="M33.8 31 Q35 25.3 40.8 25.3 H87.2 Q93 25.3 94.2 31 L103 70 H25 Z" fill="none"'
    assert s.count(anchor) == 1
    s = s.replace(anchor, extra + anchor, 1)
    return SHADOW + s


T_ARM, D_ARM = 2.05, 1.5          # tutor's reach: start, duration
T_PLACE = T_ARM + D_ARM * .55      # cap switches from hand to head

ANIM = f"""<style>
  .car {{ transform-box: view-box; transform-origin: 64px 117px; animation: carpop .55s cubic-bezier(.3,1.5,.5,1) .05s both; }}
  @keyframes carpop {{ from {{ transform: scale(.55); opacity: 0; }} 60% {{ opacity: 1; }} to {{ transform: none; opacity: 1; }} }}
  .sign {{ transform-box: fill-box; transform-origin: 50% 100%; animation: sign .5s cubic-bezier(.3,1.7,.5,1) .5s both; }}
  @keyframes sign {{ from {{ transform: translateY(-14px) scale(.7); opacity: 0; }} 50% {{ opacity: 1; }} to {{ transform: none; opacity: 1; }} }}
  .spark {{ transform-box: fill-box; transform-origin: center; animation: pop .5s cubic-bezier(.3,1.9,.5,1) .75s both, pulse .7s ease-in-out {T_PLACE+.75:.2f}s forwards; }}
  @keyframes pop {{ from {{ transform: scale(0) rotate(-90deg); }} to {{ transform: none; }} }}
  @keyframes pulse {{ 0%,100% {{ transform: none; }} 45% {{ transform: scale(1.35) rotate(45deg); }} }}

  /* the lesson: tutor watches the baby drive, the baby glances over, then concentrates */
  .look {{ animation: look 3.2s ease-in-out 1.0s both; }}
  @keyframes look {{ 0% {{ transform: none; }} 12%,60% {{ transform: translate(2.6px,.5px); }} 72%,100% {{ transform: none; }} }}
  .head {{ transform-box: view-box; transform-origin: 45px 58px; animation: turn 3.2s ease-in-out 1.0s both, nod .6s ease-in-out {T_PLACE+.7:.2f}s forwards; }}
  @keyframes turn {{ 0%,100% {{ transform: none; }} 12%,60% {{ transform: rotate(4.5deg); }} }}
  @keyframes nod {{ 0%,100% {{ transform: none; }} 25% {{ transform: translateY(1.6px) rotate(-1.5deg); }} 50% {{ transform: none; }} 75% {{ transform: translateY(1.1px); }} }}
  .eyes {{ transform-box: fill-box; transform-origin: center; animation: blink .22s ease-in-out {T_PLACE+.55:.2f}s both; }}
  @keyframes blink {{ 0%,100% {{ transform: none; }} 50% {{ transform: scaleY(.08); }} }}

  .blook {{ animation: blook 3.0s ease-in-out .9s both; }}
  @keyframes blook {{
    0% {{ transform: none; }}
    10%,24% {{ transform: translate(-2.3px,.3px); }}      /* peeks at the tutor */
    34%,52% {{ transform: none; }}                        /* eyes on the road */
    62%,86% {{ transform: translate(0,-1.9px); }}         /* looks up at the cap */
    100% {{ transform: none; }} }}
  .bhead {{ transform-box: view-box; transform-origin: {BX}px 58px; animation: btilt 3.0s ease-in-out .9s both; }}
  @keyframes btilt {{ 0%,100% {{ transform: none; }} 10%,24% {{ transform: rotate(-4deg); }} 34%,52% {{ transform: none; }} 62%,86% {{ transform: translateY(-.4px); }} }}
  .beyes {{ transform-box: fill-box; transform-origin: center; animation: bblink .28s ease-in-out {T_PLACE+.35:.2f}s both; }}
  @keyframes bblink {{ 0%,100% {{ transform: none; }} 50% {{ transform: scaleY(.1); }} }}
  /* proud little bounce once capped */
  .baby {{ transform-box: view-box; transform-origin: {BX}px 72px; animation: bounce .55s cubic-bezier(.3,1.6,.5,1) {T_PLACE+.05:.2f}s both; }}
  .hatOn {{ animation: hatshow .08s linear {T_PLACE:.2f}s both, bounce .55s cubic-bezier(.3,1.6,.5,1) {T_PLACE+.05:.2f}s both; transform-box: view-box; transform-origin: {BX}px 72px; }}
  @keyframes bounce {{ 0% {{ transform: none; }} 40% {{ transform: translateY(-2.2px) scale(1.02); }} 100% {{ transform: none; }} }}
  @keyframes hatshow {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  .bulb {{ animation: bulb .8s ease-out {T_PLACE+.15:.2f}s both; }}
  @keyframes bulb {{ 0%,100% {{ fill-opacity: 1; }} 30% {{ fill: #FFF7D6; }} }}

  /* the tutor reaches over with the cap and places it */
  .arm {{ transform-box: view-box; transform-origin: {SH[0]}px {SH[1]}px; animation: give {D_ARM}s cubic-bezier(.45,0,.3,1) {T_ARM}s both; }}
  @keyframes give {{
    0%   {{ transform: rotate(105deg) scale(.5); opacity: 0; }}
    8%   {{ opacity: 1; }}
    42%  {{ transform: translateY(-3px); opacity: 1; }}
    55%  {{ transform: none; opacity: 1; }}
    70%  {{ transform: none; opacity: 1; }}
    92%  {{ transform: rotate(105deg) scale(.5); opacity: 1; }}
    100% {{ transform: rotate(105deg) scale(.5); opacity: 0; }} }}
  .ihand {{ animation: ihand {D_ARM}s step-end {T_ARM}s both; }}
  @keyframes ihand {{ 0% {{ opacity: 1; }} 4% {{ opacity: 0; }} 94% {{ opacity: 1; }} }}
  .hatHand {{ animation: hide .08s linear {T_PLACE:.2f}s both; }}
  @keyframes hide {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}
  .hatOnIn {{ transform-box: view-box; transform-origin: {BX}px {CAP_Y}px; animation: squash .45s ease-out {T_PLACE:.2f}s both; }}
  @keyframes squash {{ 0% {{ transform: scale(1.12,.82); }} 45% {{ transform: scale(.96,1.05); }} 100% {{ transform: none; }} }}
  .hatOn .tassel {{ transform-box: view-box; transform-origin: {BX+8.6}px {CAP_Y-4}px; animation: tassel 1.4s ease-out {T_PLACE:.2f}s both; }}
  .tasselH {{ transform-box: view-box; transform-origin: {BX+8.6}px {CAP_Y-4}px; animation: tassel 1.2s ease-out {T_ARM+.2:.2f}s both; }}
  @keyframes tassel {{ 0% {{ transform: rotate(0); }} 18% {{ transform: rotate(-24deg); }} 40% {{ transform: rotate(13deg); }} 62% {{ transform: rotate(-6deg); }} 82% {{ transform: rotate(2deg); }} 100% {{ transform: rotate(0); }} }}

  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
"""


if __name__ == "__main__":
    def wr(name, body, style=""):
        open(f"{OUT}/{name}", "w").write(wrap("0 0 128 128", body, style).replace("<defs>", "<defs>" + BABY_DEFS, 1))
    wr("baby_grad.svg", scene("end"))
    wr("baby_handoff.svg", scene("handoff"))
    wr("baby_grad_animated.svg", scene("anim"), ANIM)
    open(f"{OUT}/baby_favicon.svg", "w").write(
        wrap("1 -1 126 126", '<ellipse cx="64" cy="117" rx="54" ry="4" fill="url(#shad)"/>' +
             scene("end", fav=True)[len(SHADOW):]).replace("<defs>", "<defs>" + BABY_DEFS, 1))
