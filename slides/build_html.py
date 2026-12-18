# -*- coding: utf-8 -*-
"""Builds slides/RuView_Twin_presentation.html: one self-contained, animated HTML deck.

Keys: → / Space / click = next step, ← = back, F = full screen, N = speaker notes (Arabic), ? = help.
"""
import os, json, base64

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
OUT = os.path.join(ROOT, "slides", "RuView_Twin_presentation.html")
S = json.load(open(os.path.join(ROOT, "results", "stats.json")))


def img(name):
    with open(os.path.join(FIG, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


KG = S["keygen"]
DATA = {
    "eveD": KG["eve_d_lambda"], "eveC": KG["bob_eve_amp_corr"],
}
V = S["vital_vs_snr"]
SNR = V["antenna-ratio phase, 5 GHz"]["snr_db"]


def pick(key, snr):
    return V[key]["BR_success_pct"][SNR.index(snr)]


def band_bars():
    out = []
    for i, snr in enumerate((10, 15, 20, 25)):
        vals = [("b-5", pick("antenna-ratio phase, 5 GHz", snr)), ("b-24", pick("antenna-ratio phase, 2.4 GHz", snr)),
                ("b-raw", pick("raw phase, 5 GHz", snr))]
        cols = "".join(f'<div class="col grow" style="--i:{i*3+j}"><p class="val">{v:.1f}</p>'
                       f'<div class="bar {c}" style="height:{max(4, v*4.0):.0f}px"></div></div>' for j, (c, v) in enumerate(vals))
        out.append(f'<div class="grp">{cols}</div>')
    return "".join(out)


def guard_bars():
    g = S["guard"]; out = []
    for i, a in enumerate(g["alpha"]):
        ab, ev = g["KDR_AB"][i], g["KDR_Eve_0.5"][i]
        out.append(f'<div class="grp"><div class="col grow" style="--i:{2*i}"><p class="val">{ab:.2f}</p>'
                   f'<div class="bar b-5" style="height:{max(4, ab*600):.0f}px"></div></div>'
                   f'<div class="col grow" style="--i:{2*i+1}"><p class="val">{ev:.2f}</p>'
                   f'<div class="bar b-eve" style="height:{max(4, ev*600):.0f}px"></div></div></div>')
    labs = "".join(f'<p>α = {a:.1f}<br><span class="mono" style="font-size:20px;color:#9FB3C4">{b:g} bit/probe</span></p>'
                   for a, b in zip(g["alpha"], g["bits_per_probe"]))
    return "".join(out), labs


GB, GL = guard_bars()

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>RuView-Twin: Sionna-RT Digital Twin for WiFi Sensing and Channel-Based Keys</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&family=Inter:wght@400;600&family=JetBrains+Mono:wght@400;600&display=swap">
<style>
*{margin:0}
html,body{height:100%;background:#050B14;overflow:hidden}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:50% 50%}
#stage>section{position:absolute;inset:0;width:1920px;height:1080px;overflow:hidden;box-sizing:border-box;isolation:isolate;
 padding:120px 128px 160px;display:flex;flex-direction:column}
#stage>section[hidden],aside{display:none!important}
#stage>section.in{animation:secfade .55s ease-out}
@keyframes secfade{from{opacity:0}}
body{font-family:Inter,'Segoe UI',Arial,sans-serif;font-size:30px;line-height:1.38}
.dark{background:#0B1F33;color:#B9C8D8}
.light{background:#F4F7F8;color:#3E4C5E}
canvas.anim{position:absolute;display:block}
.eyebrow{font-family:'JetBrains Mono',Consolas,monospace;font-size:24px;font-weight:600;letter-spacing:3px;text-transform:uppercase;color:#0E8A8F}
.dark .eyebrow{color:#F2A541}
h1{font-family:Sora,'Segoe UI',Arial,sans-serif;font-size:112px;font-weight:700;line-height:1.02;letter-spacing:-3px;color:#F4F7F8}
h2{font-family:Sora,'Segoe UI',Arial,sans-serif;font-size:62px;font-weight:600;line-height:1.08;letter-spacing:-1px;color:#0B1F33}
.dark h2{color:#F4F7F8}
h3{font-family:Sora,'Segoe UI',Arial,sans-serif;font-size:38px;font-weight:600;line-height:1.15;color:#0B1F33}
.dark h3{color:#F4F7F8}
.head{display:flex;flex-direction:column;gap:14px;margin-bottom:44px;position:relative;z-index:2}
.mono{font-family:'JetBrains Mono',Consolas,monospace}
.small{font-size:24px;line-height:1.35}
.lede{font-size:38px;line-height:1.3}
.foot{position:absolute;left:128px;bottom:60px;width:1664px;font-size:22px;display:flex;justify-content:space-between;opacity:.7}
.card{background:#FFFFFF;border:1px solid #DCE4E8;border-radius:22px;padding:30px;display:flex;flex-direction:column;gap:10px}
.dark .card{background:#13304D;border:1px solid #24476B}
.fig{background:#FFFFFF;border-radius:18px;padding:14px;border:1px solid #DCE4E8}
.fig img{display:block}
.big{font-family:Sora,'Segoe UI',Arial,sans-serif;font-size:76px;font-weight:700;line-height:1.02;color:#0B1F33}
.dark .big{color:#F4F7F8}
.huge{font-family:Sora,'Segoe UI',Arial,sans-serif;font-size:220px;font-weight:700;line-height:1;letter-spacing:-8px;color:#F06E5A}
.t-teal{color:#0E8A8F!important}.dark .t-teal{color:#4FD1C1!important}
.t-amber{color:#C77D12!important}.dark .t-amber{color:#F2A541!important}
.t-coral{color:#D2462A!important}.dark .t-coral{color:#F06E5A!important}
.pill{display:inline-block;font-family:'JetBrains Mono',Consolas,monospace;font-size:22px;padding:6px 16px;border-radius:999px;background:#E3F3F3;color:#0E6E72}
.dark .pill{background:#173C55;color:#7FE0D4}
.code{background:#071628;border:1px solid #24476B;border-radius:18px;padding:26px 34px;display:flex;flex-direction:column;gap:4px}
.code p{font-family:'JetBrains Mono',Consolas,monospace;font-size:24px;line-height:1.5;color:#DCE6F0;white-space:nowrap}
.code .c{color:#6F8299}.code .k{color:#F2A541}.code .s{color:#4FD1C1}
.eq{font-family:Sora,'Segoe UI',Arial,sans-serif;font-weight:600;color:#0B1F33}
.dark .eq{color:#F4F7F8}
.eq sub{font-size:.55em}
/* charts */
.plot{height:420px;display:flex;align-items:flex-end;gap:56px;border-bottom:3px solid #F4F7F8;overflow:hidden;padding:0 20px}
.light .plot{border-bottom-color:#0B1F33}
.grp{display:flex;align-items:flex-end;gap:12px;flex:1}
.col{flex:1;display:flex;flex-direction:column;align-items:center;gap:8px}
.val{font-family:'JetBrains Mono',Consolas,monospace;font-size:22px;font-weight:600;color:#F4F7F8}
.light .val{color:#0B1F33}
.bar{width:100%;border-radius:8px 8px 0 0}
.b-5{background:#4FD1C1}.b-24{background:#F2A541}.b-raw{background:#5B6B7A}.b-eve{background:#F06E5A}
.xlab{display:flex;gap:56px;padding:0 20px}.xlab p{flex:1;text-align:center;font-size:24px}
.legend{display:flex;gap:36px;font-size:24px;align-items:center}
.key{display:flex;gap:10px;align-items:center}.sw{width:26px;height:26px;border-radius:6px}
/* motion */
@keyframes rise{from{opacity:0;transform:translateY(28px)}}
@keyframes grow{from{transform:translateY(440px)}}
.rise{animation:rise .6s ease-out both;animation-delay:calc(var(--i)*120ms)}
.grow{animation:grow .9s cubic-bezier(.2,.7,.2,1) both;animation-delay:calc(var(--i)*70ms)}
.fragment{opacity:0;transform:translateY(24px);transition:opacity .45s ease-out,transform .45s ease-out}
.fragment.visible{opacity:1;transform:none}
/* controls */
.ctl{display:flex;flex-direction:column;gap:10px;position:relative;z-index:3}
.ctl label{font-size:22px;display:flex;justify-content:space-between}
.ctl input[type=range]{width:100%;accent-color:#F2A541;height:28px;cursor:pointer}
.btns{display:flex;gap:12px}
.btns button{font:600 22px Inter,Arial,sans-serif;padding:10px 18px;border-radius:12px;border:1px solid #24476B;background:#13304D;color:#E7EEF5;cursor:pointer}
.btns button.on{background:#F2A541;color:#0B1F33;border-color:#F2A541}
.light .btns button{background:#FFFFFF;color:#0B1F33;border-color:#C9D6E2}
.light .btns button.on{background:#0E8A8F;color:#FFFFFF;border-color:#0E8A8F}
/* chrome */
#bar{position:fixed;left:0;bottom:0;height:4px;background:#F2A541;transition:width .3s}
#hud{position:fixed;right:16px;bottom:12px;font:14px/1.4 Arial,sans-serif;color:#8C96A8;opacity:0;transition:opacity .3s}
body:hover #hud{opacity:.9}
#notes{position:fixed;left:0;right:0;bottom:0;max-height:40%;overflow:auto;background:rgba(7,22,40,.97);color:#DCE6F0;
 font:22px/1.7 Tahoma,'Segoe UI',Arial,sans-serif;padding:22px 36px;display:none;border-top:2px solid #F2A541;direction:rtl;text-align:right}
#help{position:fixed;inset:0;display:none;align-items:center;justify-content:center;background:rgba(5,11,20,.88);color:#F4F7F8;font:22px/1.8 Arial,sans-serif}
</style></head>
<body><div id="stage">

<!-- 1 COVER -->
<section hidden id="cover" class="dark" style="justify-content:center">
<canvas class="anim" data-anim="cover" width="1920" height="1080" style="left:0;top:0"></canvas>
<div style="width:1080px;display:flex;flex-direction:column;gap:26px;position:relative">
<p class="eyebrow rise" style="--i:0">Wireless Communications Project · WISLAB</p>
<h1 class="rise" style="--i:1">RuView-Twin</h1>
<p class="lede rise" style="--i:2;color:#DCE6F0">A Sionna-RT digital twin for physics-grounded WiFi sensing and channel-based secret keys</p>
<div class="rise" style="--i:3;display:flex;flex-direction:column;gap:6px;margin-top:36px;border-left:6px solid #F2A541;padding-left:28px">
<p style="font-size:34px;font-weight:600;color:#F4F7F8">Khaleel Ghazal</p>
<p style="font-size:28px">Supervisor: Dr. Jehad M. Hamamreh</p>
<p style="font-size:28px">An-Najah National University</p>
</div></div>
<aside>السلام عليكم دكتور جهاد والزملاء. اسمي خليل غزال. مشروعي RuView-Twin: أخذت مشروع RuView الذي يستخدم WiFi كحساس للتنفس والحركة، وبنيت له توأماً رقمياً فيزيائياً باستخدام NVIDIA Sionna. بالتوأم اكتشفت أن طريقة توليد البيانات بتتبع الأشعة وحده خاطئة للحركة الدقيقة، وأصلحتها بنموذج هجين، ثم استخدمت نفس القناة كمفتاح تشفير. العرض حوالي 12 دقيقة.</aside>
</section>

<!-- 2 RUVIEW -->
<section hidden id="ruview" class="light">
<canvas class="anim" data-anim="ruview" width="940" height="640" style="left:128px;top:300px"></canvas>
<div class="head"><p class="eyebrow">The original project</p><h2>RuView turns WiFi into a camera-free sensor</h2></div>
<div style="margin-left:1010px;width:654px;display:flex;flex-direction:column;gap:18px">
<div class="card rise" style="--i:0;flex-direction:row;gap:22px;align-items:center"><span class="pill">0.1–0.5 Hz</span><p style="font-size:30px;font-weight:600;color:#0B1F33">Breathing</p></div>
<div class="card rise" style="--i:1;flex-direction:row;gap:22px;align-items:center"><span class="pill">0.8–2 Hz</span><p style="font-size:30px;font-weight:600;color:#0B1F33">Heart rate</p></div>
<div class="card rise" style="--i:2;flex-direction:row;gap:22px;align-items:center"><span class="pill">ESP32 · $9</span><p style="font-size:30px;font-weight:600;color:#0B1F33">Presence, falls, pose</p></div>
<div class="card fragment" style="border:2px solid #E4572E;margin-top:8px"><p class="eyebrow" style="color:#D2462A">The catch</p>
<p style="font-size:30px;font-weight:600;color:#0B1F33">Accuracy rests on synthetic RF data that was never checked against physics</p>
<p class="small">on-device pose model: PCK@20 = 3%</p></div>
</div>
<div class="foot"><p>github.com/ruvnet/RuView · topic: wifi-security</p><p>2</p></div>
<aside>RuView هو أعلى مستودع تحت موضوع wifi-security. كل حزمة WiFi تحمل تقديراً للقناة على 52 subcarrier اسمه CSI. عندما يتنفس شخص يتغير طول المسار المنعكس عن صدره فيتغير طور الـ CSI، كما في الرسم المتحرك. من هذا يستخرج RuView التنفس والنبض والوجود والسقوط بشريحة ESP32 بتسعة دولارات. [اضغط] المشكلة: دقته مبنية على بيانات صناعية لم يُتحقق منها فيزيائياً، ونموذج الوضعية دقته 3% فقط. سؤالي: كيف نولد بيانات صحيحة فيزيائياً؟</aside>
</section>

<!-- 3 PHYSICS (interactive) -->
<section hidden id="physics" class="dark">
<canvas class="anim" data-anim="physics" width="1040" height="600" style="left:128px;top:300px"></canvas>
<div class="head"><p class="eyebrow">Course foundation · try it</p><h2>Shorter wavelength, bigger phase swing</h2></div>
<div style="margin-left:1110px;width:554px;display:flex;flex-direction:column;gap:26px">
<p class="eq" style="font-size:56px">Δφ = 4π Δd / λ</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">
<div><p class="big t-amber" id="lam-v" style="font-size:64px">5.79</p><p class="small">λ (cm)</p></div>
<div><p class="big t-teal" id="phi-v" style="font-size:64px">1.09</p><p class="small">Δφ (rad)</p></div>
</div>
<div class="ctl">
<div class="btns" id="fbtns"><button data-f="2.437">2.4 GHz</button><button data-f="5.18" class="on">5 GHz</button><button data-f="5.955">6 GHz</button></div>
<label><span>Chest motion Δd</span><span class="mono" id="d-lab">5.0 mm</span></label>
<input type="range" id="d-sl" min="0.3" max="10" step="0.1" value="5">
</div>
<p class="small">5 mm breath: <b style="color:#F2A541">0.51 rad</b> at 2.4 GHz vs <b style="color:#4FD1C1">1.09 rad</b> at 5 GHz. A 0.3 mm heartbeat stays under 0.08 rad.</p>
</div>
<div class="foot"><p>Path change ≈ 2Δd (out and back) · L1–L3</p><p>3</p></div>
<aside>الأساس من أول محاضرات المساق: الطول الموجي يساوي c على f. حركة الصدر Δd تغير المسار المنعكس بحوالي ضعفها لأن الموجة تذهب وترجع، فالطور يتغير بمقدار 4π Δd على λ. [جرّب أمامهم: اضغط 2.4 ثم 5 GHz وحرّك المنزلق] نفَس 5 ملم يعطي 0.51 راديان على 2.4 جيجا و1.09 على 5 جيجا، أي الضعف. والنبض 0.3 ملم أقل من 0.08 راديان، لذلك أصعب بكثير.</aside>
</section>

<!-- 4 METHOD -->
<section hidden id="method" class="dark">
<canvas class="anim" data-anim="pipeline" width="1664" height="340" style="left:128px;top:290px"></canvas>
<div class="head"><p class="eyebrow">Method · Sionna RT 1.1</p><h2>The twin: physics generates the CSI</h2></div>
<div class="code rise" style="--i:2;margin-top:380px">
<p><span class="c"># twin.py: the Sionna core</span></p>
<p><span class="k">scene</span> = load_scene(rt.scene.box); scene.frequency = <span class="s">5.18e9</span></p>
<p><span class="k">scene</span>.rx_array = PlanarArray(num_rows=1, num_cols=<span class="s">2</span>)   <span class="c"># two antennas → phase sanitising</span></p>
<p><span class="k">paths</span> = PathSolver()(scene, max_depth=<span class="s">4</span>, refraction=False)</p>
<p><span class="k">H</span> = paths.cfr(frequencies=k·312.5e3)   <span class="c"># 52 subcarriers × 2 antennas</span></p>
</div>
<div class="foot"><p>10 × 10 × 5 m room · ITU concrete · AP + 2-antenna station · RTX 3050 Ti laptop GPU</p><p>4</p></div>
<aside>المعمارية: المشهد غرفة 10 في 10 في 5 متر بجدران خرسانية حسب ITU. فرعان: Sionna RT يحسب مسارات الغرفة وحجب الجسم، ونموذج الجسم يحسب حركة الصدر الدقيقة. مجموعهما هو الـ CSI على 52 subcarrier وهوائيين. ثم نضيف عيوب الكرت الحقيقي: CFO و STO و AGC والضجيج، ونستخرج التنفس والوجود والدوبلر، ومن نفس الـ CSI المفتاح السري. وتحت: قلب الكود في Sionna بخمسة أسطر.</aside>
</section>

<!-- 5 SCENE -->
<section hidden id="scene" class="light">
<div class="head"><p class="eyebrow">Sionna RT · digital twin</p><h2>The room, rendered by Sionna</h2></div>
<div style="display:flex;gap:56px;align-items:flex-start">
<img class="rise" style="--i:0;width:960px;height:560px;object-fit:cover;border-radius:20px;border:1px solid #DCE4E8" src="{{fig_scene_render.png}}" alt="Sionna render of the room with access point, station, human body and ray paths">
<div style="display:grid;grid-template-columns:1fr 1fr;gap:34px 40px;flex:1">
<div><p class="big cnt" data-v="52">52</p><p class="small">subcarriers · 312.5 kHz</p></div>
<div><p class="big cnt" data-v="96">96</p><p class="small">body scatterers</p></div>
<div><p class="big cnt" data-v="4">4</p><p class="small">ray bounces</p></div>
<div><p class="big">0.25 s</p><p class="small">per trace on GPU</p></div>
<div style="grid-column:span 2"><p class="big t-teal" style="font-size:58px">2.437 · 5.18 GHz</p><p class="small">channel 6 and channel 36</p></div>
</div></div>
<div class="foot"><p>Red: access point (Alice) · green: station (Bob) · ellipsoid: human body</p><p>5</p></div>
<aside>هذه صورة الغرفة كما رسمها Sionna نفسه بعد إزالة السقف: الأحمر نقطة الوصول، والأخضر المستقبل، والبيضاوي جسم الإنسان، والخطوط المسارات. القناتان 6 و36، و52 subcarrier، وحتى 4 انعكاسات، وكل تتبع ربع ثانية على كرت اللابتوب.</aside>
</section>

<!-- 6 PROBLEM -->
<section hidden id="problem" class="dark">
<canvas class="anim" data-anim="problem" width="1664" height="640" style="left:128px;top:290px"></canvas>
<div class="head"><p class="eyebrow t-coral">The problem I found</p><h2>Ray tracing sees the chest as flat mirrors</h2></div>
<div class="fragment" style="position:absolute;left:1350px;top:735px;width:440px;z-index:3;display:flex;flex-direction:column;gap:4px">
<p class="big t-coral cnt" data-v="92.5" data-d="1" data-suf="%" style="font-size:88px">92.5%</p><p class="small">of 0.25 mm steps: CSI phase did not move at all</p></div>
<div class="foot"><p>Pure SBR ray tracing, dielectric body · results/stats.json → validate.frac_zero_steps</p><p>6</p></div>
<aside>هنا الاكتشاف الأهم. لتوليد بيانات تدريب نحرك الجسم داخل Sionna. لكن تتبع الأشعة يرى الجسم كأوجه مسطحة صغيرة مثل المرايا، والشعاع يصل للمستقبل فقط إذا كانت مرآة مائلة نحوه بالضبط. انظروا: المسار يظهر ويختفي، والإشارة على اليمين تقفز بدل أن تتبع التنفس الحقيقي المنقط. [اضغط] النتيجة: في 92.5% من خطوات ربع الملم لم يتغير الطور إطلاقاً. أي بيانات تنفس مولدة بهذه الطريقة خاطئة فيزيائياً.</aside>
</section>

<!-- 7 FIX -->
<section hidden id="fix" class="light">
<canvas class="anim" data-anim="fix" width="1664" height="560" style="left:128px;top:380px"></canvas>
<div class="head"><p class="eyebrow">My fix · hybrid model</p><h2>Rays for the room, scatterers for the body</h2></div>
<p class="eq rise" style="--i:1;font-size:54px;position:relative;z-index:2">H<sub>k</sub>(t) = <span style="color:#0E8A8F">H<sub>env</sub></span> + <span style="color:#D2462A">H<sub>body</sub></span>
<span class="small" style="font-family:Inter,Arial;font-weight:400;color:#3E4C5E;margin-left:28px">Sionna RT · 96 points, bistatic radar equation</span></p>
<div class="card fragment" style="position:absolute;left:1208px;top:760px;width:584px;z-index:3;border:2px solid #0E8A8F;padding:22px 30px;gap:4px">
<p class="eyebrow">Validated against Sionna</p>
<p class="big t-teal" style="font-size:58px">1.4 mrad</p><p class="small">phase error vs Sionna, line-of-sight case</p></div>
<div class="foot"><p>Body inside Sionna = lossy shadow volume (no fake facet reflections)</p><p>7</p></div>
<aside>الحل نموذج هجين: القناة الكلية تساوي جزء البيئة زائد جزء الجسم. جزء البيئة يحسبه Sionna: الغرفة والانعكاسات وحجب الجسم، والجسم داخله مادة ممتصة فلا انعكاسات وهمية. جزء الجسم: 96 نقطة على سطح الصدر، كل نقطة تعكس جزءاً صغيراً من الإشارة طوال الوقت بمعادلة الرادار ثنائي الموقع. فتصبح الإشارة ناعمة وتتبع التنفس. [اضغط] تحققت منه: يطابق Sionna في حالة خط النظر، والخطأ 1.4 ملي راديان فقط.</aside>
</section>

<!-- 8 CHANNEL -->
<section hidden id="channel" class="dark">
<div class="head"><p class="eyebrow">Channel characterisation</p><h2>The room obeys the course models</h2></div>
<div style="display:flex;gap:56px;align-items:flex-start">
<div class="fig rise" style="--i:0"><img src="{{fig_radiomap.png}}" alt="Sionna radio map of the room and log-distance path-loss fit at 2.4 and 5 GHz" style="width:1000px;height:430px;object-fit:contain"></div>
<div style="display:flex;flex-direction:column;gap:30px;flex:1">
<div><p class="big t-teal">n = 1.73</p><p class="small">path-loss exponent (free space: 2) · walls return energy</p></div>
<div><p class="big">9.9 ns</p><p class="small">RMS delay spread στ</p></div>
<div class="fragment"><p class="big t-amber">20–32 MHz</p><p class="small">coherence bandwidth → a 20 MHz channel is nearly flat</p></div>
<div class="fragment"><p class="big t-coral">&gt; 50 dB</p><p class="small">thermal SNR: hardware, not noise, limits CSI</p></div>
</div></div>
<div class="foot"><p>RadioMapSolver · 9,604 cells · 2×10⁷ rays · L2–L3, L6</p><p>8</p></div>
<aside>قبل الاستشعار تأكدت أن الغرفة تتصرف كما يقول المساق. خريطة الراديو من Sionna، وأس فقد المسار 1.73، أقل من 2 لأن الجدران تعيد الطاقة. انتشار التأخير 9.9 نانوثانية. [اضغط] فعرض النطاق المترابط 20 إلى 32 ميغاهرتز، أي قناة 20 ميغا شبه مسطحة والـ subcarriers مترابطة، ولهذا ينجح PCA. [اضغط] والـ SNR الحراري أكثر من 50 dB، فالمحدد هو عيوب الهاردوير.</aside>
</section>

<!-- 9 VITAL -->
<section hidden id="vital" class="light">
<canvas class="anim" data-anim="vital" width="900" height="580" style="left:128px;top:300px"></canvas>
<div class="head"><p class="eyebrow">Result · vital signs</p><h2>From scrambled phase to a clean breath</h2></div>
<div style="margin-left:960px;width:704px;display:flex;flex-direction:column;gap:30px">
<div><p class="big t-teal cnt" data-v="16.11" data-d="1">16.1</p><p class="small">breaths/min estimated · truth 16.2</p></div>
<div><p class="big t-coral cnt" data-v="72.5" data-d="1">72.5</p><p class="small">beats/min estimated · truth 72</p></div>
<div><p class="big cnt" data-v="0.989" data-d="3" data-pre="r = ">r = 0.989</p><p class="small">waveform correlation · SNR 20 dB · 40 s at 50 Hz</p></div>
</div>
<div class="foot"><p>Antenna-ratio sanitising → PCA → band-pass → FFT</p><p>9</p></div>
<aside>أضفت عيوب كرت WiFi الحقيقي، فالطور الخام في الأعلى عشوائي تماماً بسبب CFO و STO. الحل: ضرب CSI الهوائي الأول بمرافق الثاني. الإزاحات العشوائية مشتركة لأن الهوائيين على نفس الساعة فتُلغى، وتظهر موجة التنفس في الأسفل. بعد PCA والفلترة: التنفس 16.1 والحقيقي 16.2، والنبض 72.5 والحقيقي 72، والارتباط 0.989.</aside>
</section>

<!-- 10 BAND -->
<section hidden id="band" class="dark">
<div class="head" style="flex-direction:row;justify-content:space-between;align-items:flex-end">
<div style="display:flex;flex-direction:column;gap:14px"><p class="eyebrow">30 scenarios × 3 noise draws · breathing within ±1/min</p><h2>5 GHz wins; sanitising is mandatory</h2></div>
<div class="legend"><div class="key"><div class="sw b-5"></div><p>5 GHz</p></div><div class="key"><div class="sw b-24"></div><p>2.4 GHz</p></div><div class="key"><div class="sw b-raw"></div><p>raw phase</p></div></div>
</div>
<div style="display:flex;gap:64px;align-items:flex-end">
<div style="flex:1;display:flex;flex-direction:column;gap:14px">
<div class="plot">{{BAND}}</div>
<div class="xlab"><p>10 dB</p><p>15 dB</p><p>20 dB</p><p>25 dB</p></div>
</div>
<div style="width:440px;display:flex;flex-direction:column;gap:30px;padding-bottom:40px">
<div class="fragment"><p class="big t-teal">65.6%</p><p class="small">vs 21.1% at 15 dB: λ predicts it</p></div>
<div class="fragment"><p class="big t-coral">≤ 4.4%</p><p class="small">raw phase, any SNR: chance level</p></div>
<div class="fragment"><p class="big t-amber">15–20 s</p><p class="small">window enough at 5 GHz; 2.4 GHz needs 40 s</p></div>
</div></div>
<div class="foot"><p>Success rate (%) vs per-subcarrier SNR · 90 trials per bar</p><p>10</p></div>
<aside>مقارنة على 30 سيناريو عشوائي و90 محاولة لكل عمود. الأخضر 5 جيجا، والبرتقالي 2.4، والرمادي الطور الخام. [اضغط] عند 15 dB النجاح 65.6% على 5 جيجا مقابل 21.1% على 2.4، كما تتوقع معادلة الطول الموجي. [اضغط] الطور الخام لا يتجاوز 4.4%، أي الصدفة، فتنظيف الطور شرط أساسي. [اضغط] وعلى 5 جيجا تكفي نافذة 15 إلى 20 ثانية.</aside>
</section>

<!-- 11 PLACEMENT -->
<section hidden id="placement" class="light">
<div class="head"><p class="eyebrow">900 body positions · Fresnel zones</p><h2>Presence and breathing want opposite spots</h2></div>
<div style="display:flex;gap:48px;align-items:flex-start">
<div class="fig rise" style="--i:0"><img src="{{fig_coverage.png}}" alt="Coverage maps: presence perturbation and breathing sensitivity over a 30 by 30 grid with Fresnel ellipse" style="width:1040px;height:480px;object-fit:contain"></div>
<div style="display:flex;flex-direction:column;gap:22px;flex:1">
<div class="card fragment"><h3 class="t-teal" style="font-size:32px">On the LOS → presence</h3><p class="small">the body blocks the direct path</p></div>
<div class="card fragment"><h3 class="t-coral" style="font-size:32px">Off the LOS → breathing</h3><p class="small">0.016 vs 0.0007 rad per 5 mm: 20× more</p></div>
<div class="card fragment"><h3 style="font-size:32px">Why: Fresnel ellipses</h3><p class="small">on the LOS the chest moves along constant path length</p></div>
</div></div>
<div class="foot"><p>30 × 30 grid · 1800 ray traces · 10th Fresnel zone boundary</p><p>11</p></div>
<aside>حركت الجسم على شبكة 30 في 30، 900 موقع. [اضغط] الوجود يُكشف أقوى على خط النظر لأن الجسم يحجب المسار المباشر. [اضغط] التنفس عكس ذلك: خارج منطقة فرينل العاشرة الحساسية أكبر بعشرين مرة. [اضغط] السبب: على خط النظر يتحرك الصدر على قطع ناقص طول المسار عليه ثابت. القاعدة لمستخدم RuView: خط النظر للوجود، وبعيداً عنه للتنفس.</aside>
</section>

<!-- 12 PRESENCE + DOPPLER -->
<section hidden id="motion" class="dark">
<div class="head"><p class="eyebrow">Presence and motion</p><h2>Averaging finds still people; Doppler tracks walkers</h2></div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:40px">
<div class="fig rise" style="--i:0"><img src="{{fig_roc.png}}" alt="ROC curves for static presence detection at 10, 20 and 30 dB with 1 and 50 frame averaging" style="width:792px;height:420px;object-fit:contain"></div>
<div class="fig rise" style="--i:1"><img src="{{fig_doppler.png}}" alt="CSI Doppler spectrogram of a person approaching, standing and leaving, with the geometric Doppler ridge" style="width:792px;height:420px;object-fit:contain"></div>
</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:40px;margin-top:30px">
<div class="fragment" style="display:flex;gap:22px;align-items:baseline"><p class="big t-teal" style="font-size:60px;white-space:nowrap">AUC 0.72 → 0.996</p><p class="small">1 frame → 1 s average, 20 dB</p></div>
<div class="fragment" style="display:flex;gap:22px;align-items:baseline"><p class="big t-amber" style="font-size:60px;white-space:nowrap">27.1 Hz</p><p class="small">peak Doppler, follows −L̇/λ</p></div>
</div>
<div class="foot"><p>Presence: 900 positions · Doppler: 1000 traces at 200 Hz</p><p>12</p></div>
<aside>كشف الوجود لشخص ثابت: إطار واحد ضعيف. [اضغط] لكن المتوسط على ثانية واحدة يرفع AUC من 0.72 إلى 0.996، ولهذا يدمج RuView الميزات عبر الزمن. [اضغط] الدوبلر لشخص يقترب ويقف ويبتعد يتبع المعادلة الهندسية ويصل 27.1 هرتز، ميزة واضحة لتصنيف المشي.</aside>
</section>

<!-- 13 KEY (interactive) -->
<section hidden id="key" class="light">
<canvas class="anim" data-anim="key" width="1664" height="560" style="left:128px;top:300px"></canvas>
<div class="head"><p class="eyebrow">New security idea · drag Eve</p><h2>The sensing channel as a secret key</h2></div>
<div class="ctl" style="position:absolute;left:128px;top:880px;width:700px">
<label><span>Eve–Bob distance</span><span class="mono" id="eve-lab">0.50 λ</span></label>
<input type="range" id="eve-sl" min="0" max="100" step="0.5" value="35">
</div>
<div style="position:absolute;left:960px;top:880px;display:flex;gap:56px;z-index:3">
<div><p class="big t-teal" style="font-size:54px">3.5%</p><p class="small">Alice–Bob bit mismatch, 30 dB</p></div>
<div><p class="big t-coral" style="font-size:54px" id="rho-v">ρ = 0.85</p><p class="small">Bob–Eve correlation now</p></div>
</div>
<div class="foot"><p>500 snapshots · 11 Eve positions · Clarke J₀²(2πd/λ) dashed</p><p>13</p></div>
<aside>الفكرة الجديدة: القناة متبادلة، فـ Alice وBob يقيسان نفس العشوائية التي يصنعها الشخص المتحرك، ويحولانها لبتات دون إرسال المفتاح. عند 30 dB يختلفان في 3.5% فقط. [اسحب المنزلق ليبتعد Eve] الكتب، حسب نموذج Clarke المنقط، تقول إن Eve على بعد نصف طول موجي يرى قناة مستقلة. لكن عندنا الارتباط 0.85 عند λ/2، ولا ينخفض إلا بعد 1.5λ. السبب: العشوائية من شخص واحد باتجاه واحد، وليس تشتتاً من كل الاتجاهات. قاعدة λ/2 لا تكفي داخل الغرف.</aside>
</section>

<!-- 14 GUARD -->
<section hidden id="guard" class="dark">
<div class="head" style="flex-direction:row;justify-content:space-between;align-items:flex-end">
<div style="display:flex;flex-direction:column;gap:14px"><p class="eyebrow">Quantiser guard band · key disagreement rate · 20 dB</p><h2>Tuning fixes reliability, not secrecy</h2></div>
<div class="legend"><div class="key"><div class="sw b-5"></div><p>Alice–Bob</p></div><div class="key"><div class="sw b-eve"></div><p>Alice–Eve at λ/2</p></div></div>
</div>
<div style="display:flex;gap:64px;align-items:flex-end">
<div style="flex:1;display:flex;flex-direction:column;gap:14px">
<div class="plot" style="height:400px;gap:36px">{{GUARD}}</div>
<div class="xlab" style="gap:36px">{{GUARDLAB}}</div>
</div>
<div class="card fragment" style="width:470px;gap:16px">
<p class="eyebrow">Eve's information</p><p class="mono" style="font-size:26px;color:#F4F7F8">I = −½ log₂(1 − ρ²)</p>
<div style="display:flex;gap:30px"><div><p class="big t-coral" style="font-size:64px">0.92</p><p class="small">bit/sample at λ/2</p></div>
<div><p class="big t-teal" style="font-size:64px">0.04</p><p class="small">at 1.5 λ</p></div></div>
<p class="small" style="color:#F4F7F8">Secrecy comes from distance or more randomness (channel hopping)</p></div>
</div>
<div class="foot"><p>α in units of σ · bit/probe = raw key bits per channel probe</p><p>14</p></div>
<aside>هل يحمي توسيع حزام الحماية في المكمم؟ الأخضر اختلاف Alice وBob ينزل من 0.32 إلى 0.01، لكن البتات تنزل من 13 إلى 1.6 لكل قياس. والأحمر Eve القريبة يبقى بين 0.27 و0.37 مهما وسعنا الحزام. [اضغط] ومن معادلة المعلومات: Eve على λ/2 تعرف 0.92 بت لكل عينة، وعلى 1.5λ فقط 0.04. الأمان يأتي من المسافة أو من عشوائية أكثر مثل القفز بين القنوات، والمرجع [12] للدكتور حمامرة هو أساس هذا الجزء.</aside>
</section>

<!-- 15 LESSONS -->
<section hidden id="lessons" class="light">
<div class="head"><p class="eyebrow">What RuView should change</p><h2>Four recommendations</h2></div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:30px">
<div class="card fragment" style="flex-direction:row;gap:28px;align-items:center;padding:52px 40px"><p class="big t-coral" style="font-size:80px">1</p><div><h3>Hybrid synthetic data</h3><p style="font-size:26px">never synthesise micro-motion CSI from ray tracing alone</p></div></div>
<div class="card fragment" style="flex-direction:row;gap:28px;align-items:center;padding:52px 40px"><p class="big t-teal" style="font-size:80px">2</p><div><h3>Prefer 5 / 6 GHz</h3><p style="font-size:26px">2.1× phase sensitivity; shorter windows suffice</p></div></div>
<div class="card fragment" style="flex-direction:row;gap:28px;align-items:center;padding:52px 40px"><p class="big" style="font-size:80px">3</p><div><h3>Two RF chains</h3><p style="font-size:26px">antenna-ratio sanitising needs a shared clock</p></div></div>
<div class="card fragment" style="flex-direction:row;gap:28px;align-items:center;padding:52px 40px"><p class="big t-amber" style="font-size:80px">4</p><div><h3>Fresnel-aware placement</h3><p style="font-size:26px">LOS for presence, off-axis for breathing</p></div></div>
</div>
<div class="card rise" style="--i:4;margin-top:40px;flex-direction:row;gap:30px;align-items:center;background:#E9F1F3;padding:34px 40px">
<p class="eyebrow" style="white-space:nowrap">Limits · next</p><p style="font-size:27px">single-bounce body · empty room · not yet calibrated on real ESP32 data → differentiable calibration with Sionna, then sim-to-real training</p></div>
<div class="foot"><p>Discussion · threats to validity in the paper, Section VII</p><p>15</p></div>
<aside>أربع توصيات لـ RuView: [اضغط] لا تولّد بيانات الحركة الدقيقة بتتبع الأشعة وحده. [اضغط] فضّل 5 أو 6 جيجا. [اضغط] تنظيف الطور يحتاج سلسلتي راديو بساعة مشتركة، تحدٍ لـ ESP32 بهوائي واحد. [اضغط] ضع الحساس حسب مناطق فرينل. وبصراحة الحدود: ارتداد واحد من الجسم، غرفة فارغة، ولم أتحقق بعد على بيانات حقيقية. الخطوة القادمة معايرة التوأم بقياسات حقيقية لأن Sionna قابل للاشتقاق.</aside>
</section>

<!-- 16 CLOSE -->
<section hidden id="close" class="dark" style="justify-content:center">
<canvas class="anim" data-anim="close" width="1920" height="1080" style="left:0;top:0"></canvas>
<div style="position:relative">
<p class="eyebrow rise" style="--i:0">Takeaway</p>
<h1 class="rise" style="--i:1;width:1300px;font-size:92px;margin-top:22px">The right tool for each part of the channel</h1>
<div class="rise" style="--i:2;display:grid;grid-template-columns:1fr 1fr 1fr;gap:34px;margin-top:60px;width:1240px">
<div style="border-top:4px solid #F06E5A;padding-top:18px"><p class="big">92.5%</p><p class="small">SBR blind to breathing</p></div>
<div style="border-top:4px solid #4FD1C1;padding-top:18px"><p class="big">1.4 mrad</p><p class="small">hybrid model error</p></div>
<div style="border-top:4px solid #F2A541;padding-top:18px"><p class="big">1.5 λ</p><p class="small">before Eve decorrelates</p></div>
</div>
<p class="rise mono" style="--i:3;margin-top:64px;font-size:26px;color:#4FD1C1">github.com/khaleelzzz/RuView-Twin</p>
<p class="rise" style="--i:4;font-size:50px;font-family:Sora,Arial,sans-serif;font-weight:600;color:#F4F7F8;margin-top:20px">Thank you · Questions?</p>
</div>
<aside>الخلاصة: الأداة الصحيحة لكل جزء من القناة. تتبع الأشعة وحده أعمى عن التنفس في 92.5% من الحالات، والنموذج الهجين يصلحه بخطأ 1.4 ملي راديان، ونفس القناة تصلح مفتاحاً سرياً لكن المتنصت يبقى مرتبطاً حتى 1.5 طول موجي. كل شيء على GitHub مع نوتبوك Colab. شكراً، وأنا جاهز للأسئلة.</aside>
</section>

</div><div id="bar"></div><div id="hud"></div><div id="notes"></div>
<div id="help"><div><b>Controls</b><br>→ / Space / click: next step or slide<br>← / click on the left quarter: back<br>F: full screen · N: speaker notes (Arabic) · Home / End<br>Sliders and buttons on slides 3 and 13 are live<br>Esc: close</div></div>
<script>
const DATA=__DATA__;
const TAU=Math.PI*2,SF='Inter,Segoe UI,Arial,sans-serif';
const C={navy:'#0B1F33',navy2:'#13304D',line:'#24476B',teal:'#4FD1C1',tealD:'#0E8A8F',amber:'#F2A541',coral:'#F06E5A',coralD:'#D2462A',ink:'#F4F7F8',muted:'#9FB3C4',body:'#C9D6E2',slate:'#5B6B7A',text:'#3E4C5E'};
function rr(x,a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath();}
function dot(x,X,Y,R,c){x.beginPath();x.arc(X,Y,R,0,TAU);x.fillStyle=c;x.fill();}
function label(x,s,X,Y,f,c,al){x.font=f;x.fillStyle=c;x.textAlign=al||'left';x.fillText(s,X,Y);x.textAlign='left';}
function line(x,pts,c,w,dash){x.beginPath();x.moveTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length;i++)x.lineTo(pts[i][0],pts[i][1]);x.strokeStyle=c;x.lineWidth=w;x.setLineDash(dash||[]);x.stroke();x.setLineDash([]);}
function along(p,t){let L=[],tot=0;for(let i=1;i<p.length;i++){const d=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);L.push(d);tot+=d;}let s=t*tot;for(let i=0;i<L.length;i++){if(s<=L[i]){const u=s/L[i];return[p[i][0]+(p[i+1][0]-p[i][0])*u,p[i][1]+(p[i+1][1]-p[i][1])*u];}s-=L[i];}return p[p.length-1];}
function prand(k){const s=Math.sin(k*12.9898+78.233)*43758.5453;return s-Math.floor(s);}
function router(x,X,Y,c){rr(x,X-34,Y-18,68,36,8);x.fillStyle=c;x.fill();x.strokeStyle=c;x.lineWidth=5;x.lineCap='round';x.beginPath();x.moveTo(X-18,Y-18);x.lineTo(X-18,Y-48);x.moveTo(X+18,Y-18);x.lineTo(X+18,Y-48);x.stroke();x.lineCap='butt';}
function phone(x,X,Y,c,glow){if(glow>0)dot(x,X,Y,52,`rgba(79,209,193,${0.25*glow})`);rr(x,X-18,Y-30,36,60,8);x.fillStyle=c;x.fill();}
function person(x,cx,cy,br,col,chest){dot(x,cx,cy-120,46,col);rr(x,cx-100,cy-66,200,190,40);x.fillStyle=col;x.fill();
 if(chest){x.beginPath();x.ellipse(cx,cy+40,62+br*7,36+br*6,0,0,TAU);x.fillStyle=chest;x.fill();}}
function J0(z){let s=0;const N=64;for(let i=0;i<N;i++){s+=Math.cos(z*Math.sin((i+.5)*Math.PI/N));}return s/N;}
function interpLog(d){const D=DATA.eveD,Cc=DATA.eveC;if(d<=D[0])return Cc[0];for(let i=1;i<D.length;i++){if(d<=D[i]){const u=(Math.log10(d)-Math.log10(D[i-1]))/(Math.log10(D[i])-Math.log10(D[i-1]));return Cc[i-1]+u*(Cc[i]-Cc[i-1]);}}return Cc[Cc.length-1];}

/* ---------- facet geometry (same model as the paper's Fig. validation) ---------- */
const GTX=[1.4,2.5],GRX=[11.2,2.5],RCAP=.42,RB=1.7,NF=14;
function facets(cx,cy){const p=[];for(let i=0;i<=NF;i++){const a=Math.PI+Math.PI*i/NF;p.push([cx+RB*Math.cos(a),cy+.75*RB*Math.sin(a)]);}
 const o=[];for(let i=0;i<NF;i++){const a=p[i],b=p[i+1],m=[(a[0]+b[0])/2,(a[1]+b[1])/2];let tx=b[0]-a[0],ty=b[1]-a[1];const L=Math.hypot(tx,ty);tx/=L;ty/=L;let n=[ty,-tx];if(n[1]>0)n=[-n[0],-n[1]];o.push({a,b,m,n});}return{p,o};}
function reflect(f){let d=[f.m[0]-GTX[0],f.m[1]-GTX[1]];const L=Math.hypot(d[0],d[1]);d=[d[0]/L,d[1]/L];const dn=d[0]*f.n[0]+d[1]*f.n[1];if(dn>=0)return null;
 const r=[d[0]-2*dn*f.n[0],d[1]-2*dn*f.n[1]],v=[GRX[0]-f.m[0],GRX[1]-f.m[1]],s=v[0]*r[0]+v[1]*r[1];const ex=v[0]-s*r[0],ey=v[1]-s*r[1];return{r,hit:s>0&&Math.hypot(ex,ey)<RCAP};}
const PX=(p)=>[p[0]*85+20,640-(p[1]-1.6)*80];
function bodyCx(T){return 6.3+.9*Math.sin(TAU*T/7);}
function anyHit(T){return facets(bodyCx(T),7.0).o.some(f=>{const q=reflect(f);return q&&q.hit;});}
function signalPanel(x,X,Y,W,H,T,fn,dark,col,title){
 rr(x,X,Y,W,H,16);x.fillStyle=dark?'#13304D':'#FFFFFF';x.fill();x.strokeStyle=dark?C.line:'#DCE4E8';x.lineWidth=2;x.stroke();
 label(x,title,X+24,Y+44,'600 24px '+SF,dark?C.ink:C.navy);
 const t0=Math.max(0,T-10),py=Y+H-40,ph=H-110;
 x.beginPath();for(let i=0;i<=200;i++){const t=t0+i/200*10;if(t>T)break;const v=.5+.42*Math.sin(TAU*t/7);const xx=X+24+(t-t0)/10*(W-48),yy=py-v*ph;i?x.lineTo(xx,yy):x.moveTo(xx,yy);}
 x.strokeStyle=dark?'rgba(244,247,248,.7)':'rgba(11,31,51,.55)';x.lineWidth=2.5;x.setLineDash([6,8]);x.stroke();x.setLineDash([]);
 x.beginPath();let first=true;for(let i=0;i<=200;i++){const t=t0+i/200*10;if(t>T)break;const v=fn(t);const xx=X+24+(t-t0)/10*(W-48),yy=py-v*ph;first?x.moveTo(xx,yy):x.lineTo(xx,yy);first=false;}
 x.strokeStyle=col;x.lineWidth=5;x.stroke();
 label(x,'- - chest motion',X+24,Y+H-10,'20px '+SF,dark?C.muted:C.text);label(x,'— receiver',X+W-24,Y+H-10,'20px '+SF,col,'right');}

const ANIM={};
ANIM.cover=(x,T)=>{const AP=[1250,860],RX=[1780,860],P=[1515,430],br=Math.sin(TAU*.3*T);
 for(let w=0;w<6;w++){const ph=((T*.22+w/6)%1);x.beginPath();x.arc(AP[0],AP[1],20+ph*820,0,TAU);x.strokeStyle=`rgba(79,209,193,${.34*(1-ph)})`;x.lineWidth=2.5;x.stroke();}
 person(x,P[0],P[1],br,'rgba(201,214,226,.92)','rgba(240,110,90,.9)');
 const ch=[P[0],P[1]+76+br*5],path=[AP,ch,RX];line(x,path,'rgba(242,165,65,.6)',3,[12,12]);
 for(let j=0;j<4;j++){const q=along(path,((T*.35+j/4)%1));dot(x,q[0],q[1],8,C.amber);}
 router(x,AP[0],AP[1],C.amber);phone(x,RX[0],RX[1],C.teal,.6+.4*Math.sin(T*3));
 const g=x.createLinearGradient(0,0,1920,0);g.addColorStop(0,'rgba(11,31,51,1)');g.addColorStop(.48,'rgba(11,31,51,.96)');g.addColorStop(.64,'rgba(11,31,51,.25)');g.addColorStop(1,'rgba(11,31,51,0)');x.fillStyle=g;x.fillRect(0,0,1920,1080);};
ANIM.close=(x,T)=>{const pts=[[1500,240],[1700,520],[1450,820],[1800,880],[1620,140]];
 pts.forEach((p,j)=>{for(let w=0;w<2;w++){const ph=((T*.25+w/2+j*.13)%1);x.beginPath();x.arc(p[0],p[1],10+ph*260,0,TAU);x.strokeStyle=`rgba(79,209,193,${.3*(1-ph)})`;x.lineWidth=2;x.stroke();}dot(x,p[0],p[1],8,C.amber);});
 const g=x.createLinearGradient(0,0,1920,0);g.addColorStop(0,'rgba(11,31,51,1)');g.addColorStop(.55,'rgba(11,31,51,.95)');g.addColorStop(1,'rgba(11,31,51,.15)');x.fillStyle=g;x.fillRect(0,0,1920,1080);};
ANIM.ruview=(x,T)=>{const AP=[110,400],RX=[830,400],P=[470,190],br=Math.sin(TAU*.3*T);
 person(x,P[0],P[1],br,'#C9D6E2','rgba(210,70,42,.85)');
 const ch=[P[0],P[1]+76+br*5],path=[AP,ch,RX];line(x,path,'rgba(14,138,143,.6)',3,[10,10]);line(x,[AP,RX],'rgba(91,107,122,.35)',2,[4,8]);
 for(let j=0;j<3;j++){const q=along(path,((T*.4+j/3)%1));dot(x,q[0],q[1],7,C.tealD);}
 router(x,AP[0],AP[1],C.amber);phone(x,RX[0],RX[1],C.tealD,0);
 label(x,'WiFi AP',AP[0],AP[1]+62,'600 22px '+SF,C.navy,'center');label(x,'ESP32 receiver',RX[0],RX[1]+62,'600 22px '+SF,C.navy,'center');
 const X=40,Y=500,W=860,H=120;rr(x,X,Y,W,H,14);x.fillStyle='#FFFFFF';x.fill();x.strokeStyle='#DCE4E8';x.lineWidth=2;x.stroke();
 label(x,'CSI phase, one subcarrier',X+18,Y+30,'600 20px '+SF,C.text);
 x.beginPath();for(let i=0;i<=300;i++){const t=Math.max(0,T-8)+i/300*8;if(t>T)break;const v=Math.sin(TAU*.3*t)+.08*Math.sin(TAU*1.2*t);const xx=X+18+(t-Math.max(0,T-8))/8*(W-36),yy=Y+78-v*30;i?x.lineTo(xx,yy):x.moveTo(xx,yy);}
 x.strokeStyle=C.tealD;x.lineWidth=4;x.stroke();};
let FGHZ=5.18;
ANIM.physics=(x,T)=>{const dmm=+document.getElementById('d-sl').value,lam=29.9792458/FGHZ,phi=4*Math.PI*(dmm/10)/lam;
 document.getElementById('lam-v').textContent=lam.toFixed(2);document.getElementById('phi-v').textContent=phi.toFixed(2);document.getElementById('d-lab').textContent=dmm.toFixed(1)+' mm';
 const br=Math.sin(TAU*.3*T),plate=640+dmm*5*br,lp=lam*13,cy=300;
 rr(x,0,60,700,480,22);x.fillStyle='#13304D';x.fill();
 x.beginPath();for(let X=30;X<=plate;X+=2){const y=cy-70+48*Math.sin(TAU*(X/lp)-TAU*T*1.1);X>30?x.lineTo(X,y):x.moveTo(X,y);}x.strokeStyle=C.amber;x.lineWidth=4;x.stroke();
 x.beginPath();for(let X=plate;X>=30;X-=2){const y=cy+90+48*Math.sin(TAU*((2*plate-X)/lp)-TAU*T*1.1);X<plate?x.lineTo(X,y):x.moveTo(X,y);}x.strokeStyle=C.teal;x.lineWidth=4;x.stroke();
 rr(x,plate,110,26,380,8);x.fillStyle=C.coral;x.fill();label(x,'chest',plate+13,96,'600 22px '+SF,C.ink,'center');
 label(x,'→ incident',40,cy-140,'600 22px '+SF,C.amber);label(x,'← reflected',40,cy+170,'600 22px '+SF,C.teal);
 label(x,'λ = '+lam.toFixed(2)+' cm',40,520,'600 24px '+SF,C.muted);
 const cx=880,cyy=300,R=140;x.beginPath();x.arc(cx,cyy,R,0,TAU);x.strokeStyle=C.line;x.lineWidth=3;x.stroke();
 const sw=Math.min(phi,Math.PI);x.beginPath();x.moveTo(cx,cyy);x.arc(cx,cyy,R,-Math.PI/2-sw,-Math.PI/2+sw);x.closePath();x.fillStyle='rgba(79,209,193,.18)';x.fill();
 const a=-Math.PI/2+phi*br;line(x,[[cx,cyy],[cx+R*Math.cos(a),cyy+R*Math.sin(a)]],C.teal,6);dot(x,cx,cyy,10,C.teal);
 label(x,'CSI phase',cx,cyy+R+48,'600 22px '+SF,C.muted,'center');label(x,'±'+phi.toFixed(2)+' rad',cx,cyy+R+80,'700 26px '+SF,C.teal,'center');};
ANIM.pipeline=(x,T)=>{const N=[[0,120,230,112,'Scene','10×10×5 m room',C.muted],[300,10,260,112,'Sionna RT','room multipath',C.teal],[300,226,260,112,'Body model','96 scatterers',C.coral],
 [630,120,230,112,'CSI','52 sc × 2 ant',C.ink],[930,120,260,112,'NIC errors','CFO · STO · AGC',C.muted]];
 const O=[[1250,6,'Vital signs',C.teal],[1250,90,'Presence',C.teal],[1250,174,'Doppler',C.teal],[1250,258,'Secret key',C.amber]];
 const E=[[[230,176],[300,66]],[[230,176],[300,282]],[[560,66],[630,176]],[[560,282],[630,176]],[[860,176],[930,176]]];O.forEach(o=>E.push([[1190,176],[1250,o[1]+36]]));
 E.forEach((e,i)=>{line(x,e,C.line,4);for(let j=0;j<2;j++){const q=along(e,((T*.7+j*.5+i*.13)%1));dot(x,q[0],q[1],7,i<2?C.teal:(i<4?C.coral:C.amber));}});
 N.forEach((n,i)=>{const gl=.5+.5*Math.sin(T*2-i*.8);rr(x,n[0],n[1],n[2],n[3],18);x.fillStyle='#13304D';x.fill();x.lineWidth=3;x.strokeStyle=n[6];x.globalAlpha=.45+.55*gl;x.stroke();x.globalAlpha=1;
  label(x,n[4],n[0]+n[2]/2,n[1]+48,'700 30px '+SF,C.ink,'center');label(x,n[5],n[0]+n[2]/2,n[1]+86,'22px '+SF,C.muted,'center');});
 O.forEach(o=>{rr(x,o[0],o[1],400,72,14);x.fillStyle='#13304D';x.fill();x.strokeStyle=o[3];x.lineWidth=3;x.stroke();label(x,o[2],o[0]+28,o[1]+46,'600 28px '+SF,C.ink);});};
ANIM.problem=(x,T,st)=>{const cx=bodyCx(T),cy=7.0,F=facets(cx,cy),poly=F.p.map(PX);
 const tl=PX([cx-RB,cy+1.4]),tr=PX([cx+RB,cy+1.4]);x.beginPath();x.moveTo(poly[0][0],poly[0][1]);poly.forEach(p=>x.lineTo(p[0],p[1]));x.lineTo(tr[0],tr[1]);x.lineTo(tl[0],tl[1]);x.closePath();x.fillStyle='#2A4A6B';x.fill();
 const TXp=PX(GTX),RXp=PX(GRX);let hit=false;
 F.o.forEach(f=>{const q=reflect(f);if(!q)return;const m=PX(f.m);line(x,[TXp,m],'rgba(244,247,248,.12)',1.2);
  if(q.hit){hit=true;line(x,[TXp,m,RXp],C.teal,5);}else{const e=PX([f.m[0]+q.r[0]*2.4,f.m[1]+q.r[1]*2.4]);line(x,[m,e],'rgba(159,179,196,.4)',1.5);}});
 F.o.forEach(f=>{const a=PX(f.a),b=PX(f.b);line(x,[a,b],'#59B8FF',9);line(x,[a,b],'#FFFFFF',2);});
 x.beginPath();x.arc(RXp[0],RXp[1],RCAP*85,0,TAU);x.strokeStyle='rgba(79,209,193,.6)';x.setLineDash([6,6]);x.lineWidth=2;x.stroke();x.setLineDash([]);
 router(x,TXp[0],TXp[1],C.amber);phone(x,RXp[0],RXp[1],C.teal,hit?1:0);
 label(x,'flat mirror facets',poly[3][0]-150,poly[3][1]-40,'600 22px '+SF,'#9FD3FF','center');
 label(x,hit?'path reaches the receiver':'no path: the motion is invisible',RXp[0],RXp[1]-70,'700 26px '+SF,hit?C.teal:C.coral,'center');
 signalPanel(x,1222,20,442,400,T,t=>anyHit(t)?.9:.1,true,C.coral,'Received reflection');};
ANIM.fix=(x,T)=>{const cy=7.0+.12*Math.sin(TAU*T/7),cx=6.3,F=facets(cx,cy),poly=F.p.map(p=>{const q=PX(p);return[q[0],q[1]-80];});
 const tl=PX([cx-RB,cy+1.4]),tr=PX([cx+RB,cy+1.4]);x.beginPath();x.moveTo(poly[0][0],poly[0][1]);poly.forEach(p=>x.lineTo(p[0],p[1]));x.lineTo(tr[0],tr[1]-80);x.lineTo(tl[0],tl[1]-80);x.closePath();x.fillStyle='#C9D6E2';x.fill();
 const TXp=PX(GTX),RXp=PX(GRX);TXp[1]-=80;RXp[1]-=80;const D=[];
 for(let i=0;i<96;i++){const a=Math.PI*1.04+Math.PI*.92*i/95,p=PX([cx+RB*Math.cos(a),cy+.75*RB*Math.sin(a)]);D.push([p[0],p[1]-80]);}
 D.forEach((p,i)=>{if(i%3===0){line(x,[TXp,p],'rgba(11,31,51,.07)',1);line(x,[p,RXp],'rgba(14,138,143,.28)',1.4);}});
 D.forEach(p=>dot(x,p[0],p[1],5,C.coralD));
 x.strokeStyle='rgba(14,138,143,.55)';x.lineWidth=3;x.setLineDash([10,8]);x.strokeRect(10,10,1020,520);x.setLineDash([]);
 label(x,'Sionna RT computes the room',28,46,'600 24px '+SF,C.tealD);
 router(x,TXp[0],TXp[1],C.amber);phone(x,RXp[0],RXp[1],C.tealD,1);
 label(x,'96 points, always reflecting',poly[7][0],poly[7][1]+60,'700 24px '+SF,C.coralD,'center');
 signalPanel(x,1080,0,584,350,T,t=>.5+.42*Math.sin(TAU*t/7),false,C.tealD,'Received signal');};
ANIM.vital=(x,T)=>{const W=900,t0=Math.max(0,T-12);
 rr(x,0,0,W,230,18);x.fillStyle='#FFFFFF';x.fill();x.strokeStyle='#DCE4E8';x.lineWidth=2;x.stroke();
 label(x,'Raw CSI phase: CFO + STO scramble every packet',24,40,'600 24px '+SF,C.coralD);
 for(let k=Math.floor(t0*30);k<=T*30;k++){const t=k/30,xx=24+(t-t0)/12*(W-48),v=prand(k)*2-1;dot(x,xx,140+v*72,3.2,'rgba(91,107,122,.7)');}
 const ay=262,ax=60;line(x,[[ax,236],[ax,ay+40]],C.tealD,4);x.beginPath();x.moveTo(ax-14,ay+26);x.lineTo(ax+14,ay+26);x.lineTo(ax,ay+46);x.closePath();x.fillStyle=C.tealD;x.fill();
 label(x,'z = H₁ · H₂*   (shared offsets cancel)',ax+34,ay+30,'600 26px JetBrains Mono,Consolas,monospace',C.navy);
 rr(x,0,320,W,250,18);x.fillStyle='#FFFFFF';x.fill();x.strokeStyle='#DCE4E8';x.stroke();
 label(x,'After sanitising, PCA and band-pass: the breath',24,360,'600 24px '+SF,C.tealD);
 const f=16.2/60;x.beginPath();for(let i=0;i<=400;i++){const t=t0+i/400*12;if(t>T)break;const xx=24+(t-t0)/12*(W-48),yy=470-80*Math.sin(TAU*f*t);i?x.lineTo(xx,yy):x.moveTo(xx,yy);}
 x.strokeStyle='rgba(11,31,51,.5)';x.lineWidth=2.5;x.setLineDash([6,8]);x.stroke();x.setLineDash([]);
 x.beginPath();for(let i=0;i<=400;i++){const t=t0+i/400*12;if(t>T)break;const xx=24+(t-t0)/12*(W-48),yy=470-72*Math.sin(TAU*(16.11/60)*t+.05)-8*Math.sin(TAU*1.2*t);i?x.lineTo(xx,yy):x.moveTo(xx,yy);}
 x.strokeStyle=C.tealD;x.lineWidth=5;x.stroke();};
let EVE_MANUAL=false;
ANIM.key=(x,T)=>{const sl=document.getElementById('eve-sl');let p;if(EVE_MANUAL)p=+sl.value/100;else{p=Math.min(1,((T%16)/13));sl.value=p*100;}
 const d=Math.pow(10,-1+2*p),rho=interpLog(d);document.getElementById('eve-lab').textContent=d.toFixed(2)+' λ';document.getElementById('rho-v').textContent='ρ = '+rho.toFixed(2);
 const A=[110,110],B=[330,420];line(x,[A,B],'rgba(242,165,65,.7)',3,[10,10]);
 const px=250+110*Math.sin(TAU*T/6),py=250+50*Math.sin(TAU*T/4.3);dot(x,px,py,24,'#C9D6E2');label(x,'moving person',px,py-36,'20px '+SF,C.text,'center');
 router(x,A[0],A[1],C.amber);label(x,'Alice',A[0],A[1]+52,'700 24px '+SF,C.navy,'center');
 phone(x,B[0],B[1],C.tealD,0);label(x,'Bob',B[0],B[1]+62,'700 24px '+SF,C.navy,'center');
 const ex=B[0]+70+150*(Math.log10(d)+1);dot(x,ex,B[1],22,C.coralD);label(x,'Eve',ex,B[1]+58,'700 24px '+SF,C.coralD,'center');
 line(x,[[B[0]+26,B[1]-44],[ex-14,B[1]-44]],C.text,2);label(x,d.toFixed(2)+' λ',(B[0]+ex)/2,B[1]-56,'600 22px '+SF,C.navy,'center');
 const X0=860,X1=1640,Y0=20,Y1=500,lx=v=>X0+(Math.log10(v)+1)/2*(X1-X0),ly=v=>Y1-(v+.1)/1.15*(Y1-Y0);
 rr(x,X0-20,Y0-10,X1-X0+40,Y1-Y0+60,16);x.fillStyle='#FFFFFF';x.fill();x.strokeStyle='#DCE4E8';x.lineWidth=2;x.stroke();
 [0.1,1,10].forEach(v=>{line(x,[[lx(v),Y0],[lx(v),Y1]],'#EEF2F4',2);label(x,v+'λ',lx(v),Y1+34,'20px '+SF,C.text,'center');});
 [0,0.5,1].forEach(v=>{line(x,[[X0,ly(v)],[X1,ly(v)]],'#EEF2F4',2);label(x,v.toFixed(1),X0-8,ly(v)+7,'18px '+SF,C.text,'right');});
 x.beginPath();for(let i=0;i<=300;i++){const v=Math.pow(10,-1+2*i/300),y=ly(Math.pow(J0(TAU*v),2));i?x.lineTo(lx(v),y):x.moveTo(lx(v),y);}x.strokeStyle='rgba(91,107,122,.7)';x.lineWidth=2;x.setLineDash([7,7]);x.stroke();x.setLineDash([]);
 label(x,'Clarke model',lx(0.12),ly(0.62),'20px '+SF,C.slate);
 line(x,[[lx(.5),Y0],[lx(.5),Y1]],C.coralD,2,[4,6]);label(x,'λ/2',lx(.5)+8,Y0+26,'600 20px '+SF,C.coralD);
 line(x,[[lx(1.5),Y0],[lx(1.5),Y1]],C.tealD,2);label(x,'1.5λ',lx(1.5)+8,Y0+26,'600 20px '+SF,C.tealD);
 const D=DATA.eveD,Cc=DATA.eveC;x.beginPath();let n=0;for(let i=0;i<D.length&&D[i]<=d+1e-9;i++){n?x.lineTo(lx(D[i]),ly(Cc[i])):x.moveTo(lx(D[i]),ly(Cc[i]));n++;}
 if(n){x.lineTo(lx(d),ly(rho));x.strokeStyle=C.tealD;x.lineWidth=4;x.stroke();}
 for(let i=0;i<D.length&&D[i]<=d+1e-9;i++)dot(x,lx(D[i]),ly(Cc[i]),7,C.tealD);
 dot(x,lx(d),ly(rho),14,C.coralD);label(x,'— ray-traced Bob–Eve correlation',X1-6,Y1-14,'600 20px '+SF,C.tealD,'right');};

/* ---------- engine ---------- */
const S=[...document.querySelectorAll('#stage > section')];let cur=0,step=0,active=[];
function frags(sec){return[...sec.querySelectorAll('.fragment')].map(e=>[e]);}
function countUp(sec){sec.querySelectorAll('.cnt').forEach(el=>{const v=+el.dataset.v,d=+(el.dataset.d||0),pre=el.dataset.pre||'',suf=el.dataset.suf||'',t0=performance.now();
 (function tick(now){const u=Math.min(1,(now-t0)/1400),e=1-Math.pow(1-u,3);el.textContent=pre+(v*e).toFixed(d)+suf;if(u<1)requestAnimationFrame(tick);})(t0);});}
function startAnims(sec){active=[...sec.querySelectorAll('canvas.anim')].map(cv=>({cv,x:cv.getContext('2d'),f:ANIM[cv.dataset.anim],st:{},t0:performance.now()}));}
function loop(now){active.forEach(a=>{if(a.f){a.x.clearRect(0,0,a.cv.width,a.cv.height);a.f(a.x,(now-a.t0)/1000,a.st,a.cv);}});requestAnimationFrame(loop);}
requestAnimationFrame(loop);
function show(n,s){n=Math.max(0,Math.min(S.length-1,n));S.forEach((x,i)=>{if(i!==n){x.hidden=true;x.classList.remove('in');}});
 const sec=S[n],g=frags(sec);g.forEach((gr,i)=>gr.forEach(e=>e.classList.toggle('visible',i<s)));
 if(n!==cur||sec.hidden){sec.hidden=false;void sec.offsetWidth;sec.classList.add('in');startAnims(sec);countUp(sec);if(sec.id==='key')EVE_MANUAL=false;}
 cur=n;step=s;document.getElementById('bar').style.width=((n+1)/S.length*100)+'%';
 document.getElementById('hud').textContent=(n+1)+' / '+S.length+'  ·  ← → navigate · F fullscreen · N notes · ? help';
 const a=sec.querySelector('aside');document.getElementById('notes').textContent=a?a.textContent:'';history.replaceState(null,'','#'+(n+1));}
function next(){const g=frags(S[cur]);if(step<g.length){g[step].forEach(e=>e.classList.add('visible'));step++;}else if(cur<S.length-1)show(cur+1,0);}
function prev(){if(step>0){step--;frags(S[cur])[step].forEach(e=>e.classList.remove('visible'));}else if(cur>0)show(cur-1,frags(S[cur-1]).length);}
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);document.getElementById('stage').style.transform=`translate(-50%,-50%) scale(${k})`;}
addEventListener('resize',fit);fit();
addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;const k=e.key;
 if(['ArrowRight','ArrowDown',' ','PageDown','Enter'].includes(k)){e.preventDefault();next();}
 else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(k)){e.preventDefault();prev();}
 else if(k==='Home')show(0,0);else if(k==='End')show(S.length-1,0);
 else if(k==='f'||k==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();}
 else if(k==='n'||k==='N'){const x=document.getElementById('notes');x.style.display=x.style.display==='block'?'none':'block';}
 else if(k==='?'||k==='h'||k==='H'){const x=document.getElementById('help');x.style.display=x.style.display==='flex'?'none':'flex';}
 else if(k==='Escape'){document.getElementById('help').style.display='none';}});
addEventListener('click',e=>{if(e.target.closest('#notes,.ctl,button,input,a'))return;(e.clientX<innerWidth*.25)?prev():next();});
document.querySelectorAll('#fbtns button').forEach(b=>b.addEventListener('click',()=>{FGHZ=+b.dataset.f;document.querySelectorAll('#fbtns button').forEach(o=>o.classList.toggle('on',o===b));}));
document.getElementById('eve-sl').addEventListener('input',()=>{EVE_MANUAL=true;});
let tx=null;addEventListener('touchstart',e=>{tx=e.touches[0].clientX},{passive:true});
addEventListener('touchend',e=>{if(tx===null||e.target.closest('.ctl'))return;const dx=e.changedTouches[0].clientX-tx;if(Math.abs(dx)>40){dx<0?next():prev();}tx=null;});
const h=parseInt(location.hash.slice(1));show(isNaN(h)?0:h-1,0);
</script></body></html>
"""

html = HTML.replace("__DATA__", json.dumps(DATA)).replace("{{BAND}}", band_bars()).replace("{{GUARD}}", GB).replace("{{GUARDLAB}}", GL)
for name in ("fig_scene_render.png", "fig_radiomap.png", "fig_coverage.png", "fig_roc.png", "fig_doppler.png"):
    html = html.replace("{{" + name + "}}", img(name))
assert "{{" not in html, "unfilled placeholder"
open(OUT, "w", encoding="utf-8").write(html)
print("saved", OUT, f"{len(html)/1e6:.2f} MB")
