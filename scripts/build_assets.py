#!/usr/bin/env python3
"""Asset generator for the k0lj309 profile README.

    python3 scripts/build_assets.py

Zero dependencies. The SVGs are self-contained (no scripts, no external fonts
or images) and always use the dark design on a solid background.
With prefers-reduced-motion the header shows its finished state.
"""
from __future__ import annotations

import html
import json
import math
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets'
W = 900

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"

# GitHub's own text/border colours, so the graphics sit in the page like text
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

LIGHT = {'fg': '#1f2328', 'mu': '#59636e', 'ln': '#d1d9e0', 'bg': '#ffffff', 'rd': '#cf222e', 'gr': '#1a7f37',
         'heat': ['#eff1f3', '#d0d7de', '#8c959f', '#57606a', '#1f2328']}
DARK = {'fg': '#f0f6fc', 'mu': '#9198a1', 'ln': '#3d444d', 'bg': '#0d1117', 'rd': '#f85149', 'gr': '#3fb950',
        'heat': ['#1b1f24', '#30363d', '#5d656e', '#9198a1', '#f0f6fc']}


def theme_css(t) -> str:
    rules = [f".fg{{fill:{t['fg']}}}", f".mu{{fill:{t['mu']}}}", f".ln{{stroke:{t['ln']}}}",
             f".sf{{stroke:{t['fg']}}}", f".sm{{stroke:{t['mu']}}}", f".bg{{fill:{t['bg']}}}",
             f".rd{{fill:{t['rd']}}}", f".gr{{fill:{t['gr']}}}"]
    rules += [f'.h{i}{{fill:{c}}}' for i, c in enumerate(t['heat'])]
    return ''.join(rules)


# reduced motion: no moving parts, show the finished first run (.r1 = second run only)
# always the dark design, on a solid background so it also reads on GitHub's light theme
BASE_CSS = (theme_css(DARK)
            + '.mono{font-family:' + MONO + '}.still{display:none}.c{transform-box:fill-box;transform-origin:center}'
            + '@media (prefers-reduced-motion: reduce){*{animation:none!important}.mv,.r1,.ring{display:none}.still{display:inline}}')


def esc(s) -> str:
    return html.escape(str(s), quote=True)


PAD = 20


def svg(h, body, css='', label='', w=W) -> str:
    H = h + 2 * PAD
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}" '
        f'role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>'
        f'<style>{BASE_CSS}{css}</style><rect width="{w}" height="{H}" rx="12" class="bg"/>'
        f'<g font-family="{esc(SANS)}" transform="translate({PAD} {PAD})">{body}</g></svg>\n'
    )


# ================================================================= header
def window(name, period, on, off, fade=.12) -> str:
    """CSS class `name`: visible from `on` to `off` seconds in every `period`-second cycle."""
    p = lambda t: f'{100 * t / period:.2f}%'
    return (f'@keyframes {name}{{0%,{p(on)}{{opacity:0}}{p(on + fade)},{p(off)}{{opacity:1}}'
            f'{p(min(off + .3, period))},100%{{opacity:0}}}}.{name}{{animation:{name} {period}s linear infinite}}')


def dot(d, period, t0, t1, cls='fg') -> str:
    """A dot travelling along path d between t0 and t1 of every period."""
    a, z, e = t0 / period, t1 / period, .002
    return (f'<g class="mv" opacity="0"><circle r="2.6" class="{cls}"/>'
            f'<animateMotion dur="{period}s" repeatCount="indefinite" path="{d}" calcMode="spline" '
            f'keyPoints="0;0;1;1" keyTimes="0;{a:.4f};{z:.4f};1" keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1"/>'
            f'<animate attributeName="opacity" dur="{period}s" repeatCount="indefinite" values="0;0;1;1;0;0" '
            f'keyTimes="0;{a:.4f};{a + e:.4f};{z - e:.4f};{z:.4f};1"/></g>')


def curve(x1, y1, x2, y2) -> str:
    m = (x1 + x2) / 2
    return f'M{x1} {y1} C{m} {y1} {m} {y2} {x2} {y2}'


def flash(name, period, on, off) -> str:
    """Like window(), but with hard cuts."""
    p = lambda t: f'{100 * t / period:.3f}%'
    start = '0%{opacity:1}' if on <= 0 else f'0%,{p(on)}{{opacity:0}}{p(on + .001)}{{opacity:1}}'
    end = '100%{opacity:1}' if off >= period else f'{p(off)}{{opacity:1}}{p(off + .001)},100%{{opacity:0}}'
    return f'@keyframes {name}{{{start}{end}}}.{name}{{animation:{name} {period}s linear infinite}}'


def smoke() -> str:
    """Threads of smoke trailing off the name: sine ribbons whose phase drifts, looping seamlessly."""
    x0, x1, y0, seg, phases = 112, 860, 40, 15, 8

    def thread(i, n, ph):
        u = i / (n - 1) - .5
        pts = []
        for k in range(seg + 1):
            t = k / seg
            amp = 3 + 34 * t ** 1.1
            y = (y0 + u * 95 * t ** 1.3 + 10 * math.sin(math.pi * t)
                 + amp * (.65 + .5 * u) * math.sin(7.5 * t + 2.3 * u - ph)
                 + amp * .28 * math.sin(13 * t - 3 * u - 2 * ph))
            pts.append((x0 + (x1 - x0) * t, y))
        # smooth cubics: tangents from the neighbouring points (Catmull-Rom)
        h = (x1 - x0) / seg / 3
        m = [(pts[min(j + 1, seg)][1] - pts[max(j - 1, 0)][1]) / (6 if 0 < j < seg else 3) for j in range(seg + 1)]
        d = f'M{pts[0][0]:.0f} {pts[0][1]:.1f}C{pts[0][0] + h:.0f} {pts[0][1] + m[0]:.1f}'
        for j, (x, y) in enumerate(pts[1:], 1):
            d += f'{" " if j == 1 else "S"}{x - h:.0f} {y - m[j]:.1f} {x:.0f} {y:.1f}'
        return d

    n = 14
    out = ['<defs><linearGradient id="sg" gradientUnits="userSpaceOnUse" x1="112" y1="0" x2="860" y2="0">'
           '<stop offset="0" stop-color="#f0f6fc" stop-opacity="0"/><stop offset=".12" stop-color="#f0f6fc" stop-opacity=".5"/>'
           '<stop offset=".55" stop-color="#9198a1" stop-opacity=".28"/><stop offset="1" stop-color="#9198a1" stop-opacity="0"/>'
           '</linearGradient></defs><g fill="none" stroke="url(#sg)" stroke-width="1">']
    for i in range(n):
        ds = [thread(i, n, 2 * math.pi * k / phases) for k in range(phases)]
        out.append(f'<path class="mv" d="{ds[0]}"><animate attributeName="d" dur="14s" repeatCount="indefinite" '
                   f'values="{";".join(ds + ds[:1])}"/></path><path class="still" d="{ds[0]}"/>')
    return ''.join(out) + '</g>'


def build_header() -> str:
    """Name block plus an alert-triage workflow.

    Two events take turns (R seconds each, full cycle T = 2R): a malicious one
    that ends in "block + notify" and a benign one that ends in "close". Nodes
    shared by both runs animate on the R cycle, run-specific parts on T.
    """
    H, R = 318, 6.0
    T = 2 * R
    cy, r = 206, 5
    N = {  # name: (x, y, label, label position)
        'alert': (22, cy, 'alert', 'below'),
        'enrich': (142, cy, 'enrich', 'below'),
        'geoip': (282, cy - 46, 'geoip', 'below'),
        'rep': (282, cy, 'reputation', 'below'),
        'whois': (282, cy + 46, 'whois', 'below'),
        'score': (422, cy, 'score', 'below'),
        'verdict': (542, cy, 'verdict', 'below'),
        'block': (682, cy - 30, 'block + notify', 'right'),
        'close': (682, cy + 30, 'close', 'right'),
    }
    # (seconds into a run) when each node lights up; it stays lit until `off`
    lit = {'alert': .3, 'enrich': 1.0, 'geoip': 1.8, 'rep': 1.8, 'whois': 1.8,
           'score': 2.6, 'verdict': 3.2, 'block': 3.9, 'close': 3.9}
    off = R - .5
    edges = [('alert', 'enrich', .35, 1.0), ('enrich', 'geoip', 1.05, 1.8), ('enrich', 'rep', 1.05, 1.8),
             ('enrich', 'whois', 1.05, 1.8), ('geoip', 'score', 1.85, 2.6), ('rep', 'score', 1.85, 2.6),
             ('whois', 'score', 1.85, 2.6), ('score', 'verdict', 2.65, 3.2)]

    css = []
    b = [smoke(), '<text x="2" y="52" class="fg" font-size="44" font-weight="600" letter-spacing="-1">Sm0k</text>']
    b += [
         f'<text x="4" y="86" class="mu" font-size="17">Cybersecurity &amp; Automation</text>',
         f'<text x="4" y="110" class="mu" font-size="14" opacity=".75">always learning something new</text>']

    def path(a, z):
        (x1, y1, *_), (x2, y2, *_) = N[a], N[z]
        return curve(x1 + r + 3, y1, x2 - r - 3, y2)

    # edges
    for a, z, *_ in edges + [('verdict', 'block', 0, 0), ('verdict', 'close', 0, 0)]:
        b.append(f'<path d="{path(a, z)}" fill="none" class="ln" stroke-width="1.5"/>')
    # nodes
    for k, (x, y, label, pos) in N.items():
        diamond = k == 'verdict'
        shape = (f'<path d="M{x} {y - 6.5} L{x + 6.5} {y} L{x} {y + 6.5} L{x - 6.5} {y} Z"' if diamond
                 else f'<circle cx="{x}" cy="{y}" r="{r}"')
        b.append(f'{shape} class="bg sm" stroke-width="1.5"/>')
        if k in ('block', 'close'):
            col, run = ('rd', 0) if k == 'block' else ('gr', 1)
            t0 = run * R + lit[k]
            css.append(window(f'n_{k}', T, t0, run * R + off))
            b.append(f'{shape} class="{col} n_{k}{" r1" if run else ""}"/>')
        else:
            css.append(window(f'n_{k}', R, lit[k], off))
            b.append(f'{shape} class="fg n_{k}"/>')
        if pos == 'below':
            b.append(f'<text x="{x}" y="{y + 22}" text-anchor="middle" class="mu" font-size="12">{label}</text>')
        else:
            b.append(f'<text x="{x + 14}" y="{y + 4.5}" class="mu" font-size="12">{label}</text>')
    # incoming-alert ring
    ax, ay = N['alert'][:2]
    b.append(f'<circle cx="{ax}" cy="{ay}" r="{r}" fill="none" class="sf ring" stroke-width="1"/>')
    css.append('.ring{transform-box:fill-box;transform-origin:center;opacity:0;animation:ring 6s ease-out infinite}'
               f'@keyframes ring{{0%,{100 * .2 / R:.2f}%{{transform:scale(1);opacity:0}}'
               f'{100 * .3 / R:.2f}%{{opacity:.9}}{100 * 1.4 / R:.2f}%,100%{{transform:scale(3.4);opacity:0}}}}')
    # shockwave when the verdict lands
    p = lambda t: f'{100 * t / T:.3f}%'
    for k, col, run in (('block', '#f85149', 0), ('close', '#3fb950', 1)):
        x, y = N[k][:2]
        t0 = run * R + lit[k]
        for j in range(1):
            a = t0
            css.append(f'@keyframes w_{k}{j}{{0%,{p(a)}{{transform:scale(1);opacity:0}}{p(a + .03)}{{opacity:.9}}'
                       f'{p(a + 1.1)},100%{{transform:scale({4.2 - j});opacity:0}}}}'
                       f'.w_{k}{j}{{animation:w_{k}{j} {T}s ease-out infinite}}')
            b.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" class="mv c w_{k}{j}" opacity="0"/>')
    # score counting up above its node
    sx, sy = N['score'][:2]
    for run, (vals, col) in enumerate((((11, 34, 58, 77, 92), 'rd'), ((9, 7, 5, 4), 'gr'))):
        for j, v in enumerate(vals):
            last = j == len(vals) - 1
            t0 = run * R + lit['score'] + j * .1
            css.append(flash(f's{run}{j}', T, t0, run * R + off if last else t0 + .1))
            hide = '' if last and run == 0 else ' mv'
            b.append(f'<text x="{sx}" y="{sy - 16}" text-anchor="middle" class="mono {col}{hide} s{run}{j}" '
                     f'font-size="13" font-weight="600">{v}</text>')
    # packets
    for a, z, t0, t1 in edges:
        b.append(dot(path(a, z), R, t0, t1))
    b.append(dot(path('verdict', 'block'), T, 3.25, 3.9, 'rd'))
    b.append(dot(path('verdict', 'close'), T, R + 3.25, R + 3.9, 'gr'))

    # event log (documentation-range IPs, RFC 5737)
    ly = H - 14
    runs = [('203.0.113.42', 'risk 92/100', 'blocked', 'rd'), ('198.51.100.7', 'risk 4/100', 'closed', 'gr')]
    b.append(f'<text x="4" y="{ly}" class="mono mu" font-size="12.5">›</text>')
    for i, (ip, risk, outcome, col) in enumerate(runs):
        s, r1 = i * R, ' r1' if i else ''
        for name, x, t0, text, cls in ((f'l{i}a', 22, .3, ip, 'fg'), (f'l{i}b', 150, 2.6, risk, 'mu'),
                                       (f'l{i}c', 266, 3.9, f'→ {outcome}', col)):
            css.append(window(name, T, s + t0, s + off))
            b.append(f'<text x="{x}" y="{ly}" class="mono {cls} {name}{r1}" font-size="12.5">{esc(text)}</text>')
    return svg(H, ''.join(b), ''.join(css),
               'Sm0k — Cybersecurity & Automation. Always learning something new. An animated alert-triage '
               'workflow: an alert is enriched in parallel (geoip, reputation, whois), scored, and a verdict '
               'either blocks it and notifies, or closes it.')


# ================================================================= tech stack
def build_stack() -> str:
    """Grey icons; a wave of brand colour runs through them. Paths: simpleicons.org (CC0)."""
    icons = json.loads((ROOT / 'scripts' / 'icons.json').read_text(encoding='utf-8'))
    H, P = 46, 7
    step = (W - 2 * PAD) / len(icons)
    css = [f'@keyframes co{{0%,48%,100%{{opacity:0}}10%,32%{{opacity:1}}}}'
           f'.co{{animation:co {P}s ease-in-out infinite both}}']
    b = []
    for i, ic in enumerate(icons):
        x = step * (i + .5)
        delay = f'style="animation-delay:{i * .28:.2f}s"'
        b.append(f'<g transform="translate({x - 12:.1f} 2)">'
                 f'<path d="{ic["path"]}" class="mu" opacity=".55"/>'
                 f'<path d="{ic["path"]}" fill="{ic["color"]}" class="co" {delay}/></g>'
                 f'<text x="{x:.1f}" y="44" text-anchor="middle" class="mu" font-size="11">{esc(ic["name"])}</text>')
    return svg(H, ''.join(b), ''.join(css), 'Tech stack: ' + ', '.join(i['name'] for i in icons))


# ================================================================= project cards
CW, CH = 440, 112   # card width, inner height
VX, VY = 334, 56    # centre of the little animation on the right


def kf(name, period, stops, ease='linear') -> str:
    """@keyframes from (seconds, declarations) stops, plus the class that uses them."""
    body = ''.join(f'{100 * t / period:.2f}%{{{decl}}}' for t, decl in stops)
    return f'@keyframes {name}{{{body}}}.{name}{{animation:{name} {period}s {ease} infinite}}'


def card(name, lang, lines, art, css, w=CW, logo='') -> str:
    x = 136 if logo else 2
    b = [logo, f'<text x="{x}" y="20" class="fg" font-size="17" font-weight="600">{esc(name)}</text>']
    b += [f'<text x="{x}" y="{44 + 18 * i}" class="mu" font-size="12.5">{esc(l)}</text>' for i, l in enumerate(lines)]
    b.append(f'<text x="{x}" y="{CH - 4}" class="mono mu" font-size="11" opacity=".8">{esc(lang)}</text>')
    frame = (f'<rect x="{.5 - PAD}" y="{.5 - PAD}" width="{w - 1}" height="{CH + 2 * PAD - 1}" rx="12" '
             f'fill="none" class="ln"/>')
    return svg(CH, frame + ''.join(b) + f'<g transform="translate({w - CW} 0)">{art}</g>', css, f'{name}: {" ".join(lines)}', w=w)


# the turmfalke logo (src/cti_workbench/static/logo.svg in that repo), 64 x 64
FALCON = ('<rect width="64" height="64" rx="14" fill="#ffc81f"/><g fill="#111418" transform="translate(0 1.5)">'
          '<rect x="9" y="13" width="28" height="8.4" rx="2.6"/><rect x="28.8" y="13" width="8.4" height="40" rx="2.6"/>'
          '<path d="M35 13C43 12 50.6 9 57 4.4C55.6 7.4 54 9.6 52.2 11.2L55.4 11.6C53 14.2 50.4 15.8 47.4 16.8L50 17.4'
          'C46.6 19.6 41.6 21.2 35 21.4Z"/></g>')


def card_turmfalke() -> str:
    P, rad = 5, 50
    a = [f'<circle cx="{VX}" cy="{VY}" r="{q}" fill="none" class="ln"/>' for q in (17, 34, rad)]
    a.append(f'<path d="M{VX - rad} {VY}H{VX + rad}M{VX} {VY - rad}V{VY + rad}" class="ln" opacity=".6"/>')
    # sweep: a fan of thin wedges, fading out behind the leading edge
    fan, n = [], 14
    for i in range(n):
        t0, t1 = math.radians(-(i + 1) * 5), math.radians(-i * 5)
        fan.append(f'<path d="M0 0L{rad * math.cos(t0):.1f} {rad * math.sin(t0):.1f}'
                   f'A{rad} {rad} 0 0 1 {rad * math.cos(t1):.1f} {rad * math.sin(t1):.1f}Z" class="gr" '
                   f'opacity="{.34 * (1 - i / n) ** 1.6:.3f}"/>')
    a.append(f'<g transform="translate({VX} {VY})"><g class="rot">{"".join(fan)}<path d="M0 0H{rad}" stroke="#3fb950"/></g></g>')
    css = [f'@keyframes rot{{to{{transform:rotate(360deg)}}}}.rot{{transform-origin:0 0;animation:rot {P}s linear infinite}}']
    for i, (deg, dist, col) in enumerate(((40, 28, 'fg'), (118, 41, 'fg'), (205, 24, 'rd'), (262, 40, 'fg'), (325, 36, 'fg'))):
        x, y = VX + dist * math.cos(math.radians(deg)), VY + dist * math.sin(math.radians(deg))
        t = P * deg / 360
        css.append(kf(f'b{i}', P, [(0, 'opacity:.12'), (t, 'opacity:.12'), (t + .05, 'opacity:1'),
                                   (min(P, t + 2.4), 'opacity:.12'), (P, 'opacity:.12')]))
        a.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.2 if col == "rd" else 2.3}" class="{col} b{i}"/>')
        if col == 'rd':
            css.append(kf('hit', P, [(0, 'transform:scale(1);opacity:0'), (t, 'transform:scale(1);opacity:0'),
                                     (t + .05, 'transform:scale(1);opacity:1'), (t + 1.1, 'transform:scale(4);opacity:0'),
                                     (P, 'transform:scale(4);opacity:0')]))
            a.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="none" stroke="#f85149" class="mv c hit" opacity="0"/>')
    return card('turmfalke', 'Python', ['Personal threat-intel monitoring:', 'news, trends, ransomware, watches'], ''.join(a), ''.join(css), w=W,
                logo=f'<g transform="scale({CH / 64})">{FALCON}</g>')


def card_discord() -> str:
    P, x0 = 6, VX - 74
    a, css = [f'<rect x="{x0}" y="70" width="140" height="26" rx="6" fill="none" class="sm" opacity=".7"/>'], []
    cmd = '/status'
    for i in range(1, len(cmd) + 1):
        t = .3 + i * .13
        last = i == len(cmd)
        css.append(flash(f'k{i}', P, t, P - .6 if last else t + .13))
        a.append(f'<text x="{x0 + 10}" y="87.5" class="mono fg k{i}{"" if last else " mv"}" font-size="12">{cmd[:i]}'
                 f'<tspan class="gr">▏</tspan></text>')
    bubble = f'<rect x="{x0}" y="14" width="140" height="42" rx="8" class="h1"/><circle cx="{x0 + 17}" cy="35" r="8" fill="#5865f2"/>'
    css.append(kf('bb', P, [(0, 'opacity:0'), (1.7, 'opacity:0;transform:translateY(8px)'), (1.95, 'opacity:1;transform:none'), (P - .6, 'opacity:1;transform:none'), (P - .3, 'opacity:0'), (P, 'opacity:0')]))
    a.append(f'<g class="bb">{bubble}</g>')
    # deferred reply: typing dots first, then the answer
    css.append(flash('th', P, 1.95, 3.3) + '@keyframes hop{0%,60%,100%{transform:none}30%{transform:translateY(-4px)}}.hop{animation:hop .8s ease-in-out infinite}')
    a.append('<g class="mv th" opacity="0">' + ''.join(
        f'<circle cx="{x0 + 38 + i * 10}" cy="35" r="2.6" class="mu hop" style="animation-delay:{i * .13:.2f}s"/>' for i in range(3)) + '</g>')
    css.append(window('an', P, 3.3, P - .6))
    a.append('<g class="an">' + ''.join(
        f'<rect x="{x0 + 33}" y="{25 + i * 9}" width="{q}" height="3" rx="1.5" class="{"fg" if i == 0 else "mu"}"/>' for i, q in enumerate((60, 94, 74))) + '</g>')
    return card('n8n-discord-bot', 'n8n', ['Slash command bot built in n8n.', 'New command = new subworkflow'], ''.join(a), ''.join(css))


def card_backup() -> str:
    P, x0, x1, y = 6, VX - 70, VX + 70, 78
    a, css = [f'<path d="M{x0} {y}H{x1}" class="ln" stroke-width="1.5"/>'], []
    for i in range(4):
        x, t = x0 + 16 + i * 36, .3 + i * .9
        css.append(kf(f'f{i}', P, [(0, 'opacity:0;transform:translateY(-16px)'), (t, 'opacity:0;transform:translateY(-16px)'),
                                   (t + .25, 'opacity:1;transform:none'), (t + .6, 'opacity:1;transform:translateY(8px)'),
                                   (t + .85, 'opacity:0;transform:translateY(32px)'), (P, 'opacity:0;transform:translateY(32px)')], 'ease-in-out'))
        a.append(f'<g class="f{i}"><path d="M{x - 8} 20h11l5 5v17h-16z" class="bg sm" stroke-linejoin="round"/>'
                 f'<path d="M{x - 4} 31h8M{x - 4} 36h5" class="sm"/></g>')
        a.append(f'<circle cx="{x}" cy="{y}" r="5" class="bg sm" stroke-width="1.5"/>')
        css.append(window(f'm{i}', P, t + .75, P - .5))
        a.append(f'<circle cx="{x}" cy="{y}" r="5" class="gr m{i}"/>')
    a.append(f'<text x="{VX}" y="{y + 26}" text-anchor="middle" class="mono mu" font-size="10">main</text>')
    return card('n8n-workflow-backup', 'n8n', ['Backs up every n8n workflow', 'to GitHub, foldered by tag'], ''.join(a), ''.join(css))


CARDS = {'turmfalke': card_turmfalke, 'n8n-discord-bot': card_discord, 'n8n-backup': card_backup}


# ================================================================= swarm
# left halves of the two bosses' bodies, mirrored when drawn; eyes, mouth, arms and legs are separate parts
BOSS_1 = """
..#.......
..##......
..###.####
...#######
..########
.#########
.#########
##########
##########
##########
##########
##########
.#########
""".split('\n')[1:-1]
BOSS_2 = """
#...#....#
##..##..##
###.######
.#########
##########
##########
##########
##########
##########
##########
##########
##########
.#########
""".split('\n')[1:-1]
ARM = ('###', '###', '.##', '.##', '###', '###', '#.#')

PIXEL_FONT = {
    'S': ('.####', '#....', '#....', '.###.', '....#', '....#', '####.'), 'W': ('#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'),
    'A': ('.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'), 'R': ('####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'),
    'M': ('#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'), 'I': ('###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'),
    'T': ('#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'), '!': ('#', '#', '#', '#', '#', '.', '#'), ' ': ('..',) * 7}


def pixels(rows, px, x0=0, y0=0) -> str:
    """Path data for the # cells of a bitmap, merged into horizontal runs."""
    d = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            e = c
            while e < len(row) and row[e] == '#':
                e += 1
            if e > c:
                d.append(f'M{x0 + c * px:.4g} {y0 + r * px:.4g}h{(e - c) * px:.4g}v{px:.4g}h{(c - e) * px:.4g}z')
            c = max(e, c + 1)
    return ''.join(d)


def build_swarm() -> str:
    """Boss fight in two and a bit phases: thousands of agents against LEGACY CODE.

    1: the boss rises, fires a laser, gets buried and bursts.
    2: a bigger one rises, swats agents, and at almost zero health does a `git revert`.
    3: two gigantic eyes open. Everybody runs.

    Agents move in squads (one reusable drawing per squad shape), which is what makes
    thousands of them affordable. Squad routes are computed and sampled.
    """
    H, P, fps = 260, 30.5, 8
    WW, G = W - 2 * PAD, H - 6
    cx = WW / 2
    rng = random.Random(7)
    beam0, beam1, boom1 = 5.4, 6.1, 9.6
    rise2, revert, boom2 = 12.2, 18.0, 23.6
    wake, flee = 26.0, 27.7
    smashes = [(15.0, -1), (15.7, 1), (16.4, -1), (17.1, 1), (20.0, 1), (20.7, -1), (21.4, 1), (22.1, -1)]   # (time, side)
    red, gold, white, ink = DARK['rd'], '#ffd33d', '#f0f6fc', DARK['bg']
    css, b = [], []

    def ease(x):
        x = min(1, max(0, x))
        return x * x * (3 - 2 * x)

    def anim(name, stops, extra=''):
        css.append(kf(name, P, sorted([(0, stops[0][1])] * (stops[0][0] > 0) + stops + [(P, stops[-1][1])], key=lambda q: q[0])) + extra)

    # ---- squads
    size, bot, shapes = 26, ('..#..', '#####', '#.#.#', '#####', '#...#'), 9
    defs = []
    for k in range(shapes):
        spots = []
        while len(spots) < size:
            x, y = rng.uniform(-50, 50), rng.uniform(-16, 16)
            if (x / 50) ** 2 + (y / 16) ** 2 < 1 and all(abs(x - u) > 8.5 or abs(y - v) > 6.5 for u, v in spots) or rng.random() < .002:
                spots.append((x, y))
        # mixed colours inside each squad, so a crowd reads as individuals
        rng.shuffle(spots)
        defs.append(f'<g id="q{k}">' + ''.join(
            f'<path fill="{col}" d="{"".join(pixels(bot, 1.7, x - 4.2, y - 4.2) for x, y in part)}"/>'
            for col, part in (('#8b949e', spots[:8]), (white, spots[8:22]), ('#ff7a45', spots[22:]))) + '</g>')
    b.append(f'<defs>{"".join(defs)}</defs>')

    def pile(half, height):
        """A random spot in the heap of agents: (distance from the middle, height)."""
        dx = rng.triangular(-half, half, 0)
        return dx, height * (1 - abs(dx) / (half * 1.1)) * rng.random() ** .8

    n = 90
    squads = [{'p1': pile(205, 150)} for _ in range(n)]
    squads.sort(key=lambda q: q['p1'][1] + rng.uniform(-25, 25))
    heaps = [sorted((pile(290, 205) for _ in range(n)), key=lambda q: q[1] + rng.uniform(-30, 30)) for _ in range(2)]
    for i, q in enumerate(squads):
        q.update(p2=heaps[0][i], p3=heaps[1][i], k=i / n, party=(i * 37 % n + .5) / n * (WW + 60) - 30, py=rng.uniform(0, 34), r=rng.random())
        q['side'] = -1 if q['p1'][0] + rng.uniform(-60, 60) < 0 else 1
    squads += [{'victim': v, 'r': rng.random(), 'py': rng.uniform(0, 20)} for v in range(16)]
    off = lambda side: -90 if side < 0 else WW + 90

    def fling(x, y, d, r, side):
        return x + side * (30 + 130 * r) * d, min(H + 70, y - (380 + 150 * r) * d + 640 * d * d)

    def victim(q, t):
        """These run into the laser, and later into the big one's fists."""
        v, y = q['victim'], G - 12 - q['py']
        if t < 12:
            hit, x = beam0 + (beam1 - beam0) * v / 16, 590 + 290 * v / 16
            x += (WW + 90 - x + 12 * v) * (1 - ease((t - 3 - .03 * v) / 1.7))
            return (min(x, WW + 90), y) if t < hit else fling(x, y, t - hit, q['r'], 1) if t < hit + 1.6 else (WW + 90, H + 70)
        for g in (0, 4):
            hit, side = smashes[g + v % 4]
            if t < hit + 1.6:
                x = cx + side * (165 + 9 * (v // 4))
                x += (off(side) - x) * (1 - ease((t - hit + 1.5) / 1.4))
                return (x, y) if t < hit else fling(x, y, t - hit, q['r'], side)
        return off(1), H + 70

    def pos(q, t):
        if 'victim' in q:
            return victim(q, t)
        k, r, side, low = q['k'], q['r'], q['side'], G - 12
        x, y = off(side), low - .7 * q['py']

        def storm(x, y, heap, t0, spread):
            """Run in along the ground, then climb the heap."""
            dx, h = heap
            u = ease((t - t0 - spread * k - .15 * r) / 1.6)
            nx = x + (cx + dx - x) * u
            climb = max(0, 1 - abs(nx - cx - dx) / (30 + 1.1 * h)) if u > 0 else 0
            return nx, y + (low - h - y) * climb

        def party(x, y, t0, until):
            w = ease((t - t0) / .9)
            x, y = x + (q['party'] - x) * w, y + (low - q['py'] - y) * w - (40 + 50 * r) * math.sin(math.pi * w)
            if t0 + 1 < t < until:
                y -= 13 * abs(math.sin(5.2 * t - q['party'] / 90)) * ease((t - t0 - 1) / .3) * ease((until - t) / .2)
            return x, y

        x, y = storm(x, y, q['p1'], 2.7, 4.9)
        if t > boom1:
            x, y = party(x, y, boom1, rise2)
        away = -1 if q['party'] < cx else 1
        if t > rise2 + .3:                   # make room for the big one
            w = ease((t - rise2 - .3 - .3 * r) / 1.1)
            x += (off(away) - x) * w
        if t > 14:
            x, y = storm(off(away), low - .7 * q['py'], q['p2'], 14, 2.1)
        if t > revert:                       # the revert blows everybody away
            d = t - revert
            s2 = -1 if q['p2'][0] < 0 else 1
            x, y = x + s2 * (260 + 420 * r) * d, y - (150 + 190 * r) * d + 560 * d * d
            y = min(y, low - .7 * q['py'])
            if d > .95:
                w = ease((d - .95) / .5)
                x += (off(s2) - x) * w
            if d > 1.45:
                x, y = storm(off(s2), low - .7 * q['py'], q['p3'], revert + 1.3, 2.3)
        if t > boom2:
            x, y = party(x, y, boom2, wake)
        if t > wake + .75:                   # the jump scare
            j = min(1, (t - wake - .75) / .35)
            y -= 26 * 4 * j * (1 - j)
        if t > flee + .25 * r:
            d = t - flee - .25 * r
            x += away * (120 * d + 620 * d * d)
        return min(WW + 90, max(-90, x)), y

    def squad(i, q):
        vals = ';'.join('{:.0f} {:.0f}'.format(*pos(q, f / fps)) for f in range(int(P * fps) + 1))
        art = f'<use href="#q{i % shapes}" class="run" style="animation-delay:-{i % 5 * .05:.2f}s"/>'
        sx, sy = pos(q, 7.2)
        return (sy, f'<g class="mv" transform="translate(-90 {H})">{art}<animateTransform attributeName="transform" type="translate" dur="{P}s" '
                    f'repeatCount="indefinite" values="{vals}"/></g><g class="still" transform="translate({sx:.0f} {sy:.0f})">{art}</g>')

    css.append(f'.run{{stroke:{ink};stroke-width:.9;paint-order:stroke;animation:run .22s steps(2) infinite}}@keyframes run{{to{{transform:translateY(-4px)}}}}')

    # ---- phase 3: something much bigger opens its eyes
    eye = ('##..........', '#####.......', '########....', '###########.', '.###########', '..##########', '....#######.')
    sy = lambda *q: [(t, f'transform:scaleY({v})') for t, v in q]
    anim('eyes', sy((wake + .3, 0), (wake + .75, .12), (wake + .8, .12), (wake + .95, 1), (28.4, 1), (28.5, .05), (28.6, 1), (29.6, 1), (29.8, 0)), '.eyes{transform-origin:0 0}')
    for name, m in (('look', 1), ('kool', -1)):
        anim(name, [(t, f'transform:translateX({m * v}px)') for t, v in ((27.4, 0), (27.5, -22), (28, -22), (28.1, 22), (28.9, 22), (29, 0))])
    one = f'<path d="{pixels(eye, 17, -204, -60)}" fill="{red}"/><path d="M-98-9h34v51h-34z" fill="{gold}" class="look"/>'
    b.append(f'<g class="mv" transform="translate({cx} 118)"><g class="eyes"><g transform="translate(-60 0)">{one}</g>'
             f'<g transform="translate(60 0) scale(-1 1)">{one.replace("look", "kool")}</g></g></g>')

    # ---- the bosses. Every body pixel is its own rect, so it can break off
    css.append('@keyframes breathe{0%,100%{transform:scale(1,1)}50%{transform:scale(1.025,.955)}}@keyframes stomp{0%,50%,100%{transform:none}25%{transform:translateY(-5px)}}'
               '@keyframes swing{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(9deg)}}.swing{transform-origin:0 0;animation:swing .9s ease-in-out infinite}')

    def boss(nm, half, px, col, dark, eyes, mouth, rise, boom, fight, roars, gaze, hits, hide):
        """Body, blinking eyes with wandering pupils, a snapping jaw, swinging arms, stomping legs."""
        rows = [r + r[::-1] for r in half]
        cols, tall = len(rows[0]), (len(rows) + 3) * px
        X = lambda c: (c - cols / 2) * px      # origin: between the feet
        Y = lambda r: r * px - tall
        box = lambda c, r, w, h, fill, more='': f'<rect x="{X(c):g}" y="{Y(r):g}" width="{w * px + .9:g}" height="{h * px + .9:g}" fill="{fill}" {more}/>'
        cells = []
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch == '#':
                    vx = (c - cols / 2 + .5) * rng.uniform(14, 34)
                    early = rng.uniform(.3, boom - fight - .5) if rng.random() < .16 else 0    # shot off during the fight
                    cells.append(box(c, r, 1, 1, col if rng.random() > .2 else dark, f'class="{nm}c" style="--x:{vx:.0f}px;--m:{vx * .6:.0f}px;'
                                     f'--y:{-rng.uniform(40, 190):.0f}px{f";animation-delay:-{early:.1f}s" if early else ""}"'))
        anim(f'{nm}c', [(boom, 'transform:none;animation-timing-function:ease-out'),
                        (boom + .5, 'transform:translate(var(--m),var(--y));animation-timing-function:ease-in'), (boom + 1.2, 'transform:translate(var(--x),420px)')])

        def limbs():
            lp = ''.join(f'<g class="{nm}l" style="animation-delay:{d}s">{box(c, len(rows), 4, 3, dark)}</g>' for c, d in ((2, 0), (cols - 6, -.4)))
            css.append(f'.{nm}l{{animation:stomp .8s ease-in-out infinite}}')
            for side in (-1, 1):
                up = [(fight - 30, 0)]
                for t, s_ in hits:
                    if s_ == side:
                        up += [(t - .5, 0), (t - .18, 150), (t - .1, 155), (t, -22), (t + .12, -22), (t + .3, 0)]
                for t0, t1 in roars:
                    up += [(t0, 0), (t0 + .15, 125), (t1 - .1, 125), (t1 + .1, 0)]
                nms = f'{nm}{"r" if side > 0 else "a"}'
                anim(nms, [(t, f'transform:rotate({-side * v}deg)') for t, v in sorted(up) if t > 0] or [(0, 'transform:none')], f'.{nms}{{transform-origin:0 0}}')
                d = pixels(ARM if side < 0 else [q[::-1] for q in ARM], px, -3 * px if side < 0 else 0, -px)
                lp += (f'<g transform="translate({X(.6 if side < 0 else cols - .6):g} {Y(6):g})"><g class="{nms}"><g class="swing" '
                       f'style="animation-delay:{-.45 if side > 0 else 0}s"><path d="{d}" fill="{dark}"/></g></g></g>')
            return lp

        # face
        face = []
        for c, r in eyes:
            flip = c * 2 < cols
            face.append(box(c, r + 1, 3, 1, gold) + box(c if flip else c + 1, r, 2, 1, gold)
                        + f'<g class="{nm}g">{box(c + 1, r + .55, 1, 1.45, "#30060a")}</g>'
                        + f'<g class="{nm}b">{box(c, r, 3, 2.05, dark)}</g>')
        anim(f'{nm}g', [(t, f'transform:translateX({v * px * .9:.1f}px)') for t, v in gaze])
        css.append(f'@keyframes {nm}b{{0%,90%,100%{{transform:scaleY(0)}}94%,96%{{transform:scaleY(1)}}}}.{nm}b{{transform-box:fill-box;transform-origin:top;transform:scaleY(0);animation:{nm}b 2.3s linear infinite}}')
        mc, mr, mw = mouth
        jaw = [(rise + 1.1, 0)]
        for t0, t1 in roars:
            jaw += [(t0, 0), (t0 + .1, 1)] + [(t0 + .15 + j * .07, 1 - .18 * (j % 2)) for j in range(int((t1 - t0 - .3) / .07))] + [(t1, 0)]
        t = fight
        while t < boom - .35:                # snapping at whoever is in reach
            if not any(t0 - .4 < t < t1 + .2 for t0, t1 in roars):
                jaw += [(t, 0), (t + .16, .62), (t + .24, 0)]
            t += .42
        jaw.sort()
        anim(f'{nm}m', [(t, f'transform:scaleY({1 + 1.1 * v:.2f})') for t, v in jaw], f'.{nm}m{{transform-box:fill-box;transform-origin:top}}')
        anim(f'{nm}t', [(t, f'transform:translateY({2.2 * px * v:.1f}px)') for t, v in jaw])
        teeth = lambda r, o: ''.join(box(mc + o + 2 * j, r, 1, .8, white) for j in range((mw - o) // 2 + (mw - o) % 2))
        face.append(f'<g class="{nm}m">{box(mc, mr, mw, 2, "#30060a")}</g>{teeth(mr, 0)}<g class="{nm}t">{teeth(mr + 1.2, 1)}</g>')
        anim(f'{nm}f', [(boom - .01, 'opacity:1'), (boom, 'opacity:0')])

        moves = [(rise, f'transform:translateY({tall + 30}px)')]
        moves += [(rise + .15 + j * .1, f'transform:translate({(-3, 3)[j % 2]}px,{(tall + 30) * (1 - (j + 1) / 10):.0f}px)') for j in range(9)] + [(rise + 1.15, 'transform:none')]
        moves += [(fight + .5 + j * .12, f'transform:translate({(-1, 1)[j % 2] * (1 + j * .05):.1f}px,0) rotate({2.6 * math.sin(j * .55):.1f}deg)')
                  for j in range(int((boom - fight - .5) / .12))]
        anim(f'{nm}w', moves + [(boom, 'transform:none')], f'.{nm}w,.{nm}h{{transform-origin:0 0}}.{nm}h{{animation:breathe 1.5s ease-in-out infinite}}')
        css.append(window(f'{nm}v', P, rise, boom + 1.3, .01) if rise else kf(f'{nm}v', P, [(0, 'opacity:1'), (boom + 1.3, 'opacity:1'), (boom + 1.31, 'opacity:0'), (P, 'opacity:0')]))
        return (f'<g class="{"mv" if hide else ""}" transform="translate({cx} {G + 6})"><g class="{nm}v"><g class="{nm}w"><g class="{nm}h">'
                f'<g class="{nm}f">{limbs()}</g>{"".join(cells)}<g class="{nm}f">{"".join(face)}</g></g></g></g></g>')

    b.append(boss('p', BOSS_1, 8, red, '#c93a35', [(4, 5), (13, 5)], (4, 8, 12), 0, boom1, 4, [(1.2, 1.65), (5.2, 6.2)],
                  [(1.2, 0), (1.3, 0), (2.7, 0), (2.8, 1), (3.3, 1), (3.4, -1), (3.9, -1), (4, 1), (4.5, 1), (4.6, -1), (5.1, -1), (5.2, 1), (6.3, 1), (6.4, -1), (7, -1), (7.1, 1), (7.8, 0)],
                  [(4.6, -1), (6.9, 1), (7.6, -1), (8.2, 1)], False))
    b.append(boss('z', BOSS_2, 12, '#a371f7', '#7d4fd1', [(1, 4), (5, 5), (12, 5), (16, 4)], (3, 8, 14), rise2, boom2, 14.6, [(13.4, 14.1), (revert - .1, revert + .9)],
                  [(13.3, 0), (14.1, 0), (14.2, -1), (14.9, -1), (15.2, 1), (15.8, 1), (16, -1), (16.6, -1), (16.8, 1), (17.5, 0), (19.4, 0), (19.6, 1), (20.3, -1), (21, 1), (21.8, -1), (22.6, 0)],
                  smashes, True))

    # ---- the army
    b += [art for _, art in sorted((squad(i, q) for i, q in enumerate(squads)), key=lambda q: q[0])]

    # ---- laser, blasts, shout, health bars
    ex, ey = cx + 36, G + 6 - 10 * 8 + 4
    css.append(window('lz', P, beam0 - .1, beam1 + .1, .04))
    sweep = [f'M{ex} {ey - 5}L{x + 26} {G + 6}H{x - 26}L{ex} {ey + 5}Z' for x in (560, 890)]
    b.append(f'<g class="mv"><g class="lz"><path fill="{gold}"><animate attributeName="d" dur="{P}s" repeatCount="indefinite" '
             f'values="{sweep[0]};{sweep[0]};{sweep[1]};{sweep[1]}" keyTimes="0;{beam0 / P:.4f};{beam1 / P:.4f};1"/></path></g></g>')
    for name, t, col in (('bl1', boom1, white), ('bl2', revert, gold), ('bl3', boom2, white)):
        anim(name, [(t - .01, 'transform:scale(0);opacity:0'), (t, 'transform:scale(.2);opacity:1'), (t + .7, 'transform:scale(1);opacity:0')],
             f'.{name}{{transform-origin:0 0;animation-timing-function:ease-out}}')
        b.append(f'<g class="mv" transform="translate({cx} {G - 60})"><circle r="420" fill="none" stroke="{col}" stroke-width="26" class="{name}"/></g>')

    text, tp = 'SWARM IT!!', 14
    word = ['.'.join(PIXEL_FONT[c][r] for c in text) for r in range(7)]
    d = pixels(word, tp, -len(word[0]) * tp / 2, -3.5 * tp)
    anim('yell', [(1.7, 'transform:scale(3);opacity:0'), (1.85, 'transform:scale(1);opacity:1')]
         + [(1.9 + j * .05, f'transform:translate({(-4, 4)[j % 2] * (1 - j / 10):.1f}px,{(3, -3)[j % 2] * (1 - j / 10):.1f}px);opacity:1') for j in range(10)]
         + [(2.8, 'transform:none;opacity:1'), (2.9, 'transform:none;opacity:0')], '.yell{transform-origin:0 0}')
    b.append(f'<g class="mv" transform="translate({cx} 82)"><g class="yell"><path d="{d}" fill="{ink}" stroke="{ink}" stroke-width="16"/>'
             f'<path d="{d}" fill="{red}" transform="translate(5 5)"/><path d="{d}" fill="{white}"/></g></g>')

    def bar(name, label, w, on, end, col, drain, hide='mv'):
        css.append(window(name, P, on, end))
        anim(f'{name}f', [(t, f'transform:scaleX({v})') for t, v in drain], f'.{name}f{{transform-box:fill-box;transform-origin:left}}')
        x = cx - w / 2
        return (f'<g class="{hide}"><g class="{name}"><text x="{x}" y="8" class="mono fg" font-size="13" font-weight="700">{label}</text>'
                f'<rect x="{x}" y="15" width="{w}" height="9" fill="{DARK["heat"][1]}"/><rect x="{x}" y="15" width="{w}" height="9" fill="{col}" class="{name}f"/></g></g>')

    b.append(bar('hp', 'LEGACY CODE', 360, .9, boom1 + .2, red, [(1, 0), (1.5, 1), (4, 1), (5.4, .82), (6.2, .8), (7, .6), (8, .35), (9, .12), (boom1, 0)], ''))
    b.append(bar('hq', 'LEGACY CODE: PHASE 2', 600, rise2 + .9, boom2 + .2, '#a371f7',
                 [(rise2 + .9, 0), (rise2 + 1.6, 1), (14.8, 1), (16, .6), (17, .25), (17.7, .04), (revert, .04), (revert + .5, 1), (20, 1), (21, .7), (22, .4), (23, .12), (boom2, 0)]))
    b.append(bar('hr', 'LEGACY CODE: PHASE 3 OF 47', WW, wake + 1, 29.6, red, [(wake + 1, 0), (wake + 1.6, 1)]))
    for name, t0, t1, y, col, fs, label in (('won', boom1 + .7, rise2, 96, 'gr', 26, 'LEGACY CODE DELETED'), ('won2', boom2 + .7, wake, 96, 'gr', 26, 'OK NOW IT IS DELETED'),
                                            ('rev', revert - .25, revert + 1.7, 48, 'fg', 20, '$ git revert HEAD')):
        css.append(window(name, P, t0, t1))
        b.append(f'<g class="mv"><text x="{cx}" y="{y}" text-anchor="middle" class="mono {col} {name}" font-size="{fs}" font-weight="700" stroke="{ink}" stroke-width="7" stroke-linejoin="round" paint-order="stroke">{label}</text></g>')

    quake = lambda t0, k, m: [(t0 + j * .05, f'transform:translate({(-k, k)[j % 2] * (1 - j / m):.1f}px,{(k, -k)[j // 2 % 2] * (1 - j / m):.1f}px)') for j in range(m)] + [(t0 + m * .05, 'transform:none')]
    cam = [(.1, 'transform:none')] + quake(.15, 2, 18)
    for t0, k, m in [(boom1, 7, 14), (rise2, 4, 24), (13.45, 3, 12), (revert, 8, 18), (boom2, 9, 18), (wake + .05, 3, 26)] + [(t, 4, 5) for t, _ in smashes]:
        cam += [(t0 - .02, 'transform:none')] + quake(t0, k, m)
    anim('cam', sorted(cam, key=lambda q: q[0]))
    return svg(H, f'<g class="cam">{"".join(b)}</g>', ''.join(css),
               f'Boss fight. SWARM IT!! {len(squads) * size:,} tiny agents storm a pixel monster called LEGACY CODE, survive its laser and bury it '
               'until it bursts. Phase 2: a bigger one swats them away and heals itself with git revert, but falls too. '
               'Then two gigantic eyes open: phase 3 of 47. Everybody runs.')


# ================================================================= main
def write(name, content):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')
    print(f'wrote {p.relative_to(ROOT)} ({len(content) / 1024:.1f} KB)')


def main():
    write('header.svg', build_header())
    write('stack.svg', build_stack())
    write('swarm.svg', build_swarm())
    for name, build in CARDS.items():
        write(f'card-{name}.svg', build())


if __name__ == '__main__':
    main()
