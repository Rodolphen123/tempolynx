"""Échantillon de contrôle. Aucun traitement ne modifie les prises originales."""
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
# Identifiant, fichier, tempo, premier clic (base 0), nombre de temps analysés
TAKES = [
    ("MD60", "2026_12_19_20_38_15_1MD.wav", 60, 5, 30),
    ("MG60", "2026_12_19_20_39_06_1MG.wav", 60, 3, 30),
    ("2M60", "2026_12_19_20_39_49_2M.wav", 60, 3, 58),
    ("1M80", "2026_12_19_20_42_36_1M_80.wav", 80, 5, 30),
    ("P2M70", "2026_12_19_20_43_56_Pleyel 70 2M.wav", 70, 4, 30),
    ("P1M70", "2026_12_19_20_45_28_Pleyel 70 1M.wav", 70, 3, 58),
]
FS = 12000
RADIUS = 140  # ms


def band(x, fs, bounds):
    sos = signal.butter(4, bounds, btype="bandpass", fs=fs, output="sos")
    return signal.sosfiltfilt(sos, x, axis=0)


def load(i):
    name, file, bpm, first, n = TAKES[i]
    x, fs = sf.read(HERE.parent / file, always_2d=True)
    assert fs == 48000 and x.shape[1] == 2
    hi = band(x.mean(axis=1), fs, (4000, 8000))
    rms = np.sqrt((hi[:len(hi)//48*48].reshape(-1, 48)**2).mean(axis=1))
    clicks = signal.find_peaks(rms, height=.006, distance=300)[0]
    assert len(clicks) >= first+n+1 and np.max(abs(np.diff(clicks)-60000/bpm)) < 2
    grid = clicks[first:first+n, None] + np.arange(1, 4)*15000/bpm
    grid = grid.ravel().round().astype(int)
    # Huit cibles par subdivision, prises de façon déterministe.
    rng = np.random.default_rng(20261219+i)
    pick = np.sort(np.concatenate([3*rng.choice(n, 8, replace=False)+s for s in range(3)]))
    stereo = signal.resample_poly(x, 1, 4, axis=0)
    return stereo, grid, pick, clicks


def cut(x, grid):
    return x[12*grid[:, None]+np.arange(-12*RADIUS, 12*RADIUS)]


def plot_references(output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    output.mkdir(exist_ok=True, parents=True)
    for i, (name, *_) in enumerate(TAKES):
        stereo, grid, pick, _ = load(i)
        clips = cut(stereo, grid[pick])
        fig, axes = plt.subplots(8, 3, figsize=(18, 12))
        for k, (ax, clip) in enumerate(zip(axes.flat, clips)):
            freqs, t, z = signal.stft(clip.T, FS, nperseg=144, noverlap=138,
                                      nfft=240, boundary=None, padded=False)
            a = 20*np.log10(abs(z).max(axis=0)+1e-10)
            ax.imshow(a[:73], extent=[t[0]*1000-RADIUS-.25,t[-1]*1000-RADIUS+.25,-25,3625],
                      origin="lower", aspect="auto", vmin=-85, vmax=-42, cmap="magma")
            ax.set_xlim(-110, 110)
            ax.set_xticks(np.arange(-100,101,20))
            ax.set_xticks(np.arange(-110,111,10), minor=True)
            ax.grid(axis="x", alpha=.38)
            ax.grid(which="minor", axis="x", alpha=.18)
            ax.set_yticks([])
            ax.set_ylabel(str(k+1),rotation=0,labelpad=13,fontsize=12)
        fig.subplots_adjust(left=.035,right=.995,top=.995,bottom=.03,hspace=.28,wspace=.09)
        fig.savefig(output / (name+".png"))
        plt.close(fig)


if __name__ == "__main__":
    import sys
    plot_references(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"planches")
