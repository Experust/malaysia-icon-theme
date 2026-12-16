"""Device icons rendered like macOS hardware icons.

Apple's guidance for macOS icons asks for lifelike rendering: a front-facing, level view,
one consistent drop shadow, and objects that look made of physical materials with mass.
Edges come from light, never from an outline. The reference is the macOS 26.1 drive icon:
aluminum with rounded, cylindrically lit sides, a beveled top edge, a rounded bottom face
with its own volume, and marks pressed into the metal with a soft inner shadow.
"""
import itertools
import math
import random
import re

# one drop shadow for every device, folder and document: a soft cast shadow plus a tight contact shadow
DROP = (
    '<filter id="drop" x="-25%" y="-25%" width="150%" height="160%">'
    '<feGaussianBlur in="SourceAlpha" stdDeviation="1.6"/><feOffset dy="1.8" result="far"/>'
    '<feFlood flood-color="#000000" flood-opacity=".26"/><feComposite in2="far" operator="in" result="cast"/>'
    '<feGaussianBlur in="SourceAlpha" stdDeviation=".35"/><feOffset dy=".45" result="near"/>'
    '<feFlood flood-color="#000000" flood-opacity=".3"/><feComposite in2="near" operator="in" result="contact"/>'
    '<feMerge><feMergeNode in="cast"/><feMergeNode in="contact"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
)
DEFS = (
    DROP +
    '<filter id="soft" filterUnits="userSpaceOnUse" x="-8" y="-8" width="80" height="80"><feGaussianBlur stdDeviation=".45"/></filter>'
    # aluminum
    '<linearGradient id="alu" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#d6d6d7"/><stop offset="1" stop-color="#afafb0"/></linearGradient>'
    '<linearGradient id="alu-dark" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#c9cbcf"/><stop offset="1" stop-color="#999ba0"/></linearGradient>'
    '<linearGradient id="side" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".25"/><stop offset=".014" stop-color="#000000" stop-opacity=".2"/>'
    '<stop offset=".047" stop-color="#ffffff" stop-opacity=".18"/><stop offset=".09" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".91" stop-color="#ffffff" stop-opacity="0"/><stop offset=".953" stop-color="#ffffff" stop-opacity=".18"/>'
    '<stop offset=".986" stop-color="#000000" stop-opacity=".2"/><stop offset="1" stop-color="#ffffff" stop-opacity=".25"/></linearGradient>'
    '<linearGradient id="bevel" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".9"/><stop offset=".006" stop-color="#ffffff" stop-opacity=".45"/>'
    '<stop offset=".014" stop-color="#ffffff" stop-opacity="0"/><stop offset=".985" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".22"/></linearGradient>'
    '<linearGradient id="lip" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#8f8f8f"/><stop offset="1" stop-color="#6b6b6b"/></linearGradient>'
    '<linearGradient id="lip-dark" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#45474d"/><stop offset=".2" stop-color="#26282c"/><stop offset="1" stop-color="#0c0d0f"/></linearGradient>'
    '<linearGradient id="blue-alu" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#6c9de3"/><stop offset=".5" stop-color="#3a6ec4"/><stop offset="1" stop-color="#22498f"/></linearGradient>'
    '<linearGradient id="green" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#7be08a"/><stop offset=".5" stop-color="#34b552"/><stop offset="1" stop-color="#1d8a35"/></linearGradient>'
    '<linearGradient id="pcb" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#3fa95c"/><stop offset=".5" stop-color="#23803f"/><stop offset="1" stop-color="#15582b"/></linearGradient>'
    # frosted plastic bin
    '<linearGradient id="bin" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#868686" stop-opacity=".62"/><stop offset=".5" stop-color="#9c9c9c" stop-opacity=".68"/>'
    '<stop offset="1" stop-color="#dedede" stop-opacity=".85"/></linearGradient>'
    '<linearGradient id="bin-dark" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#6b6e74" stop-opacity=".8"/><stop offset="1" stop-color="#36383d" stop-opacity=".88"/></linearGradient>'
    '<linearGradient id="bin-full" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#a3a4a4"/><stop offset=".4" stop-color="#adaeae"/><stop offset=".7" stop-color="#c9cbcb"/>'
    '<stop offset="1" stop-color="#dadedd"/></linearGradient>'
    '<linearGradient id="bin-full-dark" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#5a5a5a"/><stop offset="1" stop-color="#505050"/></linearGradient>'
    '<linearGradient id="bin-wall" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#7f8080" stop-opacity=".62"/><stop offset=".5" stop-color="#9c9d9d" stop-opacity=".52"/>'
    '<stop offset="1" stop-color="#d4d7d6" stop-opacity=".5"/></linearGradient>'
    '<linearGradient id="bin-wall-dark" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#363636" stop-opacity=".8"/><stop offset="1" stop-color="#303030" stop-opacity=".84"/></linearGradient>'
    '<linearGradient id="bin-edge" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".22"/><stop offset=".12" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".88" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#ffffff" stop-opacity=".22"/></linearGradient>'
    '<linearGradient id="bin-inside" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#8a9099" stop-opacity=".5"/><stop offset=".4" stop-color="#ffffff" stop-opacity=".22"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity=".6"/></linearGradient>'
    '<linearGradient id="bin-inside-dark" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".4"/><stop offset=".4" stop-color="#8a8e95" stop-opacity=".18"/>'
    '<stop offset="1" stop-color="#b4b8be" stop-opacity=".42"/></linearGradient>'
    '<linearGradient id="crumple" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".35"/><stop offset=".55" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".22"/></linearGradient>'
    '<filter id="haze" filterUnits="userSpaceOnUse" x="0" y="0" width="64" height="64"><feGaussianBlur stdDeviation="1.7"/></filter>'
    '<radialGradient id="globe" cx=".5" cy=".56" r=".52">'
    '<stop offset="0" stop-color="#06123a"/><stop offset=".62" stop-color="#0c2c86"/><stop offset=".88" stop-color="#2f7ef2"/>'
    '<stop offset="1" stop-color="#9fd2ff"/></radialGradient>'
    '<linearGradient id="lip-white" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#d3d3d3"/><stop offset="1" stop-color="#b7b7b7"/></linearGradient>'
    # plastic, steel, glass
    '<linearGradient id="plastic" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#f4f4f4"/><stop offset="1" stop-color="#e6e6e6"/></linearGradient>'
    '<linearGradient id="steel" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#8e9096"/><stop offset=".18" stop-color="#e9eaed"/><stop offset=".45" stop-color="#b9bbc0"/>'
    '<stop offset=".7" stop-color="#f4f5f7"/><stop offset="1" stop-color="#8e9096"/></linearGradient>'
    '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#26282e"/><stop offset="1" stop-color="#08090b"/></linearGradient>'
    '<linearGradient id="crystal" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#48a0d7"/><stop offset="1" stop-color="#68bbf0"/></linearGradient>'
    '<linearGradient id="yellow" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffc000"/><stop offset="1" stop-color="#f0a200"/></linearGradient>'
    '<linearGradient id="titanium" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#a9a7a3"/><stop offset="1" stop-color="#7c7975"/></linearGradient>'
    '<radialGradient id="contact"><stop offset="0" stop-color="#000000"/><stop offset="1" stop-color="#000000" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="face" cx=".45" cy=".15" r=".75">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".22"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="pane" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".08"/><stop offset=".6" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="paper" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e2e2e2"/></linearGradient>'
    # the black printer, lit from above and slightly in front: the top face is lightest, the front mid-tone
    '<linearGradient id="lid" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#4c5056"/><stop offset="1" stop-color="#6d7177"/></linearGradient>'
    '<linearGradient id="case" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#3c3f44"/><stop offset="1" stop-color="#222427"/></linearGradient>'
    '<linearGradient id="tray" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#1b1d20"/><stop offset="1" stop-color="#4c4e52"/></linearGradient>'
    '<linearGradient id="tray-lip" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#6a6d72"/><stop offset=".25" stop-color="#3a3c40"/><stop offset="1" stop-color="#141517"/></linearGradient>'
    '<linearGradient id="cast" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".7"/><stop offset="1" stop-color="#000000" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="card" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#6a6a6c"/><stop offset="1" stop-color="#555557"/></linearGradient>'
    '<linearGradient id="tile" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#16c3ff"/><stop offset="1" stop-color="#0a69f5"/></linearGradient>'
    '<linearGradient id="air" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#5cc2fb"/><stop offset="1" stop-color="#2867d0"/></linearGradient>'
    '<linearGradient id="graphite" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#4a4c52"/><stop offset=".5" stop-color="#2c2e33"/><stop offset="1" stop-color="#18191c"/></linearGradient>'
    '<radialGradient id="platter" cx=".38" cy=".3" r=".8">'
    '<stop offset="0" stop-color="#ffffff"/><stop offset=".4" stop-color="#cfd2d8"/><stop offset=".75" stop-color="#9ea2aa"/>'
    '<stop offset="1" stop-color="#e2e4e8"/></radialGradient>'
    '<linearGradient id="label" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#3d8bff"/><stop offset="1" stop-color="#1048c8"/></linearGradient>'
    '<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#f6df9c"/><stop offset=".5" stop-color="#d6ae55"/><stop offset="1" stop-color="#b48a33"/></linearGradient>'
    '<radialGradient id="cone" cx=".42" cy=".36" r=".72">'
    '<stop offset="0" stop-color="#55585f"/><stop offset=".55" stop-color="#25272c"/><stop offset="1" stop-color="#0c0d0f"/></radialGradient>'
    '<radialGradient id="lens" cx=".38" cy=".32" r=".75">'
    '<stop offset="0" stop-color="#5a7fd0"/><stop offset=".45" stop-color="#1a2a55"/><stop offset="1" stop-color="#030409"/></radialGradient>'
    '<radialGradient id="disc" cx=".5" cy=".5" r=".5">'
    '<stop offset=".18" stop-color="#fbfbfc"/><stop offset=".7" stop-color="#d9dbe0"/><stop offset="1" stop-color="#b5b8bf"/></radialGradient>'
    '<linearGradient id="sheen" x1="1" y1="0" x2="0" y2="1">'
    '<stop offset=".36" stop-color="#ff9a5a" stop-opacity="0"/><stop offset=".43" stop-color="#ff9a5a" stop-opacity=".5"/>'
    '<stop offset=".5" stop-color="#5fb8ff" stop-opacity=".5"/><stop offset=".57" stop-color="#8af07a" stop-opacity=".45"/>'
    '<stop offset=".64" stop-color="#ffe066" stop-opacity="0"/></linearGradient>'
    '<linearGradient id="sheen2" x1="1" y1="0" x2="0" y2="1">'
    '<stop offset=".3" stop-color="#ffffff" stop-opacity="0"/><stop offset=".48" stop-color="#ffffff" stop-opacity=".55"/>'
    '<stop offset=".56" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
    '<pattern id="mesh" width="1.3" height="1.3" patternUnits="userSpaceOnUse">'
    '<circle cx=".65" cy=".65" r=".33" fill="#000000" fill-opacity=".55"/></pattern>'
    '<pattern id="mesh-light" width="1.1" height="1.1" patternUnits="userSpaceOnUse">'
    '<circle cx=".55" cy=".55" r=".28" fill="#ffffff" fill-opacity=".5"/></pattern>'
)


def rr(x, y, w, h, r):
    return (f'M{x + r:g} {y:g}h{w - 2 * r:g}a{r:g} {r:g} 0 0 1 {r:g} {r:g}v{h - 2 * r:g}a{r:g} {r:g} 0 0 1-{r:g} {r:g}'
            f'h-{w - 2 * r:g}a{r:g} {r:g} 0 0 1-{r:g}-{r:g}v-{h - 2 * r:g}a{r:g} {r:g} 0 0 1 {r:g}-{r:g}z')


def solid(d, fill="alu"):
    """A volume of material: base color, cylindrical side light and a beveled top edge."""
    return (f'<path d="{d}" fill="url(#{fill})"/><path d="{d}" fill="url(#side)"/>'
            f'<path d="{d}" fill="url(#bevel)"/>')


def body(x, y, w, h, r, fill="alu"):
    return solid(rr(x, y, w, h, r), fill)


def lip(x, y, w, h, fill="lip"):
    """The rounded bottom face, seen from just above: its own volume and a lit front edge."""
    d = rr(x, y, w, h, h / 2)
    return (f'<path d="{d}" fill="url(#{fill})"/><path d="{d}" fill="url(#side)"/>'
            f'<path d="M{x + h / 2} {y + .1}h{w - h}" stroke="#000000" stroke-opacity=".75" stroke-width=".18"/>'
            f'<path d="M{x + h / 2} {y + .3}h{w - h}" stroke="#ffffff" stroke-opacity=".7" stroke-width=".16"/>')


CLIPS = itertools.count()


def deboss(d, fill="#b8babe"):
    """A mark pressed into the surface: a light rim below it and a crisp shade inside its upper edge."""
    i = next(CLIPS)
    return (f'<clipPath id="in{i}"><path d="{d}"/></clipPath>'
            f'<path d="{d}" fill="#ffffff" fill-opacity=".35" transform="translate(0 .25)"/><path d="{d}" fill="{fill}"/>'
            f'<path d="{d}" fill="none" stroke="#000000" stroke-opacity=".28" stroke-width=".6" transform="translate(0 .3)" '
            f'clip-path="url(#in{i})"/>')


def glass(x, y, w, h, r):
    d = rr(x, y, w, h, r)
    return f'<path d="{d}" fill="url(#glass)"/>'


def screen(x, y, w, h, r):
    d = rr(x, y, w, h, r)
    return f'<path d="{d}" fill="url(#crystal)"/>'


def ring(cx, cy, r_out, r_in):
    return (f'M{cx} {cy - r_out}a{r_out} {r_out} 0 1 1 0 {2 * r_out}a{r_out} {r_out} 0 1 1 0-{2 * r_out}z'
            f'M{cx} {cy - r_in}a{r_in} {r_in} 0 1 0 0 {2 * r_in}a{r_in} {r_in} 0 1 0 0-{2 * r_in}z')


def emblem(cx, cy, r, fig, fill="url(#label)"):
    """A round seal with a symbol stroked in white; `fig` is a path on the 16 px grid."""
    k = r * .8 / 9
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff"/><circle cx="{cx}" cy="{cy}" r="{r - 1.2:g}" fill="{fill}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 1.2:g}" fill="url(#bevel)"/>'
            f'<g transform="translate({cx - 8 * k:g} {cy - 8 * k:g}) scale({k:g})"><path fill="none" stroke="#ffffff" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="{fig}"/></g>')


def badge(fig, fill="url(#label)"):
    return emblem(51, 13, 9, fig, fill)


def circle(cx, cy, r):
    return f'M{cx} {cy - r}a{r} {r} 0 1 1 0 {2 * r}a{r} {r} 0 1 1 0-{2 * r}z'


def sector(cx, cy, r_in, r_out, a0, a1, color):
    pt = lambda r, a: f"{cx + r * math.cos(math.radians(a)):.2f} {cy + r * math.sin(math.radians(a)):.2f}"
    big = int(a1 - a0 > 180)
    return (f'<path d="M{pt(r_out, a0)}A{r_out} {r_out} 0 {big} 1 {pt(r_out, a1)}L{pt(r_in, a1)}'
            f'A{r_in} {r_in} 0 {big} 0 {pt(r_in, a0)}z" fill="{color}" fill-opacity=".55"/>')


def drive(x, y, w, h, fill="alu", base="lip"):
    """A body whose bottom face shows as a thin, darker band the full width of the body."""
    band = round(max(7, h * .14), 1)
    return body(x, y, w, h, round(max(3.6, w * .12), 1), fill) + lip(x, y + h - band, w, band, base)


def led(cx, cy, color="#30d158"):
    return (f'<circle cx="{cx}" cy="{cy}" r="1.5" fill="{color}" fill-opacity=".25"/>'
            f'<circle cx="{cx}" cy="{cy}" r=".9" fill="{color}"/>')


def screw(cx, cy):
    return (deboss(circle(cx, cy, 1.3), "url(#steel)")
            + f'<path d="M{cx - .7} {cy}h1.4" stroke="#5c5f66" stroke-width=".45"/>')


def harddisk(partitions=()):
    """An open 3.5-inch drive seen from above: platter, spindle, actuator arm and label."""
    platter = ring(32, 25, 19, 4.6)
    arm = "M46.6 47.6 35.4 31.6a1.3 1.3 0 0 1 2-1.5l12.8 15.2z"
    label = rr(13.5, 48, 22, 8.6, 1.2)
    return (body(9, 3, 46, 57, 4) + deboss(rr(11.4, 5.4, 41.2, 52.2, 2.6), "#c3c5c9")
            + f'<path fill-rule="evenodd" d="{ring(32, 25, 19.8, 19)}" fill="#000000" fill-opacity=".15"/>'
            + f'<path fill-rule="evenodd" d="{platter}" fill="url(#platter)"/>'
            + f'<path fill-rule="evenodd" d="{platter}" fill="url(#sheen2)"/>'
            + "".join(sector(32, 25, 6, 18.4, a0, a1, color) for a0, a1, color in partitions)
            + '<circle cx="32" cy="25" r="4.6" fill="url(#steel)"/><circle cx="32" cy="25" r="1.6" fill="#3a3c41"/>'
            + "".join(f'<circle cx="{32 + 3.1 * c:.2f}" cy="{25 + 3.1 * s:.2f}" r=".45" fill="#5c5f66"/>'
                      for c, s in ((1, 0), (-.5, .866), (-.5, -.866)))
            + f'<path d="{arm}" fill="#000000" fill-opacity=".2" transform="translate(.5 .6)"/>'
            + solid(arm, "steel") + '<rect x="34.4" y="29.4" width="2.6" height="1.6" rx=".5" fill="#2c2e33" transform="rotate(50 35.7 30.2)"/>'
            + '<circle cx="47.4" cy="48.4" r="4.4" fill="url(#graphite)"/><circle cx="47.4" cy="48.4" r="1.6" fill="url(#steel)"/>'
            + f'<path d="{label}" fill="url(#plastic)"/>'
            + '<path d="M16 51h11M16 53.4h16" stroke="#a9acb3" stroke-width=".9" stroke-linecap="round"/>'
            + '<rect x="16" y="55.2" width="5" height=".7" fill="#1565e0"/>'
            + "".join(screw(x, y) for x, y in ((13.4, 7.4), (50.6, 7.4), (50.6, 55.6))))


def multidisk():
    return (f'<g transform="translate(9 -1) scale(.82)" opacity=".9">{harddisk()}</g>'
            f'<g transform="translate(1 9) scale(.82)">{harddisk()}</g>')


def optical_drive():
    d = ring(32, 25, 18, 2.4)
    disc = (f'<path fill-rule="evenodd" d="{d}" fill="url(#disc)"/><path fill-rule="evenodd" d="{d}" fill="url(#sheen)"/>'
            f'<path fill-rule="evenodd" d="{d}" fill="url(#sheen2)"/>'
            f'<path fill-rule="evenodd" d="{ring(32, 25, 7, 2.4)}" fill="#ffffff" fill-opacity=".5"/>')
    eject = "M47.6 38.4l2.8-3.2 2.8 3.2zM47.6 40h5.6"
    return disc + body(4, 29, 56, 18, 5) + lip(4, 41.5, 56, 5.5) + deboss(rr(11, 36, 31, 2.6, 1.3), "#2c2e33") + deboss(eject)


def optical_disc():
    d = ring(32, 31, 29.5, 3.7)
    return (contact(32, 60.6, 22, 1.2, .3) + f'<path fill-rule="evenodd" d="{d}" fill="url(#disc)"/>'
            f'<path fill-rule="evenodd" d="{d}" fill="url(#sheen)"/>'
            f'<path fill-rule="evenodd" d="{ring(32, 31, 29.5, 28.9)}" fill="#9a9da4" fill-opacity=".6"/>'
            f'<path fill-rule="evenodd" d="{ring(32, 31, 14.7, 11.2)}" fill="#c2c4c9"/>'
            f'<path fill-rule="evenodd" d="{ring(32, 31, 11.2, 3.7)}" fill="#c4d0ec" fill-opacity=".35"/>'
            f'<path fill-rule="evenodd" d="{ring(32, 31, 7.8, 7.2)}" fill="#ffffff" fill-opacity=".35"/>')


def sd_card():
    d = "M10 1.2h36.7l7.5 7.5V19h-.8v3.5h.8V60a1.3 1.3 0 0 1-1.3 1.3H10A1.3 1.3 0 0 1 8.7 60V2.5A1.3 1.3 0 0 1 10 1.2z"
    return (contact(31.5, 61.6, 22, 1, .3) + solid(d, "card") + '<rect x="8.1" y="16.3" width=".9" height="2.4" fill="#e4b131"/>'
            + card_label(13.7, 9.2, 35.3, 45.8, 9.5, 44))


def laptop():
    deck = "M3.3 46.1h57.4l-.6 1.4H3.9z"
    front = "M3.9 47.5h56.2c0 1.4-1.4 2.5-3.2 2.5H7.1c-1.8 0-3.2-1.1-3.2-2.5z"
    return (contact(32, 50.2, 29, 1.2, .45) + solid(rr(9.1, 16.3, 46, 30.2, 1.8), "alu")
            + glass(9.5, 16.7, 45.2, 29.6, 1.4) + screen(10.3, 17.6, 43.6, 27.6, .3)
            + f'<path d="{rr(10.3, 17.6, 43.6, 27.6, .3)}" fill="url(#pane)"/>' + '<circle cx="32" cy="17.15" r=".22" fill="#2a3448"/>'
            + f'<path d="{deck}" fill="#c9cacc"/><path d="M9.6 46.5h44.8" stroke="#2a2b2e" stroke-width=".5"/>'
            + solid(front, "alu") + '<path d="M3.9 47.55h56.2" stroke="#ffffff" stroke-opacity=".8" stroke-width=".18"/>'
            + deboss("M27 47.6h10l-.6.9h-8.8z", "#a4a6a9"))


def display():
    foot = "M22.6 57.4h18.8l1.6 1.8H21z"
    return (contact(32, 59.4, 13, 1, .4) + solid(foot, "alu") + body(24.5, 45.6, 15, 12.6, .5, "alu")
            + '<path d="M24.6 46.9h14.8" stroke="#000000" stroke-opacity=".3" stroke-width=".25"/>'
            + solid(rr(1.2, 11.5, 61.6, 36.1, 1.1), "alu") + glass(1.5, 11.8, 61, 35.5, .8) + screen(2.5, 12.8, 59, 33.5, .2)
            + f'<path d="{rr(2.5, 12.8, 59, 33.5, .2)}" fill="url(#pane)"/>')


def phone():
    keys = "".join(f'<path d="{rr(46, y, .8, h, .35)}" fill="url(#alu-dark)"/>' for y, h in ((16.4, 4.4), (23.4, 8.2)))
    return (keys + handset("alu-dark", 6.2) + '<circle cx="32" cy="7.1" r="1" fill="#000000"/>'
            + '<circle cx="32.25" cy="6.85" r=".3" fill="#1b2a4a"/>')


def ebook():
    lines = "".join(f'<path d="M21.6 {14.2 + i * 4}h{20.8 - (8 if i == 6 else 0)}" stroke="#8f8c82" stroke-opacity=".75" '
                    f'stroke-width="1.2" stroke-linecap="round"/>' for i in range(7))
    paper = rr(18.5, 8, 27, 39, 1.2)
    return (body(14.5, 3.5, 35, 54, 5.2, "graphite")
            + deboss(paper, "#e9e7e0") + lines
            + '<path d="M21.6 10.6h4M38.4 10.6h4" stroke="#8f8c82" stroke-width=".7" stroke-linecap="round"/>'
            + '<path d="M21.6 44h20.8" stroke="#c9c6bc" stroke-width=".9" stroke-linecap="round"/>'
            + '<path d="M21.6 44h7.6" stroke="#5c5a54" stroke-width=".9" stroke-linecap="round"/>' + deboss(rr(28, 50.5, 8, 1.8, .9), "#3a3c41"))


def drawing_tablet():
    pen = ('<path d="M21.6 46.6 48.4 17.6" stroke="#000000" stroke-opacity=".15" stroke-width="3.6" stroke-linecap="round"/>'
           '<path d="M22 46 48 18" stroke="#c9cbd0" stroke-width="3.6" stroke-linecap="round"/>'
           '<path d="M22 46 48 18" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>'
           '<path d="M22 46l2.4-2.6" stroke="#4a4d53" stroke-width="3.2" stroke-linecap="round"/>')
    area = rr(13, 17.5, 43, 22.5, 2)
    keys = "".join(deboss(rr(6, 18 + i * 5.4, 3.6, 4.2, 1), "#3a3c41") for i in range(4))
    return (body(3, 13, 58, 33, 5, "graphite") + lip(3, 40.5, 58, 5.5, "lip-dark") + keys
            + deboss(area, "#111214")
            + "".join(f'<path d="M{x} {y}h{dx}M{x} {y}v{dy}" stroke="#5c5f66" stroke-width=".6" stroke-linecap="round"/>'
                      for x, y, dx, dy in ((15, 19.5, 2, 2), (54, 19.5, -2, 2), (15, 38, 2, -2), (54, 38, -2, -2))) + led(57.6, 17.6, "#5ac8fa") + pen)


def keyboard():
    keys, y = [], 22.6
    for h, n, wide in [(2.4, 14, None), (3.8, 13, "tail"), (3.8, 13, "head"), (3.8, 12, "both"), (3.8, 9, "space")]:
        unit = (52.4 - .9 * (n - 1)) / n
        widths = [unit] * n
        if wide == "space":
            widths = [unit] * 3 + [unit * 3 + 1.8] + [unit] * 3
        elif wide == "tail":
            widths[-1] += unit * .5; widths[0] -= unit * .5
        elif wide == "head":
            widths[0] += unit * .5; widths[-1] -= unit * .5
        elif wide == "both":
            widths[0] += unit * .7; widths[-1] += unit * .7
        scale = 52.4 / (sum(widths) + .9 * (len(widths) - 1))
        x = 5.8
        for w in widths:
            w *= scale
            keys.append(f'<path d="{rr(x - .15, y - .15, w + .3, h + .5, .8)}" fill="#8b8d92" fill-opacity=".55"/>'
                        f'<path d="{rr(x, y, w, h, .75)}" fill="url(#plastic)"/>')
            x += w + .9
        y += h + .9
    return body(3, 20, 58, 25, 3.6) + lip(3, 40.2, 58, 4.8) + "".join(keys)


def mouse():
    return (contact(32, 58.6, 14, 1.3) + solid(rr(16, 2.2, 32, 56.3, 16), "plastic")
            + '<circle cx="32" cy="14.3" r="2.3" fill="url(#platter)"/><circle cx="32" cy="14.3" r="2.3" fill="none" stroke="#8a8c90" stroke-width=".3"/>')


def gamepad():
    d = ("M20 15h24c6.5 0 9.6 3.6 11.4 9.4l3.6 12.4c1.5 5.2-3.2 9.3-7.8 6.6L45 39H19l-6.2 4.4"
         "c-4.6 2.7-9.3-1.4-7.8-6.6l3.6-12.4C10.4 18.6 13.5 15 20 15z")
    buttons = "".join(deboss(ring(x, y, 2.1, .01), color) for (x, y), color in zip(((45, 21), (49, 25), (45, 29), (41, 25)),
                                          ("#ffd60a", "#ff453a", "#30d158", "#0a84ff")))
    sticks = "".join(f'<circle cx="{x}" cy="33" r="4.2" fill="#000000" fill-opacity=".2"/>'
                     f'<circle cx="{x}" cy="32.6" r="3.9" fill="url(#cone)"/>'
                     f'<circle cx="{x}" cy="32.6" r="2.5" fill="none" stroke="#ffffff" stroke-opacity=".16" stroke-width=".6"/>'
                     for x in (25, 39))
    return (solid(d, "graphite") + deboss("M17.6 20.4h3.2v3.2h3.2v3.2h-3.2v3.2h-3.2v-3.2h-3.2v-3.2h3.2z", "#55585f")
            + buttons + sticks)


def headphones(mic=False):
    band = ('<path d="M14.6 30V25a17.4 17.4 0 0 1 34.8 0v5" fill="none" stroke="#7d7f85" stroke-width="5" stroke-linecap="round"/>'
            '<path d="M14.6 30V25a17.4 17.4 0 0 1 34.8 0v5" fill="none" stroke="#e8e9ec" stroke-width="3.8" stroke-linecap="round"/>'
            '<path d="M14.2 28V25a17.8 17.8 0 0 1 35.6 0v3" fill="none" stroke="#ffffff" stroke-width=".8" stroke-linecap="round"/>'
            '<path d="M18 28.4V25.6a14 14 0 0 1 28 0v2.8" fill="none" stroke="url(#mesh)" stroke-width="2.6" stroke-linecap="round"/>')
    cups = ""
    for x, cx in ((6, 19.2), (43, 40.8)):
        cushion = rr(cx - 3.2, 30.4, 6.4, 20.4, 3.2)
        cups += (body(x, 28, 15, 25, 6.8, "graphite") + f'<path d="{cushion}" fill="url(#graphite)"/>'
                 + f'<path d="{cushion}" fill="url(#mesh-light)" fill-opacity=".35"/><path d="{cushion}" fill="url(#side)"/>')
    boom = ('<path d="M12 52c1 4.4 6 5.4 13 5.4" fill="none" stroke="#7d7f85" stroke-width="2.6" stroke-linecap="round"/>'
            '<path d="M12 52c1 4.4 6 5.4 13 5.4" fill="none" stroke="#eceef1" stroke-width="1.6" stroke-linecap="round"/>'
            '<rect x="23.6" y="55.2" width="6.8" height="4.2" rx="2.1" fill="url(#cone)"/>') if mic else ""
    return band + cups + boom


def speaker():
    def cone(cy, r, dome):
        return (f'<path fill-rule="evenodd" d="{ring(32, cy, r + .3, r)}" fill="#ffffff" fill-opacity=".55"/>'
                + deboss(circle(32, cy, r), "url(#cone)") +
                f'<circle cx="32" cy="{cy}" r="{dome}" fill="#3b3d42"/>'
                f'<circle cx="{32 - dome * .3:.2f}" cy="{cy - dome * .3:.2f}" r="{dome * .5:.2f}" fill="#ffffff" fill-opacity=".12"/>')
    return contact(32, 59.6, 18, 1.2, .4) + body(13.7, 4.7, 36.6, 54.6, 1.6, "alu-dark") + cone(15, 6.2, 2.5) + cone(41, 13.3, 4.2)


def webcam():
    clip = "M26 36h12v4h7a2 2 0 0 1 2 2v3H17v-3a2 2 0 0 1 2-2h7z"
    return (solid(clip, "alu-dark") + body(12, 16, 40, 21, 10.5, "graphite")
            + '<circle cx="32" cy="26.5" r="8.4" fill="url(#steel)"/><circle cx="32" cy="26.5" r="7" fill="#08090b"/>'
            + '<circle cx="32" cy="26.5" r="4.4" fill="url(#lens)"/><circle cx="32" cy="26.5" r="2" fill="#0a1022"/>'
            + '<ellipse cx="30.4" cy="24.8" rx="1.3" ry=".9" fill="#ffffff" fill-opacity=".75"/>'
            + '<circle cx="44.6" cy="26.5" r="1" fill="#30d158"/><circle cx="44.6" cy="26.5" r="1.5" fill="#30d158" fill-opacity=".25"/>')


def microphone():
    capsule = rr(22, 3.5, 20, 30.5, 10)
    yoke = ('<path d="M18.5 20v5a13.5 13.5 0 0 0 27 0v-5" fill="none" stroke="#7d7f85" stroke-width="3.2" stroke-linecap="round"/>'
            '<path d="M18.5 20v5a13.5 13.5 0 0 0 27 0v-5" fill="none" stroke="#e8e9ec" stroke-width="2.2" stroke-linecap="round"/>')
    return (body(30.6, 38, 2.8, 14, 1.2, "steel") + yoke + solid(capsule, "alu-dark")
            + f'<path d="{capsule}" fill="url(#mesh)" fill-opacity=".7"/><path d="{capsule}" fill="url(#side)"/>'
            + body(21.6, 21.6, 20.8, 3.4, 1.7, "steel") + body(18.5, 47, 27, 8, 3) + lip(18.5, 50.5, 27, 4.5))


def printer():
    """A compact boxy all-in-one seen slightly from above: paper fed at the back, a scanner lid on top,
    a centred tilting panel and a slide-out tray under the output slot."""
    top = "M10.6 16h42.8a1.2 1.2 0 0 1 1.1.8l3.5 7.2H6l3.5-7.2a1.2 1.2 0 0 1 1.1-.8z"
    front = rr(6, 23.6, 52, 26.6, 1.6)
    keys = "".join(f'<path d="{rr(x, 26.6, 2.4, 1.7, .4)}" fill="#3f4348"/><path d="M{x + .4:g} 26.72h1.6" '
                   'stroke="#a3a8ae" stroke-opacity=".7" stroke-width=".14"/>' for x in (19.4, 22.8, 38.8, 42.2))
    ui = ('<path d="M28.3 26.2h3.6M28.3 27.5h2.6" stroke="#7fc4ff" stroke-opacity=".75" stroke-width=".45" stroke-linecap="round"/>'
          f'<path d="{rr(33.2, 25.9, 2.6, 2.6, .5)}" fill="#3a86cf" fill-opacity=".8"/>'
          f'<path d="{rr(28.2, 28.8, 7.6, 1.2, .4)}" fill="#30d158" fill-opacity=".55"/>')
    tray = "M18.6 35.4h26.8l1.4 13H17.2z"
    return (contact(32, 50.6, 27, 1.2, .5)
            + '<path d="M18.6 17V10.4a1 1 0 0 1 1-1h24.8a1 1 0 0 1 1 1V17z" fill="url(#graphite)"/>'
            + '<path d="M21 5.6h22l.8 11.4H20.2z" fill="url(#paper)"/>'
            + f'<path d="{top}" fill="url(#lid)"/><path d="{top}" fill="url(#face)"/>'
            + '<path d="M10.8 16.25h42.4" stroke="#a3a8ae" stroke-opacity=".6" stroke-width=".18"/>'
            + '<path d="M8.1 21.6h47.8" stroke="#000000" stroke-opacity=".5" stroke-width=".18"/>'
            + '<path d="M8 21.85h48" stroke="#a3a8ae" stroke-opacity=".35" stroke-width=".15"/>'
            + f'<path d="{front}" fill="url(#case)"/><path d="{front}" fill="url(#side)" fill-opacity=".6"/>'
            + '<path d="M6.4 23.75h51.2" stroke="#9a9fa5" stroke-opacity=".75" stroke-width=".2"/>'
            + '<path d="M14.8 23.6h34.4l.8 8H14z" fill="#16171a"/><path d="M14.8 23.6h34.4" stroke="#000000" stroke-opacity=".6" stroke-width=".2"/>'
            + '<path d="M14.1 31.45h35.8" stroke="#9a9fa5" stroke-opacity=".5" stroke-width=".15"/>'
            + f'<path d="{rr(27.4, 24.9, 9.2, 5.8, .6)}" fill="url(#glass)"/>' + ui
            + '<path d="M27.9 25.1h8.2" stroke="#ffffff" stroke-opacity=".3" stroke-width=".14"/>' + keys
            + '<circle cx="16.6" cy="27.4" r="1" fill="#2a2d31"/><circle cx="16.6" cy="27.4" r=".55" fill="none" stroke="#30d158" stroke-width=".3"/>'
            + f'<path d="{rr(45.6, 26.5, 2.2, 1.9, .5)}" fill="#3f4348"/><path d="M46.2 27.45h1" stroke="#30d158" stroke-width=".35" stroke-linecap="round"/>'
            + '<path d="M6.6 48.6h50.8" stroke="#000000" stroke-opacity=".45" stroke-width=".5"/>'
            + f'<path d="{rr(16, 33.4, 32, 2, .9)}" fill="#08090a"/>'
            + f'<path d="{tray}" fill="url(#tray)"/><path d="{tray}" fill="url(#face)"/><path d="M18.6 35.4h26.8v1.4H18.6z" fill="url(#cast)"/>'
            + f'<path d="{tray}" fill="none" stroke="#000000" stroke-opacity=".5" stroke-width=".18"/>'
            + '<path d="M17.9 42.6h28.2" stroke="#000000" stroke-opacity=".45" stroke-width=".15"/>'
            + '<path d="M17.9 42.8h28.2" stroke="#9a9fa5" stroke-opacity=".3" stroke-width=".12"/>'
            + f'<path d="{rr(17, 47.6, 30, 1.2, .5)}" fill="url(#tray-lip)"/>'
            + '<path d="M17.5 47.7h29" stroke="#a3a8ae" stroke-opacity=".7" stroke-width=".15"/>')


def scanner():
    bed = "M4.7 23.8h54.6l-.9 12.2H5.6z"
    glass_ = "M7.2 25.4h49.6l-.7 9H7.9z"
    return (contact(31.5, 48.8, 30, 1.3, .4) + solid("M7 15.3h50l6.3 8.5H.7z", "alu") + f'<path d="{bed}" fill="#f4f6f8"/>'
            + f'<path d="{glass_}" fill="url(#crystal)" fill-opacity=".55"/>'
            + body(1.3, 36, 60.4, 12.5, 1.5, "alu") + deboss(rr(55.4, 40, 3.2, 2.4, .4), "#b8babe"))


def sim():
    d = "M19 6h21l8 8v40a3 3 0 0 1-3 3H19a3 3 0 0 1-3-3V9a3 3 0 0 1 3-3z"
    chip = rr(21, 22, 22, 18, 3.4)
    return (solid(d, "plastic") + f'<path d="{chip}" fill="url(#gold)"/><path d="{chip}" fill="url(#bevel)"/>'
            + '<path d="M21 31h22M32 22v18M21 26.5h7M36 26.5h7M21 35.5h7M36 35.5h7" stroke="#9a7428" stroke-width=".7"/>')


def battery():
    wrap = rr(21, 15, 22, 43, 4.5)
    return (body(28, 6, 8, 6, 1.5, "steel") + body(21, 10, 22, 48, 4.5, "steel") + solid(wrap, "green")
            + deboss("M31 21h2v3h3v2h-3v3h-2v-3h-3v-2h3z", "#1d8a35") + deboss(rr(28, 44, 8, 2, 1), "#1d8a35"))


def bluetooth():
    return (contact(32, 57.8, 24, 1, .25) + f'<path d="{rr(6.3, 6.3, 51, 51, 11.5)}" fill="url(#tile)"/>'
            '<path d="M22 25 42.3 40.6 32 49.8V14.3l10.3 9.2L22 39.3" fill="none" stroke="#ffffff" stroke-width="2.4" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def camera_photo():
    lens = ('<circle cx="32" cy="37" r="13.2" fill="url(#steel)"/><circle cx="32" cy="37" r="11.2" fill="#08090b"/>'
            '<circle cx="32" cy="37" r="7.6" fill="url(#lens)"/><circle cx="32" cy="37" r="3" fill="#0a1022"/>'
            '<ellipse cx="29" cy="34" rx="2.4" ry="1.6" fill="#ffffff" fill-opacity=".7"/>')
    return (body(13, 12, 15, 9, 2, "alu") + body(43, 14, 9, 6, 2, "steel") + body(5, 18, 54, 36, 5)
            + '<rect x="5" y="27" width="54" height="20" fill="url(#graphite)"/><rect x="5" y="27" width="54" height="20" fill="url(#mesh-light)" fill-opacity=".15"/>'
            + '<rect x="5" y="27" width="54" height="20" fill="url(#side)"/>'
            + glass(9, 21, 9, 4, 1) + '<rect x="10" y="21.8" width="7" height="2.4" rx=".6" fill="#ffffff" fill-opacity=".55"/>'
            + lens + led(52, 23, "#ff9f0a"))


def camera_video():
    panel = rr(2, 23, 13, 18, 2)
    return (body(12, 15, 13, 8, 2, "graphite") + body(8, 20, 38, 26, 6, "graphite")
            + body(44, 23, 15, 20, 3, "graphite") + '<path d="M55.8 33a2.2 8 0 1 0 4.4 0a2.2 8 0 1 0-4.4 0z" fill="url(#lens)"/>'
            + '<ellipse cx="57.6" cy="30" rx=".8" ry="2.4" fill="#ffffff" fill-opacity=".6"/>'
            + solid(panel, "graphite") + f'<path d="{rr(3.4, 24.4, 10.2, 15.2, 1.2)}" fill="url(#crystal)"/>' + led(20, 27, "#ff453a")
            + "".join(deboss(rr(24 + i * 5, 38, 3.4, 2, 1), "#3a3c41") for i in range(3)))


def cpu():
    pins = "".join(f'<rect x="{12.5 + i * 4}" y="{y}" width="2" height="1.2" rx=".3" fill="url(#gold)"/>'
                   for i in range(10) for y in (8.6, 54.2))
    return (body(6, 6, 52, 52, 4, "pcb") + pins + '<path d="M9 9h5l-5 5z" fill="url(#gold)"/>'
            + body(14, 14, 36, 36, 4) + deboss(rr(20, 40, 24, 2.4, 1.2)) + deboss(rr(20, 20, 10, 2.4, 1.2)))


def memory():
    board = "M4.6 20h54.8a1.6 1.6 0 0 1 1.6 1.6V42H36v-2.6h-3V42H3V21.6A1.6 1.6 0 0 1 4.6 20z"
    fingers = "".join(f'<rect x="{4.4 + i * 2.1:.1f}" y="38.4" width="1.3" height="3.4" fill="url(#gold)"/>'
                      for i in range(27) if not 30.6 < 4.4 + i * 2.1 < 36.4)
    chips = "".join(body(6.6 + i * 13.2, 24, 11, 11, .8, "graphite") for i in range(4))
    return solid(board, "pcb") + fingers + chips


def network_card():
    board = "M10 14h46a1.6 1.6 0 0 1 1.6 1.6V42H52v4.4H22V42H10z"
    fingers = "".join(f'<rect x="{23.2 + i * 2.1:.1f}" y="42.6" width="1.3" height="3.6" fill="url(#gold)"/>' for i in range(14))
    return (body(4, 8, 6, 46, 1, "steel") + solid(board, "pcb") + fingers
            + body(10, 18, 11, 13, 1, "graphite") + '<rect x="12" y="21" width="7" height="5" rx=".6" fill="#08090b"/>'
            + '<path d="M13.2 21.4v1.8M14.6 21.4v1.8M16 21.4v1.8M17.4 21.4v1.8" stroke="#d6ae55" stroke-width=".5"/>'
            + body(32, 20, 14, 14, 1.2, "graphite") + led(14, 36) + led(18, 36, "#ff9f0a"))


def media_cf():
    pins = '<path d="M10.2 9.1h43.3" stroke="#232325" stroke-width="1.3" stroke-dasharray=".35 .3"/>'
    return (contact(32, 57.3, 28, 1, .3) + pins + body(2.7, 9.6, 58.3, 47.4, .9, "card") + f'<path d="{rr(6, 10.4, 52, 45.4, .8)}" fill="#7c7c7e"/>'
            + card_label(7.3, 11.3, 49, 41.5, 9.7, 32))


def media_ms():
    return contact(32, 61.6, 13, 1, .3) + solid("M22.7 1.3h23v60H18.7V9.1z", "card") + card_label(22.8, 18.7, 18.9, 44, 9.6, 32.3)


def media_sm():
    pad = rr(13, 7.8, 37.8, 23, 2.5)
    lines = "".join(f'<path d="M{16 + i * 3.1:.1f} 9.6v19.4" stroke="#a88a3e" stroke-width=".35"/>' for i in range(11))
    return (contact(32, 61.6, 23, 1, .3) + solid("M9.6 1H50l5.7 5.7v54.6H8.3V2.3A1.3 1.3 0 0 1 9.6 1z", "card")
            + f'<path d="{pad}" fill="url(#gold)"/>' + lines
            + '<path d="M14 21c8-4 14 3 22-1s10-2 14-1M14 24c8-4 14 3 22-1s10-2 14-1" fill="none" stroke="#a88a3e" stroke-width=".35"/>'
            + card_label(13.8, 41.2, 36.2, 22, 9.6, 31.8))


def dialpad():
    keys = "".join(deboss(rr(17.4 + c * 10.4, 9 + r * 11.6, 8.4, 9.2, 3.2), "#d4d6db") for c in range(3) for r in range(4))
    return body(12, 3, 40, 56, 7, "plastic") + lip(12, 52, 40, 7, "lip-white") + keys


def touchpad():
    return body(4, 13, 56, 36, 5) + deboss(rr(6.4, 15.4, 51.2, 26.6, 3.4), "#e2e4e7") + lip(4, 43, 56, 6)


def touchscreen():
    touch = ('<circle cx="35" cy="31" r="8" fill="#ffffff" fill-opacity=".18"/><circle cx="35" cy="31" r="5" fill="#ffffff" fill-opacity=".3"/>'
             '<circle cx="35" cy="31" r="2.6" fill="#ffffff" fill-opacity=".9"/>')
    return (body(5, 8, 54, 46, 5, "graphite") + glass(6.5, 9.5, 51, 43, 3.6) + screen(9, 12, 46, 38, 1.4) + touch)


def tvremote():
    buttons = "".join(deboss(circle(x, y, 1.9), "#4a4c52") for x in (28, 36) for y in (29, 35))
    return (body(24, 3, 16, 58, 8, "graphite") + solid(circle(32, 16, 6.6), "alu-dark")
            + '<circle cx="32" cy="16" r="2.6" fill="url(#graphite)"/>' + buttons
            + deboss(rr(29.6, 41, 4.8, 13, 2.4), "#4a4c52") + led(32, 8, "#ff453a"))


def player():
    return (contact(32, 61, 14, 1.1) + body(16.2, 4.2, 31.6, 56.6, 4, "graphite") + glass(17, 5, 30, 55, 3.4) + screen(18.7, 13, 26.6, 39, 0)
            + home(56, 2.4))


def router():
    antennas = body(12, 6, 3.6, 30, 1.8, "graphite") + body(48.4, 6, 3.6, 30, 1.8, "graphite")
    lights = "".join(led(16 + i * 5.2, 38.4) for i in range(5))
    return (antennas + body(6, 29, 52, 22, 5, "plastic") + lip(6, 44.6, 52, 6.4, "lip-white") + lights
            + deboss(rr(44, 37.4, 9, 2, 1), "#d4d6db"))


def jack(pins):
    w = 4 + pins * 2.2
    socket = rr(32 - w / 2, 20, w, 22, 2)
    contacts = "".join(f'<rect x="{32 - (pins - 1) * 1.1 + i * 2.2 - .45:.2f}" y="21.6" width=".9" height="7" fill="url(#gold)"/>'
                       for i in range(pins))
    return (body(10, 5, 44, 54, 6, "plastic") + deboss(socket, "#151618") + contacts
            + f'<rect x="{32 - w / 4:.1f}" y="38" width="{w / 2:.1f}" height="4" fill="#2a2c31"/>' + screw(32, 11) + screw(32, 53))


def television():
    feet = solid("M13 46l-4.4 10h4.4l5-10z", "alu-dark") + solid("M51 46l4.4 10H51l-5-10z", "alu-dark")
    return (feet + body(2, 8, 60, 40, 2.6, "graphite") + glass(3, 9, 58, 38, 2) + screen(4.4, 10.4, 55.2, 35.2, .6))


def volume(fill, base_fill, mark, port=True):
    """A macOS volume: a tall body with cylindrical sides on a rounded base, `mark` pressed into its face."""
    # the walls run straight down behind the base, which is a full-width slab with round ends
    face = "M9.6 56.4V8.3a3.8 3.8 0 0 1 3.8-3.8h37.2a3.8 3.8 0 0 1 3.8 3.8v48.1z"
    base = rr(9.6, 52.6, 44.8, 6.8, 3.4)
    led = ('<ellipse cx="49.6" cy="56.2" rx="1.25" ry=".85" fill="#000000" fill-opacity=".18"/>'
           '<ellipse cx="49.6" cy="56" rx="1.2" ry=".8" fill="#ffffff"/>') if port else ""
    return (contact(32, 59.4, 24, 1.6) + solid(face, fill) + f'<path d="{face}" fill="url(#face)"/>' + mark
            + f'<path d="{base}" fill="url(#{base_fill})"/><path d="{base}" fill="url(#side)"/>'
            + f'<path d="{base}" fill="none" stroke="#000000" stroke-opacity=".6" stroke-width=".16"/>'
            + '<path d="M13 52.86h38" stroke="#ffffff" stroke-opacity=".6" stroke-width=".14"/>' + led)


def internal_disk():
    arm = ('<path d="M38.4 34.9 34.6 30.9" stroke="#c4c6ca" stroke-width="1.4" stroke-linecap="round"/>'
           '<circle cx="38.6" cy="35.1" r="1.6" fill="#c4c6ca"/>')
    return volume("alu", "lip", deboss(ring(32, 28.5, 10, 2.2), "#9c9ea2") + arm, port=False)


def external_disk():
    plug = rr(29.95, 16.2, 4.1, 3.8, .7) + rr(28.45, 21.2, 7.1, 10.9, .9) + "M31 32h2v8.9h-2z"
    return volume("yellow", "lip-white", deboss(plug, "#f08c00"))


def removable_disk():
    arrow = ("M29.3 17.5h5.4a1.4 1.4 0 0 1 1.4 1.4v9.3h4.5a.9.9 0 0 1 .66 1.5l-8.6 9.4a.9.9 0 0 1-1.32 0l-8.6-9.4"
             "a.9.9 0 0 1 .66-1.5h4.5v-9.3a1.4 1.4 0 0 1 1.4-1.4z")
    return volume("plastic", "lip-white", deboss(arrow, "#bdbec2"))


def card_label(x, y, w, h, band, cx):
    """The label of a memory card or floppy: pale, with a yellow band and the white arrow that points inward."""
    top = f"M{x} {y + band}V{y + .9}a.9.9 0 0 1 .9-.9h{w - 1.8:g}a.9.9 0 0 1 .9.9V{y + band}z"
    t = y + band / 2 - 2.7
    return (deboss(rr(x - 1.4, y - 1.4, w + 2.8, h + 2.8, 1.6), "#3e3e40")
            + f'<path d="{rr(x, y, w, h, .9)}" fill="#e2e2e2"/><path d="{top}" fill="#e4b131"/>'
            f'<path d="M{cx} {t:g}l2.8 5.4h-5.6z" fill="#ffffff" stroke="#ffffff" stroke-width=".5" stroke-linejoin="round"/>')


def air_disk():
    wifi = ('<g fill="none" stroke="#ffffff" stroke-width="3.3" stroke-linecap="round">'
            '<path d="M16.4 18.4a22 22 0 0 1 31.2 0M21.2 23.2a15.2 15.2 0 0 1 21.6 0"/></g>'
            '<path d="M27 29.2a7.1 7.1 0 0 1 10 0L32 34.2z" fill="#ffffff" stroke="#ffffff" stroke-width="1.2" stroke-linejoin="round"/>')
    return (contact(32, 59.4, 25, 1.4) + body(5.7, 2.3, 52.5, 50, 3, "alu") + lip(5.7, 49.8, 52.5, 9.4, "lip-white")
            + f'<path d="{rr(7.3, 3.7, 49.4, 37.1, 2)}" fill="url(#air)"/><path d="{rr(7.3, 3.7, 49.4, 37.1, 2)}" fill="url(#bevel)"/>'
            + wifi + led(48.2, 54.6))


def airport():
    return (contact(32, 45.2, 24, 1.2, .4) + solid(rr(8.6, 27.2, 46.8, 10, 2.6), "plastic") + body(8, 34.4, 48, 10.6, 2.4, "plastic")
            + '<path d="M10 44.9h44" stroke="#000000" stroke-opacity=".18" stroke-width=".3"/>'
            + '<path d="M9.4 34.5h45.2" stroke="#000000" stroke-opacity=".35" stroke-width=".18"/>'
            + '<path d="M9.4 34.75h45.2" stroke="#ffffff" stroke-opacity=".9" stroke-width=".18"/>'
            + '<circle cx="48.5" cy="40.6" r=".55" fill="#30d158"/>')


def home(cy, r):
    return (f'<circle cx="32" cy="{cy}" r="{r}" fill="url(#cone)"/>'
            f'<path d="{rr(31.1, cy - .9, 1.8, 1.8, .4)}" fill="none" stroke="#ffffff" stroke-opacity=".6" stroke-width=".25"/>')


def contact(cx, cy, rx, ry, opacity=.35):
    """The soft contact shadow where an object meets the desk: a radial fade, no filter."""
    d = f"M{cx - rx:g} {cy:g}a{rx:g} {ry:g} 0 1 0 {2 * rx:g} 0a{rx:g} {ry:g} 0 1 0-{2 * rx:g} 0z"
    return f'<path d="{d}" fill="url(#contact)" fill-opacity="{opacity}"/>'


def handset(frame, inner):
    """A current all-screen phone seen from the front: metal frame, thin even bezel, glass screen."""
    return (contact(32, 61, 13, 1.1) + solid(rr(17.9, 3, 28.2, 58, inner + .7), frame)
            + f'<path d="{rr(18.25, 3.35, 27.5, 57.3, inner + .35)}" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width=".18"/>'
            + f'<path d="{rr(18.6, 3.7, 26.8, 56.6, inner)}" fill="#050506"/>' + screen(19.5, 4.6, 25, 54.8, inner - .9)
            + f'<path d="{rr(19.5, 4.6, 25, 54.8, inner - .9)}" fill="url(#pane)"/>')


def iphone():
    keys = "".join(f'<path d="{rr(x, y, .8, h, .35)}" fill="url(#titanium)"/>'
                   for x, y, h in ((17.2, 13, 2.6), (17.2, 17.6, 4.4), (17.2, 23, 4.4), (46, 18, 6.8), (46, 36.4, 4.6)))
    return (keys + handset("titanium", 5.3) + f'<path d="{rr(28.4, 6, 7.2, 2.1, 1.05)}" fill="#000000"/>'
            + '<circle cx="34.3" cy="7.05" r=".45" fill="#1b2a4a"/>')


FLAME = "M8 2.5c.4 2.6 3.8 4.2 3.8 7.4a3.8 3.8 0 0 1-7.6 0c0-1.5.7-2.5 1.6-3.3.1 1.3.6 2 1.3 2.3C6.8 6.9 7.2 4.7 8 2.5z"
PARTITION = (-90, 30, "#1e9bf5")


def crumple(cx, cy, rx, ry, seed, prints=()):
    """A crumpled sheet: an irregular outline, printed patches, light and shadow facets and creases."""
    rnd = random.Random(seed)
    edge = [(cx + rx * rnd.uniform(.72, 1) * math.cos(a), cy + ry * rnd.uniform(.72, 1) * math.sin(a))
            for a in sorted(rnd.uniform(0, 2 * math.pi) for _ in range(13))]
    d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in edge) + "z"
    pick = lambda: (rnd.uniform(cx - rx, cx + rx), rnd.uniform(cy - ry, cy + ry))
    tri = lambda: "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in (pick(), pick(), pick())) + "z"
    patches = "".join(f'<path d="{tri()}" fill="{c}"/>' for c in prints[1:] for _ in range(2))
    facets = "".join(f'<path d="{tri()}" fill="{c}" fill-opacity="{a:.2f}"/>'
                     for c, a in [("#000000", rnd.uniform(.05, .14)) for _ in range(4)] + [("#ffffff", rnd.uniform(.25, .5)) for _ in range(3)])
    creases = "".join("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in (pick(), pick())) for _ in range(3))
    return (f'<clipPath id="sheet{seed}"><path d="{d}"/></clipPath><path d="{d}" fill="{prints[0] if prints else "#f2f3f5"}"/>'
            f'<g clip-path="url(#sheet{seed})"><g filter="url(#soft)">{patches}{facets}</g><path d="{d}" fill="url(#crumple)"/>'
            f'<path d="{creases}" fill="none" stroke="#7d828b" stroke-opacity=".3" stroke-width=".4" stroke-linecap="round"/></g>'
            f'<path d="{d}" fill="none" stroke="#8a8f98" stroke-opacity=".4" stroke-width=".35" stroke-linejoin="round"/>')


PAPER = ("#f2f3f5", "#f2f3f5", "#dfe1e5", "#f2f3f5", ("#dbe9ff", "#7fa8f0"), "#f2f3f5", "#e6e7ea",
         ("#ffe3d1", "#f0a070"), "#f2f3f5", "#dfe1e5", ("#e3f3dc", "#8fcf86"), "#f2f3f5")


def trash_inside():
    """Crumpled sheets filling the bin, seen blurred through the frosted wall."""
    sheets = ""
    for row, y in enumerate(range(20, 62, 8)):
        for col, x in enumerate(range(13 + row % 2 * 5, 56, 10)):
            seed = 10 + row * 6 + col
            color = PAPER[seed % len(PAPER)]
            sheets += crumple(x, y, 6.6, 5.4, seed, color if isinstance(color, tuple) else (color,))
    return f'<g clip-path="url(#bin-clip)"><g filter="url(#haze)">{sheets}</g></g>'


def trash_contents():
    return ('<g transform="translate(0 13) scale(1 .72) translate(0 -13)">'
            + crumple(15, 9.4, 8.6, 7, 1, ("#b9bcc1", "#8d9096", "#e4e6e9"))
            + crumple(48.6, 9.2, 8.4, 7, 2, ("#9cc8ff", "#4a8ff0", "#2f6fd0"))
            + crumple(24.4, 10, 6.4, 5.6, 6, ("#f4d23c", "#2b2b2b", "#f8e27a"))
            + crumple(36, 9, 9.4, 7.2, 3, ("#ff9ec4", "#ff6fa0", "#ff9a3c", "#9be36b", "#4ea8ff"))
            + crumple(32, 13, 7.4, 4.2, 5) + '</g>')


def trash(full=False, dark=False):
    """A frosted, translucent bin with a rounded mouth seen slightly from above, after the macOS Trash."""
    k = "-dark" if dark else ""
    rim = "M7.5 11.7A3.7 3.7 0 0 0 11.2 15.4H52.8A3.7 3.7 0 0 0 56.5 11.7"
    body = rim + "L51.51 55.5Q51 60 46.5 60H17.5Q13 60 12.49 55.5z"
    mouth = "M11.2 8H52.8A3.7 3.7 0 0 1 52.8 15.4H11.2A3.7 3.7 0 0 1 11.2 8z"
    return (f'<clipPath id="bin-clip"><path d="{body}"/></clipPath><path d="{mouth}" fill="url(#bin-inside{k})"/>' + (trash_contents() if full else "")
            + (f'<path d="{body}" fill="url(#bin-full{k})"/>' + trash_inside() + f'<path d="{body}" fill="url(#bin-wall{k})"/>'
               if full else f'<path d="{body}" fill="url(#bin{k})"/>') + ("" if dark else f'<path d="{body}" fill="url(#bin-edge)"/>')
            + f'<path d="{rim}" fill="none" stroke="#ffffff" stroke-opacity="{.4 if dark else .95}" stroke-width="1"/>'
            + ("" if full else f'<path d="{mouth}" fill="none" stroke="#ffffff" stroke-opacity="{.3 if dark else .8}" stroke-width=".8"/>')
            + '<path d="M12.6 56.5Q13.2 60 17.5 60H46.5Q50.8 60 51.4 56.5" fill="none" stroke="#000000" stroke-opacity=".1" stroke-width="1"/>')


def trash_icons(dark=False):
    return {"user-trash": wrap(trash(dark=dark)), "user-trash-full": wrap(trash(full=True, dark=dark))}


def server():
    bays = "".join(f'<rect x="{x0 + i * 3:.1f}" y="38.6" width="2.6" height="15.8" rx=".3" fill="url(#plastic)"/>'
                   f'<rect x="{x0 + i * 3 + .8:.1f}" y="39.6" width="1" height=".7" fill="#3a86cf"/>'
                   for x0 in (6.5, 36.5) for i in range(7))
    leds = "".join(f'<circle cx="32" cy="{40 + i * 1.3:.1f}" r=".35" fill="#3a9cff"/>' for i in range(11))
    return (contact(32, 56.1, 30, 1.2, .4) + solid("M8.5 11.3h47l6.2 18.9H2.3z", "alu") + body(1.5, 30, 61, 25.8, .8, "alu")
            + deboss(rr(15.5, 32.6, 7.5, 2.5, .3), "#2c2e33") + deboss(rr(41, 32.6, 7.5, 2.5, .3), "#2c2e33")
            + '<path d="M2 37.4h60" stroke="#8a8c90" stroke-width=".4"/>'
            + f'<path d="{rr(6, 38.1, 21.9, 16.8, .4)}" fill="#3a3c41"/><path d="{rr(36, 38.1, 21.9, 16.8, .4)}" fill="#3a3c41"/>'
            + bays + leds)


def globe():
    rings = ((27.2, 9, -28), (27.2, 14, 40), (27.2, 6, 78), (27.2, 19, -62))
    arcs = "".join(f'<ellipse cx="32" cy="32" rx="{rx}" ry="{ry}" transform="rotate({a} 32 32)"/>' for rx, ry, a in rings)
    nodes = ((38.3, 19.4), (24.6, 25.8), (39.4, 38.2), (25.7, 44.6), (50, 30.5), (14, 33.5), (23.7, 12.1))
    stars = "".join(f'<circle cx="{x}" cy="{y}" r=".25" fill="#ffffff" fill-opacity=".7"/>'
                    for x, y in ((20, 22), (27, 17), (42, 35), (35, 46), (14, 38), (50, 30), (28, 39), (40, 14), (31, 53)))
    glow = "".join(f'<circle cx="{x}" cy="{y}" r="1.8" fill="#8fd0ff" fill-opacity=".35"/>'
                   f'<circle cx="{x}" cy="{y}" r="1" fill="#ffffff"/>' for x, y in nodes)
    return (contact(32, 59.6, 18, 1.4, .3) + '<clipPath id="sphere"><circle cx="32" cy="32" r="27.2"/></clipPath>'
            '<circle cx="32" cy="32" r="27.2" fill="url(#globe)"/><g clip-path="url(#sphere)">' + stars
            + f'<g fill="none" stroke="#5fb4ff" stroke-width="1.6" stroke-opacity=".3">{arcs}</g>'
            + f'<g fill="none" stroke="#cfeaff" stroke-width=".6">{arcs}</g>' + glow + '</g>'
)


def floppy():
    recess = "M9.2 1h38.3v19.3a1.5 1.5 0 0 1-1.5 1.5H10.7a1.5 1.5 0 0 1-1.5-1.5z"
    return (contact(32, 61.6, 28, 1, .3) + solid("M4.3 1h52.9l3.6 3.6v55.7a1 1 0 0 1-1 1H4.3a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1z", "card")
            + deboss(recess, "#4a4a4c") + body(18.7, 1, 28.8, 20, .6, "alu")
            + f'<path d="{rr(35, 3.7, 7.5, 14.8, .4)}" fill="#59595b"/>'
            + card_label(11.7, 28.5, 41, 34, 10.3, 32)
            + deboss(rr(5, 54.7, 3, 2.6, .3), "#2a2a2c") + deboss(rr(56.3, 54.7, 3, 2.6, .3), "#2a2a2c"))


def picture():
    return (body(5, 11, 54, 42, 4, "plastic") + deboss(rr(9.5, 15.5, 45, 33, 1.6), "#d5d8de")
            + '<circle cx="43" cy="24" r="3.6" fill="#c0c4cb"/>'
            + '<path d="M9.5 46.9 22 31l8 10 6-7 18.5 13.4v-.3a1.6 1.6 0 0 1-1.6 1.6H11.1z" fill="#aeb2ba"/>')


def avatar():
    return ('<clipPath id="face"><circle cx="32" cy="32" r="26"/></clipPath>'
            '<circle cx="32" cy="32" r="26" fill="url(#alu-dark)"/>'
            '<g clip-path="url(#face)" fill="#ffffff" fill-opacity=".92"><circle cx="32" cy="25" r="9.5"/>'
            '<ellipse cx="32" cy="56" rx="19" ry="16"/></g>'
            '<circle cx="32" cy="32" r="26" fill="url(#bevel)"/>')


def status(glyph):
    """Status icons drawn as objects."""
    return {name: wrap(art) for name, art in {
        "avatar-default": avatar(), "image-missing": picture() + badge(glyph("exclaim"), "#e0321f"),
        "image-loading": picture() + badge(glyph("clock"), "url(#graphite)")}.items()}


DEVICES = {
    "audio-card": speaker, "audio-headphones": headphones, "audio-headset": lambda: headphones(mic=True),
    "camera-web": webcam, "computer": laptop, "drive-harddisk": internal_disk, "drive-multidisk": multidisk,
    "drive-optical": optical_drive, "drive-removable-media": removable_disk, "ebook-reader": ebook,
    "input-gaming": gamepad, "input-keyboard": keyboard, "input-mouse": mouse, "input-tablet": drawing_tablet,
    "media-flash": sd_card, "media-optical": optical_disc, "media-removable": removable_disk,
    "microphone": microphone, "phone": phone, "phone-apple-iphone": iphone, "printer": printer, "scanner": scanner, "video-display": display,
    "audio-input-microphone": microphone, "audio-speakers": speaker, "auth-sim": sim, "battery": battery,
    "camera-photo": camera_photo, "camera-video": camera_video, "computer-laptop": laptop, "cpu": cpu,
    "device-harddisk-usb": external_disk, "drive-harddisk-usb": external_disk,
    "drive-harddisk-root": internal_disk, "drive-removable-media-usb": removable_disk, "bluetooth": bluetooth,
    "network-wireless": airport, "network_fs": air_disk,
    "drive-partition": lambda: harddisk((PARTITION,)),
    "drive-multipartition": lambda: harddisk((PARTITION, (30, 140, "#ff9f0a"), (140, 215, "#30d158"))),
    "gnome-dev-media-cf": media_cf, "gnome-dev-media-ms": media_ms, "gnome-dev-media-sdmmc": sd_card,
    "gnome-dev-media-sm": media_sm, "input-dialpad": dialpad, "input-touchpad": touchpad,
    "input-touchscreen": touchscreen, "input-tvremote": tvremote, "memory": memory, "modem": router,
    "multimedia-player": player, "network-card": network_card, "network-modem": router,
    "network-rj11-female": lambda: jack(4), "network-rj45-female": lambda: jack(8), "network-wired": lambda: jack(8),
    "video-television": television, "media-floppy": floppy,
}


def discs(glyph, label):
    ink = "#7d8088"
    cd = (optical_disc() + label("CD", 32, 46.4, 6.4, ink) + label("R", 33.6, 54.6, 3.6, ink)
          + f'<path d="M29.2 56.4h1.8" stroke="{ink}" stroke-width=".9" stroke-linecap="round"/>')
    dvd = optical_disc() + label("DVD", 32, 46.4, 6, ink)
    return {"media-cdr": cd, "media-dvd": dvd, "media-write-cd": cd + emblem(51, 51, 9, FLAME, "url(#graphite)"),
            "media-write-dvd": dvd + emblem(51, 51, 9, FLAME, "#8e44d6"),
            "media-cdrom-audio": optical_disc() + f'<g transform="translate(26.4 44.6) scale(.7)"><path d="{glyph("note")}" '
            f'fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>'}


DEF = re.compile(r'<(\w+)\b[^>]*\bid="([^"]+)".*?</\1>')


def wrap(art):
    # a device drawn with its own contact shadow needs no blur filter
    drop = "" if "url(#contact)" in art else ' filter="url(#drop)"'
    body = f'<g{drop}>{art}</g>'
    used = set(re.findall(r"url\(#([^)]+)\)", body))
    defs = "".join(m[0] for m in DEF.finditer(DEFS) if m[2] in used)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 64 64">'
            f'<defs>{defs}</defs>{body}</svg>\n')


def places():
    """The places drawn as objects rather than folders."""
    return {**trash_icons(), "network-server": wrap(server()), "network-workgroup": wrap(globe())}


def icons(glyph, label):
    """name → SVG for every device; `glyph(name)` returns the `d` of a symbolic source and
    `label(text, cx, top, height, color)` draws stroked letters."""
    out = {name: draw() for name, draw in DEVICES.items()}
    out.update(discs(glyph, label))
    out["printer-network"] = printer() + badge(glyph("network-wireless"))
    out["gnome-dev-printer-new"] = printer() + badge(glyph("list-add"), "url(#green)")
    return {name: wrap(art) for name, art in sorted(out.items())}
