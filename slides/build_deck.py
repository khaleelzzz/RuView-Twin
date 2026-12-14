"""Builds the defence deck RuView_Twin_Defense.pptx (16:9) with python-pptx."""
import os, json
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
OUT = os.path.join(ROOT, "slides", "RuView_Twin_Defense.pptx")
S = json.load(open(os.path.join(ROOT, "results", "stats.json")))

# ---------------------------------------------------------------- palette
NAVY, NAVY2 = "0B1F33", "13304D"
TEAL, TEAL_L = "0E8A8F", "7FD1CF"
AMBER = "F2A541"
CORAL = "E4572E"
INK, MUTED = "1B2B3A", "5B6B7A"
TINT, TINT2 = "EEF5F6", "FDF3E3"
WHITE = "FFFFFF"
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5
_count = [0]


def rgb(h): return RGBColor.from_string(h)


def bg(slide, color):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = rgb(color)


def txt(slide, x, y, w, h, runs, size=16, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, italic=False, name=None, line=1.0):
    """runs: str | list of paragraphs; a paragraph is str or list of (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align; para.line_spacing = line
        segs = p if isinstance(p, list) else [(p, {})]
        for t, o in segs:
            r = para.add_run(); r.text = t
            f = r.font; f.name = o.get("font", font); f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold); f.italic = o.get("italic", italic)
            f.color.rgb = rgb(o.get("color", color))
        if isinstance(p, list) and p and p[0][1].get("space"):
            para.space_after = Pt(p[0][1]["space"])
    return tb


def shape(slide, kind, x, y, w, h, fill=None, line=None, lw=1.0, name=None):
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: s.name = name
    if fill: s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else: s.fill.background()
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
    else: s.line.fill.background()
    s.shadow.inherit = False
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = 0.08
    return s


def card(slide, x, y, w, h, fill=TINT, name=None):
    return shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=fill, name=name)


def badge(slide, x, y, d, label, fill=TEAL, color=WHITE, size=16, name=None):
    c = shape(slide, MSO_SHAPE.OVAL, x, y, d, d, fill=fill, name=name)
    tf = c.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label; r.font.size = Pt(size); r.font.bold = True
    r.font.color.rgb = rgb(color); r.font.name = HEAD
    return c


def rings(slide, cx, cy, radii, color, lw=1.25):
    """Concentric radio-wave rings: the deck's motif."""
    for i, rr in enumerate(radii):
        shape(slide, MSO_SHAPE.OVAL, cx - rr, cy - rr, 2 * rr, 2 * rr, line=color, lw=lw, name=f"Wave ring {i+1}")


def pic(slide, path, x, y, w=None, h=None, name=None):
    iw, ih = Image.open(path).size
    if w and not h: h = w * ih / iw
    if h and not w: w = h * iw / ih
    p = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    p.name = name or os.path.basename(path)
    return p, w, h


def fig(n): return os.path.join(FIG, n)


def new_slide(dark=False, kicker=None, title=None, notes=""):
    s = prs.slides.add_slide(BLANK); _count[0] += 1
    bg(s, NAVY if dark else WHITE)
    if kicker:
        txt(s, 0.6, 0.38, 9, 0.3, kicker.upper(), size=12, color=TEAL if not dark else TEAL_L, bold=True, name="Kicker")
    if title:
        txt(s, 0.6, 0.68, 12.1, 0.8, title, size=32, color=INK if not dark else WHITE, bold=True, font=HEAD, name="Title")
    if not dark or _count[0] > 1:
        txt(s, 11.4, 7.02, 1.35, 0.3, f"RuView-Twin  ·  {_count[0]}", size=10, color=MUTED if not dark else TEAL_L,
            align=PP_ALIGN.RIGHT, name="Footer")
    s.notes_slide.notes_text_frame.text = notes
    return s


def stat(slide, x, y, w, big, label, color=TEAL, big_size=40, label_size=13, name="Stat"):
    txt(slide, x, y, w, 0.75, big, size=big_size, color=color, bold=True, font=HEAD, name=name + " value")
    txt(slide, x, y + 0.78, w, 0.7, label, size=label_size, color=MUTED, name=name + " label")


def bullets(slide, x, y, w, h, items, size=16, color=INK, gap=8, dot=TEAL):
    """Icon-free bullet rows using a small coloured circle."""
    yy = y
    for head, body in items:
        shape(slide, MSO_SHAPE.OVAL, x, yy + 0.09, 0.16, 0.16, fill=dot, name="Bullet dot")
        paras = [[(head, {"bold": True, "size": size})]]
        if body: paras.append([(body, {"size": size - 2, "color": MUTED})])
        txt(slide, x + 0.32, yy, w - 0.32, 1.0, paras, size=size, color=color)
        yy += 0.42 + (0.32 if body else 0) + gap / 72


# ====================================================================== 1 Title
s = new_slide(dark=True, notes=(
    "السلام عليكم. اسمي خليل غزال، وهذا مشروع مساق الاتصالات اللاسلكية. "
    "عنوانه RuView-Twin: توأم رقمي فيزيائي لتقنية استشعار WiFi باستخدام Sionna من NVIDIA. "
    "سأشرح أولاً المشروع الأصلي RuView، ثم فكرتي الجديدة، ثم النتائج، وأخيراً الجزء الأمني."))
rings(s, 11.2, 3.75, [0.6, 1.2, 1.8, 2.4, 3.0, 3.6], TEAL, lw=1.0)
badge(s, 10.85, 3.4, 0.7, "", fill=AMBER, name="Signal source")
txt(s, 0.8, 1.35, 8.2, 0.4, "WIRELESS COMMUNICATIONS  ·  COURSE PROJECT", size=13, color=TEAL_L, bold=True)
txt(s, 0.8, 1.9, 8.4, 2.0, "RuView-Twin", size=60, color=WHITE, bold=True, font=HEAD)
txt(s, 0.8, 2.95, 8.0, 1.6, "A Sionna-RT digital twin for physics-grounded WiFi CSI sensing and channel-based secret keys",
    size=22, color="D6E4EE", font=HEAD, line=1.1)
txt(s, 0.8, 5.35, 7.5, 1.0, [[("Khaleel Ghazal", {"bold": True, "size": 18, "color": WHITE})],
                              [("An-Najah National University  ·  Instructor: Dr. Jehad Hamamreh", {"size": 14, "color": "9FB3C4"})]])

# ====================================================================== 2 Agenda
s = new_slide(kicker="Roadmap", title="What this talk covers", notes=(
    "خطة العرض: ست محطات. أولاً ما هو RuView وما هي مشكلته. ثانياً فكرتي: توأم رقمي بـ Sionna. "
    "ثالثاً اكتشاف أن تتبع الأشعة وحده يفشل والنموذج الهجين. رابعاً نتائج الاستشعار. "
    "خامساً الفكرة الأمنية: توليد مفتاح تشفير من نفس القناة. وأخيراً الدروس والخلاصة."))
items = [("The original project", "RuView: WiFi as a camera-free sensor"),
         ("Our idea", "A physics-based digital twin in Sionna RT"),
         ("A negative result", "Ray tracing alone misses millimetre motion"),
         ("Sensing results", "Vital signs, presence, placement, Doppler"),
         ("New security idea", "The sensing channel as a secret key"),
         ("Lessons & conclusion", "What RuView should change")]
for i, (h, b) in enumerate(items):
    col, row = i % 3, i // 3
    x, y = 0.6 + col * 4.1, 1.95 + row * 2.45
    card(s, x, y, 3.8, 2.1, fill=TINT if row == 0 else TINT2, name=f"Agenda card {i+1}")
    badge(s, x + 0.3, y + 0.3, 0.62, f"{i+1}", fill=TEAL if row == 0 else AMBER, size=18)
    txt(s, x + 0.3, y + 1.08, 3.3, 0.45, h, size=19, bold=True, font=HEAD)
    txt(s, x + 0.3, y + 1.5, 3.3, 0.55, b, size=14, color=MUTED)

# ====================================================================== 3 RuView
s = new_slide(kicker="1 · The original project", title="RuView turns ordinary WiFi into a sensor", notes=(
    "RuView هو أعلى مستودع نجوماً تحت topic اسمه wifi-security على GitHub. "
    "الفكرة: كل حزمة WiFi فيها تقدير للقناة لكل subcarrier اسمه CSI. عندما يتحرك إنسان أو حتى يتنفس تتغير أطوال المسارات فيتغير الـ CSI. "
    "RuView يستخدم شرائح ESP32 رخيصة (حوالي 9 دولار) ويستخرج: الوجود، التنفس بين 0.1 و0.5 هرتز، النبض بين 0.8 و2 هرتز، السقوط، ووضعية الجسم 17 نقطة. رخصته MIT."))
caps = [("Presence", "Who is in the room, how many"), ("Breathing", "0.1 – 0.5 Hz band of CSI phase"),
        ("Heart rate", "0.8 – 2.0 Hz band"), ("Activity & pose", "Falls, gait, 17-keypoint pose")]
for i, (h, b) in enumerate(caps):
    y = 1.85 + i * 1.18
    card(s, 0.6, y, 6.1, 1.0, name=f"Capability {i+1}")
    badge(s, 0.85, y + 0.2, 0.6, h[0], fill=TEAL if i % 2 == 0 else NAVY2, size=18)
    txt(s, 1.7, y + 0.16, 4.8, 0.4, h, size=18, bold=True, font=HEAD)
    txt(s, 1.7, y + 0.55, 4.8, 0.4, b, size=14, color=MUTED)
card(s, 7.2, 1.85, 5.5, 4.55, fill=NAVY, name="Hardware panel")
rings(s, 9.95, 3.2, [0.35, 0.7, 1.05], TEAL_L, lw=1.0)
badge(s, 9.75, 3.0, 0.4, "", fill=AMBER, name="ESP32 node")
txt(s, 7.6, 4.45, 4.8, 0.4, "ESP32-S3 node streams CSI", size=17, color=WHITE, bold=True, font=HEAD)
for j, (v, l) in enumerate([("~$9", "per node"), ("52", "subcarriers"), ("MIT", "open source")]):
    txt(s, 7.6 + j * 1.65, 5.05, 1.6, 0.6, v, size=28, color=AMBER, bold=True, font=HEAD)
    txt(s, 7.6 + j * 1.65, 5.7, 1.6, 0.4, l, size=13, color="9FB3C4")

# ====================================================================== 4 Gap
s = new_slide(kicker="1 · The problem", title="Its accuracy rests on synthetic data with unchecked physics", notes=(
    "المشكلة: RuView نفسه يقول إن كثيراً من أرقام دقته مأخوذة من عالم RF صناعي، ولم يتم التحقق منها على بيانات حقيقية، "
    "ونموذج الوضعية على الجهاز دقته PCK@20 فقط 3%. "
    "فيبقى سؤالان: لماذا يعمل الاستشعار حيث يعمل؟ وكيف نبني عالماً صناعياً صحيحاً فيزيائياً؟ "
    "والسؤالان من صميم مادة المساق: نمذجة القناة."))
card(s, 0.6, 1.9, 6.0, 4.5, fill=TINT2, name="Quote card")
txt(s, 0.95, 2.15, 5.4, 0.8, "“", size=72, color=AMBER, bold=True, font=HEAD)
txt(s, 0.95, 3.0, 5.4, 1.6, "Many accuracy figures come from a physics-guided synthetic RF world and still await real-data validation.",
    size=20, color=INK, font=HEAD, italic=True, line=1.1)
txt(s, 0.95, 5.35, 5.4, 0.8, "Paraphrased from the RuView documentation; the on-device pose model reports PCK@20 = 3%.",
    size=13, color=MUTED)
for i, (q, d) in enumerate([("Why does sensing work where it works?", "Geometry, wavelength, Fresnel zones"),
                            ("How should a synthetic world be built?", "So that models transfer to real rooms")]):
    y = 1.9 + i * 2.3
    badge(s, 7.1, y, 0.75, "?", fill=CORAL, size=24)
    txt(s, 8.1, y - 0.02, 4.6, 0.9, q, size=21, bold=True, font=HEAD)
    txt(s, 8.1, y + 0.95, 4.6, 0.5, d, size=15, color=MUTED)
txt(s, 7.1, 6.0, 5.6, 0.5, "Both are channel-modelling questions: the subject of this course.", size=15, color=TEAL, bold=True)

# ====================================================================== 5 Idea
s = new_slide(kicker="2 · Our idea", title="RuView-Twin: let physics generate the CSI", notes=(
    "فكرتي: بدل البيانات الصناعية غير المتحقق منها، أبني توأماً رقمياً للغرفة باستخدام NVIDIA Sionna RT، وهو تتبع أشعة يعمل على GPU. "
    "وأستخدم التوأم لثلاثة أشياء: أولاً تفسير سلوك RuView بفيزياء المساق. ثانياً كشف خطأ في طريقة توليد البيانات وإصلاحه. "
    "ثالثاً فكرة جديدة: استخدام نفس الـ CSI لتوليد مفتاح تشفير سري، وهذا يربط المشروع بالـ wifi-security وبأبحاث WISLAB."))
pillars = [("Explain", "Tie every RuView design choice to course physics: λ, multipath, Doppler, Fresnel zones", TEAL),
           ("Fix", "Show that ray tracing alone fails for vital signs, and validate a hybrid model", NAVY2),
           ("Secure", "Reuse the same CSI as a source of secret keys, and test the λ/2 rule", AMBER)]
for i, (h, b, c) in enumerate(pillars):
    x = 0.6 + i * 4.1
    card(s, x, 2.0, 3.8, 4.3, name=f"Pillar {i+1}")
    rings(s, x + 1.9, 3.05, [0.45, 0.7], c, lw=1.0)
    badge(s, x + 1.6, 2.75, 0.6, str(i + 1), fill=c, size=18)
    txt(s, x + 0.35, 4.0, 3.1, 0.5, h, size=24, bold=True, font=HEAD, align=PP_ALIGN.CENTER)
    txt(s, x + 0.35, 4.6, 3.1, 1.5, b, size=15, color=MUTED, align=PP_ALIGN.CENTER)
txt(s, 0.6, 6.5, 12.1, 0.4, "Tool: NVIDIA Sionna RT 1.1 — GPU ray tracer, running on a 4 GB laptop GPU (RTX 3050 Ti)",
    size=14, color=MUTED, align=PP_ALIGN.CENTER)

# ====================================================================== 6 Wavelength
w5, w2 = S["wavelength_cm"]["5.18 GHz (ch. 36)"], S["wavelength_cm"]["2.437 GHz (ch. 6)"]
p5, p2 = S["dphi_5mm_rad"]["5.18 GHz (ch. 36)"], S["dphi_5mm_rad"]["2.437 GHz (ch. 6)"]
s = new_slide(kicker="2 · Course foundation", title="Shorter wavelength, bigger phase swing", notes=(
    "من محاضرة 29 سبتمبر: الطول الموجي لامدا يساوي c على f. على 2.4 جيجا لامدا 12.3 سم، وعلى 5 جيجا 5.79 سم. "
    "حركة الصدر بمقدار d تغيّر طول المسار المنعكس بحوالي 2d، فالطور يتغير بمقدار 4 باي d على لامدا. "
    "لذلك 5 ملم تنفس تعطي 0.51 راديان على 2.4 و1.09 على 5 جيجا، أي ضعفين. والنبض 0.3 ملم يعطي أقل من 0.08 راديان، لذلك هو أصعب بكثير."))
txt(s, 0.6, 1.75, 5.2, 0.9, [[("Δφ = 4π Δd / λ", {"size": 34, "bold": True, "font": HEAD, "color": NAVY})]])
stat(s, 0.6, 2.85, 2.5, f"{w2:.1f} cm", "λ at 2.437 GHz", color=AMBER)
stat(s, 3.2, 2.85, 2.5, f"{w5:.2f} cm", "λ at 5.18 GHz", color=TEAL)
stat(s, 0.6, 4.45, 2.5, f"{p2:.2f} rad", "5 mm breath, 2.4 GHz", color=AMBER)
stat(s, 3.2, 4.45, 2.5, f"{p5:.2f} rad", "5 mm breath, 5 GHz", color=TEAL)
txt(s, 0.6, 6.15, 5.3, 0.6, "Heartbeat (0.3 mm) gives under 0.08 rad: much harder to see.", size=14, color=CORAL, bold=True)
pic(s, fig("fig_wavelength.png"), 6.1, 2.3, w=6.7)

# ====================================================================== 7 Architecture (native shapes)
s = new_slide(kicker="2 · System design", title="How the twin produces realistic CSI", notes=(
    "المعمارية: نبدأ بالمشهد: غرفة 10 في 10 في 5 متر بجدران خرسانية حسب ITU، ونقطة وصول، ومستقبل بهوائيين. "
    "Sionna RT يحسب مسارات الغرفة وحجب الجسم لها. ونموذج نقاط التشتت يحسب حركة الجسم الدقيقة. مجموعهما هو الـ CSI على 52 subcarrier. "
    "ثم نضيف عيوب الكرت الحقيقية: CFO و STO و AGC والضجيج. ثم نطبق خط معالجة شبيه بـ RuView ونخرج التنفس والوجود والدوبلر. "
    "ومن نفس الـ CSI نولد المفتاح السري ونختبر المتنصت."))


def node(x, y, w, h, head, sub, fill, fc=WHITE, sc="D6E4EE"):
    card(s, x, y, w, h, fill=fill, name=f"Block {head}")
    txt(s, x + 0.15, y + 0.15, w - 0.3, 0.4, head, size=15, bold=True, color=fc, font=HEAD, align=PP_ALIGN.CENTER)
    txt(s, x + 0.15, y + 0.58, w - 0.3, h - 0.65, sub, size=12, color=sc, align=PP_ALIGN.CENTER)


def arrow(x1, y1, x2, y2, color=MUTED):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(2)
    ln = c.line._get_or_add_ln(); tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle"}); ln.append(tail)
    c.name = "Flow arrow"


node(0.6, 2.75, 2.0, 1.4, "Scene", "10×10×5 m room\nconcrete walls", NAVY)
node(3.1, 1.85, 2.4, 1.4, "Sionna RT", "room multipath +\nbody shadowing", TEAL)
node(3.1, 3.7, 2.4, 1.4, "Body model", "96 scatterers\nchest motion d(t)", CORAL)
node(6.0, 2.75, 1.9, 1.4, "CSI", "52 subcarriers\n× 2 antennas", NAVY2)
node(8.4, 2.75, 1.9, 1.4, "Impairments", "CFO, STO,\nAGC, noise", "5B6B7A")
node(10.8, 1.75, 1.95, 1.15, "Vital signs", "BR, HR", TINT, fc=INK, sc=MUTED)
node(10.8, 3.05, 1.95, 1.15, "Presence", "ROC", TINT, fc=INK, sc=MUTED)
node(10.8, 4.35, 1.95, 1.15, "Doppler", "activity", TINT, fc=INK, sc=MUTED)
node(6.0, 5.2, 4.3, 1.2, "Key generation", "Alice–Bob reciprocity · Eve at 0.1–10 λ", AMBER, fc=INK, sc=INK)
arrow(2.6, 3.3, 3.1, 2.55); arrow(2.6, 3.6, 3.1, 4.4)
arrow(5.5, 2.55, 6.0, 3.3); arrow(5.5, 4.4, 6.0, 3.6)
arrow(7.9, 3.45, 8.4, 3.45)
arrow(10.3, 3.2, 10.8, 2.35); arrow(10.3, 3.45, 10.8, 3.62); arrow(10.3, 3.7, 10.8, 4.9)
arrow(6.95, 4.15, 6.95, 5.2)

# ====================================================================== 8 Scene
s = new_slide(kicker="2 · The digital twin", title="The room, rendered by Sionna RT", notes=(
    "هذه صورة الغرفة من Sionna نفسها بعد قص السقف. النقطة الحمراء هي نقطة الوصول Alice، والخضراء هي المستقبل Bob، والشكل البيضاوي هو جسم الإنسان. "
    "الخطوط هي المسارات: المباشر والانعكاسات. المحاكاة تأخذ حوالي ربع ثانية لكل تتبع على كرت شاشة اللابتوب."))
pic(s, fig("fig_scene_render.png"), 0.6, 1.7, h=5.2)
rows = [("Carrier", "2.437 GHz (ch. 6) and 5.18 GHz (ch. 36)"), ("CSI", "52 subcarriers, 312.5 kHz spacing"),
        ("Antennas", "AP: 1 · station: 2 at λ/2"), ("Ray tracing", "LOS + specular, up to 4 bounces"),
        ("Body", "ellipsoid + 96 scatterers, RCS 0.5 m²"), ("Speed", "≈ 0.25 s per trace on GPU")]
card(s, 8.1, 1.7, 4.6, 5.2, name="Parameter card")
for i, (k, v) in enumerate(rows):
    y = 1.95 + i * 0.8
    txt(s, 8.4, y, 4.1, 0.35, k, size=13, color=TEAL, bold=True)
    txt(s, 8.4, y + 0.3, 4.1, 0.45, v, size=15)

# ====================================================================== 9 SBR fails
zero = S["validate"]["H_sbr"]["frac_zero_steps"] * 100
s = new_slide(kicker="3 · A negative result", title="Pure ray tracing cannot see a breathing chest", notes=(
    "أول اكتشاف مهم: جربت أن أحرك جسماً عازلاً بخطوات ربع ملم في Sionna. "
    "تتبع الأشعة SBR يجد الانعكاس من جسم منحنٍ فقط إذا كان وجه الشبكة موجهاً بالضبط نحو المستقبل، فالمسارات تظهر وتختفي. "
    "النتيجة: في 92.5% من الخطوات لم يتغير الطور إطلاقاً، والباقي قفزات. الخط الأحمر درجات بينما الفيزياء تقول يجب أن يتغير بسلاسة. "
    "معنى ذلك أن أي بيانات تنفس صناعية مولدة بهذه الطريقة خاطئة فيزيائياً، وهذه نقطة ضعف مباشرة في RuView."))
stat(s, 0.6, 1.85, 3.6, f"{zero:.1f}%", "of 0.25 mm steps: CSI phase did not change at all", color=CORAL, big_size=54)
bullets(s, 0.6, 3.75, 3.7, 2.8, [("Facets switch paths on and off", "a curved body reflects only at exact angles"),
                                 ("Result: a staircase", "physics requires a smooth 4πΔd/λ change"),
                                 ("Synthetic vital-sign data from SBR is wrong", None)], size=15, dot=CORAL)
pic(s, fig("fig_validate.png"), 4.6, 2.2, w=8.1)

# ====================================================================== 10 Hybrid model
s = new_slide(kicker="3 · The fix", title="Hybrid model: rays for the room, scatterers for the body", notes=(
    "الحل نموذج هجين. القناة الكلية تساوي جزء البيئة زائد جزء الجسم. "
    "جزء البيئة يحسبه Sionna RT: مسارات الغرفة، والجسم داخل المحاكي مادة ممتصة تحجب فقط بدون انعكاسات وهمية. "
    "جزء الجسم: 96 نقطة على سطح الصدر تتحرك مع التنفس، وكل نقطة تحسبها معادلة الرادار ثنائي الموقع. "
    "تحققت من النموذج: في حالة خط النظر يطابق Sionna تماماً في السعة وبخطأ طور 1.4 ملي راديان فقط."))
txt(s, 0.6, 1.8, 12.1, 0.8, [[("H", {"color": NAVY}), ("k", {"size": 20, "color": NAVY}), ("(t)  =  ", {"color": NAVY}),
                              ("H", {"color": TEAL}), ("env", {"size": 20, "color": TEAL}), ("  +  ", {"color": NAVY}),
                              ("H", {"color": CORAL}), ("body", {"size": 20, "color": CORAL})]],
    size=40, bold=True, font=HEAD, align=PP_ALIGN.CENTER)
for i, (h, items, c, fillc) in enumerate([
        ("Environment term · Sionna RT", [("Room multipath", "walls, floor, ceiling, up to 4 bounces"),
                                          ("Body as a lossy shadow volume", "blocks paths, no fake facet reflections")], TEAL, TINT),
        ("Body term · bistatic radar equation", [("96 points on the chest surface", "each moves with the breathing d(t)"),
                                                 ("RCS 0.5 m², random roughness", "single-bounce scattering")], CORAL, "FCEDE8")]):
    x = 0.6 + i * 6.25
    card(s, x, 2.9, 5.85, 2.75, fill=fillc, name=f"Term card {i+1}")
    txt(s, x + 0.35, 3.1, 5.2, 0.45, h, size=18, bold=True, font=HEAD, color=c)
    bullets(s, x + 0.35, 3.7, 5.2, 1.9, items, size=15, dot=c)
card(s, 0.6, 5.95, 12.1, 0.85, fill=NAVY, name="Validation banner")
txt(s, 0.9, 6.05, 11.5, 0.65, [[("Validated against Sionna:  ", {"color": TEAL_L, "bold": True}),
                                ("identical amplitude, phase error only 1.4 mrad", {"color": WHITE})]],
    size=18, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)

# ====================================================================== 11 Channel & path loss
rm, ch = S["radiomap"]["5GHz"], S["channel"]["5GHz_empty"]
s = new_slide(kicker="4 · Channel characterisation", title="The room obeys the course models", notes=(
    "توصيف القناة باستخدام خريطة الراديو من Sionna. أس فقد المسار n يساوي 1.73، أقل من 2، لأن الغرفة مغلقة والجدران تعيد الطاقة. "
    "والـ RMS delay spread حوالي 9.9 نانو ثانية، فعرض النطاق المترابط حوالي 20 إلى 32 ميغاهرتز. "
    "معنى ذلك أن قناة ESP32 بعرض 20 ميغا شبه مسطحة، والـ subcarriers مترابطة بقوة، ولهذا ينجح PCA ونأخذ كل رابع subcarrier للمفتاح. "
    "وحساب الـ link budget يعطي SNR حراري أكثر من 50 dB، فالمحدد الحقيقي هو عيوب الهاردوير."))
pic(s, fig("fig_radiomap.png"), 0.6, 1.75, w=8.3)
for i, (v, l, c) in enumerate([(f"n = {rm['n']:.2f}", "path-loss exponent (free space: 2)", TEAL),
                               (f"{ch['rms_delay_spread_ns']:.1f} ns", "RMS delay spread στ", NAVY),
                               ("20–32 MHz", "coherence bandwidth → 20 MHz CSI is nearly flat", AMBER),
                               ("> 50 dB", "thermal SNR: hardware limits CSI quality", CORAL)]):
    stat(s, 9.3, 1.75 + i * 1.3, 3.5, v, l, color=c, big_size=28, label_size=12)
txt(s, 0.6, 5.0, 8.3, 1.2, [[("L2–L3: ", {"bold": True, "color": TEAL}), ("log-distance path loss fitted to 9,604 radio-map cells.  ", {}),
                             ("L6: ", {"bold": True, "color": TEAL}), ("power-delay profile and B", {}), ("c", {"size": 11}),
                             (" ≈ 1/(5στ).", {})]], size=15, color=INK)

# ====================================================================== 12 Vital signs
br = S["breathing"]["5GHz_reference"]
s = new_slide(kicker="4 · Vital signs", title="Breathing and heartbeat recovered from impaired CSI", notes=(
    "نتيجة التنفس: شخص يتنفس 16.2 مرة في الدقيقة ونبضه 72، تسجيل 40 ثانية على 5 جيجا وSNR يساوي 20 dB. "
    "الطور الخام عشوائي تماماً بسبب CFO و STO، لكن ضرب الهوائيين بالمرافق يلغي هذه الإزاحات لأنها مشتركة. "
    "بعد PCA والفلترة: التنفس المقدر 16.1 والنبض 72.5، وارتباط شكل الموجة مع الحقيقة 0.989."))
pic(s, fig("fig_breathing.png"), 0.6, 1.65, w=8.6)
stat(s, 9.6, 1.75, 3.2, f"{br['BR_est_bpm']:.1f}", "breaths/min estimated (true 16.2)", color=TEAL, big_size=44)
stat(s, 9.6, 3.35, 3.2, f"{br['HR_est_bpm']:.1f}", "beats/min estimated (true 72)", color=CORAL, big_size=44)
stat(s, 9.6, 4.95, 3.2, f"r = {br['corr_with_truth']:.3f}", "waveform correlation, SNR 20 dB", color=NAVY, big_size=36)
txt(s, 0.6, 6.55, 8.6, 0.4, "Key step: z = H₁·H₂* cancels the random CFO/STO phase shared by both antennas.",
    size=14, color=MUTED, italic=True)

# ====================================================================== 13 5 vs 2.4
v = S["vital_vs_snr"]
r5 = v["antenna-ratio phase, 5 GHz"]["BR_success_pct"]; r2 = v["antenna-ratio phase, 2.4 GHz"]["BR_success_pct"]
raw = max(max(v["raw phase, 5 GHz"]["BR_success_pct"]), max(v["raw phase, 2.4 GHz"]["BR_success_pct"]))
i15 = v["antenna-ratio phase, 5 GHz"]["snr_db"].index(15)
s = new_slide(kicker="4 · Band choice", title="5 GHz wins, and phase sanitising is mandatory", notes=(
    "مقارنة عبر 30 سيناريو عشوائي و90 محاولة لكل نقطة. عند 15 dB نسبة النجاح 65.6% على 5 جيجا مقابل 21.1% على 2.4، كما تتوقع معادلة الطول الموجي. "
    "الطور الخام لا يتجاوز 4.4% أي مستوى الصدفة، فتنظيف الطور ضروري. والنبض أصعب بأكثر من 10 dB. "
    "والنافذة: على 5 جيجا تكفي 15 إلى 20 ثانية، أما 2.4 فتحتاج 40 ثانية."))
stat(s, 0.6, 1.8, 2.7, f"{r5[i15]:.1f}%", "success at 15 dB, 5 GHz", color=TEAL, big_size=46)
stat(s, 0.6, 3.4, 2.7, f"{r2[i15]:.1f}%", "success at 15 dB, 2.4 GHz", color=AMBER, big_size=46)
stat(s, 0.6, 5.0, 2.7, f"≤ {raw:.1f}%", "raw phase, any SNR (chance level)", color=CORAL, big_size=46)
pic(s, fig("fig_snr.png"), 3.7, 1.9, w=9.0)

# ====================================================================== 14 Placement
cv = S["coverage"]
s = new_slide(kicker="4 · Placement", title="Presence and breathing need opposite spots", notes=(
    "مسحت الجسم على شبكة 30 في 30، أي 900 موقع. الخريطة اليسرى: الوجود يُكشف أقوى على خط النظر لأن الجسم يحجب المسار المباشر. "
    "الخريطة اليمنى: حساسية التنفس عكس ذلك، ضعيفة جداً قرب خط النظر (0.0007 راديان داخل منطقة فرينل العاشرة) وأقوى بعيداً عنه (0.016). "
    "السبب: على خط النظر حركة الصدر تكون على قطع ناقص طول المسار فيه ثابت. هذه قاعدة عملية لمستخدمي RuView."))
pic(s, fig("fig_coverage.png"), 0.6, 1.7, w=7.9)
for i, (h, b, c) in enumerate([("On the LOS → presence", "the body blocks the direct path", TEAL),
                               ("Off the LOS → vital signs", f"{cv['dphi_outside_FZ10_rad']} vs {cv['dphi_inside_FZ10_rad']} rad per 5 mm", CORAL),
                               ("Why: Fresnel zones", "on the LOS the chest moves along constant path length", NAVY)]):
    y = 1.85 + i * 1.6
    card(s, 8.9, y, 3.85, 1.35, name=f"Takeaway {i+1}")
    txt(s, 9.15, y + 0.18, 3.4, 0.4, h, size=17, bold=True, font=HEAD, color=c)
    txt(s, 9.15, y + 0.62, 3.4, 0.7, b, size=14, color=MUTED)

# ====================================================================== 15 Presence + Doppler
roc, dop = S["presence_roc"], S["doppler"]
s = new_slide(kicker="4 · Presence and motion", title="Averaging finds still people; Doppler tracks walkers", notes=(
    "كشف الوجود لشخص ثابت: إطار واحد ضعيف، AUC تساوي 0.72 عند 20 dB، لكن متوسط ثانية واحدة (50 إطاراً) يرفعها إلى 0.996. "
    "الدوبلر: شخص يقترب ثم يقف ثم يبتعد. الطيف يتبع المعادلة الهندسية ويصل 27.1 هرتز، أقل من الحد 41.5 بسبب الزاوية ثنائية الموقع."))
pic(s, fig("fig_roc.png"), 0.6, 1.7, h=3.9)
pic(s, fig("fig_doppler.png"), 6.9, 1.7, h=3.9)
stat(s, 0.6, 5.75, 6.0, f"AUC {roc['20dB_W1']['AUC']:.2f} → {roc['20dB_W50']['AUC']:.3f}", "1 frame → 1 s average, SNR 20 dB",
     color=TEAL, big_size=28, label_size=13)
stat(s, 6.9, 5.75, 6.0, f"{dop['max_bistatic_doppler_Hz']} Hz", f"peak Doppler, matches −L̇/λ (bound {dop['bound_2v_over_lambda_Hz']} Hz)",
     color=AMBER, big_size=28, label_size=13)

# ====================================================================== 16 Section divider
s = new_slide(dark=True, notes=(
    "ننتقل الآن إلى الفكرة الجديدة: هل يمكن أن تكون نفس القناة التي نستشعر بها مصدراً لمفتاح تشفير سري؟ "
    "هذا يربط المشروع بموضوع wifi-security وبأبحاث الأمان في الطبقة الفيزيائية لدى WISLAB."))
rings(s, 2.4, 3.75, [0.5, 1.0, 1.5, 2.0, 2.5], AMBER, lw=1.0)
badge(s, 2.05, 3.4, 0.7, "5", fill=AMBER, color=NAVY, size=22)
txt(s, 5.6, 2.3, 7.2, 0.4, "NEW SECURITY IDEA", size=14, color=AMBER, bold=True)
txt(s, 5.6, 2.8, 7.2, 1.8, "The sensing channel as a secret key", size=44, color=WHITE, bold=True, font=HEAD, line=1.05)
txt(s, 5.6, 4.85, 7.0, 1.0, "Same CSI, second job: Alice and Bob share the randomness that a moving person creates.",
    size=18, color="D6E4EE")

# ====================================================================== 17 Key generation
kg = S["keygen"]; corr = kg["bob_eve_amp_corr"]; dl = kg["eve_d_lambda"]
s = new_slide(kicker="5 · Key generation", title="Alice and Bob agree — but a nearby Eve still listens", notes=(
    "الفكرة: القناة متبادلة، فـ Alice وBob يقيسان نفس العشوائية ويحولانها إلى بتات بمكمم بحزام حماية. "
    "عند 30 dB يختلفان فقط في 3.5% من البتات، وهذا يصححه الـ reconciliation. "
    "لكن المفاجأة: Eve على بعد نصف طول موجة (2.9 سم) ارتباطها مع Bob 0.85، وتطابق حوالي 71% من البتات. "
    "نموذج Clarke يتوقع الاستقلال عند 0.38 لامدا، لكن عندنا الارتباط لا ينخفض إلا بعد 1.5 لامدا. "
    "السبب: مصدر العشوائية شخص واحد يُرى من زاوية ضيقة، وليس تشتتاً من كل الاتجاهات."))
pic(s, fig("fig_keygen.png"), 0.6, 1.75, w=8.6)
stat(s, 9.6, 1.75, 3.2, f"{kg['snr30']['KDR_alice_bob']*100:.1f}%", "Alice–Bob disagreement at 30 dB", color=TEAL, big_size=40)
stat(s, 9.6, 3.3, 3.2, f"ρ = {corr[dl.index(0.5)]:.2f}", "Eve at λ/2 (2.9 cm) still correlated", color=CORAL, big_size=36)
stat(s, 9.6, 4.85, 3.2, "> 1.5 λ", "needed before Eve decorrelates (Clarke: 0.38 λ)", color=NAVY, big_size=36)
card(s, 0.6, 5.0, 8.6, 1.5, fill=TINT2, name="Finding card")
txt(s, 0.9, 5.15, 8.0, 1.25, [[("Finding: ", {"bold": True, "color": CORAL}),
                               ("the textbook λ/2 rule fails when one person is the only source of randomness.", {})]],
    size=17, anchor=MSO_ANCHOR.MIDDLE)

# ====================================================================== 18 Leakage + guard band
g = S["guard"]
s = new_slide(kicker="5 · Security analysis", title="Quantiser tuning fixes reliability, not secrecy", notes=(
    "تحليل معلوماتي: من معادلة السعة، Eve على بعد نصف لامدا تعرف 0.92 بت لكل عينة، وعلى 1.5 لامدا فقط 0.04. "
    "وحزام الحماية في المكمم: توسيعه يخفض اختلاف Alice وBob من 0.317 إلى 0.013، لكنه يقلل البتات من 13 إلى 1.58 لكل probe، "
    "ولا يحمي من Eve القريبة، فاختلافها يبقى بين 0.27 و0.37. الخلاصة: الأمان يأتي من المسافة أو من عشوائية أكثر، مثل القفز بين القنوات."))
pic(s, fig("fig_guard.png"), 0.6, 1.85, h=4.1)
card(s, 7.3, 1.75, 5.4, 2.15, name="Leakage card")
txt(s, 7.6, 1.9, 4.9, 0.4, "Eve's information  I = −½ log₂(1−ρ²)", size=16, bold=True, font=HEAD, color=NAVY)
for j, (val, lab, c) in enumerate([("0.92", "bits/sample at λ/2", CORAL), ("0.04", "bits/sample at 1.5 λ", TEAL)]):
    txt(s, 7.6 + j * 2.5, 2.45, 2.3, 0.7, val, size=36, bold=True, font=HEAD, color=c)
    txt(s, 7.6 + j * 2.5, 3.2, 2.3, 0.5, lab, size=13, color=MUTED)
bullets(s, 7.3, 4.25, 5.4, 2.5, [
    (f"Guard band α: 0 → 0.8", f"Alice–Bob KDR {g['KDR_AB'][0]:.3f} → {g['KDR_AB'][4]:.3f}"),
    (f"Key rate drops", f"{g['bits_per_probe'][0]:.0f} → {g['bits_per_probe'][4]:.2f} bits per probe"),
    ("Eve at λ/2 unaffected", "KDR stays 0.27–0.37 for every α")], size=15)

# ====================================================================== 19 Lessons
s = new_slide(kicker="6 · Lessons", title="Four recommendations for RuView", notes=(
    "الدروس لمشروع RuView: أولاً لا تولّد بيانات حركة دقيقة بتتبع الأشعة وحده، استخدم نموذجاً هجيناً. "
    "ثانياً فضّل 5 جيجا أو 6 جيجا للعلامات الحيوية. ثالثاً تنظيف الطور يحتاج سلسلتي راديو بساعة مشتركة، وهذا تحدٍ لـ ESP32 بهوائي واحد. "
    "رابعاً ضع الحساس حسب خرائط فرينل: خط النظر للوجود، وخارجه للتنفس."))
recs = [("Hybrid synthetic data", "Never generate micro-motion CSI from ray tracing alone", CORAL),
        ("Prefer 5 / 6 GHz", "2.1× phase sensitivity; shorter windows suffice", TEAL),
        ("Two RF chains", "Antenna-ratio sanitising needs a shared clock", NAVY2),
        ("Fresnel-aware placement", "LOS for presence, off-axis for breathing", AMBER)]
for i, (h, b, c) in enumerate(recs):
    col, row = i % 2, i // 2
    x, y = 0.6 + col * 6.2, 1.95 + row * 2.55
    card(s, x, y, 5.9, 2.3, name=f"Recommendation {i+1}")
    badge(s, x + 0.35, y + 0.67, 0.95, str(i + 1), fill=c, size=26)
    txt(s, x + 1.6, y + 0.5, 4.0, 0.5, h, size=21, bold=True, font=HEAD)
    txt(s, x + 1.6, y + 1.08, 4.0, 0.9, b, size=15, color=MUTED)

# ====================================================================== 20 Limits & future
s = new_slide(kicker="6 · Honest limits", title="Limitations and next steps", notes=(
    "حدود العمل بصراحة: التشتت من الجسم بارتداد واحد، والغرفة فارغة بلا أثاث، ولا يوجد تشتت منتشر من الجدران، والأهم: لم أتحقق بعد على بيانات ESP32 حقيقية. "
    "الخطوة التالية: Sionna RT قابل للاشتقاق، فيمكن معايرة المواد والـ RCS من عدد قليل من القياسات الحقيقية، ثم تدريب نماذج RuView على بيانات صناعية معايرة، "
    "وربطه بتوأم شبكة كامل مثل Tiny-Twin."))
for i, (head, items, c, fl) in enumerate([
        ("Limitations", [("Single-bounce body scattering", None), ("Empty room, no furniture", None),
                         ("No diffuse wall scattering", None), ("Not yet calibrated on real ESP32 data", None)], CORAL, "FCEDE8"),
        ("Next steps", [("Differentiable calibration", "learn materials and RCS from a few real traces"),
                        ("Sim-to-real pretraining", "train RuView models on calibrated twin data"),
                        ("Full-stack twin", "feed CSI into Tiny-Twin for end-to-end ISAC")], TEAL, TINT)]):
    x = 0.6 + i * 6.25
    card(s, x, 1.85, 5.85, 4.3, fill=fl, name=f"{head} card")
    txt(s, x + 0.4, 2.1, 5.0, 0.5, head, size=24, bold=True, font=HEAD, color=c)
    bullets(s, x + 0.4, 2.9, 5.1, 3.3, items, size=18, dot=c, gap=22)

# ====================================================================== 21 Conclusion
s = new_slide(dark=True, notes=(
    "الخلاصة في ثلاث نقاط: تتبع الأشعة وحده يفشل في الحركة الدقيقة والنموذج الهجين يصلحه ومتحقق منه. "
    "5 جيجا مع تنظيف الطور يعطي أفضل استشعار للعلامات الحيوية، والمكان يحدده فرينل. "
    "ونفس القناة تصلح كمفتاح سري لكن قاعدة نصف الطول الموجي لا تكفي داخل الغرف. شكراً لكم، وأنا جاهز للأسئلة."))
rings(s, 11.6, 6.4, [0.6, 1.2, 1.8, 2.4], TEAL, lw=1.0)
txt(s, 0.8, 0.9, 9, 0.4, "CONCLUSION", size=14, color=TEAL_L, bold=True)
txt(s, 0.8, 1.35, 11, 0.9, "Three things to remember", size=38, color=WHITE, bold=True, font=HEAD)
for i, (h, b, c) in enumerate([("Ray tracing alone fails for vital signs", "the hybrid model fixes it, validated to 1.4 mrad", CORAL),
                               ("5 GHz + phase sanitising + Fresnel placement", "65.6% vs 21.1% success at 15 dB", TEAL_L),
                               ("CSI can be a secret key, but λ/2 is not enough", "Eve stays correlated up to 1.5 λ", AMBER)]):
    y = 2.6 + i * 1.15
    badge(s, 0.8, y, 0.7, str(i + 1), fill=c, color=NAVY, size=20)
    txt(s, 1.8, y - 0.04, 9.5, 0.45, h, size=21, bold=True, color=WHITE, font=HEAD)
    txt(s, 1.8, y + 0.42, 9.5, 0.4, b, size=15, color="9FB3C4")
txt(s, 0.8, 6.25, 8, 0.7, "Thank you  ·  Questions?", size=30, bold=True, color=AMBER, font=HEAD)

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
