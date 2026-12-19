"""Comparaison hors ligne de localisateurs d'attaque pour le piano acoustique."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, uniform_filter1d
from numpy.lib.stride_tricks import sliding_window_view as windows
from corpus import RADIUS

EPS = 1e-10
FREQ = np.arange(3, 70)*50
TIME = np.arange(-RADIUS+10, RADIUS-9)  # fenêtres FFT centrées, pas de 1 ms
NAMES = ["RMS", "Flux4", "Flux4_RMS", "Flux12", "LogFlux", "Groupe",
         "Kurtosis", "LPC16", "Harmoniques", "NMF", "Nouveaute", "Fusion"]


def positive(x):
    return np.maximum(x, 0)


def smooth(x, sigma=2):
    return gaussian_filter1d(x, sigma, axis=1, mode="nearest")


def change(x, lag):
    half = lag//2
    return np.pad(positive(x[:, lag:]-x[:, :-lag]).sum(axis=2), ((0, 0), (half, half)))


def peak(a, radius):
    segment = a[:, TIME.size//2-radius:TIME.size//2+radius+1]
    return np.argmax(segment, axis=1)-radius


def normal(a):
    return a/(np.max(a, axis=1, keepdims=True)+EPS)


def nmf(m):
    """Factorisation locale non supervisée, rang 5. W en temps et H en fréquence."""
    v = m/(m.max(axis=(1, 2), keepdims=True)+EPS)
    # Initialisation identique pour tout extrait, aucune annotation utilisée.
    rng = np.random.default_rng(59)
    h = np.broadcast_to(rng.uniform(.1, 1, (5, m.shape[-1])), (len(m), 5, m.shape[-1])).copy()
    w = v @ h.transpose(0, 2, 1)
    for _ in range(24):
        wt = w.transpose(0, 2, 1)
        h *= (wt @ v)/((wt @ w) @ h+EPS)
        ht = h.transpose(0, 2, 1)
        w *= (v @ ht)/(w @ (h @ ht)+EPS)
    w *= np.linalg.norm(h, axis=-1)[:, None, :]
    return change(w, 10)


def group_delay(z, frames):
    # Pente de phase par bandes, adaptation de Holzapfel et Stylianou (2008).
    # Contrôle des zéros spectraux et vote des passages ascendants par zéro.
    nz = np.fft.rfft(frames*((np.arange(240)-119.5)/12), axis=-1)[:, :, 3:70]
    power = abs(z)**2
    ratio = -(nz*z.conj()).real/(power + .001*power.mean(axis=-1, keepdims=True)+EPS)
    votes = np.zeros(z.shape[:2])
    for part in np.array_split(ratio, 6, axis=2):
        s = smooth(np.clip(part, -10, 10).mean(axis=-1), 1.5)
        crossing = (s[:, :-1] < 0) & (s[:, 1:] >= 0)
        votes[:, 1:] += crossing * positive(np.gradient(s, axis=1)[:, 1:])
    return smooth(votes, 2)


def lpc(x):
    # Coefficients par autocorrélation (Yule-Walker) sur les 28 ms précédentes.
    # L'échantillon testé n'entre pas dans l'apprentissage du prédicteur.
    order = 16
    first = 30
    frame = windows(x, first*12, axis=1)[:, :-1:12, :]
    past = frame[:, :, 24:]
    corr = np.stack([(past*frame[:, :, 24-j:frame.shape[-1]-j]).sum(axis=-1)
                     for j in range(order+1)], axis=2)
    corr /= np.maximum(EPS, corr[:, :, :1])
    corr[:, :, 0] += .0001
    # Récursion de Levinson, convention x[n] = somme a[k] x[n-k-1].
    a = np.zeros((*corr.shape[:2], order))
    err = corr[:, :, 0].copy()
    for k in range(order):
        pred = (a[:, :, :k]*corr[:, :, k:0:-1]).sum(axis=2)
        refl = np.clip((corr[:, :, k+1]-pred)/np.maximum(err, EPS), -.9999, .9999)
        a[:, :, :k] -= refl[:, :, None]*a[:, :, :k][:, :, ::-1]
        a[:, :, k] = refl
        err *= 1-refl**2
    lookback = windows(x[:, first*12-order:], order+1, axis=1)[:, :, ::-1]
    lags = lookback.reshape(len(x), len(frame[0]), 12, order+1)
    res = lags[:, :, :, 0]-np.einsum("ntik,ntk->nti", lags[:, :, :, 1:], a)
    rms = np.sqrt((res**2).mean(axis=2))
    env = np.pad(rms, ((0, 0), (first, 0)), mode="edge")
    sm = smooth(env, 2.5)
    score = positive(sm[:, 6:] - sm[:, :-6])/np.sqrt(sm[:, :-6]+.15*sm.mean(axis=1, keepdims=True)+EPS)
    return score[:, 7:-6]


def harmonic_change(m):
    # Peigne de partiels sans identification des notes. Toutes les fréquences < 3,5 kHz.
    base = np.geomspace(105, 1450, 100)
    parts = np.arange(1, 10)
    bumps = np.exp(-.5*((base[:, None, None]*parts[None, :, None]-FREQ)/40)**2)
    comb = (bumps/np.sqrt(parts[None, :, None])).sum(axis=1)
    comb /= np.linalg.norm(comb, axis=1, keepdims=True)+EPS
    delta = positive(m[:, 12:] - m[:, :-12])
    strength = delta @ comb.T
    return np.pad(strength.max(axis=2), ((0, 0), (6, 6)))


def locate(x, radius=100):
    """Une estimation par méthode dans une même zone, aucun recalage sur le clic."""
    assert x.ndim == 2 and x.shape[1] == RADIUS*24
    x = x/np.sqrt((x*x).mean(axis=1, keepdims=True)+EPS)
    frames = windows(x, 240, axis=1)[:, ::12] * np.hanning(240)
    z = np.fft.rfft(frames, axis=-1)[:, :, 3:70]
    m = abs(z)
    f4 = change(m, 4)
    f12 = change(m, 12)
    log = change(np.log1p(m), 10)
    a = peak(f4, radius)
    p = (x.reshape(len(x), -1, 12)**2).mean(axis=-1)
    rms = np.sqrt(positive(uniform_filter1d(p, 10, axis=1)))
    slope = np.gradient(rms, axis=1)
    indices = a[:, None]+RADIUS+np.arange(-8, 19)
    refine = a-8+np.argmax(np.take_along_axis(slope, indices, axis=1), axis=1)
    sl = smooth(slope[:, 10:-9], 2)
    gd = group_delay(z, frames)
    kc = windows(x, 144, axis=1)[:, 48:-47:12]
    kc = kc-kc.mean(axis=-1, keepdims=True)
    s2 = (kc**2).mean(axis=-1)
    ku = smooth((kc**4).mean(axis=-1)/(s2+.0001)**2)
    pred = lpc(x)
    harm = harmonic_change(m)
    nm = nmf(m)
    # Détection d'apparition de composantes par rapport aux 25 ms antérieures.
    # La racine réduit le poids des notes déjà fortes, le voisinage tolère le vibrato.
    comp = np.sqrt(m)
    past = maximum_filter1d(comp, 25, axis=1, origin=12, mode="nearest")
    past = maximum_filter1d(past, 3, axis=2)
    novelty = np.pad(positive(comp[:, 14:]-past[:, :-14]).sum(axis=2), ((0, 0), (7, 7)))
    # Fusion des courbes avant de choisir le pic.
    fused = sum(normal(smooth(score)) for score in [log, pred, f12, novelty, harm])
    scores = [sl, f4, None, f12, log, gd, ku, pred, harm, nm, novelty, fused]
    assert all(v is None or v.shape == f4.shape for v in scores)
    return np.stack([peak(v, radius) if v is not None else refine for v in scores], axis=1)


def batch(x, radius=100):
    return np.vstack([locate(x[j:j+32], radius) for j in range(0, len(x), 32)])
