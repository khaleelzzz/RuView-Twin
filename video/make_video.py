"""Explainer video: the SBR problem and the hybrid fix, with Arabic TTS narration.

usage:  python make_video.py            full render -> video/RuView_Twin_Explainer.mp4
        python make_video.py preview    a few stills per scene -> video/build/preview_*.png
"""
import os, sys, json, wave, subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, FancyBboxPatch
import arabic_reshaper
from bidi.algorithm import get_display
from scipy.signal import butter, filtfilt, detrend
from scipy.special import j0
import imageio_ffmpeg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
VID = os.path.join(ROOT, "video")
BUILD = os.path.join(VID, "build")
os.makedirs(BUILD, exist_ok=True)
STATS = json.load(open(os.path.join(RES, "stats.json")))
W, H, FPS = 1920, 1080, 25
XW, YH = 19.2, 10.8

NAVY, NAVY2 = "#0B1F33", "#13304D"
TEAL, TEAL_L = "#0E8A8F", "#7FD1CF"
AMBER, CORAL = "#F2A541", "#E4572E"
WHITE, MUTED = "#FFFFFF", "#9FB3C4"
plt.rcParams.update({"font.family": "Tahoma", "mathtext.fontset": "dejavusans"})


def ar(s):
    return get_display(arabic_reshaper.reshape(s))


def clip01(x):
    return float(np.clip(x, 0.0, 1.0))


def prog(t, a, b):
    return clip01((t - a) / max(b - a, 1e-6))


def ease(x):
    x = clip01(x)
    return x * x * (3 - 2 * x)


# ============================================================ narration
# each line: (spoken text, on-screen subtitle)
SCENES = [
    ("title", [
        ("روفيو توين. توأم رقمي فيزيائي لاستشعار الواي فاي.", "RuView-Twin: توأم رقمي فيزيائي لاستشعار WiFi"),
        ("في هذا الفيديو، نشرح المشكلة التي اكتشفناها، وكيف حللناها.", "في هذا الفيديو نشرح المشكلة التي اكتشفناها، وكيف حللناها"),
    ]),
    ("idea", [
        ("إشارة الواي فاي، تنعكس عن جسم الإنسان، قبل أن تصل إلى المستقبل.", "إشارة WiFi تنعكس عن جسم الإنسان قبل أن تصل إلى المستقبل"),
        ("عندما يتنفس الشخص، يتحرك صدره بضعة ملليمترات، فيتغير طول المسار.", "عندما يتنفس الشخص يتحرك صدره بضعة ملليمترات، فيتغير طول المسار"),
        ("وهذا يغير طور القناة، بمقدار أربعة باي، في الإزاحة، مقسوماً على الطول الموجي.", "وهذا يغيّر طور القناة: Δφ = 4πΔd / λ"),
        ("على تردد خمسة جيجاهيرتز، نفَسٌ بعمق خمسة ملليمترات، يغير الطور بأكثر من راديان كامل.", "على 5 جيجاهيرتز، نفَس بعمق 5 ملم يغيّر الطور بأكثر من راديان كامل"),
    ]),
    ("problem", [
        ("لتوليد بيانات تدريب، يمكن تحريك الجسم داخل محاكي تتبع الأشعة، سيونا، ثم قياس القناة.", "لتوليد بيانات تدريب: نحرّك الجسم داخل محاكي تتبع الأشعة Sionna ونقيس القناة"),
        ("لكن النتيجة كانت مفاجئة. الطور لم يتغير إطلاقاً، في اثنين وتسعين ونصف بالمئة من الخطوات.", "النتيجة: الطور لم يتغير إطلاقاً في 92.5% من الخطوات"),
        ("فبدل المنحنى الناعم الذي تتوقعه الفيزياء، نحصل على درجات سلم.", "بدل المنحنى الناعم الذي تتوقعه الفيزياء، نحصل على درجات سلم"),
    ]),
    ("why", [
        ("السبب، أن الجسم في المحاكي مكوّن من أوجه مسطحة صغيرة.", "السبب: الجسم في المحاكي مكوّن من أوجه مسطحة صغيرة"),
        ("والشعاع المنعكس يصل إلى المستقبل، فقط إذا كان الوجه موجهاً نحوه بالضبط.", "والشعاع المنعكس يصل إلى المستقبل فقط إذا كان الوجه موجّهاً نحوه بالضبط"),
        ("فتظهر المسارات وتختفي فجأة، بدل أن تتغير بسلاسة، كما في الواقع.", "فتظهر المسارات وتختفي فجأة، بدل أن تتغير بسلاسة كما في الواقع"),
    ]),
    ("fix", [
        ("الحل، نموذج هجين.", "الحل: نموذج هجين"),
        ("سيونا يحسب مسارات الغرفة، وحجب الجسم لها.", "Sionna يحسب مسارات الغرفة وحجب الجسم لها"),
        ("وستٌّ وتسعون نقطة تشتت على سطح الصدر، تحسب أثر الحركة الدقيقة، بمعادلة الرادار.", "و96 نقطة تشتت على سطح الصدر تحسب أثر الحركة الدقيقة بمعادلة الرادار"),
        ("والنتيجة منحنى ناعم يطابق الفيزياء. والخطأ مقارنة بسيونا، واحد فاصلة أربعة ملي راديان فقط.", "النتيجة منحنى ناعم يطابق الفيزياء، والخطأ مقارنة بـ Sionna هو 1.4 ملي راديان فقط"),
    ]),
    ("breath", [
        ("الآن نضيف عيوب كرت الواي فاي الحقيقي، فيصبح الطور الخام عشوائياً تماماً.", "نضيف عيوب كرت WiFi الحقيقي، فيصبح الطور الخام عشوائياً تماماً"),
        ("ضرب الهوائيين بالمرافق، يلغي هذا التشويش المشترك، وتظهر موجة التنفس.", "ضرب الهوائيين بالمرافق يلغي التشويش المشترك، وتظهر موجة التنفس"),
        ("والتقدير ستة عشر فاصلة واحد نفساً في الدقيقة، والقيمة الحقيقية ستة عشر فاصلة اثنان.", "التقدير 16.1 نفساً في الدقيقة، والقيمة الحقيقية 16.2"),
    ]),
    ("key", [
        ("ونفس القناة، يمكن أن تكون مفتاح تشفير سري، بين أليس وبوب.", "ونفس القناة يمكن أن تكون مفتاح تشفير سري بين Alice و Bob"),
        ("الكتب تقول، إن متنصتاً على بعد نصف طول موجي، يرى قناة مستقلة.", "الكتب تقول: متنصت على بعد نصف طول موجي (λ/2) يرى قناة مستقلة"),
        ("لكن في محاكاتنا، بقي ارتباط المتنصت عالياً، حتى مسافة طول موجي ونصف.", "لكن في محاكاتنا بقي ارتباط المتنصت عالياً حتى 1.5λ"),
        ("لأن العشوائية تأتي من شخص واحد، وليس من كل الاتجاهات.", "لأن العشوائية تأتي من شخص واحد، وليس من كل الاتجاهات"),
    ]),
    ("end", [
        ("الخلاصة. تتبع الأشعة وحده، لا يكفي لمحاكاة الحركة الدقيقة.", "الخلاصة: تتبع الأشعة وحده لا يكفي لمحاكاة الحركة الدقيقة"),
        ("والنموذج الهجين يصلح ذلك، ويعطي بيانات صحيحة فيزيائياً.", "والنموذج الهجين يصلح ذلك ويعطي بيانات صحيحة فيزيائياً"),
        ("وقاعدة نصف الطول الموجي، لا تكفي لأمان المفتاح داخل الغرف. شكراً للمشاهدة.", "وقاعدة λ/2 لا تكفي لأمان المفتاح داخل الغرف. شكراً للمشاهدة"),
    ]),
]
PAD0, GAP, PAD1 = 0.6, 0.4, 1.0


def synth(idx, j, text):
    txt = os.path.join(BUILD, f"s{idx}_{j}.txt")
    wav = os.path.join(BUILD, f"s{idx}_{j}.wav")
    old = open(txt, encoding="utf-8").read() if os.path.exists(txt) else None
    if old != text or not os.path.exists(wav):
        open(txt, "w", encoding="utf-8").write(text)
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(VID, "tts.ps1"), "-textFile", txt, "-wav", wav], check=True)
    w = wave.open(wav)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    return a, w.getframerate()


def build_timeline():
    audio, timeline, t0, sr = [], [], 0.0, None
    for i, (name, lines) in enumerate(SCENES):
        marks, t = [], PAD0
        clips = []
        for j, (speak, show) in enumerate(lines):
            a, sr = synth(i, j, speak)
            dur = len(a) / sr
            marks.append((t, t + dur, show))
            clips.append((t, a))
            t += dur + GAP
        T = t - GAP + PAD1
        buf = np.zeros(int(round(T * sr)), np.int16)
        for s, a in clips:
            k = int(round(s * sr)); buf[k:k + len(a)] = a[:len(buf) - k]
        audio.append(buf)
        timeline.append(dict(name=name, start=t0, T=T, marks=marks))
        t0 += T
    return timeline, np.concatenate(audio), sr


# ============================================================ data
D0 = np.load(os.path.join(RES, "e0_validate.npz"))
DISP = D0["disps"] * 1e3


def dphi(key):
    Hh = D0[key][:, 0, :]
    return np.unwrap(np.angle(Hh * np.conj(Hh[0])), axis=0)[:, 26]


PH_SBR, PH_HYB = dphi("H_sbr"), dphi("H_hyb")
ZERO = np.abs(np.diff(PH_SBR)) < 1e-5

SC_F = np.array([k for k in range(-26, 27) if k != 0]) * 312.5e3
rng = np.random.default_rng(101)
D3 = np.load(os.path.join(RES, "e3_breathing.npz"))
TB, DB = D3["t"], D3["d"]
FSB = 1 / (TB[1] - TB[0])


def impair(Hc, snr_db):
    T = Hc.shape[0]
    p = np.mean(np.abs(Hc) ** 2)
    n = np.sqrt(p / 10 ** (snr_db / 10) / 2) * (rng.standard_normal(Hc.shape) + 1j * rng.standard_normal(Hc.shape))
    Y = Hc + n
    cfo = rng.uniform(0, 2 * np.pi, (T, 1, 1))
    sto = rng.uniform(-50e-9, 50e-9, (T, 1, 1))
    Y = Y * np.exp(1j * (cfo + 2 * np.pi * SC_F[None, None, :] * sto))
    return Y * 10 ** (rng.normal(0, 0.5, (T, 1, 1)) / 20)


def bandpass(x, lo, hi, fs, order=3):
    b, a = butter(order, [lo / (fs / 2), hi / (fs / 2)], btype="band")
    return filtfilt(b, a, x)


Y5 = impair(D3["H_5GHz"], 20)
RAW = np.angle(Y5[:, 0, 26])
_z = np.unwrap(np.angle(Y5[:, 0, :] * np.conj(Y5[:, 1, :])), axis=0)
_z = _z - _z.mean(0)
_u, _s, _ = np.linalg.svd(_z, full_matrices=False)
SIG = bandpass(_u[:, 0] * _s[0], 0.1, 0.6, FSB)
GT = bandpass(DB, 0.1, 0.6, FSB)
SIG = np.sign(np.corrcoef(SIG, GT)[0, 1]) * SIG / np.max(np.abs(SIG))
GT = GT / np.max(np.abs(GT))
_x = detrend(SIG) * np.hanning(len(SIG))
FSP = np.fft.rfftfreq(8192, 1 / FSB) * 60
PSP = np.abs(np.fft.rfft(_x, 8192)) ** 2
PSP = 10 * np.log10(PSP / PSP.max() + 1e-12)
BR_EST = STATS["breathing"]["5GHz_reference"]["BR_est_bpm"]

KG = STATS["keygen"]
EVE_D = np.array(KG["eve_d_lambda"]); EVE_C = np.array(KG["bob_eve_amp_corr"])


# ============================================================ drawing helpers
def canvas(fig):
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, XW); ax.set_ylim(0, YH); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), XW, YH, color=NAVY, zorder=-10))
    return ax


def heading(ax, s, kicker=None, alpha=1.0):
    if kicker:
        ax.text(18.4, 10.0, ar(kicker), ha="right", va="center", fontsize=20, color=TEAL_L, weight="bold", alpha=alpha)
    ax.text(18.4, 9.35, ar(s), ha="right", va="center", fontsize=40, color=WHITE, weight="bold", alpha=alpha)


def style(ax):
    ax.set_facecolor(NAVY2)
    for sp in ax.spines.values(): sp.set_color(MUTED); sp.set_alpha(0.4)
    ax.tick_params(colors=MUTED, labelsize=15)
    ax.grid(color=WHITE, alpha=0.08)


def rings(ax, cx, cy, t, color, n=5, rmax=4.0, speed=1.0, lw=2.0, alpha=1.0):
    for k in range(n):
        r = (t * speed + k * rmax / n) % rmax
        ax.add_patch(Circle((cx, cy), r, fill=False, ec=color, lw=lw, alpha=alpha * (1 - r / rmax) * 0.9))


def dot(ax, x, y, r, color, label=None, below=True, z=5):
    ax.add_patch(Circle((x, y), r, color=color, zorder=z))
    if label:
        ax.text(x, y - r - 0.35 if below else y + r + 0.35, ar(label), ha="center", va="top" if below else "bottom",
                fontsize=19, color=WHITE, zorder=z)


def subtitle(fig, marks, t):
    for a, b, s in marks:
        if a - 0.15 <= t <= b + GAP:
            fig.text(0.5, 0.055, ar(s), ha="center", va="center", fontsize=27, color=WHITE,
                     bbox=dict(boxstyle="round,pad=0.55", fc="#000000", ec="none", alpha=0.55))
            return


def big(ax, x, y, s, color, size=64, label=None, alpha=1.0):
    ax.text(x, y, s, ha="right", va="center", fontsize=size, color=color, weight="bold", alpha=alpha)
    if label:
        ax.text(x, y - 0.85, ar(label), ha="right", va="center", fontsize=19, color=MUTED, alpha=alpha)


# ============================================================ scenes
def sc_title(fig, t, T, m):
    ax = canvas(fig)
    rings(ax, 4.6, 5.4, t, TEAL, n=6, rmax=4.6, speed=0.9)
    dot(ax, 4.6, 5.4, 0.45, AMBER)
    a = ease(prog(t, 0.2, 1.4))
    ax.text(18.2, 6.5, "RuView-Twin", ha="right", va="center", fontsize=96, color=WHITE, weight="bold", alpha=a)
    ax.text(18.2, 5.1, ar("المشكلة والحل"), ha="right", va="center", fontsize=44, color=AMBER, weight="bold", alpha=a)
    ax.text(18.2, 4.1, ar("توأم رقمي لاستشعار WiFi باستخدام NVIDIA Sionna"), ha="right", va="center",
            fontsize=26, color=MUTED, alpha=ease(prog(t, 0.8, 2.0)))


def sc_idea(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "كيف يرى WiFi التنفس؟", "الفكرة")
    ap, rx = np.array([1.6, 3.0]), np.array([10.6, 3.0])
    f = 0.35
    dy = 0.22 * np.sin(2 * np.pi * f * t)
    chest = np.array([6.1, 6.6 + dy])
    rings(ax, *ap, t, AMBER, n=4, rmax=3.2, speed=1.2, lw=1.6, alpha=0.8)
    ax.plot([ap[0], rx[0]], [ap[1], rx[1]], ls="--", color=MUTED, lw=1.5, alpha=0.5)
    sh = ease(prog(t, m[0][0], m[0][0] + 1.5))
    ax.plot([ap[0], chest[0]], [ap[1], chest[1] - 0.45], color=CORAL, lw=3, alpha=sh)
    ax.plot([chest[0], rx[0]], [chest[1] - 0.45, rx[1]], color=CORAL, lw=3, alpha=sh)
    # person: head + torso + breathing chest
    ax.add_patch(Circle((6.1, 8.75), 0.45, color="#C9D6E2", zorder=4))
    ax.add_patch(FancyBboxPatch((5.35, 6.4), 1.5, 1.85, boxstyle="round,pad=0.12", color="#C9D6E2", zorder=4))
    ax.add_patch(Ellipse((chest[0], chest[1] + 0.2), 1.25 + dy * 0.6, 0.95 + dy, color=CORAL, alpha=0.85, zorder=5))
    dot(ax, *ap, 0.32, AMBER, "نقطة الوصول")
    dot(ax, *rx, 0.32, TEAL_L, "المستقبل")
    # live phase trace
    a2 = ease(prog(t, m[1][0], m[1][0] + 1.0))
    if a2 > 0:
        axp = fig.add_axes([0.62, 0.24, 0.33, 0.36]); style(axp)
        tt = np.linspace(max(0, t - 10), t, 300)
        axp.plot(tt, 1.09 * np.sin(2 * np.pi * f * tt), color=TEAL_L, lw=3, alpha=a2)
        axp.set_xlim(max(0, t - 10), max(10, t)); axp.set_ylim(-1.4, 1.4)
        axp.set_xlabel(ar("الزمن (ث)"), color=MUTED, fontsize=17); axp.set_ylabel(ar("تغيّر الطور (راديان)"), color=MUTED, fontsize=17)
    a3 = ease(prog(t, m[2][0], m[2][0] + 1.0))
    ax.text(15.3, 7.5, r"$\Delta\varphi = \dfrac{4\pi\,\Delta d}{\lambda}$", ha="center", va="center",
            fontsize=48, color=AMBER, alpha=a3)
    a4 = ease(prog(t, m[3][0], m[3][0] + 1.0))
    ax.text(18.3, 1.75, ar("نفَس 5 ملم على 5 جيجاهيرتز  ←  1.09 راديان"), ha="right", va="center", fontsize=24, color=TEAL_L,
            weight="bold", alpha=a4)


def phase_axes(fig, rect):
    axp = fig.add_axes(rect); style(axp)
    axp.set_xlim(0, 20); axp.set_ylim(-0.065, 0.006)
    axp.set_xlabel(ar("إزاحة الصدر (ملم)"), color=MUTED, fontsize=18)
    axp.set_ylabel(ar("تغيّر الطور (راديان)"), color=MUTED, fontsize=18)
    return axp


def sc_problem(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "تتبع الأشعة وحده لا يرى التنفس", "المشكلة")
    axp = phase_axes(fig, [0.07, 0.2, 0.55, 0.6])
    p = ease(prog(t, m[0][0] + 1.0, m[1][1]))
    n = max(2, int(round(p * len(DISP))))
    axp.step(DISP[:n], PH_SBR[:n], where="post", color=CORAL, lw=3.5)
    if n > 2:
        axp.plot(DISP[n - 1], PH_SBR[n - 1], "o", color=CORAL, ms=12)
    a3 = ease(prog(t, m[2][0], m[2][0] + 1.5))
    if a3 > 0:
        q = int(round(a3 * len(DISP)))
        axp.plot(DISP[:q], PH_HYB[:q], color=WHITE, lw=2.5, ls="--")
        axp.text(12.5, -0.047, ar("المتوقع فيزيائياً"), color=WHITE, fontsize=19, ha="center", alpha=a3)
        axp.text(15.5, 0.0005, ar("Sionna: درجات سلم"), color=CORAL, fontsize=19, ha="center", va="bottom", alpha=a3)
    a2 = ease(prog(t, m[1][0], m[1][0] + 0.8))
    frac = 100 * ZERO[:max(1, n - 1)].mean()
    big(ax, 18.3, 6.0, f"{frac:.1f}%", CORAL, size=82, alpha=a2)
    ax.text(18.3, 4.9, ar("من خطوات ربع الملم"), ha="right", fontsize=22, color=MUTED, alpha=a2)
    ax.text(18.3, 4.3, ar("لم يتغير الطور إطلاقاً"), ha="right", fontsize=22, color=MUTED, alpha=a2)


# facet geometry for the "why" scene
TX, RX, RCAP = np.array([1.4, 2.5]), np.array([11.2, 2.5]), 0.42
NF, RB = 14, 1.7


def facets(cx, cy):
    ang = np.linspace(np.pi, 2 * np.pi, NF + 1)
    pts = np.c_[cx + RB * np.cos(ang), cy + 0.75 * RB * np.sin(ang)]
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        mid = (a + b) / 2; tvec = (b - a) / np.linalg.norm(b - a)
        nrm = np.array([tvec[1], -tvec[0]])
        if nrm[1] > 0: nrm = -nrm
        out.append((a, b, mid, nrm))
    return pts, out


def reflect(mid, nrm):
    d = mid - TX; d /= np.linalg.norm(d)
    if d @ nrm >= 0: return None, False
    r = d - 2 * (d @ nrm) * nrm
    v = RX - mid; s = v @ r
    hit = s > 0 and np.linalg.norm(v - s * r) < RCAP
    return r, hit


def why_cx(t, T):
    return 6.3 + 0.9 * np.sin(2 * np.pi * t / 7.0)


def sc_why(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "لماذا؟ الأوجه المسطحة", "السبب")
    cx, cy = why_cx(t, T), 7.0
    pts, fs = facets(cx, cy)
    ax.add_patch(Polygon(np.r_[pts, [[cx + RB, cy + 1.4], [cx - RB, cy + 1.4]]], closed=True, fc="#2A4A6B", ec="none"))
    any_hit = False
    for a, b, mid, nrm in fs:
        r, hit = reflect(mid, nrm)
        if r is None: continue
        ax.plot([TX[0], mid[0]], [TX[1], mid[1]], color=WHITE, lw=0.8, alpha=0.18)
        if hit:
            any_hit = True
            ax.plot([mid[0], RX[0]], [mid[1], RX[1]], color=TEAL_L, lw=4)
            ax.plot([TX[0], mid[0]], [TX[1], mid[1]], color=TEAL_L, lw=4)
            ax.plot([a[0], b[0]], [a[1], b[1]], color=AMBER, lw=8, solid_capstyle="round", zorder=6)
        else:
            e = mid + r * 2.6
            ax.plot([mid[0], e[0]], [mid[1], e[1]], color=MUTED, lw=1.2, alpha=0.45)
    ax.plot(pts[:, 0], pts[:, 1], color=WHITE, lw=2.5, marker="o", ms=4, zorder=5)
    ax.add_patch(Circle(RX, RCAP, fill=False, ec=TEAL_L, lw=1.5, ls="--"))
    dot(ax, *TX, 0.28, AMBER, "المرسل")
    dot(ax, *RX, 0.28, TEAL_L, "المستقبل")
    a0 = ease(prog(t, m[0][0], m[0][0] + 1.0))
    ax.annotate(ar("أوجه مسطحة"), xy=(pts[3][0], pts[3][1]), xytext=(2.2, 8.4), color=WHITE, fontsize=21,
                arrowprops=dict(arrowstyle="->", color=WHITE, lw=1.5), alpha=a0)
    a1 = ease(prog(t, m[1][0], m[1][0] + 0.8))
    if any_hit:
        msg, c = "يوجد مسار منعكس إلى المستقبل", TEAL_L
    else:
        msg, c = "لا يوجد مسار: القناة لا ترى الحركة", CORAL
    ax.add_patch(FancyBboxPatch((12.6, 4.6), 5.8, 1.3, boxstyle="round,pad=0.15", fc=NAVY2, ec=c, lw=2.5, alpha=a1))
    ax.text(18.2, 5.25, ar(msg), ha="right", va="center", fontsize=22, color=c, weight="bold", alpha=a1)
    # on/off history strip
    a2 = ease(prog(t, m[2][0], m[2][0] + 0.8))
    if a2 > 0:
        axh = fig.add_axes([0.66, 0.2, 0.29, 0.16]); style(axh)
        ts = np.linspace(0, t, 400)
        on = [any(reflect(mm, nn)[1] for _, _, mm, nn in facets(why_cx(x, T), cy)[1]) for x in ts]
        axh.step(ts, on, where="post", color=AMBER, lw=3)
        axh.set_ylim(-0.2, 1.3); axh.set_yticks([0, 1]); axh.set_yticklabels([ar("لا"), ar("نعم")])
        axh.set_xlim(0, T); axh.set_xlabel(ar("الزمن"), color=MUTED, fontsize=16)
        axh.set_title(ar("هل يصل المسار؟"), color=WHITE, fontsize=18)


def sc_fix(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "الحل: نموذج هجين", "الإصلاح")
    a0 = ease(prog(t, m[0][0], m[0][0] + 0.8))
    ax.text(17.4, 7.9, r"$H_k(t)$", fontsize=50, color=WHITE, ha="center", va="center", alpha=a0)
    ax.text(16.1, 7.9, "=", fontsize=50, color=WHITE, ha="center", va="center", alpha=a0)
    a1 = ease(prog(t, m[1][0], m[1][0] + 0.8))
    ax.text(14.8, 7.9, r"$H_{\mathrm{env}}$", fontsize=50, color=TEAL_L, ha="center", va="center", alpha=a1)
    ax.text(14.8, 6.9, ar("Sionna: الغرفة"), fontsize=20, color=TEAL_L, ha="center", alpha=a1)
    a2 = ease(prog(t, m[2][0], m[2][0] + 0.8))
    ax.text(13.5, 7.9, "+", fontsize=50, color=WHITE, ha="center", va="center", alpha=a2)
    ax.text(12.0, 7.9, r"$H_{\mathrm{body}}$", fontsize=50, color=CORAL, ha="center", va="center", alpha=a2)
    ax.text(12.0, 6.9, ar("96 نقطة على الصدر"), fontsize=20, color=CORAL, ha="center", alpha=a2)
    # breathing chest of scatterers
    dy = 0.18 * np.sin(2 * np.pi * 0.35 * t)
    th = np.linspace(0.15 * np.pi, 0.85 * np.pi, 96)
    xs = 15.0 + 2.6 * np.cos(th); ys = 2.4 + (1.3 + dy) * np.sin(th)
    ax.scatter(xs, ys, s=28, color=CORAL, alpha=a2, zorder=5)
    ax.text(15.0, 1.6, ar("نقاط التشتت تتحرك مع التنفس"), ha="center", fontsize=18, color=MUTED, alpha=a2)
    axp = phase_axes(fig, [0.065, 0.2, 0.435, 0.6])
    axp.step(DISP, PH_SBR, where="post", color=CORAL, lw=2.5, alpha=0.35)
    p = ease(prog(t, m[2][0], m[3][0] + 1.5))
    q = max(2, int(round(p * len(DISP))))
    if p > 0:
        axp.plot(DISP[:q], PH_HYB[:q], color=TEAL_L, lw=4)
        axp.plot(DISP[q - 1], PH_HYB[q - 1], "o", color=TEAL_L, ms=12)
    a3 = ease(prog(t, m[3][0] + 1.5, m[3][0] + 2.5))
    if a3 > 0:
        ax.add_patch(FancyBboxPatch((11.4, 4.2), 7.0, 1.25, boxstyle="round,pad=0.15", fc=NAVY2, ec=AMBER, lw=2.5, alpha=a3))
        ax.text(18.1, 4.82, ar("التحقق مقابل Sionna: الخطأ 1.4 ملي راديان"), ha="right", va="center",
                fontsize=23, color=AMBER, weight="bold", alpha=a3)


def sc_breath(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "استخراج التنفس من CSI مشوّش", "النتيجة")
    n = len(TB)
    p1 = ease(prog(t, m[0][0], m[0][1]))
    ax1 = fig.add_axes([0.06, 0.53, 0.55, 0.2]); style(ax1)
    k1 = max(2, int(p1 * n))
    ax1.plot(TB[:k1], RAW[:k1], ".", ms=3, color=MUTED)
    ax1.set_xlim(0, 40); ax1.set_ylim(-3.5, 3.5)
    ax1.set_title(ar("الطور الخام: عشوائي بسبب CFO و STO"), color=WHITE, fontsize=19, loc="right")
    p2 = ease(prog(t, m[1][0], m[1][1]))
    ax2 = fig.add_axes([0.06, 0.2, 0.55, 0.22]); style(ax2)
    ax2.set_xlim(0, 40); ax2.set_ylim(-1.3, 1.3)
    ax2.set_xlabel(ar("الزمن (ث)"), color=MUTED, fontsize=17)
    ax2.set_title(ar("بعد ضرب الهوائيين بالمرافق والفلترة"), color=WHITE, fontsize=19, loc="right")
    if p2 > 0:
        k2 = max(2, int(p2 * n))
        ax2.plot(TB[:k2], GT[:k2], ls=":", color=WHITE, lw=2)
        ax2.plot(TB[:k2], SIG[:k2], color=TEAL_L, lw=3)
    p3 = ease(prog(t, m[2][0], m[2][0] + 1.5))
    if p3 > 0:
        ax3 = fig.add_axes([0.68, 0.36, 0.27, 0.34]); style(ax3)
        mask = FSP < 40
        ax3.plot(FSP[mask], PSP[mask], color=AMBER, lw=3, alpha=p3)
        ax3.axvline(16.2, color=WHITE, ls=":", lw=2, alpha=p3)
        ax3.set_xlim(0, 40); ax3.set_ylim(-60, 3)
        ax3.set_xlabel(ar("نفَس في الدقيقة"), color=MUTED, fontsize=17)
        ax3.set_title(ar("الطيف"), color=WHITE, fontsize=19)
        big(ax, 18.3, 2.3, f"{BR_EST:.1f}", AMBER, size=56, alpha=p3)
        ax.text(15.8, 2.3, ar("المقدّر  /  الحقيقي 16.2"), ha="right", va="center", fontsize=21, color=MUTED, alpha=p3)


def eve_at(t, m):
    p = ease(prog(t, m[1][0], m[2][1]))
    return 10 ** (-1 + 2 * p)


def sc_key(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "القناة كمفتاح سري", "الفكرة الأمنية")
    alice, bob = np.array([2.0, 7.2]), np.array([6.0, 3.4])
    a0 = ease(prog(t, m[0][0], m[0][0] + 1.0))
    ax.plot(*zip(alice, bob), color=AMBER, lw=2, ls="--", alpha=a0)
    dot(ax, *alice, 0.38, AMBER, "Alice")
    dot(ax, *bob, 0.38, TEAL_L, "Bob")
    # moving person: the source of randomness
    px = 4.6 + 1.2 * np.sin(2 * np.pi * t / 6.0); py = 5.9 + 0.6 * np.sin(2 * np.pi * t / 4.3)
    ax.add_patch(Circle((px, py), 0.3, color="#C9D6E2", alpha=0.9))
    ax.text(px, py + 0.5, ar("شخص يتحرك"), ha="center", fontsize=16, color=MUTED)
    d = eve_at(t, m) if t >= m[1][0] else 0.1
    a1 = ease(prog(t, m[1][0], m[1][0] + 0.8))
    ex = bob[0] + 0.5 + 1.3 * (np.log10(d) + 1)
    if a1 > 0:
        dot(ax, ex, bob[1], 0.32, CORAL, "Eve", z=6)
        ax.annotate("", xy=(ex - 0.35, bob[1] + 0.55), xytext=(bob[0] + 0.3, bob[1] + 0.55),
                    arrowprops=dict(arrowstyle="<->", color=MUTED, lw=1.5), alpha=a1)
        ax.text((ex + bob[0]) / 2, bob[1] + 0.85, f"{d:.2f} λ", ha="center", fontsize=19, color=WHITE, alpha=a1)
    axp = fig.add_axes([0.6, 0.22, 0.35, 0.52]); style(axp)
    dd = np.logspace(-1, 1.02, 400)
    axp.plot(dd, j0(2 * np.pi * dd) ** 2, color=MUTED, ls="--", lw=2)
    axp.set_xscale("log"); axp.set_xlim(0.09, 11); axp.set_ylim(-0.1, 1.05)
    axp.set_xlabel(ar("المسافة بين Eve و Bob (بوحدة λ)"), color=MUTED, fontsize=17)
    axp.set_ylabel(ar("الارتباط"), color=MUTED, fontsize=17)
    axp.text(0.11, 0.05, ar("نموذج Clarke"), color=MUTED, fontsize=16)
    axp.axvline(0.5, color=CORAL, ls=":", lw=2); axp.text(0.52, 0.95, "λ/2", color=CORAL, fontsize=18)
    if a1 > 0:
        msk = EVE_D <= d + 1e-9
        axp.plot(EVE_D[msk], EVE_C[msk], "o-", color=TEAL_L, lw=3, ms=9)
        c_now = np.interp(np.log10(d), np.log10(EVE_D), EVE_C)
        axp.plot(d, c_now, "o", color=CORAL, ms=16, zorder=6)
        ax.text(18.3, 8.45, f"ρ = {c_now:.2f}", ha="right", va="center", fontsize=32, color=CORAL, weight="bold")
    a2 = ease(prog(t, m[2][1] - 1.0, m[2][1]))
    if a2 > 0:
        axp.axvline(1.5, color=TEAL_L, ls="-", lw=2, alpha=a2)
        axp.text(1.6, 0.6, "1.5λ", color=TEAL_L, fontsize=20, alpha=a2)


def sc_end(fig, t, T, m):
    ax = canvas(fig)
    rings(ax, 2.6, 2.4, t, TEAL, n=5, rmax=3.6, speed=0.7, lw=1.5, alpha=0.7)
    ax.text(18.2, 9.2, ar("الخلاصة"), ha="right", va="center", fontsize=48, color=WHITE, weight="bold")
    items = [("تتبع الأشعة وحده لا يرى الحركة الدقيقة (92.5%)", CORAL),
             ("النموذج الهجين يصلحها بخطأ 1.4 mrad فقط", TEAL_L),
             ("قاعدة λ/2 لا تكفي للأمان: Eve مرتبطة حتى 1.5λ", AMBER)]
    for i, (s, c) in enumerate(items):
        a = ease(prog(t, m[i][0], m[i][0] + 0.8))
        y = 7.4 - i * 1.6
        ax.add_patch(Circle((17.7, y), 0.42, color=c, alpha=a))
        ax.text(17.7, y, str(i + 1), ha="center", va="center", fontsize=26, color=NAVY, weight="bold", alpha=a)
        ax.text(16.9, y, ar(s), ha="right", va="center", fontsize=30, color=WHITE, alpha=a)
    a = ease(prog(t, m[2][1] - 1.6, m[2][1] - 0.6))
    ax.text(18.2, 2.2, ar("شكراً للمشاهدة"), ha="right", va="center", fontsize=40, color=AMBER, weight="bold", alpha=a)


DRAW = dict(title=sc_title, idea=sc_idea, problem=sc_problem, why=sc_why, fix=sc_fix, breath=sc_breath,
            key=sc_key, end=sc_end)


def frame(fig, sc, t):
    fig.clf()
    DRAW[sc["name"]](fig, t, sc["T"], sc["marks"])
    subtitle(fig, sc["marks"], t)
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()


def srt(timeline, path):
    def ts(x):
        h, r_ = divmod(x, 3600); mi, s = divmod(r_, 60)
        return f"{int(h):02d}:{int(mi):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
    k, out = 1, []
    for sc in timeline:
        for a, b, s in sc["marks"]:
            out.append(f"{k}\n{ts(sc['start'] + a)} --> {ts(sc['start'] + b)}\n{s}\n"); k += 1
    open(path, "w", encoding="utf-8").write("\n".join(out))


def main():
    timeline, audio, sr = build_timeline()
    total = sum(s["T"] for s in timeline)
    print(f"duration {total:.1f} s, scenes:", [f"{s['name']} {s['T']:.1f}" for s in timeline])
    fig = plt.figure(figsize=(XW, YH), dpi=100)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for sc in timeline:
            for frac in (0.35, 0.95):
                plt.imsave(os.path.join(BUILD, f"preview_{sc['name']}_{int(frac*100)}.png"), frame(fig, sc, frac * sc["T"]))
        return
    wav = os.path.join(BUILD, "narration.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio.tobytes())
    silent = os.path.join(BUILD, "silent.mp4")
    gen = imageio_ffmpeg.write_frames(silent, (W, H), fps=FPS, codec="libx264", pix_fmt_out="yuv420p",
                                      macro_block_size=8, output_params=["-crf", "20", "-preset", "medium"])
    gen.send(None)
    for i, sc in enumerate(timeline):
        nf = int(round(sc["T"] * FPS))
        for f in range(nf):
            gen.send(frame(fig, sc, f / FPS))
        print("scene", i + 1, sc["name"], "done", flush=True)
    gen.close()
    out = os.path.join(VID, "RuView_Twin_Explainer.mp4")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", silent, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", out], check=True)
    srt(timeline, os.path.join(VID, "RuView_Twin_Explainer_AR.srt"))
    print("saved", out)


if __name__ == "__main__":
    main()
