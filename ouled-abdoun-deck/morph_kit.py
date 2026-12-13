"""morph_kit — shared python-pptx / OpenXML helpers for the ppt-* Morph skills.

Import from any skill:
    import sys, os
    sys.path.insert(0, os.path.expanduser("~/.claude/skills/ppt-3d-morph-continuity/scripts"))
    from morph_kit import *

Functions
    set_morph(slide, dur_ms=1000, option="byObject")  inject Morph transition (+ Fade fallback)
    name_actor(shape, actor)                            set Selection Pane name to "!!actor"
    duplicate_slide(prs, slide)                         deep-copy a slide (shapes + rels) to the end
    find_actor(slide, actor)                            get shape named "!!actor" (or None)
    ghost(shape, mode="offcanvas"|"transparent", prs=None)  turn a shape into an exit/entry ghost
    morph_duration(distance_emu, scale_delta=0, rot_delta_deg=0, prs=None)  recommended duration in ms
    add_ambient_loop(slide, shape, kind="spin"|"pulse", period_ms=...)  looping emphasis animation
"""
from __future__ import annotations

import copy
import math
import re

from lxml import etree
from pptx.oxml.ns import qn

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "p159": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
}

ACTOR_RE = re.compile(r"^!![a-z0-9]+(?:_[a-z0-9]+)*$")
MORPH_OPTIONS = {"byObject", "byWord", "byChar"}


# --------------------------------------------------------------------------- transitions
def _morph_xml(dur_ms: int, option: str) -> str:
    spd = "fast" if dur_ms <= 500 else "med" if dur_ms <= 750 else "slow"
    return (
        f'<mc:AlternateContent xmlns:mc="{NS["mc"]}" xmlns:p="{NS["p"]}">'
        f'<mc:Choice xmlns:p159="{NS["p159"]}" xmlns:p14="{NS["p14"]}" Requires="p159">'
        f'<p:transition spd="{spd}" p14:dur="{dur_ms}"><p159:morph option="{option}"/></p:transition>'
        f"</mc:Choice>"
        f'<mc:Fallback><p:transition spd="{spd}"><p:fade/></p:transition></mc:Fallback>'
        f"</mc:AlternateContent>"
    )


def clear_transition(slide) -> None:
    sld = slide._element
    for el in list(sld):
        if el.tag == qn("p:transition"):
            sld.remove(el)
        elif el.tag == f'{{{NS["mc"]}}}AlternateContent' and el.find(".//p:transition", NS) is not None:
            sld.remove(el)


def set_morph(slide, dur_ms: int = 1000, option: str = "byObject") -> None:
    """Morph INTO this slide. CT_Slide order: cSld, clrMapOvr, transition, timing, extLst."""
    if option not in MORPH_OPTIONS:
        raise ValueError(f"option must be one of {MORPH_OPTIONS}")
    if not 200 <= dur_ms <= 3000:
        raise ValueError("dur_ms outside sane range 200–3000")
    clear_transition(slide)
    sld = slide._element
    node = etree.fromstring(_morph_xml(int(dur_ms), option))
    anchor = sld.find(qn("p:clrMapOvr"))
    if anchor is None:
        anchor = sld.find(qn("p:cSld"))
    anchor.addnext(node)


def has_morph(slide) -> bool:
    return slide._element.find(".//p159:morph", NS) is not None


# --------------------------------------------------------------------------- naming
def name_actor(shape, actor: str) -> str:
    """Selection Pane name -> '!!actor'. actor must be snake_case [a-z0-9_]."""
    name = actor if actor.startswith("!!") else f"!!{actor}"
    if not ACTOR_RE.match(name):
        raise ValueError(f"bad actor name {name!r}: use !!lower_snake_case")
    shape.name = name
    return name


def find_actor(slide, actor: str):
    name = actor if actor.startswith("!!") else f"!!{actor}"
    for shp in slide.shapes:
        if shp.name == name:
            return shp
    return None


def actor_names(slide) -> list[str]:
    return [s.name for s in slide.shapes if s.name.startswith("!!")]


def assert_unique_actors(slide) -> None:
    names = actor_names(slide)
    dupes = {n for n in names if names.count(n) > 1}
    if dupes:
        raise AssertionError(f"duplicate actor names on slide: {sorted(dupes)}")


# --------------------------------------------------------------------------- slides
def duplicate_slide(prs, slide):
    """Append a deep copy of `slide` (shapes, background, picture/media rels) and return it."""
    # NB: never touch new.shapes before cSld is swapped — python-pptx caches it.
    new = prs.slides.add_slide(slide.slide_layout)
    rid_map = {}
    for rid, rel in slide.part.rels.items():
        if "notesSlide" in rel.reltype or "slideLayout" in rel.reltype:
            continue
        if rel.is_external:
            rid_map[rid] = new.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else:
            rid_map[rid] = new.part.relate_to(rel.target_part, rel.reltype)
    # Mutate the existing cSld/spTree in place (python-pptx caches wrappers around them).
    src_csld = slide._element.find(qn("p:cSld"))
    dst_csld = new._element.find(qn("p:cSld"))
    src_tree, dst_tree = src_csld.find(qn("p:spTree")), dst_csld.find(qn("p:spTree"))
    for child in list(dst_tree):
        dst_tree.remove(child)
    for child in src_tree:
        dst_tree.append(copy.deepcopy(child))
    old_bg, src_bg = dst_csld.find(qn("p:bg")), src_csld.find(qn("p:bg"))
    if old_bg is not None:
        dst_csld.remove(old_bg)
    if src_bg is not None:
        dst_csld.insert(0, copy.deepcopy(src_bg))
    r_ns = "{%s}" % NS["r"]
    for el in dst_csld.iter():
        for attr, val in list(el.attrib.items()):
            if attr.startswith(r_ns) and val in rid_map:
                el.set(attr, rid_map[val])
    return new


# --------------------------------------------------------------------------- ghosts
def ghost(shape, mode: str = "offcanvas", prs=None, side: str = "right") -> None:
    """Exit/entry ghost. 'offcanvas' parks it fully outside the slide; 'transparent' sets alpha 0."""
    if mode == "offcanvas":
        if prs is None:
            raise ValueError("prs required for offcanvas ghosts")
        W, H = prs.slide_width, prs.slide_height
        pad = int(W * 0.02)
        if side == "right":
            shape.left = W + pad
        elif side == "left":
            shape.left = -shape.width - pad
        elif side == "top":
            shape.top = -shape.height - pad
        else:
            shape.top = H + pad
    elif mode == "transparent":
        for srgb in shape._element.iter(qn("a:srgbClr")):
            for a in srgb.findall(qn("a:alpha")):
                srgb.remove(a)
            etree.SubElement(srgb, qn("a:alpha")).set("val", "0")
        for schm in shape._element.iter(qn("a:schemeClr")):
            for a in schm.findall(qn("a:alpha")):
                schm.remove(a)
            etree.SubElement(schm, qn("a:alpha")).set("val", "0")
    else:
        raise ValueError("mode must be 'offcanvas' or 'transparent'")


# --------------------------------------------------------------------------- timing
def morph_duration(distance_emu: float, scale_delta: float = 0.0, rot_delta_deg: float = 0.0,
                   prs=None) -> int:
    """Duration (ms) from the largest move. distance as fraction of slide diagonal -> 600..1400 ms."""
    diag = math.hypot(prs.slide_width, prs.slide_height) if prs else math.hypot(12192000, 6858000)
    travel = distance_emu / diag
    effort = max(travel, abs(scale_delta) * 0.5, abs(rot_delta_deg) / 360.0)
    ms = 600 + 800 * min(effort / 0.8, 1.0)
    return int(round(ms / 50.0) * 50)


def max_actor_delta(prs, slide_a, slide_b):
    """Largest center travel (EMU), scale delta, and rotation delta among actors shared by two slides."""
    a = {s.name: s for s in slide_a.shapes if s.name.startswith("!!")}
    b = {s.name: s for s in slide_b.shapes if s.name.startswith("!!")}
    dist = scl = rot = 0.0
    for n in a.keys() & b.keys():
        sa, sb = a[n], b[n]
        ca = (sa.left + sa.width / 2, sa.top + sa.height / 2)
        cb = (sb.left + sb.width / 2, sb.top + sb.height / 2)
        dist = max(dist, math.dist(ca, cb))
        if sa.width:
            scl = max(scl, abs(sb.width / sa.width - 1))
        rot = max(rot, abs((getattr(sb, "rotation", 0) or 0) - (getattr(sa, "rotation", 0) or 0)))
    return dist, scl, rot


def auto_morph(prs, slide_index: int, option: str = "byObject") -> int:
    """Set Morph on slides[slide_index] with a duration derived from the actor deltas vs the previous slide."""
    prev, cur = prs.slides[slide_index - 1], prs.slides[slide_index]
    d, s, r = max_actor_delta(prs, prev, cur)
    ms = morph_duration(d, s, r, prs)
    set_morph(cur, ms, option)
    return ms


# --------------------------------------------------------------------------- ambient loops
_TIMING_TMPL = (
    '<p:timing xmlns:p="{p}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
    '<p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq">'
    '<p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
    '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
    '<p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
    "{effects}"
    "</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>"
    '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
    '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
    "</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>"
)


def _effect_xml(kind: str, spid: int, period_ms: int, delay_ms: int, cid: int, amplitude: float) -> str:
    if kind == "spin":
        head = (f'<p:par><p:cTn id="{cid}" presetID="8" presetClass="emph" presetSubtype="0" '
                f'repeatCount="indefinite" fill="hold" nodeType="withEffect">')
        body = (f'<p:animRot by="21600000"><p:cBhvr><p:cTn id="{cid + 1}" dur="{period_ms}" fill="hold"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>r</p:attrName>'
                f"</p:attrNameLst></p:cBhvr></p:animRot>")
    elif kind == "pulse":
        pct = int(round(100000 * (1 + amplitude)))
        head = (f'<p:par><p:cTn id="{cid}" presetID="6" presetClass="emph" presetSubtype="0" '
                f'repeatCount="indefinite" autoRev="1" fill="hold" nodeType="withEffect">')
        body = (f'<p:animScale><p:cBhvr><p:cTn id="{cid + 1}" dur="{period_ms // 2}" fill="hold"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr><p:by x="{pct}" y="{pct}"/></p:animScale>')
    else:
        raise ValueError("kind must be 'spin' or 'pulse'")
    return (head + f'<p:stCondLst><p:cond delay="{delay_ms}"/></p:stCondLst><p:childTnLst>'
            + body + "</p:childTnLst></p:cTn></p:par>")


def add_ambient_loops(slide, specs) -> None:
    """specs: list of dicts {shape, kind: 'spin'|'pulse', period_ms, delay_ms=0, amplitude=0.03}.
    Replaces the slide's <p:timing>. Loops start automatically after the transition."""
    effects, cid = [], 5
    for sp in specs:
        spid = sp["shape"].shape_id
        effects.append(_effect_xml(sp["kind"], spid, int(sp["period_ms"]), int(sp.get("delay_ms", 0)),
                                   cid, float(sp.get("amplitude", 0.03))))
        cid += 2
    sld = slide._element
    old = sld.find(qn("p:timing"))
    if old is not None:
        sld.remove(old)
    timing = etree.fromstring(_TIMING_TMPL.format(p=NS["p"], effects="".join(effects)))
    # timing must follow transition / its AlternateContent wrapper
    trans = None
    for el in sld:
        if el.tag == qn("p:transition") or (
                el.tag == f'{{{NS["mc"]}}}AlternateContent' and el.find(".//p:transition", NS) is not None):
            trans = el
    (trans if trans is not None else sld.find(qn("p:clrMapOvr"))).addnext(timing)


def add_ambient_loop(slide, shape, kind="spin", period_ms=None, amplitude=0.03) -> None:
    period_ms = period_ms or (20000 if kind == "spin" else 3000)
    add_ambient_loops(slide, [dict(shape=shape, kind=kind, period_ms=period_ms, amplitude=amplitude)])


__all__ = [n for n in dir() if not n.startswith("_") and n not in {"annotations", "copy", "math", "re", "etree", "qn"}]
