"""
RuView-Twin: Sionna-RT digital twin of an indoor WiFi CSI sensing room.

Shared scene builder + CSI extraction used by every experiment script.
"""
import time
import numpy as np
import mitsuba as mi
import sionna.rt as rt
from sionna.rt import (load_scene, Transmitter, Receiver, PlanarArray,
                       PathSolver, SceneObject, RadioMaterial, ITURadioMaterial)

C = 299_792_458.0

# ---- WiFi numerology (802.11n/ac, 20 MHz) ---------------------------------
SC_SPACING = 312.5e3
SC_IDX = np.array([k for k in range(-26, 27) if k != 0])        # 52 data/pilot tones
CH = {"2.4GHz": 2.437e9, "5GHz": 5.18e9}                          # ch 6 and ch 36

# ---- Geometry (room = 10 x 10 x 5 m box, origin at the floor centre) ------
AP_POS = [-3.5, -2.5, 2.2]        # access point (Alice)
STA_POS = [3.0, 2.0, 1.0]         # ESP32 / station (Bob)
HUMAN_SCALE = [0.22, 0.14, 0.85]  # ellipsoid semi-axes (m): torso-sized body
HUMAN_Z = 1.0                     # body centre height


def human_material(kind="absorber"):
    if kind == "dielectric":
        # Bulk body tissue at WiFi frequencies (muscle/skin average, Gabriel 1996)
        return RadioMaterial("human-tissue", thickness=0.15,
                             relative_permittivity=50.0, conductivity=2.0,
                             color=(0.85, 0.55, 0.45))
    # Hybrid model: inside the ray tracer the body is a lossy, nearly
    # non-reflecting volume (|Gamma| ~ -27 dB) that only SHADOWS environment
    # paths; its scattering is added by the surface-scatterer model below.
    return RadioMaterial("human-shadow", thickness=0.3, relative_permittivity=1.0,
                         conductivity=0.05, color=(0.85, 0.55, 0.45))


def build_scene(freq, rx_positions=None, with_human=True, rx_cols=2, body="absorber"):
    """Create the room, AP, receiver(s) and (optionally) a human body."""
    scene = load_scene(rt.scene.box, merge_shapes=False)
    scene.frequency = freq
    scene.bandwidth = 20e6
    wall = ITURadioMaterial("concrete-wall", "concrete", thickness=0.2)
    for obj in scene.objects.values():
        obj.radio_material = wall

    scene.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    # 2-element receive array (lambda/2) -> enables antenna-ratio phase sanitising
    scene.rx_array = PlanarArray(num_rows=1, num_cols=rx_cols, vertical_spacing=0.5,
                                 horizontal_spacing=0.5, pattern="iso", polarization="V")
    scene.add(Transmitter("ap", position=mi.Point3f(AP_POS)))
    rx_positions = rx_positions or {"sta": STA_POS}
    for name, p in rx_positions.items():
        rx = Receiver(name, position=mi.Point3f(p))
        scene.add(rx)
        rx.look_at(mi.Point3f(AP_POS))

    human = None
    if with_human:
        human = SceneObject(fname=rt.scene.sphere, name="human",
                            radio_material=human_material(body))
        scene.edit(add=human)
        human.scaling = mi.Vector3f(HUMAN_SCALE)
        human.position = mi.Point3f([0.0, 0.0, HUMAN_Z])
    return scene, human


def subcarrier_freqs():
    return (SC_IDX * SC_SPACING).astype(np.float32)


_solver = PathSolver()


def trace(scene, max_depth=4, samples=500_000, refraction=False):
    return _solver(scene, max_depth=max_depth, samples_per_src=samples,
                   los=True, specular_reflection=True, diffuse_reflection=False,
                   refraction=refraction, synthetic_array=True)


def csi(scene, **kw):
    """Return CSI tensor [num_rx, num_rx_ant, num_sc] (complex64)."""
    paths = trace(scene, **kw)
    h = paths.cfr(frequencies=mi.Float(subcarrier_freqs()), normalize_delays=False,
                  out_type="numpy")
    # [rx, rx_ant, tx, tx_ant, t, f] -> [rx, rx_ant, f]
    return h[:, :, 0, 0, 0, :]


# --------------------------------------------------------------------------
# Body surface-scatterer model (bistatic radar equation, single bounce)
# --------------------------------------------------------------------------
BODY_RCS = 0.5          # m^2, adult torso at 2-6 GHz (approx. -3 dBsm)
N_SCAT = 96
_r = np.random.default_rng(11)
# points on the front hemi-ellipsoid of the torso, body frame: x = facing
_u = _r.uniform(-np.pi / 2, np.pi / 2, N_SCAT)      # azimuth around facing dir
_v = _r.uniform(-0.6, 0.6, N_SCAT)                  # elevation
SCAT_LOCAL = np.stack([0.14 * np.cos(_u) * np.cos(_v), 0.22 * np.sin(_u) * np.cos(_v),
                       0.30 * np.sin(_v) + 0.25], 1)   # chest ~25 cm above body centre
SCAT_W = np.cos(_u) * np.cos(_v)                    # how much each point follows the chest
SCAT_PHASE = _r.uniform(0, 2 * np.pi, N_SCAT)       # sub-wavelength surface roughness


def rx_antenna_positions(scene, name="sta"):
    """World coordinates of the RX array elements, consistent with Sionna RT."""
    rx = scene.receivers[name]
    lam = C / float(scene.frequency[0])
    loc = np.array(scene.rx_array.positions(lam).numpy()).T          # [N,3]
    R = np.array(rt.rotation_matrix(rx.orientation).numpy())
    R = R.reshape(3, 3) if R.size == 9 else R[0]
    return np.array(rx.position.numpy()).reshape(3) + loc @ R.T


def body_points(center, facing, disp=0.0):
    fx = np.array([facing[0], facing[1], 0.0]); fx /= np.linalg.norm(fx)
    fy = np.array([-fx[1], fx[0], 0.0])
    loc = SCAT_LOCAL.copy()
    loc[:, 0] += disp * SCAT_W                       # chest wall excursion
    return center + loc[:, :1] * fx + loc[:, 1:2] * fy + loc[:, 2:3] * np.array([0, 0, 1.0])


def body_csi(points, tx, rx_ants, fc, sc_f=None, phase=None):
    """Scattered CFR [n_ant, n_sc] from scatterer points (bistatic radar eq.)."""
    sc_f = SC_IDX * SC_SPACING if sc_f is None else sc_f
    f = fc + sc_f
    lam = C / fc
    d1 = np.linalg.norm(points - tx, axis=1)                       # [N]
    out = []
    for ant in rx_ants:
        d2 = np.linalg.norm(points - ant, axis=1)
        amp = lam * np.sqrt(BODY_RCS / N_SCAT) / ((4 * np.pi) ** 1.5 * d1 * d2)
        tau = (d1 + d2) / C
        ph = SCAT_PHASE if phase is None else phase
        out.append(np.sum(amp[:, None] * np.exp(1j * ph[:, None])
                          * np.exp(-2j * np.pi * f[None, :] * tau[:, None]), 0))
    return np.array(out).astype(np.complex64)


if __name__ == "__main__":
    scene, human = build_scene(CH["5GHz"])
    t0 = time.time(); h = csi(scene); t1 = time.time()
    print("CSI shape", h.shape, "time %.2fs" % (t1 - t0))
    human.position = mi.Point3f([0.0, 0.005, HUMAN_Z])
    t0 = time.time(); h2 = csi(scene); t1 = time.time()
    print("re-trace time %.2fs" % (t1 - t0))
    print("|H| mean dB", 20 * np.log10(np.abs(h).mean()))
    print("phase change ant0 (rad)", np.angle(h2[0, 0] * np.conj(h[0, 0]))[:5])
    scene_e, _ = build_scene(CH["5GHz"], with_human=False)
    he = csi(scene_e)
    print("empty vs human |dH|/|H|", np.linalg.norm(h - he) / np.linalg.norm(he))

