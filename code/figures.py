"""
RuView-Twin: signal processing + figures.  Reads ../results/*.npz, writes
../figures/*.pdf (for LaTeX) and *.png, and ../results/stats.json (every
number quoted in the paper comes from this file).
"""
import os, json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt, stft, detrend
from scipy.special import j0

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twin import C, CH, AP_POS, STA_POS, SC_IDX, SC_SPACING, HUMAN_Z

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
FIG = os.path.join(HERE, "..", "figures")
STATS_F = os.path.join(RES, "stats.json")
STATS = json.load(open(STATS_F)) if os.path.exists(STATS_F) else {}
rng = np.random.default_rng(2026)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8,
    "axes.titlesize": 8, "legend.fontsize": 7, "xtick.labelsize": 7,
    "ytick.labelsize": 7, "axes.grid": True, "grid.alpha": 0.3,
    "grid.linewidth": 0.5, "lines.linewidth": 1.1, "figure.dpi": 150,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})
COL1, COL2 = 3.45, 7.1           # IEEE column widths (inch)
BLUE, ORANGE, GREEN, RED, GREY, PURPLE = "#1f5fa8", "#d9822b", "#2e8b57", "#c0392b", "#7f7f7f", "#7b4fa0"


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".pdf"))
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=300)
    plt.close(fig)
    print("saved", name)


def r(x, n=3):
    return float(np.round(float(x), n))


# ---------------------------------------------------------------- impairments
SC_F = SC_IDX * SC_SPACING


def impair(H, snr_db, phase=True):
    """Commodity-NIC impairments: AWGN + per-frame random common phase (CFO /
    PLL) + random timing offset (linear phase over subcarriers) + AGC gain.
    H: [T, ant, F].  Offsets are common to both antennas of one NIC."""
    T = H.shape[0]
    p = np.mean(np.abs(H) ** 2)
    n = np.sqrt(p / 10 ** (snr_db / 10) / 2) * (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape))
    Y = H + n
    if phase:
        cfo = rng.uniform(0, 2 * np.pi, (T, 1, 1))
        sto = rng.uniform(-50e-9, 50e-9, (T, 1, 1))
        Y = Y * np.exp(1j * (cfo + 2 * np.pi * SC_F[None, None, :] * sto))
    agc = 10 ** (rng.normal(0, 0.5, (T, 1, 1)) / 20)
    return (Y * agc).astype(np.complex64)


def pca1(X):
    X = X - X.mean(0)
    u, s, vt = np.linalg.svd(X, full_matrices=False)
    return u[:, 0] * s[0]


def bandpass(x, lo, hi, fs, order=3):
    b, a = butter(order, [lo / (fs / 2), hi / (fs / 2)], btype="band")
    return filtfilt(b, a, x)


def spectrum(x, fs, nfft=4096):
    x = detrend(x) * np.hanning(len(x))
    X = np.abs(np.fft.rfft(x, nfft)) ** 2
    return np.fft.rfftfreq(nfft, 1 / fs), X


def peak(f, X, lo, hi):
    m = (f >= lo) & (f <= hi)
    return f[m][np.argmax(X[m])]


# methods for vital-sign extraction --------------------------------------
def sig_ratio(Y):          # antenna conjugate product -> offsets cancel
    z = Y[:, 0, :] * np.conj(Y[:, 1, :])
    ph = np.unwrap(np.angle(z), axis=0)
    return pca1(ph)


def sig_rawphase(Y):       # naive single-antenna phase
    ph = np.unwrap(np.angle(Y[:, 0, :]), axis=0)
    return pca1(ph)


def sig_amp(Y):            # amplitude only (gain-normalised)
    a = 20 * np.log10(np.abs(Y[:, 0, :]) + 1e-12)
    a = a - a.mean(1, keepdims=True)
    return pca1(a)


# ===================================================================== FIG 1
def fig_wavelength():
    f = np.linspace(1e9, 7e9, 300)
    d = np.linspace(0, 10e-3, 200)
    fig, ax = plt.subplots(1, 2, figsize=(COL2, 2.0))
    ax[0].plot(f / 1e9, C / f * 100, color=BLUE)
    bands = {"2.437 GHz (ch. 6)": 2.437e9, "5.18 GHz (ch. 36)": 5.18e9, "5.955 GHz (6E)": 5.955e9}
    for (lab, fb), c in zip(bands.items(), [ORANGE, GREEN, PURPLE]):
        lam = C / fb
        ax[0].plot(fb / 1e9, lam * 100, "o", color=c, ms=5, label=f"{lab}: $\\lambda$={lam*100:.2f} cm")
        ax[1].plot(d * 1e3, 4 * np.pi * d / lam, color=c, label=lab)
    ax[0].set_xlabel("Carrier frequency $f_c$ (GHz)"); ax[0].set_ylabel("Wavelength $\\lambda=c/f_c$ (cm)")
    ax[0].legend(loc="upper right"); ax[0].set_title("(a) Wavelength of WiFi bands")
    ax[1].axvline(5, color=GREY, ls="--", lw=0.8); ax[1].text(5.15, 0.15, "breathing\n(5 mm)", fontsize=6.5)
    ax[1].axvline(0.3, color=RED, ls=":", lw=0.8); ax[1].text(0.45, 1.55, "heartbeat\n(0.3 mm)", fontsize=6.5, color=RED)
    ax[1].set_xlabel("Chest displacement $\\Delta d$ (mm)")
    ax[1].set_ylabel("Reflected-path phase $\\Delta\\phi=4\\pi\\Delta d/\\lambda$ (rad)")
    ax[1].legend(loc="upper left", bbox_to_anchor=(0.12, 1.0)); ax[1].set_title("(b) Phase sensitivity to body motion")
    save(fig, "fig_wavelength")
    STATS["wavelength_cm"] = {k: r(C / v * 100, 3) for k, v in bands.items()}
    STATS["dphi_5mm_rad"] = {k: r(4 * np.pi * 5e-3 / (C / v), 3) for k, v in bands.items()}
    STATS["dphi_0.3mm_rad"] = {k: r(4 * np.pi * 0.3e-3 / (C / v), 4) for k, v in bands.items()}


# ===================================================================== FIG 3
def delay_stats(a, tau):
    p = np.abs(a) ** 2
    m = np.sum(p * tau) / p.sum()
    s = np.sqrt(np.sum(p * (tau - m) ** 2) / p.sum())
    return m, s


def coherence_bw(H, df, thr=0.5):
    Hn = H - 0  # frequency autocorrelation of the CFR
    R = np.array([np.abs(np.vdot(Hn[:len(Hn) - k], Hn[k:])) for k in range(len(Hn) // 2)])
    R = R / R[0]
    k = np.argmax(R < thr)
    return k * df, R


def fig_channel():
    d = np.load(os.path.join(RES, "e2_channel.npz"))
    fw = d["fw"]
    fig, ax = plt.subplots(1, 2, figsize=(COL2, 2.0))
    for tag, c, ls in (("empty", BLUE, "-"), ("human", RED, "--")):
        H = d[f"Hw_{tag}_5GHz"]
        ax[0].plot(fw / 1e6, 20 * np.log10(np.abs(H)), color=c, ls=ls,
                   label="empty room" if tag == "empty" else "one person present")
    ax[0].axvspan(-10, 10, color=GREY, alpha=0.12, lw=0)
    ax[0].text(-9.5, ax[0].get_ylim()[0] + 1, "20 MHz\nESP32 CSI", fontsize=6)
    ax[0].set_xlabel("Frequency offset from 5.18 GHz (MHz)"); ax[0].set_ylabel("$|H(f)|$ (dB)")
    ax[0].legend(loc="lower right"); ax[0].set_title("(a) Ray-traced CFR, 80 MHz")
    st = {}
    for band, c, mk in (("5GHz", BLUE, "o"), ("2.4GHz", ORANGE, "s")):
        a, tau = d[f"a_empty_{band}"], d[f"tau_empty_{band}"]
        tau = tau - tau.min()
        pdb = 10 * np.log10(np.abs(a) ** 2 / np.max(np.abs(a) ** 2))
        if band == "5GHz":
            ml, sl, _ = ax[1].stem(tau * 1e9, pdb, linefmt=c, markerfmt=mk, basefmt=" ", bottom=-60,
                                    label="5.18 GHz")
            ml.set_markersize(2.5); sl.set_linewidth(0.6)
        for tag in ("empty", "human"):
            aa, tt = d[f"a_{tag}_{band}"], d[f"tau_{tag}_{band}"]
            m, s = delay_stats(aa, tt)
            bc, _ = coherence_bw(d[f"Hw_{tag}_{band}"], 312.5e3)
            st[f"{band}_{tag}"] = {"num_paths": int(len(aa)), "mean_excess_delay_ns": r((m - tt.min()) * 1e9, 2),
                                   "rms_delay_spread_ns": r(s * 1e9, 2),
                                   "Bc_approx_1_over_5sigma_MHz": r(1 / (5 * s) / 1e6, 2),
                                   "Bc_measured_0.5_MHz": r(bc / 1e6, 3)}
    ax[1].set_ylim(-60, 3); ax[1].set_xlim(-2, 120)
    ax[1].set_xlabel("Excess delay $\\tau$ (ns)"); ax[1].set_ylabel("Normalised path power (dB)")
    s5 = st["5GHz_empty"]["rms_delay_spread_ns"]
    ax[1].set_title(f"(b) Power-delay profile, $\\sigma_\\tau$ = {s5:.1f} ns")
    save(fig, "fig_channel")
    STATS["channel"] = st


# ===================================================================== FIG 2b
def fig_validate():
    d = np.load(os.path.join(RES, "e0_validate.npz"))
    x = d["disps"] * 1e3
    fig, ax = plt.subplots(1, 2, figsize=(COL2, 1.9))
    for key, lab, c in (("H_sbr", "pure SBR ray tracing (dielectric body)", RED),
                        ("H_hyb", "hybrid: Sionna RT + body scatterers", BLUE)):
        H = d[key][:, 0, :]
        dphi = np.unwrap(np.angle(H * np.conj(H[0])), axis=0)
        ax[0].plot(x, dphi[:, 26], color=c, label=lab, drawstyle="steps-post" if key == "H_sbr" else "default")
        dA = 20 * np.log10(np.abs(H[:, 26]) / np.abs(H[0, 26]))
        ax[1].plot(x, dA, color=c, label=lab, drawstyle="steps-post" if key == "H_sbr" else "default")
        STATS.setdefault("validate", {})[key] = {
            "frac_zero_steps": r(np.mean(np.abs(np.diff(dphi[:, 26])) < 1e-5), 3),
            "max_jump_rad": r(np.max(np.abs(np.diff(dphi[:, 26]))), 4)}
    ax[0].set_xlabel("Chest displacement (mm)"); ax[0].set_ylabel("$\\angle H_k(d)H_k^*(0)$ (rad)")
    ax[0].set_title("(a) CSI phase vs. mm-scale motion (subcarrier $k{=}{+}1$)")
    ax[1].set_xlabel("Chest displacement (mm)"); ax[1].set_ylabel("$|H_k(d)|/|H_k(0)|$ (dB)")
    ax[1].set_title("(b) CSI amplitude vs. mm-scale motion")
    ax[0].legend(loc="best", fontsize=6)
    save(fig, "fig_validate")


# ===================================================================== FIG 4
def fig_breathing():
    global rng; rng = np.random.default_rng(101)
    d = np.load(os.path.join(RES, "e3_breathing.npz"))
    t, disp = d["t"], d["d"]; fs = 1 / (t[1] - t[0])
    snr = 20
    res = {}
    fig, ax = plt.subplots(2, 2, figsize=(COL2, 3.6))
    ax[0, 0].plot(t, disp * 1e3, color="k", lw=0.9)
    ax[0, 0].set_xlabel("Time (s)"); ax[0, 0].set_ylabel("Chest displacement (mm)")
    ax[0, 0].set_title("(a) Ground-truth motion: 16.2 br/min + 72 beats/min")
    Y5 = impair(d["H_5GHz"], snr)
    z = Y5[:, 0, :] * np.conj(Y5[:, 1, :])
    ax[0, 1].plot(t, np.angle(Y5[:, 0, 26]), ".", ms=0.8, color=GREY, label="raw CSI phase (one subcarrier)")
    ax[0, 1].plot(t, np.angle(z[:, 26]), color=BLUE, lw=0.5, label="antenna-ratio phase (sanitised)")
    ax[0, 1].set_xlabel("Time (s)"); ax[0, 1].set_ylabel("Phase (rad)")
    ax[0, 1].set_title(f"(b) Commodity-NIC CSI phase, 5.18 GHz, SNR {snr} dB")
    ax[0, 1].legend(loc="lower right", framealpha=0.9)
    s = sig_ratio(Y5)
    sb = bandpass(s, 0.1, 0.6, fs)
    gt = bandpass(disp, 0.1, 0.6, fs)
    sgn = np.sign(np.corrcoef(sb, gt)[0, 1])
    ax[1, 0].plot(t, sgn * sb / np.max(np.abs(sb)), color=BLUE, label="recovered (5.18 GHz)")
    ax[1, 0].plot(t, gt / np.max(np.abs(gt)), "k:", lw=0.9, label="ground truth")
    sh = bandpass(s, 0.9, 2.0, fs, order=4)
    ax[1, 0].plot(t, sh / np.max(np.abs(sh)) * 0.4 - 1.6, color=RED, lw=0.6, label="heartbeat band (0.9-2 Hz)")
    ax[1, 0].set_xlabel("Time (s)"); ax[1, 0].set_ylabel("Normalised amplitude")
    ax[1, 0].set_title("(c) Recovered breathing and heartbeat waveforms")
    ax[1, 0].legend(loc="upper right", ncol=3, fontsize=5.5); ax[1, 0].set_ylim(-2.2, 1.6)
    f, X = spectrum(s, fs)
    br = peak(f, X, 0.1, 0.6) * 60
    fh, Xh = spectrum(sh, fs)
    hr = peak(fh, Xh, 0.9, 2.0) * 60
    ax[1, 1].plot(f, 10 * np.log10(X / X.max()), color=BLUE, label=f"sanitised CSI: BR = {br:.1f} br/min")
    ax[1, 1].plot(fh, 10 * np.log10(Xh / X.max()), color=RED, lw=0.8, label=f"heart band: HR = {hr:.1f} beats/min")
    ax[1, 1].axvline(0.27, color="k", ls=":", lw=0.8); ax[1, 1].axvline(1.2, color="k", ls=":", lw=0.8)
    ax[1, 1].set_xlim(0, 2.2); ax[1, 1].set_ylim(-60, 2)
    ax[1, 1].set_xlabel("Frequency (Hz)"); ax[1, 1].set_ylabel("Normalised PSD (dB)")
    ax[1, 1].set_title("(d) Spectrum (dotted: true 0.27 Hz and 1.2 Hz)")
    ax[1, 1].legend(loc="upper right", fontsize=6)
    fig.tight_layout(h_pad=0.6, w_pad=1.0)
    save(fig, "fig_breathing")
    res["5GHz_reference"] = {"BR_est_bpm": r(br, 2), "HR_est_bpm": r(hr, 2),
                             "corr_with_truth": r(abs(np.corrcoef(sb, gt)[0, 1]), 3)}
    res["truth"] = {"BR_bpm": 16.2, "HR_bpm": 72.0, "snr_db": snr, "fs_hz": fs, "duration_s": float(t[-1] + 1 / fs)}
    STATS["breathing"] = res


# ===================================================================== FIG 5
def fig_snr(trials=3):
    global rng; rng = np.random.default_rng(102)
    d = np.load(os.path.join(RES, "e3_breathing.npz"))
    t = d["t"]; fs = 1 / (t[1] - t[0])
    snrs = np.arange(-10, 31, 5)
    methods = {"antenna-ratio phase": sig_ratio, "amplitude only": sig_amp, "raw phase": sig_rawphase}
    out = {}
    fig, ax = plt.subplots(1, 2, figsize=(COL2, 2.0))
    styles = {"5GHz": "-", "2.4GHz": "--"}
    colors = {"antenna-ratio phase": BLUE, "amplitude only": GREEN, "raw phase": RED}
    for band in ("5GHz", "2.4GHz"):
        E = d[f"Hens_{band}"]
        for mname, fn in methods.items():
            succ, succ_h = [], []
            for snr in snrs:
                ok = okh = n = 0
                for Hk in E:
                    for _ in range(trials):
                        s = fn(impair(Hk, snr))
                        f, X = spectrum(s, fs)
                        ok += abs(peak(f, X, 0.1, 0.6) * 60 - 16.2) <= 1.0
                        fh, Xh = spectrum(bandpass(s, 0.9, 2.0, fs, 4), fs)
                        okh += abs(peak(fh, Xh, 0.9, 2.0) * 60 - 72.0) <= 3.0
                        n += 1
                succ.append(100 * ok / n); succ_h.append(100 * okh / n)
            lab = f"{mname}, {band.replace('GHz', ' GHz')}"
            ax[0].plot(snrs, succ, styles[band], color=colors[mname], marker="o", ms=2.5, label=lab)
            ax[1].plot(snrs, succ_h, styles[band], color=colors[mname], marker="o", ms=2.5, label=lab)
            out[lab] = {"snr_db": snrs.tolist(), "BR_success_pct": [r(v, 1) for v in succ],
                        "HR_success_pct": [r(v, 1) for v in succ_h], "n_trials_per_point": n}
            print(lab, succ, succ_h)
    ax[0].set_xlabel("Per-subcarrier SNR (dB)"); ax[0].set_ylabel("Success rate (%)")
    ax[0].set_title("(a) Breathing rate within $\\pm$1 br/min")
    ax[1].set_xlabel("Per-subcarrier SNR (dB)"); ax[1].set_ylabel("Success rate (%)")
    ax[1].set_title("(b) Heart rate within $\\pm$3 beats/min")
    ax[0].set_ylim(-3, 103); ax[1].set_ylim(-3, 103)
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.02), fontsize=6.5)
    save(fig, "fig_snr")
    STATS["vital_vs_snr"] = out

# ===================================================================== FIG 6
def fresnel_excess(X, Y, z=HUMAN_Z):
    p = np.stack([X, Y, np.full_like(X, z)], -1)
    return (np.linalg.norm(p - np.array(AP_POS), axis=-1) + np.linalg.norm(p - np.array(STA_POS), axis=-1)
            - np.linalg.norm(np.array(AP_POS) - np.array(STA_POS)))


def fig_coverage():
    d = np.load(os.path.join(RES, "e4_coverage.npz"))
    g, H0, Hp, Hb = d["grid"], d["H0"], d["Hp"], d["Hb"]
    lam = C / CH["5GHz"]
    pert = 20 * np.log10(np.linalg.norm(Hp - H0, axis=(-1, -2)) / np.linalg.norm(H0))
    zp = Hp[..., 0, :] * np.conj(Hp[..., 1, :]); zb = Hb[..., 0, :] * np.conj(Hb[..., 1, :])
    dphi = np.mean(np.abs(np.angle(zb * np.conj(zp))), -1)          # rad per 5 mm
    X, Y = np.meshgrid(g, g)
    ex = fresnel_excess(X, Y)
    fig, ax = plt.subplots(1, 2, figsize=(COL2, 2.7))
    ext = [g[0] - (g[1] - g[0]) / 2, g[-1] + (g[1] - g[0]) / 2] * 2
    im0 = ax[0].imshow(pert, origin="lower", extent=ext, cmap="viridis", vmin=-30, vmax=0)
    fig.colorbar(im0, ax=ax[0], fraction=0.046, pad=0.03, label="$\\|H_{p}-H_0\\|/\\|H_0\\|$ (dB)")
    im1 = ax[1].imshow(dphi, origin="lower", extent=ext, cmap="magma", vmin=0, vmax=np.percentile(dphi, 98))
    fig.colorbar(im1, ax=ax[1], fraction=0.046, pad=0.03, label="mean $|\\Delta\\phi|$ per 5 mm (rad)")
    for a, ttl in zip(ax, ["(a) Presence perturbation map", "(b) Breathing (5 mm) sensitivity map"]):
        a.plot(AP_POS[0], AP_POS[1], "^", color="w", mec="k", ms=7, label="AP (Alice)")
        a.plot(STA_POS[0], STA_POS[1], "s", color="w", mec="k", ms=6, label="ESP32 STA (Bob)")
        a.plot([AP_POS[0], STA_POS[0]], [AP_POS[1], STA_POS[1]], "w--", lw=0.7)
        cs = a.contour(X, Y, ex, levels=[lam / 2, 10 * lam / 2], colors=["w", "c"], linewidths=0.7)
        a.set_xlabel("x (m)"); a.set_ylabel("y (m)"); a.set_title(ttl); a.grid(False)
    ax[0].legend(loc="upper left", fontsize=5.5, framealpha=0.8)
    fig.tight_layout(w_pad=1.2)
    save(fig, "fig_coverage")
    first = ex <= lam / 2
    STATS["coverage"] = {"grid_points": int(pert.size), "pert_median_db": r(np.median(pert), 2),
                         "pert_min_db": r(pert.min(), 2), "pert_max_db": r(pert.max(), 2),
                         "dphi_median_rad": r(np.median(dphi), 4),
                         "dphi_inside_FZ10_rad": r(np.median(dphi[ex <= 10 * lam / 2]), 4),
                         "dphi_outside_FZ10_rad": r(np.median(dphi[ex > 10 * lam / 2]), 4),
                         "pert_inside_FZ10_db": r(np.median(pert[ex <= 10 * lam / 2]), 2),
                         "pert_outside_FZ10_db": r(np.median(pert[ex > 10 * lam / 2]), 2),
                         "points_in_first_FZ": int(first.sum())}
    return d


# ===================================================================== FIG 7
def roc(s0, s1):
    th = np.sort(np.concatenate([s0, s1]))[::-1]
    pfa = np.array([np.mean(s0 >= x) for x in th]); pd = np.array([np.mean(s1 >= x) for x in th])
    pfa = np.concatenate([[0], pfa, [1]]); pd = np.concatenate([[0], pd, [1]])
    return pfa, pd, np.trapz(pd, pfa)


def presence_stat(Y, base):
    a = 20 * np.log10(np.abs(Y) + 1e-12)
    a = a - a.mean(-1, keepdims=True)          # remove AGC gain
    return np.sqrt(np.mean((a - base) ** 2, axis=(-1, -2)))


def averaged(H, snr, W, n):
    """n test statistics, each from W noisy frames of the same channel H [ant,F]."""
    Y = impair(np.repeat(H[None], n * W, 0), snr)
    return np.abs(Y).reshape(n, W, *H.shape).mean(1)


def fig_roc():
    global rng; rng = np.random.default_rng(103)
    d = np.load(os.path.join(RES, "e4_coverage.npz"))
    H0, Hp = d["H0"], d["Hp"].reshape(-1, 2, 52)
    fig, ax = plt.subplots(figsize=(COL1, 2.4))
    out = {}
    for snr, W, c, ls in ((10, 1, RED, "--"), (10, 50, RED, "-"), (20, 1, BLUE, "--"), (20, 50, BLUE, "-"),
                          (30, 1, GREEN, "--"), (30, 50, GREEN, "-")):
        ac = 20 * np.log10(averaged(H0, snr, 200, 1)[0]); base = ac - ac.mean(-1, keepdims=True)
        s0 = presence_stat(averaged(H0, snr, W, 1500), base)
        s1 = presence_stat(np.concatenate([averaged(h, snr, W, 3) for h in Hp]), base)
        pfa, pd, auc = roc(s0, s1)
        pd1 = np.interp(0.01, pfa, pd)
        ax.plot(pfa, pd, color=c, ls=ls, label=f"SNR {snr} dB, $W$={W} (AUC {auc:.2f})")
        out[f"{snr}dB_W{W}"] = {"AUC": r(auc, 4), "Pd_at_Pfa_1pct": r(pd1, 4)}
    ax.plot([0, 1], [0, 1], ":", color=GREY, lw=0.7)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.02)
    ax.set_xlabel("False-alarm probability $P_{FA}$"); ax.set_ylabel("Detection probability $P_D$")
    ax.set_title("Static-person presence detection (900 positions)")
    ax.legend(loc="lower right", fontsize=5.8)
    save(fig, "fig_roc")
    STATS["presence_roc"] = out

# ===================================================================== FIG 8
def fig_doppler():
    d = np.load(os.path.join(RES, "e5_doppler.npz"))
    H, fs, pos, t = d["H"], float(d["fs"]), d["pos"], d["t"]
    lam = C / CH["5GHz"]
    x = H[:, 0, :]
    x = x - np.mean(x, 0)                        # remove static paths
    nper = 64
    f, tt, Z = stft(x.T, fs=fs, nperseg=nper, noverlap=nper - 4, nfft=256, return_onesided=False,
                    detrend="constant", axis=-1)          # per-window static-path removal
    P = np.mean(np.abs(Z) ** 2, 0)
    P = np.fft.fftshift(P, 0); f = np.fft.fftshift(f)
    Pdb = 10 * np.log10(P / P.max())
    # Analytic bistatic Doppler of the direct body reflection
    L = np.linalg.norm(pos - np.array(AP_POS), axis=1) + np.linalg.norm(pos - np.array(STA_POS), axis=1)
    fd = -np.gradient(L, t) / lam
    fig, ax = plt.subplots(figsize=(COL1, 2.3))
    im = ax.pcolormesh(tt, f, Pdb, vmin=-35, vmax=0, cmap="jet", shading="auto", rasterized=True)
    ax.plot(t, fd, "w--", lw=1.0, label="geometric $f_D=-\\dot{L}(t)/\\lambda$")
    vmax = np.max(np.linalg.norm(d["v"], axis=1))
    ax.axhline(2 * vmax / lam, color="w", ls=":", lw=0.6); ax.axhline(-2 * vmax / lam, color="w", ls=":", lw=0.6)
    ax.set_ylim(-60, 60); ax.set_xlabel("Time (s)"); ax.set_ylabel("Doppler (Hz)")
    ax.set_title("CSI Doppler spectrogram: approach / stand / leave")
    fig.colorbar(im, ax=ax, pad=0.02, label="dB")
    ax.legend(loc="upper right", fontsize=6)
    save(fig, "fig_doppler")
    # agreement between spectrogram ridge and geometry while moving
    ridge = f[np.argmax(P, 0)]
    fd_i = np.interp(tt, t, fd)
    mov = (tt > 0.3) & ((tt < 1.7) | (tt > 3.3)) & (tt < 4.7)
    STATS["doppler"] = {"max_bistatic_doppler_Hz": r(np.max(np.abs(fd)), 2), "bound_2v_over_lambda_Hz": r(2 * vmax / lam, 2),
                        "ridge_vs_geometry_MAE_Hz": r(np.mean(np.abs(ridge[mov] - fd_i[mov])), 2),
                        "freq_resolution_Hz": r(fs / nper, 3)}


# ===================================================================== FIG 9/10
def quantize(x, alpha):
    """Guard-band 1-bit quantiser (Mathur et al.): bits & kept mask."""
    mu, sd = x.mean(0), x.std(0)
    up, lo = x > mu + alpha * sd, x < mu - alpha * sd
    return up.astype(np.uint8), (up | lo)


def keygen_eval(HA, HB, HE, snr, alpha=0.4, sc_step=4):
    ya = impair(HA[:, None, :], snr, phase=False)[:, 0, ::sc_step]
    yb = impair(HB[:, None, :], snr, phase=False)[:, 0, ::sc_step]
    ye = impair(HE[:, None, :], snr, phase=False)[:, 0, ::sc_step]
    fa, fb, fe = (20 * np.log10(np.abs(v)) for v in (ya, yb, ye))
    ka, ma = quantize(fa, alpha); kb, mb = quantize(fb, alpha); ke, _ = quantize(fe, alpha)
    keep = ma & mb                                   # indices agreed over public channel
    return ka[keep], kb[keep], ke[keep], keep.mean()


def fig_keygen():
    global rng; rng = np.random.default_rng(104)
    d = np.load(os.path.join(RES, "e6_keygen.npz"))
    H, eve_d, lam = d["H"], d["eve_d"], float(d["lam"])
    Hb = H[:, 0]; He = H[:, 1:]
    fb = 20 * np.log10(np.abs(Hb)); fb = fb - fb.mean(0)
    corr = []
    for j in range(len(eve_d)):
        fe = 20 * np.log10(np.abs(He[:, j])); fe = fe - fe.mean(0)
        corr.append(np.mean([np.corrcoef(fb[:, k], fe[:, k])[0, 1] for k in range(52)]))
    corr = np.array(corr)
    dd = np.linspace(0, 10.5, 400)
    res = {"eve_d_lambda": eve_d.tolist(), "bob_eve_amp_corr": [r(c, 3) for c in corr]}
    fig, ax = plt.subplots(1, 2, figsize=(COL2, 2.1))
    ax[0].plot(eve_d, corr, "o-", color=BLUE, ms=3, label="Bob-Eve, ray-traced")
    ax[0].plot(dd, j0(2 * np.pi * dd) ** 2, color=GREY, ls="--", lw=0.9, label="Clarke: $J_0^2(2\\pi d/\\lambda)$")
    ax[0].axvline(0.5, color=RED, ls=":", lw=0.8); ax[0].text(0.36, 0.45, "$\\lambda/2$", color=RED, fontsize=7)
    ax[0].set_xscale("log"); ax[0].set_xlabel("Eve-Bob separation $d/\\lambda$")
    ax[0].set_ylabel("CSI amplitude correlation"); ax[0].set_title("(a) Spatial decorrelation of the channel")
    ax[0].legend(loc="lower left")
    ab_corr = {}
    for snr, c in ((10, RED), (20, ORANGE), (30, GREEN)):
        kdr_e, kdr_ab, rate = [], [], []
        for j in range(len(eve_d)):
            ka, kb, ke, kr = keygen_eval(Hb, Hb, He[:, j], snr)
            kdr_e.append(np.mean(ka != ke)); kdr_ab.append(np.mean(ka != kb)); rate.append(kr)
        ax[1].plot(eve_d, kdr_e, "o-", color=c, ms=3, label=f"Alice-Eve, SNR {snr} dB")
        ax[1].axhline(np.mean(kdr_ab), color=c, ls="--", lw=0.8)
        res[f"snr{snr}"] = {"KDR_alice_bob": r(np.mean(kdr_ab), 4), "KDR_alice_eve": [r(v, 4) for v in kdr_e],
                            "kept_fraction": r(np.mean(rate), 3),
                            "bits_per_probe": r(np.mean(rate) * 13, 2)}
    ax[1].axhline(0.5, color=GREY, ls=":", lw=0.8)
    ax[1].text(0.11, 0.035, "dashed: Alice-Bob KDR", fontsize=6.5)
    ax[1].set_xscale("log"); ax[1].set_ylim(0, 0.6)
    ax[1].set_xlabel("Eve-Bob separation $d/\\lambda$"); ax[1].set_ylabel("Key disagreement rate (KDR)")
    ax[1].set_title("(b) Secret-key agreement vs. eavesdropper"); ax[1].legend(loc="center right", fontsize=6)
    save(fig, "fig_keygen")
    # bit-map illustration
    ka, kb, ke1, _ = keygen_eval(Hb, Hb, He[:, list(eve_d).index(0.1)], 20)
    _, _, ke2, _ = keygen_eval(Hb, Hb, He[:, list(eve_d).index(1.0)], 20)
    n = 512
    rows = [ka[:n], kb[:n], ke1[:n], ke2[:n]]
    fig, ax = plt.subplots(figsize=(COL1, 1.2))
    M = np.vstack([np.repeat(rr[None], 6, 0) for rr in rows])
    ax.imshow(M, aspect="auto", cmap="Greys", interpolation="nearest")
    ax.set_yticks([3, 9, 15, 21]); ax.set_yticklabels(["Alice", "Bob", "Eve 0.1$\\lambda$", "Eve 1$\\lambda$"])
    ax.set_xlabel("Key bit index (SNR 20 dB, before reconciliation)"); ax.grid(False)
    for k, rr in enumerate(rows[1:], 1):
        mm = np.where(rr != rows[0])[0]
        ax.plot(mm, np.full_like(mm, 6 * k + 2.5), "|", color=RED, ms=4, mew=0.6)
    save(fig, "fig_keybits")
    import hashlib
    key = hashlib.sha256(np.packbits(ka[:256]).tobytes()).hexdigest()
    res["example_key_sha256_prefix"] = key[:32]
    res["bit_balance_alice"] = r(ka.mean(), 3)
    STATS["keygen"] = res


# ===================================================================== FIG 13
def fig_radiomap():
    d = np.load(os.path.join(RES, "e7_radiomap.npz"))
    cen = d["centers"]
    fig, ax = plt.subplots(1, 2, figsize=(COL2, 2.5))
    pg5 = 10 * np.log10(d["pg_5GHz"])
    x, y = cen[0, :, 0], cen[:, 0, 1]
    im = ax[0].pcolormesh(x, y, pg5, cmap="viridis", shading="auto", rasterized=True)
    fig.colorbar(im, ax=ax[0], fraction=0.046, pad=0.03, label="Path gain (dB)")
    ax[0].plot(AP_POS[0], AP_POS[1], "^", color="w", mec="k", ms=7)
    ax[0].plot(STA_POS[0], STA_POS[1], "s", color="w", mec="k", ms=6)
    ax[0].set_aspect("equal"); ax[0].grid(False)
    ax[0].set_xlabel("x (m)"); ax[0].set_ylabel("y (m)")
    ax[0].set_title("(a) Sionna RT radio map, 5.18 GHz, z = 1 m")
    res = {}
    dist = np.linalg.norm(cen - np.array(AP_POS), axis=-1).ravel()
    dd = np.linspace(0.8, 9.5, 100)
    for band, c in (("5GHz", BLUE), ("2.4GHz", ORANGE)):
        f = CH[band]; lam = C / f
        pl = -10 * np.log10(d[f"pg_{band}"]).ravel()
        ax[1].plot(dist, -pl, ".", ms=0.6, color=c, alpha=0.25, rasterized=True)
        # log-distance fit PL(d) = PL0 + 10 n log10(d/1m)
        A = np.vstack([np.ones_like(dist), 10 * np.log10(dist)]).T
        (pl0, n), *_ = np.linalg.lstsq(A, pl, rcond=None)
        sh = np.std(pl - A @ np.array([pl0, n]))
        fspl = 20 * np.log10(4 * np.pi * dd / lam)
        ax[1].plot(dd, -(pl0 + 10 * n * np.log10(dd)), color=c,
                   label=f"{band.replace('GHz', ' GHz')} fit: $n$={n:.2f}, $\\sigma$={sh:.1f} dB")
        ax[1].plot(dd, -fspl, ":", color=c, lw=0.9, label=f"{band.replace('GHz', ' GHz')} free space ($n$=2)")
        res[band] = {"PL0_dB": r(pl0, 2), "n": r(n, 3), "shadow_sigma_dB": r(sh, 2),
                     "FSPL_1m_dB": r(20 * np.log10(4 * np.pi / lam), 2),
                     "pg_min_dB": r(-pl.max(), 2), "pg_max_dB": r(-pl.min(), 2)}
    ax[1].set_xscale("log"); ax[1].set_xticks([1, 2, 5, 10]); ax[1].set_xticklabels(["1", "2", "5", "10"])
    ax[1].set_xlabel("Distance from AP (m)"); ax[1].set_ylabel("Path gain (dB)")
    ax[1].set_title("(b) Indoor path loss vs. log-distance model")
    ax[1].legend(loc="lower left", fontsize=5.8)
    fig.tight_layout(w_pad=3.0)
    save(fig, "fig_radiomap")
    STATS["radiomap"] = res


# ===================================================================== FIG 14
def fig_window():
    global rng; rng = np.random.default_rng(105)
    d = np.load(os.path.join(RES, "e3_breathing.npz"))
    t = d["t"]; fs = 1 / (t[1] - t[0])
    wins = [10, 15, 20, 30, 40]
    fig, ax = plt.subplots(figsize=(COL1, 2.1))
    out = {}
    for band, ls in (("5GHz", "-"), ("2.4GHz", "--")):
        E = d[f"Hens_{band}"]
        for snr, c in ((15, ORANGE), (20, BLUE), (30, GREEN)):
            acc = []
            for w in wins:
                n_s = int(w * fs); ok = n = 0
                for Hk in E:
                    for _ in range(3):
                        s = sig_ratio(impair(Hk[:n_s], snr))
                        f, X = spectrum(s, fs)
                        ok += abs(peak(f, X, 0.1, 0.6) * 60 - 16.2) <= 1.0; n += 1
                acc.append(100 * ok / n)
            ax.plot(wins, acc, ls, color=c, marker="o", ms=2.5,
                    label=f"{band.replace('GHz', ' GHz')}, SNR {snr} dB")
            out[f"{band}_snr{snr}"] = {"window_s": wins, "BR_success_pct": [r(a, 1) for a in acc]}
    ax.set_xlabel("Observation window (s)"); ax.set_ylabel("Breathing success (%)")
    ax.set_title("Breathing-rate success vs. window length")
    ax.set_ylim(-3, 103); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), fontsize=5.8, ncol=2)
    save(fig, "fig_window")
    STATS["window"] = out


# ===================================================================== FIG 15
def fig_guard():
    global rng; rng = np.random.default_rng(106)
    d = np.load(os.path.join(RES, "e6_keygen.npz"))
    H, eve_d = d["H"], list(d["eve_d"])
    Hb, He = H[:, 0], H[:, 1:]
    alphas = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    out = {"alpha": alphas}
    ab, e05, e3, bpp = [], [], [], []
    for a in alphas:
        ka, kb, ke, kr = keygen_eval(Hb, Hb, He[:, eve_d.index(0.5)], 20, alpha=a)
        ka3, _, ke3, _ = keygen_eval(Hb, Hb, He[:, eve_d.index(3.0)], 20, alpha=a)
        ab.append(np.mean(ka != kb)); e05.append(np.mean(ka != ke)); e3.append(np.mean(ka3 != ke3)); bpp.append(kr * 13)
    fig, ax = plt.subplots(figsize=(COL1, 2.1))
    ax.plot(alphas, ab, "o-", color=GREEN, ms=3, label="Alice-Bob")
    ax.plot(alphas, e05, "s-", color=RED, ms=3, label="Alice-Eve, $0.5\\lambda$")
    ax.plot(alphas, e3, "^-", color=ORANGE, ms=3, label="Alice-Eve, $3\\lambda$")
    ax.set_xlabel("Guard-band width $\\alpha$ (in $\\sigma$)"); ax.set_ylabel("KDR")
    ax.set_ylim(0, 0.6)
    ax2 = ax.twinx(); ax2.plot(alphas, bpp, "k--", lw=0.9, label="raw bits / probe"); ax2.set_ylabel("Raw key bits per probe")
    ax2.grid(False); ax2.set_ylim(0, 14)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=5.8)
    ax.set_title("Quantiser guard band: reliability vs. key rate (20 dB)")
    save(fig, "fig_guard")
    out.update({"KDR_AB": [r(v, 4) for v in ab], "KDR_Eve_0.5": [r(v, 4) for v in e05],
                "KDR_Eve_3": [r(v, 4) for v in e3], "bits_per_probe": [r(v, 2) for v in bpp]})
    STATS["guard"] = out


ALL = [fig_wavelength, fig_channel, fig_validate, fig_breathing, fig_snr, fig_coverage, fig_roc, fig_doppler, fig_keygen,
       fig_radiomap, fig_window, fig_guard]

if __name__ == "__main__":
    names = sys.argv[1:]
    for fn in ALL:
        if names and fn.__name__ not in names: continue
        try:
            fn()
        except FileNotFoundError as e:
            print("skip", fn.__name__, e)
    json.dump(STATS, open(STATS_F, "w"), indent=2)




