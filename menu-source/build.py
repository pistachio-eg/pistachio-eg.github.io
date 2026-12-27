# -*- coding: utf-8 -*-
import json, subprocess, re, sys, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import menu_data as D

BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = "google-chrome"
MM2PX = 3.7795275591
BODY_MM = 233.0
BODY_MM_PAGE = {"f": 233.0, "b": 262.5}
BODY_PX = BODY_MM*MM2PX
NCOL = 4

CSS_COMMON = r"""
@page { size: A4; margin: 0; }
* { margin:0; padding:0; box-sizing:border-box; }
html,body { background:#2C4C8C; }
body { font-family:"Noto Sans Arabic", sans-serif; -webkit-font-smoothing:antialiased; }
.page {
  width:210mm; height:297mm; position:relative; overflow:hidden;
  padding:3.5mm 5mm 0 5mm; display:flex; flex-direction:column;
  background: radial-gradient(125% 85% at 50% -10%, #3E62AE 0%, #35589E 34%, #2D4E92 68%, #26447F 100%);
  color:#FFFFFF;
}
.page.p2 { padding-top:9mm; }
.page:before{
  content:""; position:absolute; inset:0; pointer-events:none; opacity:.055;
  background-image:
    repeating-linear-gradient(45deg, #FFFFFF 0 .2mm, transparent .2mm 3.6mm),
    repeating-linear-gradient(-45deg, #FFFFFF 0 .2mm, transparent .2mm 3.6mm);
}
.head { position:relative; flex:0 0 auto; height:35mm; display:flex; flex-direction:column;
        align-items:center; justify-content:flex-end; gap:1.4mm; padding-bottom:1mm; }
.head img { height:30mm; display:block; }
.head .rule { width:100%; height:.25mm; background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent); }
.head .wm { display:flex; flex-direction:column; align-items:center; gap:.5mm; }
.head .wm-ar { font-family:"Noto Kufi Arabic", sans-serif; font-weight:700; font-size:29pt; color:#fff;
               line-height:1; letter-spacing:.3mm; }
.head .wm-en { font-size:10.5pt; letter-spacing:2.4mm; color:#EAF0FC; line-height:1; }
.head .wm-tag { font-size:8.4pt; color:#D3E0F8; letter-spacing:.5mm; line-height:1; }
.head .sub { font-size:6.6pt; letter-spacing:1.6mm; color:rgba(255,255,255,.72); padding-top:.2mm;
             font-family:"Noto Kufi Arabic", sans-serif; }
.body { position:relative; flex:1 1 auto; min-height:0; display:flex; flex-direction:row-reverse; gap:2mm; padding:.9mm 0 1.2mm; }
.col { width:48.5mm; flex:0 0 48.5mm; display:flex; flex-direction:column; gap:var(--cg,1.7mm); }
.card { background:#3A5CA8; border:.22mm solid rgba(255,255,255,.26); border-radius:1.8mm;
        overflow:hidden; font-size:7pt; }
.card .hd { background:linear-gradient(180deg, #1C3D84, #142F6B);
            color:#fff; font-family:"Noto Kufi Arabic", sans-serif; font-weight:700;
            font-size:9.7pt; text-align:center; padding:.75mm .8mm .55mm; line-height:1.12;
            border-bottom:.25mm solid rgba(168,196,107,.6); }
.card .rows { padding:var(--rp,.55mm) .9mm var(--rp,.7mm); display:flex; flex-direction:column; gap:var(--rg,.22mm); }
.row { display:grid; grid-template-columns:minmax(0,1fr) 8.6mm; align-items:center; gap:.6mm; line-height:1.06; }
.row.c3 { grid-template-columns:minmax(0,1fr) 6.6mm 6.6mm 6.6mm; gap:.55mm; }
.row.c2 { grid-template-columns:minmax(0,1fr) 9.2mm 9.2mm; gap:.5mm; }
.p.empty { background:none; border:none; }
.row.wide { grid-template-columns:minmax(0,1fr) 24mm; }
.row.wide .p { font-size:.8em; }
.row.flag { background:#FFE066; border:.35mm solid #D81B22; border-radius:.9mm; padding:.25mm .5mm; }
.row.flag .nm { color:#7A0F12; font-weight:700; }
.row.flag .p { background:#FFF8D8; border-color:#D81B22; color:#B3141B; }
.row.lbl { font-size:.73em; color:#C6D5F2; line-height:1; padding-bottom:.35mm; }
.row.lbl .p { background:none; border:none; color:#C6D5F2; font-weight:600; }
.nm { white-space:nowrap; overflow:hidden; color:#FFFFFF; font-weight:600; }
.p { direction:ltr; background:#E9F0FC; border:.18mm solid rgba(255,255,255,.45); border-radius:.9mm;
     color:#0A2668; font-weight:700; text-align:center; padding:.04mm 0 .1mm; font-size:.88em;
     font-variant-numeric:tabular-nums; white-space:nowrap; }

/* ---- flat list mode (page 1: no section headers) ---- */
.body.flat { flex-direction:column; gap:.7mm; }
.legend { font-size:6.2pt; color:rgba(255,255,255,.80); text-align:right; padding:0 .4mm;
          letter-spacing:.15mm; font-weight:600; }
.cols { display:flex; flex-direction:row-reverse; gap:2mm; flex:1 1 auto; min-height:0; }
.grp { font-size:7pt; }
.grp .rows { display:flex; flex-direction:column; gap:var(--rg,.16mm); padding:var(--rp,.3mm) 0; }
.grp + .grp { border-top:.16mm solid rgba(255,255,255,.12); margin-top:.32mm; padding-top:.32mm; }
.grp .row { grid-template-columns:minmax(0,1fr) 10.4mm; gap:.5mm; padding:.34mm .8mm;
            border-radius:.8mm; }
.grp .row:nth-child(even) { background:rgba(255,255,255,.055); }
.grp .row.c3 { grid-template-columns:minmax(0,1fr) 5.9mm 5.9mm 5.9mm; gap:.45mm; }
.grp .row.c2 { grid-template-columns:minmax(0,1fr) 8.3mm 8.3mm; gap:.45mm; }
.grp .p { font-size:.84em; padding:0 0 .1mm; border-radius:.7mm; }
.grp .row.lbl { padding:0 .8mm .35mm; }
.grp .row.lbl .p { font-size:.72em; }

.foot { position:relative; flex:0 0 auto; height:16mm; margin:0 -5mm; padding:1.2mm 5mm 1.4mm;
        display:flex; flex-direction:row; align-items:center; justify-content:space-between; gap:3mm;
        background:linear-gradient(180deg, #1B3B7E, #12295E);
        border-top:.25mm solid rgba(255,255,255,.28); }
.foot .qr { height:14mm; display:block; border-radius:.8mm; }
.foot .addr { flex:1; display:flex; flex-direction:column; gap:.7mm; align-items:center; }
.foot .addr div { font-size:5.9pt; color:#DCE6FA; line-height:1.1; white-space:nowrap; }
.foot .tel { display:flex; flex-direction:column; gap:.8mm; align-items:flex-start; }
.foot .tel div { font-size:7pt; font-weight:700; color:#fff; letter-spacing:.2mm;
                 font-variant-numeric:tabular-nums; direction:ltr; }
"""

MEASURE_JS = r"""
<script>
async function run(){
  await document.fonts.ready;
  const cards=[...document.querySelectorAll('.card,.grp')];
  const res=[];
  for(const c of cards){
    let fs=Math.min(parseFloat(c.dataset.base), parseFloat(c.dataset.cap||11.5));
    if(c.classList.contains('grp')){
      c.style.fontSize=fs.toFixed(2)+'pt';
      for(const n of c.querySelectorAll('.nm')){
        let s=fs;
        while(s>8.6 && n.scrollWidth>n.clientWidth+0.6){ s-=0.2; n.style.fontSize=s.toFixed(2)+'pt'; }
      }
      const ov=[...c.querySelectorAll('.nm')].filter(n=>n.scrollWidth>n.clientWidth+0.6).map(n=>n.textContent);
      res.push({id:c.dataset.id, fs:fs, h:c.getBoundingClientRect().height,
                rows:c.querySelectorAll('.row').length, over:ov});
      continue;
    }
    for(; fs>=5.3; fs-=0.1){
      c.style.fontSize=fs.toFixed(2)+'pt';
      let ok=true;
      for(const n of c.querySelectorAll('.nm')){
        if(n.scrollWidth>n.clientWidth+0.6){ ok=false; break; }
      }
      if(ok) for(const q of c.querySelectorAll('.p')){
        if(q.scrollWidth>q.clientWidth+0.6){ ok=false; break; }
      }
      if(ok) break;
    }
    let over=[];
    for(const n of c.querySelectorAll('.nm')){ if(n.scrollWidth>n.clientWidth+0.6) over.push(n.textContent); }
    for(const q of c.querySelectorAll('.p')){ if(q.scrollWidth>q.clientWidth+0.6) over.push('$'+q.textContent); }
    res.push({id:c.dataset.id, fs:+fs.toFixed(2), h:c.getBoundingClientRect().height,
              rows:c.querySelectorAll('.row').length, over:over});
  }
  const pre=document.createElement('pre'); pre.id='out'; pre.textContent=JSON.stringify(res);
  document.body.appendChild(pre);
}
run();
</script>
"""

def card_html(sec, cid="", fs=None, flat=False):
    cls = ("grp" if flat else "card") + (" small" if sec.get("small") and not flat else "")
    attr = f' data-id="{cid}"' if cid else ""
    if fs: attr += f' style="font-size:{fs:.2f}pt"' 
    out = [f'<div class="{cls}"{attr}>']
    if flat:
        out.append('<div class="rows">')
    else:
        out.append(f'<div class="hd">{html.escape(sec["t"])}</div><div class="rows">')
    cols = sec.get("cols")
    if cols and (not flat or len(cols)==2):
        cls2 = "c2" if len(cols)==2 else "c3"
        out.append(f'<div class="row {cls2} lbl"><div class="nm"></div>' +
                   "".join(f'<div class="p">{html.escape(c)}</div>' for c in cols) + '</div>')
    flag=getattr(D,"FLAG",set())
    for name, price in sec["items"]:
        marked = (sec["t"], name) in flag
        if isinstance(price, list):
            cls2 = "c2" if len(price)==2 else "c3"
            vals = list(reversed(price)) if len(price)==3 else price
            cells = "".join(f'<div class="p">{p}</div>' for p in vals)
            out.append(f'<div class="row {cls2}{" flag" if marked else ""}"><div class="nm">{html.escape(name)}</div>{cells}</div>')
        elif isinstance(price, int) and cols and len(cols)==2:
            out.append(f'<div class="row c2{" flag" if marked else ""}"><div class="nm">{html.escape(name)}</div>'
                       f'<div class="p empty"></div><div class="p">{price}</div></div>')
        elif isinstance(price, str):
            out.append(f'<div class="row wide{" flag" if marked else ""}"><div class="nm">{html.escape(name)}</div>'
                       f'<div class="p">{html.escape(price)}</div></div>')
        else:
            out.append(f'<div class="row{" flag" if marked else ""}"><div class="nm">{html.escape(name)}</div>'
                       f'<div class="p">{price}</div></div>')
    out.append('</div></div>')
    return "".join(out)

def measure(base_f, base_b, cap_f=13.0, cap_b=11.5):
    parts=[]
    for page,secs in (("f",D.FRONT),("b",D.BACK)):
        base = base_f if page=="f" else base_b
        cap = cap_f if page=="f" else cap_b
        for i,s in enumerate(secs):
            c = card_html(s, f"{page}{i}", flat=(page=="f" and FLAT_P1)).replace(
                'data-id="', f'data-base="{base}" data-cap="{cap}" data-id="',1)
            parts.append(f'<div style="margin-bottom:1.7mm">{c}</div>')
    doc = f"""<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8">
<style>{CSS_COMMON}</style></head><body>
<div style="display:flex;flex-direction:column;width:48.5mm">{''.join(parts)}</div>
{MEASURE_JS}</body></html>"""
    p=os.path.join(BASE,"_measure.html"); open(p,"w").write(doc)
    out = subprocess.run([CHROME,"--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars",
        "--force-device-scale-factor=1","--virtual-time-budget=8000","--dump-dom","file://"+p],
        capture_output=True,text=True,timeout=120).stdout
    m = re.search(r'<pre id="out">(.*?)</pre>', out, re.S)
    if not m:
        open(os.path.join(BASE,"_dom.html"),"w").write(out); raise SystemExit("measure failed")
    return {d["id"]: d for d in json.loads(html.unescape(m.group(1)))}

def partition(heights, page, secs, gap_px=6.4):
    """Contiguous split into NCOL columns, exhaustive for small menus:
    minimise the tallest column, then the spread between columns."""
    n=len(secs); k=NCOL
    h=[heights[f"{page}{i}"]["h"] for i in range(n)]
    import itertools
    best=None
    for cuts in itertools.combinations(range(1,n), k-1):
        bounds=[0]+list(cuts)+[n]
        cols=[[bounds[j],bounds[j+1]] for j in range(k)]
        sizes=[sum(h[a:b])+gap_px*(b-a-1) for a,b in cols]
        key=(max(sizes), sum((x-sum(sizes)/k)**2 for x in sizes))
        if best is None or key<best[0]:
            best=(key, cols, max(sizes))
    return [list(range(a,b)) for a,b in best[1]], best[2]

HEADER = {
 "f": '<img src="assets/logo_disc.png"><div class="rule"></div>',
 "b": "",   # page 2: no title (Zizo, 27 Dec) - the space goes to the cards
}

LEGEND_PX = 17.0
TARGET_ADJ = 0.0
FLAT_P1 = False
PAGE_COLS = {}   # empty: columns are balanced automatically, order preserved      # page 1 with section headers, same design as page 2
FLAT_GAP_PX = 9.6    # 1.7mm column gap + ~0.85mm group separator
PAGE1_LEGEND = "ك = كيلو  ·  نص = نصف كيلو  ·  ربع = ربع كيلو"

def explicit_groups(page, secs):
    """hand-fixed column assignment for a page, by section title (RTL reading order)"""
    spec = PAGE_COLS.get(page)
    if not spec: return None
    titles=[s["t"] for s in secs]
    flat=[t for col in spec for t in col]
    assert sorted(flat)==sorted(titles), (set(titles)^set(flat))
    return [[titles.index(t) for t in col] for col in spec]

def page_html(page, secs, heights, stretch=1.7, flat=False):
    ex = explicit_groups(page, secs)
    if ex:
        gap_px=(FLAT_GAP_PX if flat else 6.4)
        groups = ex
        maxh = max(sum(heights[f"{page}{i}"]["h"] for i in g)+gap_px*(len(g)-1) for g in groups)
    else:
        groups, maxh = partition(heights, page, secs, gap_px=(FLAT_GAP_PX if flat else 6.4))
    target = BODY_MM_PAGE.get(page, BODY_MM)*MM2PX*0.995 - ((LEGEND_PX + TARGET_ADJ) if flat else 0.0)
    body=[]
    for g in groups:
        sumh = sum(heights[f"{page}{i}"]["h"] for i in g)
        n=len(g); rows=sum(heights[f"{page}{i}"]["rows"] for i in g)
        # Spread this column's slack so every column ends on the same line.
        # Caps start tight (uniform look); if a column is short on content the
        # caps scale up until it fills, so no dead space is left at the bottom.
        for scale in [1.0,1.15,1.3,1.5,1.7,2.0,2.3,2.6,3.0,3.5,4.0,5.0]:
            left = max(0.0, target - sumh)
            if n>1:
                gap_mm = min(left/(n-1)/MM2PX, 5.0*scale)
                gap_mm = max(gap_mm, stretch)
                left = max(0.0, left - (gap_mm*MM2PX-stretch*MM2PX)*(n-1))
            else:
                gap_mm = stretch
            rg_extra = min(left/max(rows,1)/MM2PX, 0.7*scale)
            left = max(0.0, left - rg_extra*MM2PX*rows)
            extra_mm = min(left/n/MM2PX/2.0, 1.6*scale) if n else 0.0
            left = max(0.0, left - extra_mm*MM2PX*2*n)
            if left <= 1.0:
                break
        cards="".join(card_html(secs[i], f"{page}{i}", heights[f"{page}{i}"]["fs"], flat=flat) for i in g)
        body.append(f'<div class="col" style="--cg:{gap_mm:.2f}mm; --rg:{0.22+rg_extra:.2f}mm; '
                    f'--rp:{0.55+extra_mm:.2f}mm">{cards}</div>')
    body.reverse()   # first column must sit at the right edge (Arabic reading order)
    if flat:
        inner = f'<div class="legend">{PAGE1_LEGEND}</div><div class="cols">{"".join(body)}</div>'
    else:
        inner = "".join(body)
    foot = f"""<div class="foot">
  <div class="tel"><div>{D.PHONES[0]}</div><div>{D.PHONES[1]}</div></div>
  <div class="addr"><div>{html.escape(D.BRANCHES[0])}</div><div>{html.escape(D.BRANCHES[1])}</div></div>
  <img class="qr" src="assets/qr_card.png">
</div>"""
    bcls = "body flat" if flat else "body"
    head_html = f'<div class="head">{HEADER[page]}</div>' if HEADER[page] else ""
    pcls = "page p2" if not HEADER[page] else "page"
    return f"""<div class="{pcls}">
  {head_html}
  <div class="{bcls}">{inner}</div>
  {foot}
</div>""", maxh, groups

def fill_stretch(page, secs, heights, gap_px=6.4):
    """extra card gap so the shortest column reaches ~97% of body height"""
    groups, maxh = partition(heights, page, secs, gap_px)
    # recompute per column heights with default gap
    colh=[]
    for g in groups:
        s=sum(heights[f"{page}{i}"]["h"] for i in g)+gap_px*(len(g)-1)
        colh.append(s)
    target=BODY_PX*0.965
    need=target-max(colh)
    maxcards=max(len(g) for g in groups)
    extra_mm = max(0.0, need/(max(maxcards-1,1)))/MM2PX
    return min(extra_mm, 4.0), max(colh)


PROBE_JS = """<script>window.addEventListener('load',()=>{setTimeout(()=>{
const p=document.querySelectorAll('.page')[0];
const cols=[...p.querySelectorAll('.col')].map(c=>Math.round(c.scrollHeight-c.clientHeight));
const pre=document.createElement('pre');pre.id='ov';pre.textContent=JSON.stringify(cols);
document.body.appendChild(pre);},350)});</script>"""

def flat_overflow():
    """max px by which page-1 columns overflow their box in the real render"""
    src=open(os.path.join(BASE,"menu.html"),encoding="utf-8").read()
    tmp=os.path.join(BASE,"_probe.html")
    open(tmp,"w",encoding="utf-8").write(src.replace("</body>", PROBE_JS+"</body>"))
    out=subprocess.run([CHROME,"--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars",
        "--force-device-scale-factor=1","--virtual-time-budget=6000","--dump-dom","file://"+tmp],
        capture_output=True,text=True,timeout=120).stdout
    m=re.search(r'<pre id="ov">(.*?)</pre>', out, re.S)
    if not m: return 0
    return max(json.loads(html.unescape(m.group(1))) or [0])

def build(heights):
    f_html, fmax, _ = page_html("f", D.FRONT, heights, flat=FLAT_P1)
    b_html, bmax, _ = page_html("b", D.BACK, heights)
    sf=sb=0.0
    doc = f"""<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8">
<title>Pistachio Menu</title><style>{CSS_COMMON}
.page {{ page-break-after:always; }} .page:last-child {{ page-break-after:auto; }}
</style></head><body>{f_html}{b_html}</body></html>"""
    p=os.path.join(BASE,"menu.html"); open(p,"w").write(doc)
    pdf=os.path.join(BASE,"Pistachio-Menu-A4.pdf")
    subprocess.run([CHROME,"--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars",
        "--no-pdf-header-footer","--virtual-time-budget=6000",
        f"--print-to-pdf={pdf}","file://"+p], capture_output=True,text=True,timeout=180)
    return pdf, fmax, bmax, sf, sb

def try_base(bf, bb):
    h = measure(bf, bb, cap_f=14.0, cap_b=14.0)
    fmax = partition(h, "f", D.FRONT)[1]
    bmax = partition(h, "b", D.BACK)[1]
    return h, fmax, bmax

def search_page(page, other, lo=7.4, hi=14.0):
    """largest base font for one page that still fits its own column budget"""
    budget = BODY_MM_PAGE[page]*MM2PX*0.995
    best=None
    for _ in range(7):
        mid=(lo+hi)/2
        if page=="f":
            h,f,b = try_base(mid, other); m=f
        else:
            h,f,b = try_base(other, mid); m=b
        print("  probe %s=%.2f -> front %.0f back %.0f" % (page, mid, f, b))
        if m <= budget:
            best=mid; lo=mid
        else:
            hi=mid
    return best if best is not None else 7.6

if __name__=="__main__":
    if len(sys.argv)>1:
        base=float(sys.argv[1]); h=measure(base,base,cap_f=14.0,cap_b=14.0)
    else:
        base_f = search_page("f", 11.0)
        base_b = search_page("b", base_f)
        h = measure(base_f, base_b, cap_f=14.0, cap_b=14.0)
        base = base_b
    pdf,fmax,bmax,sf,sb=build(h)
    print("page1 %.2fpt | page2 %.2fpt | budget f %.0f b %.0f px | front %.0f | back %.0f"
          %(h["f0"]["fs"], h["b0"]["fs"], BODY_MM_PAGE["f"]*MM2PX, BODY_MM_PAGE["b"]*MM2PX, fmax, bmax))
    bad=[(k,v["fs"],v["over"]) for k,v in h.items() if v.get("over")]
    if bad:
        print("CLIPPED (%d cards):"%len(bad))
        for k,fs,ov in bad: print("  ",k,fs,ov[:4])
