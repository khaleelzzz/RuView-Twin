# RuView-Twin

A Sionna-RT digital twin of a WiFi-CSI sensing deployment (based on [ruvnet/RuView](https://github.com/ruvnet/RuView)), with physical-layer secret-key generation.

**Student:** Khaleel Ghazal · **Instructor:** Dr. Jehad M. Hamamreh (WISLAB)

**Institution:** An-Najah National University · **Course:** Wireless Communications

* Paper (IEEE style, 12 pages): [`paper/main.pdf`](paper/main.pdf). LaTeX source: [`paper/main.tex`](paper/main.tex)
* Presentation: [`slides/RuView_Twin_Defense.pptx`](slides/RuView_Twin_Defense.pptx)
* Explainer videos (Arabic narration): [`video/`](video/)
* Colab notebook: [`notebook/RuView_Twin_Colab.ipynb`](notebook/RuView_Twin_Colab.ipynb)

## Folder layout

| Path | Contents |
|---|---|
| `code/twin.py` | Scene builder (Sionna RT), CSI extraction, and the body surface-scatterer model |
| `code/experiments.py` | Ray-tracing experiments E0–E7. Raw data is written to `results/*.npz` |
| `code/figures.py` | Signal processing and figures. Writes `figures/*.pdf\|png` and `results/stats.json` |
| `results/stats.json` | Every number quoted in the paper |
| `paper/` | **Overleaf project**: `main.tex`, `references.bib`, `figures/` |
| `RuView_Twin_Overleaf.zip` | The same paper folder, zipped for Overleaf → New Project → Upload Project |
| `notebook/RuView_Twin_Colab.ipynb` | Runs everything on Google Colab (free GPU) |
| `DISCUSSION_NOTES_AR.md` | Arabic notes for the oral discussion |
| `slides/` | Defence presentation (`.pptx`), its generator `build_deck.py`, and the Arabic talk script `SCRIPT_AR.md` |
| `video/` | Two explainer videos with Arabic subtitles (`.srt`) and the scripts that render them |

`results/e3_breathing.npz` (103 MB) is not in the repository because it is larger than GitHub's 100 MB file limit. Run `code\experiments.py breathing` to regenerate it.

## Run locally

Tested with Python 3.9, an NVIDIA RTX 3050 Ti, and Windows 11.

```powershell
.venv\Scripts\python.exe code\experiments.py all
```

```powershell
.venv\Scripts\python.exe code\figures.py
```

Total runtime is about 15 minutes on a laptop GPU. Sionna RT also runs on CPU through LLVM, but more slowly.

On Python 3.9, `sionna-rt==1.1.0` has to be installed with `--no-deps`, together with `mitsuba==3.6.2` and `drjit==1.0.3`. Each `sionna/rt/*.py` file also needs `from __future__ import annotations` added, because the package uses the `X | None` type-hint syntax. Python ≥ 3.11 together with `pip install sionna` avoids both steps.

## Experiments

| ID | What it does |
|---|---|
| E0 | Pure SBR ray tracing vs. the hybrid model under mm-scale motion (validation) |
| E1 | 3-D render of the scene with paths |
| E2 | CFR, power-delay profile, delay spread, coherence bandwidth |
| E3 | Breathing and heartbeat (40 s at 50 Hz), plus a 30-scenario Monte-Carlo ensemble |
| E4 | 30×30 coverage maps: presence and breathing sensitivity |
| E5 | Doppler spectrogram of a walking person (200 Hz, 1000 traces) |
| E6 | Key generation: Bob plus 11 Eves at 0.1–10 λ, over 500 snapshots |
| E7 | Path-gain radio maps of the room (2 bands), log-distance fit, link budget |
