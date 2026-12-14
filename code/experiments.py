"""
RuView-Twin experiments (Sionna RT 1.1 + body surface-scatterer model).
Usage:  python experiments.py <name ...|all>

E0 validate   : pure-SBR dielectric body vs. hybrid model under mm-scale motion
E1 render     : 3-D render of the digital-twin room with traced paths
E2 channel    : empty vs occupied CFR, power-delay profile, delay spread, B_c
E3 breathing  : vital-sign CSI time series at 2.4 / 5 GHz
E4 coverage   : presence-perturbation map + breathing phase-sensitivity map
E5 doppler    : walking-person Doppler spectrogram
E6 keygen     : reciprocal CSI for Alice/Bob + Eve at d = k*lambda
Raw results -> ../results/*.npz ; figures are produced by figures.py
"""
import os, sys, time
import numpy as np
import mitsuba as mi
import twin
from twin import (build_scene, csi, trace, subcarrier_freqs, CH, C, AP_POS, STA_POS,
                  HUMAN_Z, body_points, body_csi, rx_antenna_positions, SC_IDX, SC_SPACING)

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(RES, exist_ok=True); os.makedirs(FIG, exist_ok=True)

BODY0 = np.array([1.2, -1.6, HUMAN_Z])       # reference body location (off the LOS axis)
TX = np.array(AP_POS)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def facing_to(p, target=None):
    """Body faces the bisector of the AP and STA directions (towards the link)."""
    if target is not None:
        v = np.array(target, float) - p
    else:
        ua = TX - p; ub = np.array(STA_POS, float) - p
        v = ua / np.linalg.norm(ua) + ub / np.linalg.norm(ub)
        if np.linalg.norm(v[:2]) < 1e-3: v = ub
    v = v.copy(); v[2] = 0
    return v / np.linalg.norm(v)


def hybrid(scene, hum, center, facing, disps=(0.0,), names=("sta",), phase=None):
    """Hybrid CSI: Sionna-RT environment (+ body shadowing) + body scattering.
    Returns [len(disps), n_rx, n_ant, n_sc]."""
    hum.position = mi.Point3f([float(v) for v in center])
    Henv = csi(scene)                                   # [rx, ant, F]
    fc = float(scene.frequency[0])
    ants = [rx_antenna_positions(scene, n) for n in names]
    out = np.zeros((len(disps),) + Henv.shape, np.complex64)
    for k, dsp in enumerate(disps):
        pts = body_points(np.asarray(center, float), facing, dsp)
        out[k] = Henv + np.stack([body_csi(pts, TX, a, fc, phase=phase) for a in ants])
    return out


# --------------------------------------------------------------------------
def e0_validate():
    f = CH["5GHz"]; disps = np.arange(0, 20.01e-3, 0.25e-3)
    fac = facing_to(BODY0)
    s_d, h_d = build_scene(f, body="dielectric")
    Hd = []
    for dsp in disps:
        h_d.position = mi.Point3f((BODY0 + dsp * fac).tolist())
        Hd.append(csi(s_d)[0])
    s_h, h_h = build_scene(f)
    Hh = hybrid(s_h, h_h, BODY0, fac, disps)[:, 0]
    np.savez(os.path.join(RES, "e0_validate.npz"), disps=disps, H_sbr=np.array(Hd), H_hyb=Hh)
    log("validate done")


def e1_render():
    from sionna.rt import Camera
    scene, human = build_scene(CH["5GHz"], body="dielectric")
    human.position = mi.Point3f(BODY0.tolist())
    paths = trace(scene, max_depth=1)
    cam = Camera(position=mi.Point3f([-1.0, -13.5, 13.0]), look_at=mi.Point3f([0.0, 0.3, 0.6]))
    scene.render_to_file(camera=cam, filename=os.path.join(FIG, "fig_scene_render.png"),
                         paths=paths, clip_at=3.0, resolution=(1400, 1000), num_samples=256, fov=46)
    log("render done")


def e2_channel():
    out = {}
    fw = (np.arange(-128, 128) * 312.5e3)
    for band, f in CH.items():
        se, _ = build_scene(f, with_human=False)
        sh, hum = build_scene(f)
        hum.position = mi.Point3f(BODY0.tolist())
        for tag, s in (("empty", se), ("human", sh)):
            p = trace(s)
            Hw = p.cfr(frequencies=mi.Float(fw.astype(np.float32)), normalize_delays=False,
                       out_type="numpy")[0, 0, 0, 0, 0]
            a, tau = p.cir(normalize_delays=False, out_type="numpy")
            a = a[0, 0, 0, 0, :, 0]; tau = np.asarray(tau).reshape(-1)[: a.shape[0]]
            ok = np.abs(a) > 0
            a, tau = a[ok], tau[ok]
            if tag == "human":       # add body-scattered rays (one per scatterer)
                pts = body_points(BODY0, facing_to(BODY0))
                ant = rx_antenna_positions(s)[0]
                Hw = Hw + body_csi(pts, TX, [ant], f, fw)[0]
                d1 = np.linalg.norm(pts - TX, axis=1); d2 = np.linalg.norm(pts - ant, axis=1)
                lam = C / f
                ab = lam * np.sqrt(twin.BODY_RCS / twin.N_SCAT) / ((4 * np.pi) ** 1.5 * d1 * d2)
                a = np.concatenate([a, ab * np.exp(1j * twin.SCAT_PHASE - 2j * np.pi * f * (d1 + d2) / C)])
                tau = np.concatenate([tau, (d1 + d2) / C])
                out[f"nbody_{band}"] = len(ab)
            out[f"Hw_{tag}_{band}"] = Hw; out[f"a_{tag}_{band}"] = a; out[f"tau_{tag}_{band}"] = tau
    out["fw"] = fw
    np.savez(os.path.join(RES, "e2_channel.npz"), **out)
    log("channel done")


# --------------------------------------------------------------------------
BREATH_F, BREATH_A = 0.27, 5.0e-3      # 16.2 breaths/min, 5 mm chest excursion
HEART_F, HEART_A = 1.20, 0.30e-3       # 72 beats/min, 0.3 mm
FS_VITAL, T_VITAL = 50.0, 40.0


def chest_displacement(t):
    return BREATH_A * np.sin(2 * np.pi * BREATH_F * t) + HEART_A * np.sin(2 * np.pi * HEART_F * t + 0.7)


def e3_breathing():
    t = np.arange(0, T_VITAL, 1 / FS_VITAL)
    d = chest_displacement(t)
    out = {"t": t, "d": d}
    # Monte-Carlo ensemble: random body location + random surface roughness
    rng = np.random.default_rng(3)
    K = 30
    cand = []
    while len(cand) < K:
        p = np.array([rng.uniform(-4, 4), rng.uniform(-4, 4), HUMAN_Z])
        if min(np.linalg.norm(p[:2] - TX[:2]), np.linalg.norm(p[:2] - np.array(STA_POS[:2]))) > 1.0:
            cand.append(p)
    phases = rng.uniform(0, 2 * np.pi, (K, twin.N_SCAT))
    out["ens_pos"] = np.array(cand)
    for band, f in CH.items():
        scene, hum = build_scene(f)
        out[f"H_{band}"] = hybrid(scene, hum, BODY0, facing_to(BODY0), d)[:, 0]
        out[f"Hens_{band}"] = np.stack([hybrid(scene, hum, cand[k], facing_to(cand[k]), d, phase=phases[k])[:, 0]
                                        for k in range(K)])
        log("breathing", band, "done")
    np.savez(os.path.join(RES, "e3_breathing.npz"), **out)


# --------------------------------------------------------------------------
GRID = np.linspace(-4.3, 4.3, 30)


def e4_coverage():
    f = CH["5GHz"]
    se, _ = build_scene(f, with_human=False)
    H0 = csi(se)[0]
    scene, hum = build_scene(f)
    Hp = np.zeros((len(GRID), len(GRID), 2, 52), np.complex64)
    Hb = np.zeros_like(Hp)
    for iy, y in enumerate(GRID):
        for ix, x in enumerate(GRID):
            c = np.array([x, y, HUMAN_Z])
            h = hybrid(scene, hum, c, facing_to(c), (0.0, 5e-3))[:, 0]
            Hp[iy, ix], Hb[iy, ix] = h[0], h[1]
        if iy % 5 == 0: log("coverage row", iy)
    np.savez(os.path.join(RES, "e4_coverage.npz"), grid=GRID, H0=H0, Hp=Hp, Hb=Hb)


# --------------------------------------------------------------------------
def e5_doppler():
    f = CH["5GHz"]
    scene, hum = build_scene(f)
    fs, T = 200.0, 5.0
    t = np.arange(0, T, 1 / fs)
    # walk towards the link, perpendicular to the LOS (0-2 s, 1.0 m/s), stand
    # still (2-3 s), walk away from the link (3-5 s, 1.2 m/s)
    los = np.array(STA_POS) - TX; los[2] = 0; los /= np.linalg.norm(los)
    nrm = np.array([los[1], -los[0], 0.0])           # points from upper-left towards the LOS
    v = np.zeros((len(t), 3))
    v[t < 2.0] = 1.0 * nrm
    v[t >= 3.0] = -1.2 * nrm
    pos = np.array([-0.6, 3.0, HUMAN_Z]) + np.vstack([np.zeros(3), np.cumsum(v[:-1] / fs, 0)])
    H = np.zeros((len(t), 2, 52), np.complex64)
    fac = facing_to(pos[0])
    for i, p in enumerate(pos):
        if np.linalg.norm(v[i]) > 0: fac = v[i] / np.linalg.norm(v[i])
        H[i] = hybrid(scene, hum, p, fac)[0, 0]
        if i % 250 == 0: log("doppler sample", i)
    np.savez(os.path.join(RES, "e5_doppler.npz"), H=H, fs=fs, v=v, pos=pos, t=t)
    log("doppler done")


# --------------------------------------------------------------------------
EVE_D = np.array([0.1, 0.25, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0])   # in wavelengths


def e6_keygen(n_snap=500, seed=7):
    f = CH["5GHz"]; lam = C / f
    rng = np.random.default_rng(seed)
    bob = np.array(STA_POS, float)
    perp = np.array([-(AP_POS[1] - bob[1]), AP_POS[0] - bob[0], 0.0]); perp /= np.linalg.norm(perp)
    rxs = {"bob": bob.tolist()}
    for j, dk in enumerate(EVE_D):
        rxs[f"eve{j}"] = (bob + dk * lam * perp).tolist()
    scene, hum = build_scene(f, rx_positions=rxs, rx_cols=1)
    p = np.array([0.0, 0.0]); ang = 0.0
    H = np.zeros((n_snap, len(rxs), 52), np.complex64)
    for i in range(n_snap):
        step = rng.normal(0, 0.10, 2)
        p = np.clip(p + step, -4.0, 4.0)
        ang += rng.normal(0, 0.4)
        c = np.array([p[0], p[1], HUMAN_Z])
        H[i] = hybrid(scene, hum, c, np.array([np.cos(ang), np.sin(ang), 0.0]), names=list(rxs))[0, :, 0]
        if i % 100 == 0: log("keygen snap", i)
    np.savez(os.path.join(RES, "e6_keygen.npz"), H=H, eve_d=EVE_D, lam=lam, names=np.array(list(rxs)))


def e7_radiomap():
    """Path-gain radio map of the empty room at body height (course L2-L3)."""
    from sionna.rt import RadioMapSolver
    solver = RadioMapSolver()
    out = {}
    for band, f in CH.items():
        scene, _ = build_scene(f, with_human=False)
        rm = solver(scene, center=mi.Point3f([0.0, 0.0, HUMAN_Z]),
                    orientation=mi.Point3f([0.0, 0.0, 0.0]), size=mi.Point2f([9.8, 9.8]),
                    cell_size=mi.Point2f([0.1, 0.1]), samples_per_tx=20_000_000, max_depth=4,
                    refraction=False)
        out[f"pg_{band}"] = np.array(rm.path_gain.numpy())[0]
        out["centers"] = np.array(rm.cell_centers.numpy())
        log("radio map", band, "done")
    np.savez(os.path.join(RES, "e7_radiomap.npz"), **out)


ALL = {"validate": e0_validate, "render": e1_render, "channel": e2_channel,
       "breathing": e3_breathing, "coverage": e4_coverage, "doppler": e5_doppler,
       "keygen": e6_keygen, "radiomap": e7_radiomap}

if __name__ == "__main__":
    names = sys.argv[1:] or ["all"]
    if names == ["all"]: names = list(ALL)
    for n in names:
        t0 = time.time(); ALL[n](); log(n, "took %.1fs" % (time.time() - t0))



