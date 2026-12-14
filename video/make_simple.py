"""Short illustrative video for students: the mirror analogy and the scatter-point fix.

usage:  python make_simple.py            -> video/RuView_Simple_Explainer.mp4
        python make_simple.py preview    -> video/build/simple_*.png
"""
import os, sys, wave, subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon
import imageio_ffmpeg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_video as mv
from make_video import (ar, prog, ease, canvas, dot, rings, subtitle, style, NAVY, NAVY2, TEAL, TEAL_L,
                        AMBER, CORAL, WHITE, MUTED, XW, YH, W, H, FPS, BUILD, VID)

PAD0, GAP, PAD1 = 0.5, 0.35, 0.9
mv.GAP = GAP

SCENES = [
    ("intro", [
        ("كيف يرى الواي فاي تنفسك؟", "كيف يرى WiFi تنفسك؟"),
        ("عندما تتنفس، يتحرك صدرك قليلاً.", "عندما تتنفس، يتحرك صدرك قليلاً"),
        ("وإشارة الواي فاي المنعكسة عن صدرك، تتغير مع كل نفَس.", "وإشارة WiFi المنعكسة عن صدرك تتغير مع كل نفَس"),
    ]),
    ("sim", [
        ("لتعليم الجهاز، نحتاج آلاف التسجيلات.", "لتعليم الجهاز نحتاج آلاف التسجيلات"),
        ("فنصنعها في محاكي على الكمبيوتر، بدل تسجيلها يدوياً.", "فنصنعها في محاكي على الكمبيوتر بدل تسجيلها يدوياً"),
    ]),
    ("mirror", [
        ("لكن المحاكي يرى الصدر، كأنه مرايا صغيرة مسطحة.", "لكن المحاكي يرى الصدر كأنه مرايا صغيرة مسطحة"),
        ("والإشارة تصل فقط، إذا كانت مرآة مائلة نحو الجهاز بالضبط.", "والإشارة تصل فقط إذا كانت مرآة مائلة نحو الجهاز بالضبط"),
        ("فأغلب الوقت لا يرى الجهاز أي حركة، ثم فجأة تقفز الإشارة.", "فأغلب الوقت لا يرى الجهاز أي حركة، ثم فجأة تقفز الإشارة"),
    ]),
    ("bad", [
        ("في اثنين وتسعين ونصف بالمئة من الحالات، لم يرَ المحاكي التنفس أبداً.", "في 92.5% من الحالات لم يرَ المحاكي التنفس أبداً"),
        ("والجهاز الذي يتعلم من هذه البيانات، يتعلم شيئاً غير موجود في الواقع.", "والجهاز الذي يتعلم من هذه البيانات يتعلم شيئاً غير موجود في الواقع"),
    ]),
    ("dots", [
        ("الحل: نترك المحاكي يحسب الغرفة فقط.", "الحل: نترك المحاكي يحسب الغرفة فقط"),
        ("ونضع على الصدر، ستاً وتسعين نقطة صغيرة.", "ونضع على الصدر 96 نقطة صغيرة"),
        ("كل نقطة تعكس جزءاً صغيراً من الإشارة، طوال الوقت.", "كل نقطة تعكس جزءاً صغيراً من الإشارة طوال الوقت"),
        ("فتتغير الإشارة بسلاسة مع كل نفَس، تماماً كما في الواقع.", "فتتغير الإشارة بسلاسة مع كل نفَس، تماماً كما في الواقع"),
    ]),
    ("compare", [
        ("قبل الحل، درجات سلم. وبعد الحل، منحنى ناعم.", "قبل الحل: درجات سلم.  بعد الحل: منحنى ناعم"),
        ("وتحققنا من الطريقة، فكان الخطأ صغيراً جداً.", "وتحققنا من الطريقة، فكان الخطأ صغيراً جداً"),
        ("والآن نستخرج التنفس بدقة. ستة عشر نفساً في الدقيقة.", "والآن نستخرج التنفس بدقة: 16 نفساً في الدقيقة"),
    ]),
    ("end", [
        ("الخلاصة: الأداة الصحيحة لكل جزء.", "الخلاصة: الأداة الصحيحة لكل جزء"),
        ("المحاكي للغرفة، والنقاط الصغيرة للصدر.", "المحاكي للغرفة، والنقاط الصغيرة للصدر"),
    ]),
]


def synth(i, j, text):
    txt = os.path.join(BUILD, f"k{i}_{j}.txt"); wav = os.path.join(BUILD, f"k{i}_{j}.wav")
    old = open(txt, encoding="utf-8").read() if os.path.exists(txt) else None
    if old != text or not os.path.exists(wav):
        open(txt, "w", encoding="utf-8").write(text)
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(VID, "tts.ps1"), "-textFile", txt, "-wav", wav], check=True)
    w = wave.open(wav)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16), w.getframerate()


def build_timeline():
    audio, tl, t0, sr = [], [], 0.0, None
    for i, (name, lines) in enumerate(SCENES):
        marks, clips, t = [], [], PAD0
        for j, (speak, show) in enumerate(lines):
            a, sr = synth(i, j, speak); d = len(a) / sr
            marks.append((t, t + d, show)); clips.append((t, a)); t += d + GAP
        T = t - GAP + PAD1
        buf = np.zeros(int(round(T * sr)), np.int16)
        for s, a in clips:
            k = int(round(s * sr)); buf[k:k + len(a)] = a[:len(buf) - k]
        audio.append(buf); tl.append(dict(name=name, start=t0, T=T, marks=marks)); t0 += T
    return tl, np.concatenate(audio), sr


# ------------------------------------------------------------ shared stage
TX, RX = mv.TX, mv.RX
BREATH_F = 0.3


def body_pos(t):
    return mv.why_cx(t, 0), 7.0 + 0.12 * np.sin(2 * np.pi * BREATH_F * t)


def router(ax, x, y, label):
    ax.add_patch(FancyBboxPatch((x - 0.55, y - 0.3), 1.1, 0.6, boxstyle="round,pad=0.08", fc=AMBER, ec="none", zorder=5))
    for dx in (-0.3, 0.3):
        ax.plot([x + dx, x + dx], [y + 0.3, y + 0.85], color=AMBER, lw=4, solid_capstyle="round", zorder=5)
    ax.text(x, y - 0.75, ar(label), ha="center", va="top", fontsize=20, color=WHITE)


def phone(ax, x, y, label, lit=1.0):
    ax.add_patch(Circle((x, y), 0.75, color=TEAL_L, alpha=0.25 * lit, zorder=3))
    ax.add_patch(FancyBboxPatch((x - 0.3, y - 0.5), 0.6, 1.0, boxstyle="round,pad=0.06", fc=TEAL_L, ec="none", zorder=5))
    ax.text(x, y - 0.95, ar(label), ha="center", va="top", fontsize=20, color=WHITE)


def person(ax, cx, cy, chest=True):
    """Torso seen from above; the curved front faces the devices below."""
    pts, fs = mv.facets(cx, cy)
    top = cy + 1.5
    ax.add_patch(Polygon(np.r_[pts, [[cx + mv.RB, top], [cx - mv.RB, top]]], closed=True, fc="#C9D6E2", ec="none", zorder=4))
    ax.add_patch(Circle((cx, top + 0.6), 0.55, color="#C9D6E2", zorder=4))
    return pts, fs


def meter(fig, t, T, mode, rect=(0.665, 0.2, 0.3, 0.25)):
    axm = fig.add_axes(list(rect)); style(axm)
    ts = np.linspace(max(0, t - 12), t, 300)
    real = 0.5 + 0.4 * np.sin(2 * np.pi * BREATH_F * ts)
    axm.plot(ts, real, color=WHITE, ls=":", lw=2, label=ar("الحقيقي"))
    if mode == "mirror":
        on = np.array([any(mv.reflect(m, n)[1] for _, _, m, n in mv.facets(*body_pos(x))[1]) for x in ts])
        axm.step(ts, 0.1 + 0.8 * on, where="post", color=CORAL, lw=3.5, label=ar("المحاكي"))
    else:
        axm.plot(ts, real + 0.02 * np.sin(9 * ts), color=TEAL_L, lw=3.5, label=ar("المحاكي"))
    axm.set_xlim(max(0, t - 12), max(12, t)); axm.set_ylim(-0.05, 1.15)
    axm.set_xticks([]); axm.set_yticks([])
    axm.set_title(ar("الإشارة التي يستقبلها الجهاز"), color=WHITE, fontsize=19)
    leg = axm.legend(loc="upper right", fontsize=14, facecolor=NAVY, edgecolor="none", labelcolor=WHITE)
    return axm


def heading(ax, s, color=WHITE):
    ax.text(18.4, 9.5, ar(s), ha="right", va="center", fontsize=40, color=color, weight="bold")


# ------------------------------------------------------------ scenes
def sc_intro(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "كيف يرى WiFi تنفسك؟")
    cx, cy = 6.3, 7.0 + 0.15 * np.sin(2 * np.pi * BREATH_F * t)
    rings(ax, *TX, t, AMBER, n=4, rmax=3.4, speed=1.2, lw=1.5, alpha=0.7)
    person(ax, cx, cy)
    a = ease(prog(t, m[1][0], m[1][0] + 1.0))
    ax.add_patch(Circle((cx, cy - 0.55), 0.45 + 0.1 * np.sin(2 * np.pi * BREATH_F * t), color=CORAL, alpha=0.85 * a, zorder=6))
    a2 = ease(prog(t, m[2][0], m[2][0] + 1.0))
    mid = np.array([cx, cy - 1.0])
    ax.plot([TX[0], mid[0]], [TX[1], mid[1]], color=TEAL_L, lw=3, alpha=a2)
    ax.plot([mid[0], RX[0]], [mid[1], RX[1]], color=TEAL_L, lw=3, alpha=a2)
    router(ax, *TX, "راوتر WiFi"); phone(ax, *RX, "جهاز الاستقبال")
    if a2 > 0:
        meter(fig, t, T, "dots")


def sc_sim(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "نحتاج بيانات كثيرة للتعلّم")
    # computer screen
    ax.add_patch(FancyBboxPatch((1.4, 2.6), 9.0, 5.6, boxstyle="round,pad=0.15", fc=NAVY2, ec=MUTED, lw=3))
    ax.add_patch(FancyBboxPatch((5.2, 1.6), 1.4, 1.0, boxstyle="square,pad=0", fc=MUTED, ec="none"))
    ax.add_patch(FancyBboxPatch((4.0, 1.3), 3.8, 0.3, boxstyle="round,pad=0.05", fc=MUTED, ec="none"))
    # tiny room inside the screen
    ax.add_patch(plt.Rectangle((2.4, 3.3), 7.0, 4.2, fill=False, ec=TEAL_L, lw=2))
    bx = 5.9 + 1.8 * np.sin(2 * np.pi * t / 5.0); by = 5.4 + 1.0 * np.sin(2 * np.pi * t / 3.3)
    ax.add_patch(Circle((bx, by), 0.35, color="#C9D6E2"))
    ax.add_patch(Circle((3.0, 3.9), 0.22, color=AMBER)); ax.add_patch(Circle((8.8, 3.9), 0.22, color=TEAL_L))
    ax.text(5.9, 7.75, "Sionna", ha="center", fontsize=24, color=TEAL_L, weight="bold")
    a = ease(prog(t, m[0][0], m[0][0] + 0.8))
    n = int(round(1000 * ease(prog(t, m[0][0], T - 0.8)) ** 1.5))
    ax.text(16.0, 6.2, f"{n:,}", ha="center", va="center", fontsize=90, color=AMBER, weight="bold", alpha=a)
    ax.text(16.0, 4.8, ar("تسجيل في دقائق"), ha="center", fontsize=28, color=MUTED, alpha=a)


def sc_mirror(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "المشكلة: الصدر كمرايا مسطحة", CORAL)
    cx, cy = body_pos(t)
    pts, fs = person(ax, cx, cy)
    hit_any = False
    a1 = ease(prog(t, m[1][0], m[1][0] + 0.8))
    for a_, b_, mid, nrm in fs:
        r, hit = mv.reflect(mid, nrm)
        if r is None: continue
        if a1 > 0:
            ax.plot([TX[0], mid[0]], [TX[1], mid[1]], color=WHITE, lw=0.8, alpha=0.15 * a1)
            if hit:
                hit_any = True
                ax.plot([TX[0], mid[0], RX[0]], [TX[1], mid[1], RX[1]], color=TEAL_L, lw=4.5, alpha=a1)
            else:
                e = mid + r * 2.2
                ax.plot([mid[0], e[0]], [mid[1], e[1]], color=MUTED, lw=1.2, alpha=0.4 * a1)
    for a_, b_, mid, nrm in fs:   # mirror tiles
        ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color="#4FB3FF", lw=9, solid_capstyle="butt", zorder=6)
        ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color=WHITE, lw=2, zorder=7)
    a0 = ease(prog(t, m[0][0], m[0][0] + 0.8))
    ax.annotate(ar("مرايا مسطحة صغيرة"), xy=(pts[2][0], pts[2][1]), xytext=(0.9, 8.6), fontsize=22, color=WHITE,
                arrowprops=dict(arrowstyle="->", color=WHITE, lw=1.8), alpha=a0)
    router(ax, *TX, "راوتر WiFi"); phone(ax, *RX, "جهاز الاستقبال", lit=1.0 if (hit_any and a1 > 0) else 0.0)
    if a1 > 0:
        msg, c = (("وصلت الإشارة!", TEAL_L) if hit_any else ("لا شيء...", CORAL))
        ax.text(RX[0], RX[1] + 1.25, ar(msg), ha="center", fontsize=24, color=c, weight="bold", alpha=a1)
    if t > m[2][0]:
        meter(fig, t, T, "mirror")


def sc_bad(fig, t, T, m):
    ax = canvas(fig)
    a = ease(prog(t, m[0][0], m[0][0] + 0.8))
    ax.text(9.6, 7.3, "92.5%", ha="center", va="center", fontsize=150, color=CORAL, weight="bold", alpha=a)
    ax.text(9.6, 5.3, ar("من الحالات: المحاكي لم يرَ التنفس"), ha="center", fontsize=32, color=WHITE, alpha=a)
    a2 = ease(prog(t, m[1][0], m[1][0] + 0.8))
    for i, (s, c) in enumerate([("بيانات خاطئة", CORAL), ("نموذج يتعلم الخطأ", CORAL)]):
        x = 12.6 - i * 6.0
        ax.add_patch(FancyBboxPatch((x - 2.3, 2.3), 4.6, 1.3, boxstyle="round,pad=0.15", fc=NAVY2, ec=c, lw=3, alpha=a2))
        ax.text(x, 2.95, ar(s), ha="center", va="center", fontsize=28, color=WHITE, weight="bold", alpha=a2)
    if a2 > 0:
        ax.annotate("", xy=(8.95, 2.95), xytext=(10.25, 2.95), arrowprops=dict(arrowstyle="->", color=WHITE, lw=3, alpha=a2))


def sc_dots(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "الحل: نقاط صغيرة بدل المرايا", TEAL_L)
    cx, cy = 6.3, 7.0 + 0.15 * np.sin(2 * np.pi * BREATH_F * t)
    pts, fs = person(ax, cx, cy)
    a0 = ease(prog(t, m[0][0], m[0][0] + 0.8))
    ax.add_patch(plt.Rectangle((0.4, 1.0), 12.0, 7.9, fill=False, ec=TEAL, lw=2.5, ls="--", alpha=a0))
    ax.text(0.7, 8.5, "Sionna", fontsize=22, color=TEAL, weight="bold", alpha=a0)
    ax.text(12.1, 8.5, ar("المحاكي يحسب الغرفة"), ha="right", fontsize=20, color=TEAL, alpha=a0)
    a1 = ease(prog(t, m[1][0], m[1][0] + 1.2))
    th = np.linspace(np.pi * 1.04, np.pi * 1.96, 96)
    xs = cx + mv.RB * np.cos(th); ys = cy + 0.75 * mv.RB * np.sin(th)
    nshow = int(96 * a1)
    a2 = ease(prog(t, m[2][0], m[2][0] + 1.0))
    if a2 > 0:
        for k in range(0, 96, 3):
            ax.plot([TX[0], xs[k]], [TX[1], ys[k]], color=WHITE, lw=0.6, alpha=0.08 * a2)
            ax.plot([xs[k], RX[0]], [ys[k], RX[1]], color=TEAL_L, lw=1.0, alpha=0.3 * a2)
    ax.scatter(xs[:nshow], ys[:nshow], s=36, color=CORAL, zorder=8)
    if a1 > 0:
        ax.text(cx, cy - 1.75, ar(f"{nshow} نقطة"), ha="center", fontsize=22, color=CORAL, weight="bold", zorder=9)
    router(ax, *TX, "راوتر WiFi"); phone(ax, *RX, "جهاز الاستقبال", lit=a2)
    if t > m[3][0] - 0.3:
        meter(fig, t, T, "dots")


def sc_compare(fig, t, T, m):
    ax = canvas(fig)
    heading(ax, "قبل وبعد")
    for i, (key, lab, c, ph) in enumerate([("b", "قبل: مرايا", CORAL, mv.PH_SBR), ("a", "بعد: نقاط", TEAL_L, mv.PH_HYB)]):
        a = ease(prog(t, m[0][0] + i * 1.2, m[0][0] + i * 1.2 + 1.5))
        axp = fig.add_axes([0.53 - i * 0.47, 0.32, 0.42, 0.45]); style(axp)
        q = max(2, int(a * len(mv.DISP)))
        if i == 0: axp.step(mv.DISP[:q], ph[:q], where="post", color=c, lw=4)
        else: axp.plot(mv.DISP[:q], ph[:q], color=c, lw=4)
        axp.set_xlim(0, 20); axp.set_ylim(-0.065, 0.006); axp.set_xticks([]); axp.set_yticks([])
        axp.set_title(ar(lab), color=c, fontsize=28, weight="bold")
        axp.set_xlabel(ar("حركة الصدر"), color=MUTED, fontsize=19); axp.set_ylabel(ar("الإشارة"), color=MUTED, fontsize=19)
    a1 = ease(prog(t, m[1][0], m[1][0] + 0.8))
    ax.text(4.6, 2.3, ar("الخطأ: 1.4 ملي راديان فقط"), ha="center", fontsize=26, color=AMBER, weight="bold", alpha=a1)
    a2 = ease(prog(t, m[2][0], m[2][0] + 0.8))
    ax.text(14.6, 2.3, ar("التنفس: 16.1 (الحقيقي 16.2)"), ha="center", fontsize=26, color=AMBER, weight="bold", alpha=a2)


def sc_end(fig, t, T, m):
    ax = canvas(fig)
    rings(ax, 2.6, 2.6, t, TEAL, n=5, rmax=3.6, speed=0.7, lw=1.5, alpha=0.7)
    ax.text(9.6, 8.3, ar("الأداة الصحيحة لكل جزء"), ha="center", fontsize=50, color=WHITE, weight="bold")
    a = ease(prog(t, m[1][0], m[1][0] + 0.8))
    for x, s, c in ((13.2, "المحاكي  ←  الغرفة", TEAL_L), (6.0, "النقاط الصغيرة  ←  الصدر", CORAL)):
        ax.add_patch(FancyBboxPatch((x - 3.0, 4.6), 6.0, 1.6, boxstyle="round,pad=0.15", fc=NAVY2, ec=c, lw=3, alpha=a))
        ax.text(x, 5.4, ar(s), ha="center", va="center", fontsize=32, color=c, weight="bold", alpha=a)
    ax.text(9.6, 3.0, "RuView-Twin", ha="center", fontsize=30, color=MUTED, alpha=a)


DRAW = dict(intro=sc_intro, sim=sc_sim, mirror=sc_mirror, bad=sc_bad, dots=sc_dots, compare=sc_compare, end=sc_end)


def frame(fig, sc, t):
    fig.clf()
    DRAW[sc["name"]](fig, t, sc["T"], sc["marks"])
    subtitle(fig, sc["marks"], t)
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()


def main():
    tl, audio, sr = build_timeline()
    print(f"duration {sum(s['T'] for s in tl):.1f} s:", [f"{s['name']} {s['T']:.1f}" for s in tl])
    fig = plt.figure(figsize=(XW, YH), dpi=100)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for sc in tl:
            for frac in (0.4, 0.95):
                plt.imsave(os.path.join(BUILD, f"simple_{sc['name']}_{int(frac*100)}.png"), frame(fig, sc, frac * sc["T"]))
        return
    wav = os.path.join(BUILD, "simple_narration.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio.tobytes())
    silent = os.path.join(BUILD, "simple_silent.mp4")
    gen = imageio_ffmpeg.write_frames(silent, (W, H), fps=FPS, codec="libx264", pix_fmt_out="yuv420p",
                                      macro_block_size=8, output_params=["-crf", "20", "-preset", "medium"])
    gen.send(None)
    for sc in tl:
        for f in range(int(round(sc["T"] * FPS))):
            gen.send(frame(fig, sc, f / FPS))
        print("scene", sc["name"], "done", flush=True)
    gen.close()
    out = os.path.join(VID, "RuView_Simple_Explainer.mp4")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", silent, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", out], check=True)
    mv.srt(tl, os.path.join(VID, "RuView_Simple_Explainer_AR.srt"))
    print("saved", out)


if __name__ == "__main__":
    main()
