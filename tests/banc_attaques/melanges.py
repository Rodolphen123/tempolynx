"""Contrôles par mélange, avant et après ajout d'une résonance différente."""
from banc import (np, csv, OUT, TAKES, FS, RADIUS, load, band, batch, stats, write_csv,
                  NAMES, FIELDS, ProcessPoolExecutor, time)
from methodes import windows


def make_banks():
    # Même règle que le premier banc, avec une troisième banque à deux mains.
    banks = []
    for i in [0, 1, 2]:
        stereo, grid, _, _ = load(i)
        mono = band(stereo.mean(axis=1), FS, (110, 3300))
        anchors = grid[:87]
        clip = mono[12*anchors[:, None]+np.arange(-1200, 1200)]
        frames = windows(clip, 240, axis=1)[:, ::12] * np.hanning(240)
        m = abs(np.fft.rfft(frames, axis=2)[:, :, 3:70])
        flux = np.maximum(m[:, 4:]-m[:, :-4], 0).sum(axis=2)
        a = (anchors+np.argmax(flux[:, 18:159], axis=1)-70).reshape(-1, 3)
        starts = a[:, :-1][np.diff(a, axis=1) >= 250]
        seg = mono[12*starts[:, None]+np.arange(35*12, 235*12)]
        banks.append((starts, seg/np.sqrt((seg**2).mean(axis=1, keepdims=True))))
    return banks


def samples(i, banks):
    """Les extraits proviennent du signal existant. Les rampes sont artificielles."""
    name = TAKES[i][0]
    with (OUT/"observations.csv").open(encoding="utf-8-sig") as file:
        refs = [row for row in csv.DictReader(file) if row["prise"] == name and row["repere_rel_ms"]]
    stereo, _, _, _ = load(i)
    mono = band(stereo.mean(axis=1), FS, (110, 3300))
    rng = np.random.default_rng(6253+i)
    donors = [j for j in range(len(banks)) if j != i]
    t = np.arange(-12*RADIUS, 12*RADIUS)
    records, clips = [], []
    for row in refs:
        case = int(row["case"])
        event = 12*(int(row["centre_ms"])+int(row["repere_rel_ms"]))
        for rep, rise in enumerate((6, 15, 30)):
            donor = donors[(case+rep) % len(donors)]
            starts, tails = banks[donor]
            j = rng.integers(len(starts))
            # Les 200 ms centrales sont authentiques. Les marges protègent la FFT.
            background = np.pad(tails[j], 40*12, mode="reflect")
            pos = int(rng.integers(-300,301))
            rel = t-pos
            raw = mono[event+rel]
            # Source déjà en vibration à +15 ms du repère, introduite par une
            # demi-cosinus. On limite le contenu à 120 ms pour éviter la note suivante.
            source = mono[event+15*12+np.clip(rel, 0, 120*12-1)]
            env = .5-.5*np.cos(np.pi*np.clip(rel/(rise*12), 0, 1))
            end = .5+.5*np.cos(np.pi*np.clip((rel-105*12)/(15*12), 0, 1))
            gated = source*env*end
            for kind, target, levels in [("naturel",raw,[None,-12,-6]), ("injecte",gated,[-12,-6])]:
                rms = np.sqrt(np.mean(target[(rel >= 0) & (rel < 80*12)]**2))
                for level in levels:
                    power = 0 if level is None else 10**(level/20)*rms
                    clips.append(target+power*background)
                    records.append([name,case,rep,kind,"aucun" if level is None else level,
                                    TAKES[donor][0],int(starts[j]),rise if kind=="injecte" else "",
                                    pos])
    pred = batch(np.array(clips), radius=70)
    return [meta+values.tolist() for meta, values in zip(records,pred)]


def compare(rows):
    a = np.array([row[9:] for row in rows], dtype=float)
    tag = np.array([row[3] for row in rows])
    db = np.array([str(row[4]) for row in rows])
    ramp = np.array([str(row[7]) for row in rows])
    src = np.array([row[0] for row in rows])
    donor = np.array([row[5] for row in rows])
    true = np.array([row[8]/12 for row in rows])
    raw = a-true[:, None]
    corrected = raw.copy()
    offsets = []
    for g in np.unique(src):
        # Correction sur mélanges avec attaque imposée. Aucune piste du WAV testé
        # (cible ou donneur) n'entre dans l'estimation de ce retard.
        train = (src!=g) & (donor!=g) & (tag=="injecte")
        bias = np.median(raw[train], axis=0)
        corrected[src==g] -= bias
        offsets.append([g, *bias])
    write_csv("biais_injection.csv",["prise_exclue",*NAMES],offsets)
    reports = []
    def add(test, label, arr):
        for j,n in enumerate(NAMES):
            reports.append([test,label,n,*stats(arr[:,j])])
    for test, data in [("injection_brute",raw), ("injection_corrigee",corrected)]:
        for part, mask in [("ensemble",tag=="injecte"),("1_main",np.char.find(src,"2M")<0),
                           ("2_mains",np.char.find(src,"2M")>=0),
                           *((g,src==g) for g in np.unique(src)),
                           *((v+"ms",ramp==v) for v in ("6","15","30")),
                           *((v+"dB",db==v) for v in ("-12","-6"))]:
            add(test,part,data[mask & (tag=="injecte")])
    for level in ["-12", "-6"]:
        sel = (tag=="naturel") & (db==level)
        ref = (tag=="naturel") & (db=="aucun")
        assert [r[:3] for r,b in zip(rows,sel) if b]==[r[:3] for r,b in zip(rows,ref) if b]
        add("deplacement",level+"dB",a[sel]-a[ref])
        add("naturel_visuel",level+"dB",raw[sel])
    write_csv("comparatif_melanges.csv",["test","sous_ensemble","methode",*FIELDS],reports)
    for row in reports:
        if row[1]=="ensemble" or row[2]=="LogFlux":
            print(*row)


if __name__=="__main__":
    start = time.monotonic()
    banks = make_banks()
    print("Banques", [len(tails) for _,tails in banks])
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = sum(pool.map(samples, range(6), [banks]*6), [])
    write_csv("melanges.csv",["prise","case","repetition","type","fond_dB","donneur",
                               "ancre_donneur_ms","montee_ms","depart_echantillons_12k",*NAMES],rows)
    compare(rows)
    print("Durée (s)", round(time.monotonic()-start,1))
