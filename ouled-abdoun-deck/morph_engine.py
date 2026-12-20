"""Scene-spec Morph engine (python-pptx + raw OOXML).

Every slide is a dict of '!!actor' -> props. Actors are created in one global stacking order, so z-order
never flips between slides. Actors missing on a neighbour slide get automatic ghosts (alpha 0 + offset,
or a custom g_in / g_out spec) so Morph never pops. Entrance animations, looping motion and autoplaying
video are written into <p:timing>.
"""
from __future__ import annotations

import copy
import math
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

import morph_kit

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"

BANDS = dict(bg=0, photo=5, scrim=8, map=10, image=30, card=40, cardtext=45, text=60, callout=70, chrome=90)


class Deck:
    def __init__(self, W=13.333, H=7.5, font="Calibri", bg=None):
        self.W, self.H, self.font, self.bg = W, H, font, bg
        self.reg: dict[str, tuple[int, int]] = {}
        self.scenes: list[dict] = []

    # ------------------------------------------------------------ scene building
    def scene(self, notes="", dur=None, morph=True):
        sc = dict(actors={}, notes=notes, dur=dur, morph=morph, anims=[], loops=[], videos=[])
        self.scenes.append(sc)
        return sc

    def put(self, sc, name, band, **p):
        name = name if name.startswith("!!") else "!!" + name
        if name not in self.reg:
            self.reg[name] = (BANDS[band], len(self.reg))
        p.setdefault("alpha", 1.0)
        sc["actors"][name] = p
        return name

    def anim(self, sc, name, delay=0, dur=450, kind="fade"):
        name = name if name.startswith("!!") else "!!" + name
        sc["anims"].append((name, delay, dur, kind))
        sc["actors"][name]["animated"] = True

    def box(self, sc, name, band, x, y, w, h, fill=None, kind="rect", **kw):
        return self.put(sc, name, band, kind=kind, x=x, y=y, w=w, h=h, fill=fill, **kw)

    def text(self, sc, name, x, y, w, h, runs, band="text", size=18, color="F3EFE7", bold=False, align="l",
             anchor="t", font=None, spacing=1.1, **kw):
        if isinstance(runs, str):
            runs = [[(runs, {})]]
        if anchor == "t":  # grow the box to fit its text (same heuristic as deck_qa: 0.5 em/char, 1.2 line)
            wpt = (w - 0.2) * 72
            tot = 0.0
            for para in runs:
                n = sum(len(t) for t, _ in para) or 1
                sz = next((o["size"] for _, o in para if "size" in o), size)
                tot += -(-n // max(1, int(wpt / (sz * 0.5)))) * sz * 1.2 + kw.get("space_after", 0)
            h = max(h, tot * 1.07 / 72 + 0.12)
        return self.put(sc, name, band, kind="text", x=x, y=y, w=w, h=h, runs=runs, size=size, color=color,
                        bold=bold, align=align, anchor=anchor, font=font or self.font, spacing=spacing, **kw)

    def poly(self, sc, name, band, pts, fill=None, line=None, lw=1.0, closed=True, **kw):
        return self.put(sc, name, band, kind="free", pts=[tuple(p) for p in pts], fill=fill, line=line, lw=lw,
                        closed=closed, **kw)

    def pic(self, sc, name, band, path, x, y, w=None, h=None, crop=None, **kw):
        """crop: target aspect (w/h) -> centre-crop ('cover'); or explicit (l, t, r, b) fractions."""
        iw, ih = Image.open(path).size
        if isinstance(crop, (int, float)):
            src = iw / ih
            if src > crop:
                c = (1 - crop / src) / 2
                crop = (c, 0, c, 0)
            else:
                c = (1 - src / crop) / 2
                crop = (0, c, 0, c)
        if crop:
            vis_w = iw * (1 - crop[0] - crop[2])
            vis_h = ih * (1 - crop[1] - crop[3])
        else:
            vis_w, vis_h = iw, ih
        if h is None:
            h = w * vis_h / vis_w
        if w is None:
            w = h * vis_w / vis_h
        return self.put(sc, name, band, kind="pic", path=str(path), x=x, y=y, w=w, h=h, crop=crop, **kw)

    def video(self, sc, name, band, path, poster, x, y, w, h, **kw):
        n = self.put(sc, name, band, kind="video", path=str(path), poster=str(poster), x=x, y=y, w=w, h=h, **kw)
        sc["videos"].append(n)
        return n

    # ------------------------------------------------------------ ghosts
    @staticmethod
    def ghost_props(p, mode):
        g = copy.deepcopy(p)
        spec = p.get("g_in" if mode == "in" else "g_out", {})
        g.pop("animated", None)
        g["alpha"] = spec.get("alpha", 0.0)
        dx = spec.get("dx", 0.0)
        dy = spec.get("dy", 0.3 if mode == "in" else -0.3)
        if g["kind"] == "free":
            pts = g["pts"]
            if spec.get("collapse") is not None:
                at = spec["collapse"]
                anchor = pts[0] if at == "start" else pts[-1]
                g["pts"] = [anchor] * len(pts)
                g["alpha"] = spec.get("alpha", 1.0)
            elif "zoom" in spec:
                (fx, fy), z = spec["zoom"]
                g["pts"] = [(fx + (x - fx) * z, fy + (y - fy) * z) for x, y in pts]
            else:
                g["pts"] = [(x + dx, y + dy) for x, y in pts]
            return g
        if "to" in spec:  # explicit ghost rectangle (e.g. emerge from a point)
            g["x"], g["y"], g["w"], g["h"] = spec["to"]
            if g["kind"] == "text":
                g["size"] = spec.get("size", g["size"])
            return g
        if "zoom" in spec:
            (fx, fy), z = spec["zoom"]
            cx, cy = g["x"] + g["w"] / 2, g["y"] + g["h"] / 2
            g["w"], g["h"] = g["w"] * z, g["h"] * z
            g["x"], g["y"] = fx + (cx - fx) * z - g["w"] / 2, fy + (cy - fy) * z - g["h"] / 2
        s = spec.get("scale", 1.0)
        if s != 1.0:
            cx, cy = g["x"] + g["w"] / 2, g["y"] + g["h"] / 2
            g["w"], g["h"] = g["w"] * s, g["h"] * s
            g["x"], g["y"] = cx - g["w"] / 2, cy - g["h"] / 2
        if "w" in spec:
            g["w"] = spec["w"]
        g["x"] += dx
        g["y"] += dy
        return g

    def make_ghosts(self):
        orig = [set(sc["actors"]) for sc in self.scenes]
        for i in range(1, len(self.scenes)):
            prev, cur = self.scenes[i - 1], self.scenes[i]
            for n in orig[i] - orig[i - 1]:
                p = cur["actors"][n]
                if p.get("animated") or p["kind"] == "video":
                    continue
                prev["actors"].setdefault(n, self.ghost_props(p, "in"))
            for n in orig[i - 1] - orig[i]:
                p = prev["actors"][n]
                if p["kind"] == "video":
                    continue
                cur["actors"].setdefault(n, self.ghost_props(p, "out"))

    # ------------------------------------------------------------ OOXML writers
    @staticmethod
    def E(tag, **attrs):
        el = etree.Element(qn(tag))
        for k, v in attrs.items():
            el.set(k, str(v))
        return el

    def srgb(self, hexc, alpha=1.0):
        c = self.E("a:srgbClr", val=hexc)
        if alpha < 0.999:
            c.append(self.E("a:alpha", val=int(max(0.0, alpha) * 100000)))
        return c

    def set_fill(self, spPr, p):
        E, a = self.E, p["alpha"]
        for tag in ("a:solidFill", "a:gradFill", "a:noFill", "a:ln"):
            for el in spPr.findall(qn(tag)):
                spPr.remove(el)
        grad = p.get("grad")
        if grad:
            # grad = ("lin", angle_deg, [(pos 0..1, hex, alpha), ...])  or ("rad", [(pos, hex, alpha)...])
            gf = E("a:gradFill", rotWithShape="1")
            gs = E("a:gsLst")
            stops = grad[2] if grad[0] == "lin" else grad[1]
            for pos, col, al in stops:
                g = E("a:gs", pos=int(pos * 100000))
                g.append(self.srgb(col, al * a))
                gs.append(g)
            gf.append(gs)
            if grad[0] == "lin":
                gf.append(E("a:lin", ang=int(grad[1] * 60000), scaled="0"))
            else:
                path = E("a:path", path="circle")
                path.append(E("a:fillToRect", l=50000, t=50000, r=50000, b=50000))
                gf.append(path)
            fill = gf
        elif p.get("fill"):
            fill = E("a:solidFill")
            fill.append(self.srgb(p["fill"], a * p.get("fill_alpha", 1.0)))
        else:
            fill = E("a:noFill")
        geom = spPr.find(qn("a:prstGeom"))
        if geom is None:
            geom = spPr.find(qn("a:custGeom"))
        geom.addnext(fill)
        ln = E("a:ln", w=int(p.get("lw", 1.0) * 12700))
        if p.get("line"):
            sf = E("a:solidFill")
            sf.append(self.srgb(p["line"], a * p.get("line_alpha", 1.0)))
            ln.append(sf)
            if p.get("dash"):
                ln.append(E("a:prstDash", val=p["dash"]))
            ln.append(E("a:round"))
            if p.get("arrow"):
                ln.append(E("a:tailEnd", type="triangle", w="med", len="med"))
        else:
            ln.append(E("a:noFill"))
        fill.addnext(ln)
        last = ln
        if p.get("shadow"):
            eff = E("a:effectLst")
            sh = E("a:outerShdw", blurRad=381000, dist=101600, dir=5400000, algn="t", rotWithShape="0")
            sh.append(self.srgb("000000", 0.55 * a))
            eff.append(sh)
            last.addnext(eff)

    def write_text(self, shape, p):
        tf = shape.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[p["anchor"]]
        for i, para_runs in enumerate(p["runs"]):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[p["align"]]
            para.line_spacing = p["spacing"]
            if p.get("space_after"):
                para.space_after = Pt(p["space_after"])
            for txt, st in para_runs:
                r = para.add_run()
                r.text = txt
                f = r.font
                f.name = st.get("font", p["font"])
                f.size = Pt(st.get("size", p["size"]))
                f.bold = st.get("bold", p["bold"])
                f.italic = st.get("italic", False)
                rPr = r._r.get_or_add_rPr()
                if "spc" in st:
                    rPr.set("spc", str(st["spc"]))
                sf = self.E("a:solidFill")
                sf.append(self.srgb(st.get("color", p["color"]), p["alpha"]))
                rPr.insert(0, sf)

    @staticmethod
    def emu(v):
        return Emu(int(round(v * 914400)))

    def build_actor(self, slide, name, p):
        k, emu = p["kind"], self.emu
        if k in ("rect", "rrect", "ellipse"):
            st = {"rect": MSO_SHAPE.RECTANGLE, "rrect": MSO_SHAPE.ROUNDED_RECTANGLE, "ellipse": MSO_SHAPE.OVAL}[k]
            shp = slide.shapes.add_shape(st, emu(p["x"]), emu(p["y"]), emu(max(p["w"], 0.01)), emu(max(p["h"], 0.01)))
            if k == "rrect":
                shp.adjustments[0] = p.get("radius", 0.1)
            self.set_fill(shp._element.spPr, p)
        elif k == "text":
            shp = slide.shapes.add_textbox(emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
            self.write_text(shp, p)
        elif k == "free":
            pts = [(int(x * 914400), int(y * 914400)) for x, y in p["pts"]]
            if len(set(pts)) == 1:
                pts = [(pts[0][0] + i * 300, pts[0][1] + i * 200) for i in range(len(pts))]
            fb = slide.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
            fb.add_line_segments(pts[1:], close=p["closed"])
            shp = fb.convert_to_shape()
            self.set_fill(shp._element.spPr, p)
        elif k == "pic":
            shp = slide.shapes.add_picture(p["path"], emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
            if p.get("crop"):
                shp.crop_left, shp.crop_top, shp.crop_right, shp.crop_bottom = p["crop"]
            amt = p.get("pic_alpha", 1.0) * p["alpha"]
            if amt < 0.999:
                blip = shp._element.find(".//" + qn("a:blip"))
                blip.append(self.E("a:alphaModFix", amt=int(amt * 100000)))
            if p.get("line"):
                spPr = shp._element.spPr
                ln = self.E("a:ln", w=int(p.get("lw", 1) * 12700))
                sf = self.E("a:solidFill"); sf.append(self.srgb(p["line"], p["alpha"]))
                ln.append(sf)
                spPr.append(ln)
            if p.get("shadow"):
                spPr = shp._element.spPr
                eff = self.E("a:effectLst")
                sh = self.E("a:outerShdw", blurRad=381000, dist=101600, dir=5400000, algn="t", rotWithShape="0")
                sh.append(self.srgb("000000", 0.6 * p["alpha"]))
                eff.append(sh)
                spPr.append(eff)
        elif k == "video":
            shp = slide.shapes.add_movie(p["path"], emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]),
                                         poster_frame_image=p["poster"], mime_type="video/mp4")
        else:
            raise ValueError(k)
        if p.get("rot"):
            shp.rotation = p["rot"]
        shp.name = name
        return shp

    # ------------------------------------------------------------ timing
    @staticmethod
    def _entr(cid, spid, delay, dur, kind):
        if kind == "rise":  # documentary lower-third style: fade in while settling upward, eased out
            return (
                f'<p:par><p:cTn id="{cid}" presetID="42" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" '
                f'nodeType="withEffect"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
                f'<p:set><p:cBhvr><p:cTn id="{cid + 1}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/>'
                f'</p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst>'
                f'<p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/>'
                f'</p:to></p:set><p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{cid + 2}" '
                f'dur="{dur}"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
                f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{cid + 3}" dur="{dur}" decel="100000" '
                f'fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_y'
                f'</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_y+0.025"/>'
                f'</p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst>'
                f'</p:anim></p:childTnLst></p:cTn></p:par>'
            )
        filt = {"fade": "fade", "wipe": "wipe(left)", "wipe_up": "wipe(down)", "wipe_down": "wipe(up)",
                "wipe_r": "wipe(right)"}[kind]
        sub = {"fade": "0", "wipe": "8", "wipe_up": "4", "wipe_down": "1", "wipe_r": "2"}[kind]
        preset = "10" if kind == "fade" else "22"
        return (
            f'<p:par><p:cTn id="{cid}" presetID="{preset}" presetClass="entr" presetSubtype="{sub}" '
            f'fill="hold" grpId="0" nodeType="withEffect"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>'
            f'<p:childTnLst><p:set><p:cBhvr><p:cTn id="{cid + 1}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/>'
            f'</p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst>'
            f'<p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to>'
            f'</p:set><p:animEffect transition="in" filter="{filt}"><p:cBhvr><p:cTn id="{cid + 2}" dur="{dur}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>'
        )

    @staticmethod
    def _float(cid, spid, period, amp, axis="y"):
        path = f"M 0 0 L 0 -{amp} E" if axis == "y" else f"M 0 0 L -{amp} 0 E"
        return (
            f'<p:par><p:cTn id="{cid}" presetID="0" presetClass="path" presetSubtype="0" repeatCount="indefinite" '
            f'autoRev="1" fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst><p:animMotion origin="layout" path="{path}" pathEditMode="relative" ptsTypes="AA">'
            f'<p:cBhvr><p:cTn id="{cid + 1}" dur="{period // 2}" accel="50000" decel="50000" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_x</p:attrName>'
            f'<p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion></p:childTnLst></p:cTn></p:par>'
        )

    @staticmethod
    def _kenburns(cid, spid, period, amp):
        z = int(round((1 + amp) * 100000))
        return (
            f'<p:par><p:cTn id="{cid}" presetID="6" presetClass="emph" presetSubtype="0" repeatCount="indefinite" '
            f'autoRev="1" fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst><p:animScale><p:cBhvr><p:cTn id="{cid + 1}" dur="{period // 2}" accel="50000" '
            f'decel="50000" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
            f'<p:by x="{z}" y="{z}"/></p:animScale></p:childTnLst></p:cTn></p:par>'
        )

    @staticmethod
    def _play(cid, spid):
        return (
            f'<p:par><p:cTn id="{cid}" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" '
            f'nodeType="withEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="{cid + 1}" dur="1" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par>'
        )

    def build_timing(self, slide, sc, by_name):
        sld = slide._element
        for old in sld.findall(qn("p:timing")):
            sld.remove(old)
        effects, cid, bld = [], 5, []
        for name in sc["videos"]:
            effects.append(self._play(cid, by_name[name].shape_id))
            cid += 2
        for name, delay, dur, kind in sc["anims"]:
            shp = by_name[name]
            effects.append(self._entr(cid, shp.shape_id, delay, dur, kind))
            cid += 4
            if shp._element.tag == qn("p:sp"):
                bld.append(f'<p:bldP spid="{shp.shape_id}" grpId="0" animBg="1"/>')
        for name, kind, period, amp in sc["loops"]:
            shp = by_name[name]
            if kind == "kenburns":
                effects.append(self._kenburns(cid, shp.shape_id, period, amp))
            elif kind in ("float", "drift"):
                effects.append(self._float(cid, shp.shape_id, period, amp, "y" if kind == "float" else "x"))
            else:
                effects.append(morph_kit._effect_xml(kind, shp.shape_id, period, 0, cid, amp))
            cid += 2
        if not effects:
            return
        xml = morph_kit._TIMING_TMPL.format(p=P_NS, effects="".join(effects))
        timing = etree.fromstring(xml)
        root_children = timing.find(f".//{{{P_NS}}}cTn[@nodeType='tmRoot']/{{{P_NS}}}childTnLst")
        for name in sc["videos"]:
            spid = by_name[name].shape_id
            v = etree.fromstring(
                f'<p:video xmlns:p="{P_NS}"><p:cMediaNode vol="0" mute="1"><p:cTn id="{cid}" repeatCount="indefinite" '
                f'fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cMediaNode></p:video>')
            cid += 1
            root_children.append(v)
        if bld:
            timing.append(etree.fromstring(f'<p:bldLst xmlns:p="{P_NS}">{"".join(bld)}</p:bldLst>'))
        anchor = None
        for el in sld:
            if el.tag in (qn("p:transition"), f"{{{MC_NS}}}AlternateContent"):
                anchor = el
        (anchor if anchor is not None else sld.find(qn("p:clrMapOvr"))).addnext(timing)

    # ------------------------------------------------------------ build
    def build(self, out, title="", lo=700, hi=1500):
        self.make_ghosts()
        prs = Presentation()
        prs.slide_width, prs.slide_height = Inches(self.W), Inches(self.H)
        blank = prs.slide_layouts[6]
        order = sorted(self.reg, key=lambda n: self.reg[n])
        for i, sc in enumerate(self.scenes):
            slide = prs.slides.add_slide(blank)
            if self.bg:
                slide.background.fill.solid()
                slide.background.fill.fore_color.rgb = RGBColor.from_string(sc.get("bg") or self.bg)
            by_name = {}
            for name in order:
                if name in sc["actors"]:
                    by_name[name] = self.build_actor(slide, name, sc["actors"][name])
            morph_kit.assert_unique_actors(slide)
            if i == 0:
                morph_kit.set_morph(slide, 1000)
            else:
                d, s_, r = morph_kit.max_actor_delta(prs, prs.slides[i - 1], slide)
                ms = sc["dur"] or morph_kit.morph_duration(d, s_, r, prs)
                morph_kit.set_morph(slide, max(lo, min(hi, ms)))
            self.build_timing(slide, sc, by_name)
            if sc["notes"]:
                slide.notes_slide.notes_text_frame.text = sc["notes"]
        prs.core_properties.title = title
        prs.core_properties.language = "fr-FR"
        prs.save(out)
        return prs
