"""Audit complémentaire de 2 pulsations consécutives par prise, clic compris."""
import sys
from pathlib import Path
from continu import np, TAKES, FS, OUT, load, declink, write_csv, free, band
from corpus import HERE, cut
from scipy import signal

# Deux pulsations sans case déjà annotée dans le premier échantillon.
START = [14, 17, 12, 2, 13, 14]


def panels(output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    output.mkdir(exist_ok=True, parents=True)
    for part in range(2):
        fig, axes = plt.subplots(6,4,figsize=(18,9))
        for j in range(3):
            i = part*3+j
            name, _, bpm, first, _ = TAKES[i]
            stereo, _, pick, clicks = load(i)
            grid = centers(i, clicks, pick)
            clips = cut(declink(stereo, clicks, first, bpm),grid)
            for k, (ax, clip) in enumerate(zip(axes[2*j:2*j+2].flat, clips)):
                _, t, z = signal.stft(clip.T, FS, nperseg=144,noverlap=138,
                                      nfft=240, boundary=None, padded=False)
                a = 20*np.log10(abs(z).max(axis=0)+1e-10)
                ax.imshow(a[:73], extent=[t[0]*1000-140.25,t[-1]*1000-139.75,-25,3625],
                          origin="lower", aspect="auto", vmin=-85, vmax=-38, cmap="magma")
                ax.set_xlim(-110, 110)
                ax.set_xticks(np.arange(-100,101,20))
                ax.set_xticks(np.arange(-110,111,10), minor=True)
                ax.grid(axis="x", alpha=.38)
                ax.grid(which="minor", axis="x", alpha=.18)
                ax.set_yticks([])
                ax.set_ylabel(name if k%4==0 else "")
        fig.subplots_adjust(left=.025,right=.995,top=.995,bottom=.03,hspace=.28,wspace=.10)
        fig.savefig(output/("passage"+str(part)+".png"))
        plt.close(fig)


def centers(i,c,pick):
    _,_,bpm,first,_ = TAKES[i]
    start = first+START[i]
    assert not np.isin(pick//3, [START[i], START[i]+1]).any()
    return (c[start:start+2,None]+np.arange(4)*15000/bpm).ravel().round().astype(int)


def audit():
    rows = []
    summary = []
    targets = {s.split()[0]:s.split()[1:] for s in (HERE/"passages.txt").read_text(
        encoding="utf-8").splitlines() if s and not s.startswith("#")}
    for i, (name, _, bpm, first, _) in enumerate(TAKES):
        stereo, _, pick, clicks = load(i)
        grid = centers(i, clicks, pick)
        labels = targets[name]
        assert len(labels)==8
        true = grid+np.array([int(a.rstrip("?")) for a in labels])
        a = declink(stereo, clicks, first, bpm)
        for label, src in [("brut",stereo),("clic_attenue",a)]:
            x = band(src.mean(axis=1),FS,(110,3300))
            for gate in [1.6,2.2]:
                peaks,_,_ = free(x,gate)
                step = 15000/bpm
                p = peaks[(peaks>=grid[0]-step/2) & (peaks<grid[-1]+step/2)]
                e = p[None,:]-true[:,None]
                best = np.argmin(abs(e),axis=1)
                dist = e[np.arange(8),best]
                match = abs(dist)<=50
                assert len(set(best[match]))==match.sum()
                for k, err in enumerate(dist):
                    rows.append([name,label,gate,k+1,"clic" if k%4==0 else "entre",
                                 int(true[k]),int("?" in labels[k]),int(err),int(match[k])])
                summary.append([name,label,gate,len(p),int(match.sum()),len(p)-int(match.sum()),
                                8-int(match.sum()),int((abs(dist)<=5).sum())])
    write_csv("audit.csv",["prise","signal","seuil","index","position","repere_ms",
                           "incertain","ecart_proche_ms","apparie"],rows)
    write_csv("audit_detection.csv",["prise","signal","seuil","pics","apparies","en_trop",
                                     "manques","dans_5ms"],summary)
    for label in ["brut","clic_attenue"]:
        for gate in [1.6,2.2]:
            print(label,gate,np.array([r[3:] for r in summary if r[1:3]==[label,gate]]).sum(axis=0))
            for pos in ["clic","entre"]:
                v = abs(np.array([r[-2] for r in rows if r[1:3]==[label,gate] and r[4]==pos]))
                print(pos,sum(v<=5),np.percentile(v,[50,90]))


if __name__=="__main__":
    if len(sys.argv)>1:
        panels(Path(sys.argv[1]))
    else:
        audit()
