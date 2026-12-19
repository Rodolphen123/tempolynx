"""Test en continu. Recherche de pics libre, sans imposer de subdivision."""
from banc import np, csv, OUT, load, FS, TAKES, band, write_csv
from scipy import signal
from scipy.ndimage import uniform_filter1d, median_filter
from numpy.lib.stride_tricks import sliding_window_view as windows


def declink(stereo, clicks, first, bpm):
    # Le clic enregistré sur ces six pistes est périodique et synchronisé.
    # Alignement sous-échantillon des clics seuls puis soustraction d'un gabarit.
    positions = clicks[0]*12 + np.arange(len(clicks))*FS*60/bpm
    frac = positions-positions.round()
    kernel = np.arange(-12*12, 118*12)
    indices = positions.round().astype(int)[:, None]+kernel
    sel = indices[:, -1] < len(stereo)
    indices = indices[sel]
    z = stereo[indices]
    rot = np.exp(2j*np.pi*frac[sel,None]*np.fft.rfftfreq(len(kernel)))[:, :, None]
    aligned = np.fft.irfft(np.fft.rfft(z[:first],axis=1)*rot[:first],axis=1)
    template = np.median(aligned, axis=0)
    template *= signal.windows.tukey(len(template), .15)[:,None]
    result = stereo.copy()
    result[indices] -= np.fft.irfft(np.fft.rfft(template,axis=0)[None,:,:]*rot.conj(),axis=1)
    return result


def free(x, seuil=1.6):
    # Chaque trame compare deux spectres distants de 10 ms. Aucun repère de note.
    rms = np.sqrt(np.maximum(0,uniform_filter1d(x*x, size=280*12)) + 1e-10)
    windows_x = windows(x, 240)[::12]
    mag = []
    for i in range(0,len(windows_x),2048):
        fft = np.fft.rfft(windows_x[i:i+2048]*np.hanning(240), axis=1)
        mag.append(abs(fft[:,3:70]))
    m = np.vstack(mag)
    t = np.arange(15,15+len(m)-10)
    scale = rms[t*12, None]
    change = np.log1p(m[10:]/scale)-np.log1p(m[:-10]/scale)
    score = np.maximum(0,change).sum(axis=1)
    background = median_filter(score, size=201)
    peaks = signal.find_peaks(score, distance=110, height=seuil*background,
                             prominence=0.5*background)[0]
    return t[peaks], score, background


def main():
    with (OUT/"observations.csv").open(encoding="utf-8-sig") as file:
        observations = list(csv.DictReader(file))
    data = []
    detected = []
    for i,(name, _, bpm, first, n) in enumerate(TAKES):
        stereo, grid, pick, c = load(i)
        for label, src in [("brut",stereo),("clic_attenue", declink(stereo,c,first,bpm))]:
            x = band(src.mean(axis=1),FS,(110,3300))
            peaks, _, _ = free(x)
            peaks = peaks[(peaks>=c[first]-130) & (peaks<c[first+n]+130)]
            refs = [row for row in observations if row["prise"]==name and row["repere_rel_ms"]]
            times = np.array([int(r["centre_ms"])+int(r["repere_rel_ms"]) for r in refs])
            distances = peaks[None,:]-times[:,None]
            hit = np.argmin(abs(distances), axis=1)
            errs = distances[np.arange(len(times)),hit]
            valid = abs(errs)<=50
            assert len(set(hit[valid])) == valid.sum()
            for row, t, e in zip(refs,times,errs):
                data.append([name,label,row["case"],t,int(t+e),int(e),int(abs(e)<=50)])
            detected += [[name,label,int(p)] for p in peaks]
            print(name,label,len(peaks),len(refs),sum(valid),sum(abs(errs)<=5))
    write_csv("continu.csv",["prise","signal","case","repere_ms","pic_proche_ms","ecart_ms","apparie"],data)
    write_csv("pics.csv",["prise","signal","instant_ms"],detected)
    for label in ["brut","clic_attenue"]:
        err = np.abs([r[5] for r in data if r[1]==label])
        print(label,len(err),sum(err<=5),sum(err<=50),np.percentile(err,[50,90,95]))


if __name__ == "__main__":
    main()
