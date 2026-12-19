#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد قوالب بوستات 1080×1350 — 13 فورمة.
python3 posts.py          → 12 قالب عام + كارت العرض
python3 posts.py dental   → نسخة عيادة أسنان
"""
import json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
FONTS = os.path.join(ROOT, "fonts")
CHROME = "google-chrome"

BRAND = {
    "name": "اسم النشاط", "handle": "@your.page", "phone": "01x xxxx xxxx",
    "ink": "#0b162e", "accent": "#ff5448", "paper": "#f0f5fc", "muted": "#92a6c4",
    "bg_top": "#0c1a34", "bg_bot": "#040a16",
}

def _rgba(hexv, a):
    h = hexv.lstrip("#")
    return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a})"

def css(b):
    return f"""
@font-face {{ font-family:'Cairo'; src:url('file://{FONTS}/cairo-1.ttf'); font-weight:400; }}
@font-face {{ font-family:'Cairo'; src:url('file://{FONTS}/cairo-2.ttf'); font-weight:700; }}
@font-face {{ font-family:'Cairo'; src:url('file://{FONTS}/cairo-3.ttf'); font-weight:900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:1080px; height:1350px; overflow:hidden; }}
body {{
  font-family:'Cairo',sans-serif; direction:rtl; color:{b['paper']};
  background:
    radial-gradient(820px 820px at 12% -8%, {_rgba(b['accent'],0.30)}, transparent 62%),
    radial-gradient(700px 700px at 100% 108%, rgba(42,108,255,0.18), transparent 62%),
    linear-gradient(160deg,{b['bg_top']} 0%,{b['bg_bot']} 100%);
}}
.canvas {{ position:relative; width:1080px; height:1350px; padding:64px 72px 64px;
          display:flex; flex-direction:column; overflow:hidden; }}
.top {{ display:flex; align-items:center; gap:20px; flex:none; }}
.mark {{ width:78px; height:78px; border-radius:22px; background:{b['accent']}; color:#0a1020;
        display:flex; align-items:center; justify-content:center; font-weight:900; font-size:36px; flex:none; }}
.bname {{ font-size:34px; font-weight:700; }}
.handle {{ margin-inline-start:auto; font-size:26px; color:{b['muted']}; font-weight:400; }}
.body {{ flex:1; display:flex; flex-direction:column; justify-content:center; gap:24px; min-height:0; padding:20px 0; }}
.kicker {{ display:inline-flex; align-items:center; gap:12px; font-size:28px; font-weight:700; color:{b['accent']}; flex:none; }}
.kicker .bar {{ width:56px; height:6px; border-radius:3px; background:{b['accent']}; }}
h1 {{ font-size:88px; line-height:1.18; font-weight:900; letter-spacing:-1px; overflow-wrap:break-word; }}
h1 .hl {{ color:{b['accent']}; }}
.sub {{ font-size:36px; line-height:1.5; color:#cdd9ec; font-weight:400; }}
.bottom {{ flex:none; display:flex; align-items:center; gap:20px; padding-top:24px; border-top:2px solid rgba(255,255,255,.10); }}
.cta {{ font-size:32px; font-weight:700; }}
.phone {{ margin-inline-start:auto; font-size:28px; color:{b['muted']}; }}
.slot {{ border:3px dashed rgba(255,255,255,.22); border-radius:28px; display:flex; align-items:center; justify-content:center;
        color:{b['muted']}; font-size:26px; background:rgba(255,255,255,.03); }}
.panel {{ background:rgba(255,255,255,.05); border-radius:28px; padding:30px 34px; border:1px solid rgba(255,255,255,.08); }}
.num {{ font-weight:900; line-height:1; color:{b['accent']}; }}
"""

FIT_JS = """
<script>
(function(){
  document.querySelectorAll('h1,.num,.fit').forEach(function(el){
    var maxLines = parseInt(el.dataset.max || '3', 10);
    var size = parseFloat(getComputedStyle(el).fontSize);
    var guard = 0;
    function lines(){
      var lh = parseFloat(getComputedStyle(el).lineHeight);
      if (!lh || isNaN(lh)) lh = size * 1.2;
      return Math.round(el.getBoundingClientRect().height / lh);
    }
    while (guard < 60 && (lines() > maxLines || el.scrollWidth > el.clientWidth + 2) && size > 34) {
      size -= 3; el.style.fontSize = size + 'px'; guard++;
    }
  });
})();
</script>
"""

def page(b, inner):
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<style>{css(b)}</style></head><body><div class="canvas">{inner}</div>{FIT_JS}</body></html>"""

def top(b):
    return f"""<div class="top"><div class="mark">{b['name'].strip()[:1]}</div><div class="bname">{b['name']}</div>
<div class="handle" dir="ltr" style="unicode-bidi:isolate">{b['handle']}</div></div>"""

def bottom(b, cta):
    return f"""<div class="bottom"><div class="cta">{cta}</div><div class="phone">{b['phone']}</div></div>"""

def L01(b, d):
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>قبل / بعد</div>
  <h1 data-max="2">{d['headline']}</h1>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:22px;height:500px;flex:none">
    <div class="slot">صورة قبل</div><div class="slot">صورة بعد</div>
  </div>
</div>""" + bottom(b, d['cta']))

def L02(b, d):
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>{d.get('kicker','عرض الشهر')}</div>
  <div style="display:flex;align-items:baseline;gap:16px">
    <div class="num" data-max="1" style="font-size:190px">{d['big']}</div>
    <div style="font-size:42px;font-weight:700">{d['bigsub']}</div>
  </div>
  <h1 data-max="2" style="font-size:64px">{d['headline']}</h1>
  <div class="sub">{d['sub']}</div>
</div>""" + bottom(b, d['cta']))

def L03(b, d):
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>{d['kicker']}</div>
  <h1 data-max="2">{d['headline']}</h1>
  <div style="display:flex;flex-direction:column;gap:16px">
    {''.join(f'<div class="panel" style="font-size:33px;line-height:1.45">{x}</div>' for x in d['items'])}
  </div>
</div>""" + bottom(b, d['cta']))

def L04(b, d):
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>خطأ شائع</div>
  <h1 data-max="2" style="font-size:72px">{d['headline']}</h1>
  <div class="panel" style="border-color:rgba(255,255,255,.14)">
    <div style="font-size:24px;color:{b['muted']};margin-bottom:8px">الخطأ</div>
    <div style="font-size:36px;line-height:1.4;color:#8d9bb0">{d['wrong']}</div>
  </div>
  <div class="panel" style="border-color:{b['accent']};background:{_rgba(b['accent'],0.10)}">
    <div style="font-size:24px;color:{b['accent']};margin-bottom:8px">الصح</div>
    <div style="font-size:36px;line-height:1.4">{d['right']}</div>
  </div>
</div>""" + bottom(b, d['cta']))

def L05(b, d):
    return page(b, top(b) + f"""
<div class="body" style="gap:34px">
  <div class="kicker"><span class="bar"></span>سؤال</div>
  <h1 data-max="2">{d['headline']}</h1>
  <div style="display:flex;gap:18px">
    <div class="panel" style="flex:1;text-align:center;font-size:38px;font-weight:700">{d['a']}</div>
    <div class="panel" style="flex:1;text-align:center;font-size:38px;font-weight:700;border-color:{b['accent']}">{d['bb']}</div>
  </div>
  <div class="sub">اكتب رأيك في كومنت</div>
</div>""" + bottom(b, d['cta']))

def L06(b, d):
    items = ''.join(f"""<div style="display:flex;gap:20px;align-items:flex-start">
      <div style="font-size:50px;font-weight:900;color:{b['accent']};min-width:58px;line-height:1">{i+1}</div>
      <div style="font-size:34px;line-height:1.4">{x}</div></div>""" for i, x in enumerate(d['items']))
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>{d['kicker']}</div>
  <h1 data-max="2" style="font-size:76px">{d['headline']}</h1>
  <div style="display:flex;flex-direction:column;gap:26px">{items}</div>
</div>""" + bottom(b, d['cta']))

def L07(b, d):
    return page(b, top(b) + f"""
<div class="body" style="gap:18px">
  <div style="font-size:150px;line-height:.55;color:{b['accent']};font-weight:900;height:70px">”</div>
  <h1 data-max="3" style="font-size:60px;line-height:1.35">{d['quote']}</h1>
  <div class="sub">{d['who']}</div>
</div>""" + bottom(b, d['cta']))

def L08(b, d):
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>مواعيدنا</div>
  <h1 data-max="2" style="font-size:74px">{d['headline']}</h1>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">
    <div class="panel"><div style="font-size:24px;color:{b['muted']}">المواعيد</div><div style="font-size:38px;font-weight:700;margin-top:6px">{d['hours']}</div></div>
    <div class="panel"><div style="font-size:24px;color:{b['muted']}">الحجز</div><div style="font-size:38px;font-weight:700;margin-top:6px">{d['phone']}</div></div>
  </div>
  <div class="panel"><div style="font-size:24px;color:{b['muted']}">العنوان</div><div style="font-size:34px;margin-top:6px">{d['address']}</div></div>
</div>""" + bottom(b, d['cta']))

def L09(b, d):
    return page(b, top(b) + f"""
<div class="body" style="gap:20px">
  <div class="kicker"><span class="bar"></span>{d['kicker']}</div>
  <div class="slot" style="height:640px;flex:none">صورة النشاط</div>
  <h1 data-max="2" style="font-size:48px;line-height:1.35">{d['headline']}</h1>
</div>""" + bottom(b, d['cta']))

def L10(b, d):
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>{d['kicker']}</div>
  <div style="display:flex;align-items:baseline;gap:16px">
    <div class="num" data-max="1" style="font-size:250px">{d['big']}</div>
    <div style="font-size:48px;font-weight:700">{d['unit']}</div>
  </div>
  <h1 data-max="2" style="font-size:56px;line-height:1.3">{d['headline']}</h1>
</div>""" + bottom(b, d['cta']))

def L11(b, d):
    steps = ''.join(f"""<div style="display:flex;gap:20px;align-items:center">
      <div style="width:70px;height:70px;border-radius:50%;background:{b['accent']};color:#0a1020;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:32px;flex:none">{i+1}</div>
      <div style="font-size:34px;line-height:1.35">{x}</div></div>""" for i, x in enumerate(d['items']))
    return page(b, top(b) + f"""
<div class="body">
  <div class="kicker"><span class="bar"></span>خطوة بخطوة</div>
  <h1 data-max="2" style="font-size:74px">{d['headline']}</h1>
  <div style="display:flex;flex-direction:column;gap:26px">{steps}</div>
</div>""" + bottom(b, d['cta']))

def L12(b, d):
    return page(b, top(b) + f"""
<div class="body" style="gap:22px">
  <div style="display:inline-flex;align-self:flex-start;background:{b['accent']};color:#0a1020;font-weight:900;
       font-size:28px;padding:10px 24px;border-radius:999px;flex:none">{d['badge']}</div>
  <h1 data-max="2">{d['headline']}</h1>
  <div class="sub">{d['sub']}</div>
</div>""" + bottom(b, d['cta']))

def L13(b, d):
    """كارت سعر — للعرض."""
    rows = ''.join(f"""<div style="display:flex;align-items:baseline;gap:14px;padding:18px 0;border-bottom:1px solid rgba(255,255,255,.10)">
      <div style="font-size:30px;color:{b['muted']}">{p['label']}</div>
      <div style="margin-inline-start:auto;font-size:40px;font-weight:900;color:{'%s' % b['accent'] if p.get('hot') else b['paper']}">{p['value']}</div>
      <div style="font-size:24px;color:{b['muted']}">{p.get('unit','')}</div></div>""" for p in d['prices'])
    return page(b, top(b) + f"""
<div class="body" style="gap:14px">
  <div class="kicker"><span class="bar"></span>{d['kicker']}</div>
  <h1 data-max="2" style="font-size:66px">{d['headline']}</h1>
  <div style="margin-top:6px">{rows}</div>
  <div style="font-size:26px;color:{b['muted']};line-height:1.4">{d['note']}</div>
</div>""" + bottom(b, d['cta']))

LAYOUTS = [
    ("01-قبل-بعد", L01), ("02-عرض", L02), ("03-نصيحة", L03), ("04-خطأ-شائع", L04),
    ("05-سؤال", L05), ("06-قائمة", L06), ("07-شهادة", L07), ("08-مواعيد", L08),
    ("09-صورة", L09), ("10-رقم", L10), ("11-خطوات", L11), ("12-إعلان", L12),
    ("13-كارت-سعر", L13),
]

DEMO = {
 "01-قبل-بعد": dict(headline="الفرق في التفاصيل", cta="احجز موعدك"),
 "02-عرض": dict(big="٢٠٪", bigsub="خصم", headline="على أول طلب", sub="العرض ساري لحد آخر الشهر", cta="اطلب دلوقتي"),
 "03-نصيحة": dict(kicker="نصيحة سريعة", headline="٣ حاجات تفرق فعلاً", items=["ابدأ بالحاجة اللي بتوجع أكتر","متستناش لحد ما الحل يبقى أصعب","اسأل عن السعر قبل ما تدفع"], cta="كلمنا"),
 "04-خطأ-شائع": dict(headline="فكرة منتشرة وغلط", wrong="الغالي دايمًا أحسن", right="المناسب لاحتياجك هو الأحسن", cta="اسألنا"),
 "05-سؤال": dict(headline="إيه أهم حاجة عندك؟", a="السعر", bb="السرعة", cta="شاركنا"),
 "06-قائمة": dict(kicker="قبل ما تختار", headline="٣ معايير مهمة", items=["الخبرة في نفس مجالك","وضوح السعر من الأول","ضمان أو مراجعة بعد التسليم"], cta="اعرف أكتر"),
 "07-شهادة": dict(quote="اتعاملت معاهم مرة وبقيت عميل دايم. الشغل مرتب والمواعيد محترمة.", who="— عميل، اسم النشاط", cta="احجز"),
 "08-مواعيد": dict(headline="إحنا في خدمتك", hours="١٠ ص – ١٠ م", phone="01x xxxx xxxx", address="العنوان بالتفصيل — المدينة", cta="احجز موعد"),
 "09-صورة": dict(kicker="من الشغل", headline="سطر واحد يشرح اللي في الصورة", cta="اعرف أكتر"),
 "10-رقم": dict(kicker="معلومة تستاهل تعرفها", big="٦", unit="شهور", headline="أقل مدة بين كل متابعة والتانية", cta="احجز"),
 "11-خطوات": dict(headline="الخدمة في ٣ خطوات", items=["تحجز وتبعت تفاصيل حالتك","نجهز الخطة والسعر قبل التنفيذ","تنفيذ ومراجعة معاك خطوة بخطوة"], cta="ابدأ دلوقتي"),
 "12-إعلان": dict(badge="جديد", headline="خدمة جديدة وصلت", sub="اسأل عنها في الرسايل", cta="كلمنا"),
 "13-كارت-سعر": dict(kicker="عرض رأس السنة", headline="٣ عملاء بس بالسعر ده",
    prices=[{"label":"التأسيس (مرة واحدة)","value":"١٥٠٠","unit":"جنيه"},
            {"label":"١٢ بوست + ٤ ريلز شهريًا","value":"٢٩٠٠","unit":"جنيه","hot":True},
            {"label":"٢٠ بوست + ٨ ريلز شهريًا","value":"٤٩٠٠","unit":"جنيه"}],
    note="الأسعار لأول ٣ عملاء، وبعدها ٤٥٠٠ شهريًا.", cta="احجز مكانك"),
}

DENTAL = dict(BRAND, name="عيادة أسنان", handle="@dental.clinic", phone="01x xxxx xxxx",
              accent="#3fb6c9", bg_top="#08202a", bg_bot="#040f14")
DENTAL_POSTS = {
 "01-قبل-بعد": dict(headline="نفس السن، عناية مختلفة", cta="احجز فحص"),
 "03-نصيحة": dict(kicker="عناية يومية", headline="٣ حاجات بتحمي أسنانك", items=["فرشاة ناعمة ومعجون بالفلورايد","خيط أو فرشاة بين الأسنان مرة يوميًا","تقليل السكريات بين الوجبات"], cta="احجز موعدك"),
 "04-خطأ-شائع": dict(headline="الفرشاة القوية بتنضف أكتر؟", wrong="أفرش بقوة عشان أنضف", right="فرشاة ناعمة وحركة دايرية بتوصل لنفس النضافة من غير ما تجرح اللثة", cta="اسأل الطبيب"),
 "10-رقم": dict(kicker="حاجة ينساها كتير", big="٦", unit="شهور", headline="المتابعة الدورية كل ٦ شهور بتوفر علاج وتكلفة", cta="احجز موعدك"),
 "11-خطوات": dict(headline="زيارة العيادة في ٣ خطوات", items=["بتيجي وتقول إيه اللي مضايقك","بنعمل فحص وخطة علاج مكتوبة بالسعر","بنبدأ العلاج على مراحل تناسب وقتك"], cta="احجز"),
 "08-مواعيد": dict(headline="احجز في دقيقة", hours="١٠ ص – ١٠ م", phone="01x xxxx xxxx", address="العنوان بالتفصيل — المدينة", cta="احجز موعدك"),
}

def render(html, out):
    os.makedirs(os.path.join(ROOT, "src", "html"), exist_ok=True)
    path = os.path.join(ROOT, "src", "html", os.path.basename(out).replace(".png", ".html"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    "--force-device-scale-factor=1", "--window-size=1080,1350", "--virtual-time-budget=2000",
                    f"--screenshot={out}", "file://" + path], check=True, capture_output=True)
    from PIL import Image
    im = Image.open(out)
    if im.size != (1080, 1350):
        raise SystemExit(f"bad size {im.size} for {out}")

AR2EN = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

def ascii_digits(obj):
    if isinstance(obj, str):
        return obj.translate(AR2EN)
    if isinstance(obj, list):
        return [ascii_digits(x) for x in obj]
    if isinstance(obj, dict):
        return {k: ascii_digits(v) for k, v in obj.items()}
    return obj

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "demo"
    brand = DENTAL if mode == "dental" else BRAND
    data = ascii_digits(DENTAL_POSTS if mode == "dental" else DEMO)
    outdir = os.path.join(ROOT, "dental" if mode == "dental" else "posts")
    os.makedirs(outdir, exist_ok=True)
    for name, fn in LAYOUTS:
        if name not in data:
            continue
        out = os.path.join(outdir, f"{name}.png")
        render(fn(brand, data[name]), out)
        print("ok", out)

if __name__ == "__main__":
    main()
