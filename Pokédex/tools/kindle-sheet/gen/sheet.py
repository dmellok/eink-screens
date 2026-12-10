"""Pokédex sheet renderer: HTML/CSS template rendered by Playwright Chromium.

Reconstructed from the Kanto kindle-pw sheets (1236x1648 authoring size).
usage: sheet.py --gen 2 --ids 152-251 --size kindle-pw --out out/kindle-pw
"""
import argparse, html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fetch import sprite as fetch_sprite, ROOT  # noqa: E402
import data as D  # noqa: E402

W, H = 1236, 1648
FONTS = os.path.join(ROOT, "fonts")

CSS = r"""
@font-face{font-family:PS2P;src:url('file://%(fonts)s/press_start_2p/400.woff2')}
@font-face{font-family:VT;src:url('file://%(fonts)s/vt323/400.woff2')}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1236px;height:1648px;background:#000;overflow:hidden}
body{position:relative;font-family:PS2P;color:#000;-webkit-font-smoothing:antialiased}
.ab{position:absolute}
.dev{left:22px;top:22px;width:1192px;height:1604px;background:#e8e8e8;border-radius:12px}
.lens{left:52px;top:44px;width:96px;height:96px;border:7px solid #000;border-radius:50%%;background:#fff}
.pupil{left:76px;top:68px;width:48px;height:48px;border-radius:50%%;background:#000}
.glint{left:82px;top:74px;width:16px;height:16px;border-radius:50%%;background:#fff}
.led{top:50px;width:18px;height:18px;border-radius:50%%;border:3px solid #000}
.led.on{background:#000}
.title{right:%(title_r)spx;top:%(title_t)spx;font-size:%(title_fs)spx;letter-spacing:%(title_ls)spx;line-height:1}
.main{position:absolute;left:48px;top:156px;width:1140px;height:1444px;display:flex;flex-direction:column}
.top{display:flex;gap:16px}
.left{width:612px;flex:none;display:flex;flex-direction:column}
.bezel{position:relative;height:526px;background:#777;border-radius:20px}
.screen{position:absolute;left:18px;top:18px;width:576px;height:460px;background:#fff;border-radius:10px;overflow:hidden}
.no{position:absolute;left:20px;top:%(no_t)spx;font-size:20px;line-height:1}
.gen{position:absolute;right:%(gen_r)spx;top:%(no_t)spx;font-size:20px;line-height:1}
.spr{position:absolute;left:118px;top:34px;width:340px;height:340px;image-rendering:pixelated;filter:grayscale(1) brightness(1.2)}
.nm{position:absolute;left:0;right:0;top:%(nm_t)spx;text-align:center;font-size:32px;letter-spacing:2px;line-height:1;white-space:nowrap}
.genus{position:absolute;left:0;right:0;top:%(genus_t)spx;text-align:center;font-family:VT;font-size:35px;line-height:1;white-space:nowrap}
.bdot{position:absolute;left:26.5px;top:490px;width:20px;height:20px;border-radius:50%%;background:#fff}
.dash{position:absolute;top:498px;width:46px;height:5px;background:#fff}
.badges{display:flex;justify-content:center;gap:12px;margin-top:14px}
.badge{height:40px;background:#000;color:#fff;border-radius:6px;font-size:17px;letter-spacing:2px;line-height:1;padding:0 20px 1px 20px;display:flex;align-items:center;white-space:nowrap}
.badges.tall .badge{height:43px;padding-bottom:4px}
/* types + LEGENDARY wider than the column (Kanto #145 Zapdos): the legendary badge takes what is left and
   breaks after the star, and the whole row grows to 60px, as in the original */
.badges.tall.wrapped .badge{height:60px;align-items:flex-start;padding-top:11px}
.badge.wrap{flex:1 1 0;min-width:0;display:block;position:relative;padding:0}
.badge.wrap .star{position:absolute;left:%(wst_l)spx;top:%(wst_t)spx;margin:0}
.badge.wrap .star svg{width:16.2px;height:15.1px}
.badge.wrap .bt{position:absolute;left:20px;top:%(wbt_t)spx}
.star{display:inline-block;width:19px;height:17px;position:relative;margin-right:19px}
.star svg{position:absolute;left:%(star_l)spx;top:%(star_t)spx}
.right{flex:1;display:flex;flex-direction:column;gap:14px;min-width:0}
.pan{background:#fff;border:5px solid #000;border-radius:14px;position:relative;min-width:0}
.ph{display:flex;justify-content:space-between;align-items:baseline;gap:%(ph_gap)spx}
.pt{font-size:%(pt_fs)spx;letter-spacing:%(pt_ls)spx;line-height:1;white-space:nowrap}
.pr{font-size:15px;letter-spacing:2px;line-height:1;text-align:left}
.stats{flex:1;padding:%(st_pt)spx 16px %(st_pb)spx 16px;display:flex;flex-direction:column}
.srows{flex:1;display:flex;flex-direction:column;justify-content:space-between;margin-top:%(srows_mt)spx}
.srow{display:flex;align-items:center;height:17px}
.sl{width:%(sl_w)spx;font-size:14px;line-height:1;white-space:nowrap;position:relative;top:-1px}
.bar{display:flex;gap:4px;width:%(bar_w)spx;height:17px}
.cell{flex:1;border:2px solid #000}
.cell.f{background:#000}
.sv{flex:1;text-align:right;font-size:19px;line-height:1}
.breed{padding:%(br_pt)spx 16px %(br_pb)spx 16px}
.bboxes{display:flex;gap:12px;margin-top:%(bb_mt)spx}
.bbox{flex:1;border:5px solid #000;border-radius:14px;padding:%(bb_pad)s;text-align:center;min-width:0}
.lbl{font-size:13px;letter-spacing:1px;line-height:1;white-space:nowrap}
.bv{font-family:VT;font-size:35px;line-height:1;margin-top:%(bv_mt)spx;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.egg{font-family:VT;font-size:25px;line-height:%(egg_lh)spx;margin-top:%(egg_mt)spx;overflow:hidden;text-overflow:ellipsis}
.info{display:flex;gap:12px;margin-top:16px;height:87px;flex:none}
.ibox{flex:1;background:#fff;border:5px solid #000;border-radius:14px;text-align:center;padding:%(ib_pad)s;min-width:0}
.iv{font-family:VT;font-size:35px;line-height:1;margin-top:%(iv_mt)spx;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.row2{display:flex;gap:16px;margin-top:16px;flex:none}
.evo{flex:1 1 auto;padding:%(ev_pt)spx %(ev_px)spx %(ev_pb)spx %(ev_px)spx;min-width:0}
.learn{flex:0 0 auto;min-width:466px;padding:%(ln_pt)spx 16px %(ln_pb)spx 16px}
.chain{display:flex;align-items:flex-start;margin-top:%(ch_mt)spx}
.stage{flex:1;display:flex;flex-direction:column;gap:%(stg_gap)spx;align-items:stretch;min-width:0}
.stage.multi .node img{width:%(multi_img)spx;height:%(multi_img)spx}
.node{display:flex;flex-direction:column;align-items:center}
.node img{width:108px;height:108px;image-rendering:pixelated;filter:grayscale(1) brightness(1.2)}
.en{font-size:12px;letter-spacing:1px;line-height:1;margin-top:%(en_mt)spx;white-space:nowrap}
.en.cur{padding:%(pill_pad)s}
.en.cur{background:#000;color:#fff;border-radius:4px}
.ec{font-family:VT;font-size:20px;line-height:1;margin-top:%(ec_mt)spx;white-space:nowrap}
.arrow{flex:none;width:%(arr_w)spx;display:flex;justify-content:center;align-self:center;margin-bottom:%(arr_mb)spx;height:17px}
.noevo{font-family:VT;font-size:20px;line-height:1;margin-top:%(ne_mt)spx}
.moves{display:flex;gap:%(mv_cg)spx;margin-top:%(mv_mt)spx}
.mcol{flex:1;min-width:0;display:grid;grid-template-columns:%(mv_cols)s;column-gap:%(mv_cg)spx;row-gap:%(mv_rg)spx;align-content:start;align-items:baseline}
.ml{font-family:VT;font-size:22px;line-height:22px;white-space:nowrap}
.mn{font-size:11px;letter-spacing:1.5px;line-height:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.row3{display:flex;gap:16px;margin-top:16px;flex:1;min-height:0}
.dexp{width:658px;flex:none;padding:%(dx_pt)spx 17px %(dx_pb)spx 17px;display:flex;flex-direction:column}
.dext{flex:1;display:flex;align-items:center;font-family:VT;font-size:45px;line-height:%(dx_lh)s;overflow:hidden;margin-top:%(dx_mt)spx}
.match{flex:1;padding:%(mt_pt)spx 16px 16px 16px;overflow:hidden}
.sec{font-size:13px;letter-spacing:1px;line-height:1;margin-top:%(sec_mt)spx}
.ph+.sec{margin-top:%(sec1_mt)spx}
.chips{display:flex;flex-wrap:wrap;gap:%(chip_gap)spx;margin-top:%(chips_mt)spx}
.chip{height:%(chip_h)spx;border:3px solid #000;border-radius:6px;padding:0 %(chip_px)spx;display:flex;align-items:center;white-space:nowrap}
.chip.w{background:#000;color:#fff}
.ct{font-size:12px;letter-spacing:1px;line-height:1}
.cm{font-family:VT;font-size:16px;line-height:1;margin-left:%(cm_ml)spx}
.none{font-family:VT;font-size:22px;line-height:1;margin-top:%(none_mt)spx}
.foot{display:flex;justify-content:space-between;align-items:center;height:16px;margin-top:16px;flex:none}
.fl{font-size:13px;letter-spacing:1px;line-height:1;white-space:nowrap;padding-left:%(fl_pl)spx;position:relative;top:1px}
.fr{font-size:14px;letter-spacing:1px;line-height:1;white-space:nowrap;display:flex;align-items:center;padding-right:3px}
.fdot{width:13px;height:13px;border-radius:50%%;background:#000;margin-right:%(fdot_mr)spx;position:relative;top:%(fdot_t)spx}
"""

P = dict(title_r=52, title_t=74, title_fs=34, title_ls=2, no_t=16, gen_r=20, nm_t=372, genus_t=408, star_l=0, star_t=3, wst_l=20, wst_t=11, wbt_t=34,
         ph_gap=8, st_pt=13, st_pb=16, srows_mt=14, sl_w=120, bar_w=283,
         br_pt=13, br_pb=15, bb_mt=13, bb_pad="11px 6px 11px 6px", bv_mt=7, egg_lh=28, egg_mt=7,
         ib_pad="11px 4px 0 4px", iv_mt=7,
         ev_pt=13, ev_px=16, ev_pb=17, ln_pt=13, ln_pb=16, ch_mt=13, stg_gap=10, en_mt=3, pill_pad="4px 6px 3px 6px",
         ec_mt=2, arr_w=39, arr_mb=26, ne_mt=13, multi_img=74, pt_fs=19, pt_ls=1, dx_lh=1.21, dx_mt=10,
         mv_cols="48px minmax(0,1fr)", mv_cg=22, mv_rg=9, mv_mt=12, ml_lh=22,
         dx_pt=13, dx_pb=11, mt_pt=13, sec1_mt=13, sec_mt=14, chip_gap=7, chips_mt=8, chip_h=37, chip_px=10, cm_ml=6,
         none_mt=8, fl_pl=4, fdot_mr=16, fdot_t=1.5)

STAR_SVG = ('<svg width="15" height="14" viewBox="0 0 15 14"><polygon fill="#fff" '
            'points="7.5,0 9.3,5.2 15,5.3 10.4,8.6 12.1,14 7.5,10.8 2.9,14 4.6,8.6 0,5.3 5.7,5.2"/></svg>')

ARROW_SVG = '<svg width="14" height="17" viewBox="0 0 14 17"><polygon points="0,0 14,8.5 0,17" fill="#000"/></svg>'


def esc(s):
    return html.escape(s, quote=True)


def sprite_url(rel):
    f = fetch_sprite(rel)
    return "file://" + f if f else ""


def build_html(e, p=None):
    p = dict(P, **(p or {}))
    css = CSS % dict(p, fonts=FONTS)
    o = []
    o.append('<div class="ab dev"></div>')
    o.append('<div class="ab lens"></div><div class="ab pupil"></div><div class="ab glint"></div>')
    for i, x in enumerate((168.5, 198.5, 228.5)):
        o.append('<div class="ab led%s" style="left:%spx"></div>' % (" on" if i == 0 else "", x))
    o.append('<div class="ab title">POKéDEX</div>')
    o.append('<div class="main">')
    # ---------------- top section
    o.append('<div class="top"><div class="left"><div class="bezel"><div class="screen">')
    o.append('<div class="no">No.%03d</div><div class="gen">GEN %s</div>' % (e["id"], e["gen_roman"]))
    o.append('<img class="spr" src="%s">' % sprite_url(e["sprite"]))
    o.append('<div class="nm chk">%s</div><div class="genus chk">%s</div>' % (esc(e["name"]), esc(e["genus"])))
    o.append('</div><div class="bdot"></div>')
    for x in (381, 434, 487, 540):
        o.append('<div class="dash" style="left:%dpx"></div>' % x)
    o.append('</div>')
    # badge width = 19px a character (17px + 2px spacing) + 2 x 20px padding; the star adds 19 + 19
    widths = [19 * len(t) + 40 for t in e["types"]] + ([19 * 9 + 40 + 38] if e["legendary"] else [])
    wrapped = e["legendary"] and sum(widths) + 12 * (len(widths) - 1) > 612
    o.append('<div class="badges%s%s">' % (" tall" if e["legendary"] else "", " wrapped" if wrapped else ""))
    for t in e["types"]:
        o.append('<div class="badge">%s</div>' % t.upper())
    if e["legendary"]:
        o.append('<div class="badge%s"><span class="star">%s</span><span class="bt">LEGENDARY</span></div>' % (" wrap" if wrapped else "", STAR_SVG))
    o.append('</div></div>')
    o.append('<div class="right">')
    o.append('<div class="pan stats"><div class="ph"><div class="pt">BASE STATS</div><div class="pr">TOTAL %d</div></div><div class="srows">' % e["total"])
    for lbl, v in e["stats"]:
        n = max(1, min(15, int(round(v / 11.25))))
        cells = "".join('<div class="cell%s"></div>' % (" f" if i < n else "") for i in range(15))
        o.append('<div class="srow"><div class="sl">%s</div><div class="bar">%s</div><div class="sv">%d</div></div>' % (lbl, cells, v))
    o.append('</div></div>')
    o.append('<div class="pan breed"><div class="ph"><div class="pt">BREEDING</div><div class="pr chk-wrap">EV %s</div></div>' % esc(e["ev"]))
    o.append('<div class="bboxes"><div class="bbox"><div class="lbl">EGG GROUP</div><div class="egg chk">%s</div></div>' % esc(e["egg"]))
    o.append('<div class="bbox"><div class="lbl">HATCH</div><div class="bv chk">%s</div></div>' % esc(e["hatch"]))
    o.append('<div class="bbox"><div class="lbl">GENDER</div><div class="bv chk">%s</div></div></div></div>' % esc(e["gender"]))
    o.append('</div></div>')
    # ---------------- info row
    o.append('<div class="info">')
    for lbl, key in (("HT", "ht"), ("WT", "wt"), ("EXP", "exp"), ("CATCH", "catch"), ("HABITAT", "habitat"), ("GROWTH", "growth"), ("FRIENDSHIP", "friendship")):
        o.append('<div class="ibox"><div class="lbl">%s</div><div class="iv chk">%s</div></div>' % (lbl, esc(e[key])))
    o.append('</div>')
    # ---------------- evolution + learnset
    o.append('<div class="row2"><div class="pan evo"><div class="pt">EVOLUTION</div>')
    if not e["evolution"]:
        o.append('<div class="noevo">This Pokémon does not evolve.</div>')
    else:
        o.append('<div class="chain">')
        for si, stage in enumerate(e["evolution"]):
            if si:
                o.append('<div class="arrow">%s</div>' % ARROW_SVG)
            o.append('<div class="stage%s">' % (" multi" if len(stage) > 1 else ""))
            for nd in stage:
                o.append('<div class="node"><img src="%s"><div class="en%s chk">%s</div>%s</div>' % (
                    sprite_url("pokemon/%d.png" % nd["id"]), " cur" if nd["current"] else "",
                    esc(D.display_name(nd["name"])),
                    '<div class="ec chk">%s</div>' % esc(nd["cond"]) if nd["cond"] else ""))
            o.append('</div>')
        o.append('</div>')
    o.append('</div>')
    o.append('<div class="pan learn"><div class="ph"><div class="pt">LEARNSET</div><div class="pr">%s</div></div>' % esc(e["learn_label"]))
    mv = e["learn"]
    rows = max(1, (len(mv) + 1) // 2)
    o.append('<div class="moves">')
    for col in (mv[:rows], mv[rows:]):
        o.append('<div class="mcol">')
        for lv, name in col:
            o.append('<div class="ml">%s</div><div class="mn">%s</div>' % (esc(lv), esc(name)))
        o.append('</div>')
    o.append('</div>')
    o.append('</div></div>')
    # ---------------- dex + matchup
    o.append('<div class="row3"><div class="pan dexp"><div class="pt">DEX ENTRY</div><div class="dext chk-v"><div>%s</div></div></div>' % esc(e["dex"]))
    o.append('<div class="pan match"><div class="ph"><div class="pt">MATCHUP</div><div class="pr">%s</div></div>' % "/".join(t.upper() for t in e["mt_types"]))
    for title, items, cls in (("WEAK TO", e["weak"], "w"), ("RESISTS", e["resist"], "r"), ("IMMUNE", e["immune"], "i")):
        if cls == "i" and not items:
            continue
        o.append('<div class="sec">%s</div>' % title)
        if items:
            o.append('<div class="chips">' + "".join('<div class="chip %s"><span class="ct">%s</span><span class="cm">%s</span></div>' % (cls, t.upper(), D.mult_label(m)) for t, m in items) + '</div>')
        else:
            o.append('<div class="none">none</div>')
    o.append('</div></div>')
    # ---------------- footer
    o.append('<div class="foot"><div class="fl chk">ABILITY: %s</div><div class="fr"><span class="fdot"></span>RANDOM ENCOUNTER</div></div>' % esc(e["ability"]))
    o.append('</div>')
    body = "\n".join(o)
    # learnset grid: rebuild properly (level+name pairs, column-major)
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><style>%s</style></head><body>%s</body></html>" % (css, body)


# Overflow / clipping detection, evaluated in the page after layout.
CHECK_JS = r"""() => {
  const out = [];
  const name = el => (el.className || el.tagName) + ':' + (el.textContent || '').trim().slice(0, 40);
  // text that is cut off by its own box (ellipsis or hidden overflow)
  for (const el of document.querySelectorAll('.chk, .mn, .egg, .iv, .bv')) {
    // move names, habitat and egg group are cut with an ellipsis in the Kanto originals too (SAND ATTA..., WATERS E..., INDETERMINA...)
    const kind = el.classList.contains('mn') ? 'truncated-move' : (el.classList.contains('iv') || el.classList.contains('egg')) ? 'ellipsis' : 'truncated';
    if (el.scrollWidth > el.clientWidth + 0.5) out.push({kind: kind, el: name(el), sw: el.scrollWidth, cw: el.clientWidth});
  }
  // text whose glyph box sticks out of its panel/box border
  for (const el of document.querySelectorAll('.lbl, .pt, .pr, .en, .ec, .ct, .cm, .sl, .sv, .fl, .fr, .nm, .genus, .no, .gen, .noevo, .none, .badge')) {
    const box = el.closest('.ibox, .bbox, .pan, .screen, .foot, .badges, .main');
    if (!box) continue;
    const r = el.getBoundingClientRect(), b = box.getBoundingClientRect();
    const range = document.createRange(); range.selectNodeContents(el);
    const t = range.getBoundingClientRect();
    const ls = parseFloat(getComputedStyle(el).letterSpacing) || 0;  // trailing letter-spacing is not ink
    const bw = parseFloat(getComputedStyle(box).borderLeftWidth) || 0;
    if (t.width && (t.left < b.left + bw - 0.5 || t.right - ls > b.right - bw + 0.5 || t.top < b.top + bw - 0.5 || t.bottom > b.bottom - bw + 0.5))
      out.push({kind: 'outside-box', el: name(el), text: [t.left, t.top, t.right, t.bottom].map(Math.round), box: [b.left, b.top, b.right, b.bottom].map(Math.round)});
  }
  // panels whose content overflows them vertically/horizontally
  for (const el of document.querySelectorAll('.pan, .ibox, .bbox, .dext, .chain, .moves, .chips')) {
    if (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1)
      out.push({kind: 'overflow', el: name(el), sh: el.scrollHeight, ch: el.clientHeight, sw: el.scrollWidth, cw: el.clientWidth});
  }
  // dex text block must fit inside its area
  const dx = document.querySelector('.dext'), dt = dx && dx.firstElementChild;
  if (dt) { const a = dx.getBoundingClientRect(), c = dt.getBoundingClientRect(); if (c.top < a.top - 0.5 || c.bottom > a.bottom + 0.5) out.push({kind: 'dex-clipped', h: c.height, avail: a.height}); }
  // empty panels
  for (const sel of ['.stats .srows', '.bboxes', '.info', '.evo', '.moves', '.dext', '.match']) {
    const el = document.querySelector(sel);
    if (!el || !(el.textContent || '').trim() && !el.querySelector('img')) out.push({kind: 'empty', el: sel});
  }
  if (document.querySelectorAll('.moves .mn').length === 0) out.push({kind: 'empty', el: 'learnset'});
  for (const img of document.images) if (!img.naturalWidth) out.push({kind: 'missing-image', src: img.src});
  return out;
}"""

# Cut-offs the Kanto originals show as well; reported, not counted as problems.
AS_KANTO = ("truncated-move", "ellipsis")

SIZES = {
    "kindle-pw": (1236, 1648),
    "kindle-oasis-pw12": (1264, 1680),
    "kindle-pw2": (758, 1024),
}


def parse_ids(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", type=int, default=2)
    ap.add_argument("--ids", default="152-251")
    ap.add_argument("--size", default="kindle-pw", choices=sorted(SIZES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--report", default=None)
    a = ap.parse_args()
    from render import Renderer
    import scale
    r = Renderer()
    report = {}
    os.makedirs(a.out, exist_ok=True)
    for pid in parse_ids(a.ids):
        e = D.build(pid, a.gen)
        page = build_html(e)
        fn = os.path.join(a.out, "%03d-%s.png" % (pid, e["slug"]))
        if a.size == "kindle-pw":
            im, rep = r.render(page, W, H, out=fn, check_js=CHECK_JS)
        else:
            im, rep = scale.render_scaled(r, page, SIZES[a.size], fn, CHECK_JS)
        issues = [x for x in rep if x["kind"] not in AS_KANTO]
        notes = ["%s %s" % (x["kind"], x["el"].split(":", 1)[1]) for x in rep if x["kind"] in AS_KANTO]
        report["%03d-%s" % (pid, e["slug"])] = rep
        print("%03d %-12s %s%s" % (pid, e["slug"], "OK" if not issues else "PROBLEM " + json.dumps(issues)[:300],
                                   ("   (as in Kanto: %s)" % "; ".join(notes)) if notes else ""), flush=True)
    r.close()
    if a.report:
        with open(a.report, "w") as f:
            json.dump(report, f, indent=1)


if __name__ == "__main__":
    main()
