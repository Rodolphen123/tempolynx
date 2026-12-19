"""Banc Hanon. Exécution depuis n'importe quel dossier avec python -B banc.py."""
import os
for lib in ["OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[lib] = "1"

import csv
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from corpus import HERE, TAKES, FS, RADIUS, band, load, cut
from methodes import NAMES, batch

OUT = HERE/"resultats"


def read_refs():
    annotations = {}
    for line in (HERE/"reperes.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        name, *values = line.split()
        assert len(values) == 24
        annotations[name] = values
    return annotations


def write_csv(name, fields, records):
    with (OUT/name).open("w", encoding="utf-8-sig", newline="") as file:
        w = csv.writer(file)
        w.writerow(fields)
        w.writerows(records)


def real(i):
    name = TAKES[i][0]
    stereo, grid, pick, _ = load(i)
    clips = cut(band(stereo, FS, (110, 3300)), grid)
    radius = 90 if name == "1M80" else 100
    mono = batch(clips.mean(axis=2), radius)
    diff = batch(clips[:, :, 0], radius) - batch(clips[:, :, 1], radius)
    refs = read_refs()[name]
    rows = []
    for k, (idx, mark) in enumerate(zip(pick, refs)):
        rows.append([name, k+1, grid[idx], mark.rstrip("?") if mark!="x" else "",
                     "illisible" if mark=="x" else "incertain" if "?" in mark else "lisible", *mono[idx]])
    stereo_rows = [[name, g, *d] for g, d in zip(grid, diff)]
    all_rows = [[name, g, *v] for g, v in zip(grid, mono)]
    return rows, stereo_rows, all_rows


def stats(err):
    # Une valeur exactement à 5 ou 10 ms peut être décalée de quelques ulp
    # par la soustraction du biais, exprimé en fractions d'échantillon.
    e = np.round(np.abs(err), 9)
    return [len(e), *np.round([np.median(err), np.median(e), np.mean(e),
            np.percentile(e, 90), np.percentile(e, 95), 100*np.mean(e <= 5),
            100*np.mean(e > 10)], 3)]


def summarize(refs, stereo, suffix=""):
    groups = np.array([row[0] for row in refs])
    flag = np.array([row[4] for row in refs])
    target = np.array([float(row[3]) if row[3]!="" else np.nan for row in refs])
    pred = np.array([row[5:] for row in refs], dtype=float)
    raw = pred - target[:, None]
    valid = np.isfinite(target)
    good = valid & (flag=="lisible")
    calibrated = raw.copy()
    offsets = []
    for name in np.unique(groups):
        # Exclusion stricte de tous les exemples de la prise test.
        other = (groups != name) & good
        bias = np.median(raw[other], axis=0)
        calibrated[groups == name] -= bias
        offsets.append([name, *bias])
    write_csv("biais"+suffix+".csv", ["prise_exclue", *NAMES], offsets)
    hands = np.array(["2M" in name for name in groups])
    report = []
    for label, data in [("brut",raw), ("corrige", calibrated)]:
        for part, mask in [("ensemble",valid), ("lisible",good), ("incertain",valid & ~good),
                           ("1_main", valid & ~hands), ("2_mains", valid & hands),
                           *((g, valid & (groups==g)) for g in np.unique(groups))]:
            if mask.any():
                report += [[label,part,n,*stats(data[mask,j])] for j,n in enumerate(NAMES)]
    if stereo:
        data = np.array([row[2:] for row in stereo])
        report += [["stereo","ensemble",n,*stats(data[:,j])] for j,n in enumerate(NAMES)]
    write_csv("comparatif"+suffix+".csv",
              ["test","sous_ensemble","methode",*FIELDS], report)
    for row in report:
        if row[1]=="ensemble":
            print(*row)


FIELDS = ["n","biais_median_ms","mediane_abs_ms","moyenne_abs_ms","p90_ms","p95_ms",
          "pct_5ms_ou_moins","pct_plus_de_10ms"]


def analyse(pool):
    done = list(pool.map(real, range(len(TAKES))))
    refs, stereo, real_all = [sum(rows, []) for rows in zip(*done)]
    write_csv("observations.csv", ["prise","case","centre_ms","repere_rel_ms","lecture",*NAMES], refs)
    write_csv("stereo.csv", ["prise","centre_ms",*NAMES], stereo)
    write_csv("localisations.csv", ["prise","centre_ms",*NAMES], real_all)
    summarize(refs, stereo)


if __name__ == "__main__":
    start = time.monotonic()
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=3) as pool:
        analyse(pool)
    print("Durée (s)", round(time.monotonic()-start,1))
