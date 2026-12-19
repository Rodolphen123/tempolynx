"""Contrôles structurels, transfert entre expériences et intervalles."""
from banc import csv, np, OUT, NAMES, FIELDS, stats, write_csv
from corpus import TAKES
from methodes import batch


def read(name):
    with (OUT/name).open(encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def main():
    loc = read("localisations.csv")
    vis = read("observations.csv")
    inj = read("melanges.csv")
    check = read("audit.csv")
    assert len(loc)==708 and len(vis)==144 and len(inj)==2115
    assert len(set((row["prise"],row["centre_ms"]) for row in loc))==len(loc)
    assert sum(bool(row["repere_rel_ms"]) for row in vis)==141
    assert len(NAMES)==12 and len(check)==192
    # Invariance à un déplacement de 30 ms d'une impulsion isolée.
    t = np.array([-60, -30, 0, 30])
    impulse = np.zeros((len(t),3360))
    impulse[np.arange(len(t)), 1680+t*12] = 1
    stamps = batch(impulse)
    assert np.all(np.diff(stamps,axis=0)==30)
    assert np.all(np.isfinite(batch(np.zeros((1,3360)))))
    bias = {r["prise_exclue"]:float(r["LogFlux"]) for r in read("biais_injection.csv")}
    assert set(bias)==set(take[0] for take in TAKES)
    summary = []

    def export(label, subgroup, pairs):
        errors = np.array([err for _,err in pairs])
        adj = np.array([err-bias[name] for name,err in pairs])
        for desc, values in [("brut",errors),("biais_injection",adj)]:
            summary.append([label,subgroup,desc,*stats(values)])

    export("visuel","ensemble",[(r["prise"],int(r["LogFlux"])-int(r["repere_rel_ms"]))
                                for r in vis if r["repere_rel_ms"]])
    selected = [r for r in check if r["signal"]=="clic_attenue" and r["seuil"]=="2.2"]
    assert len(selected)==48
    for cat in ["ensemble","clic","entre"]:
        export("audit",cat,[(r["prise"],int(r["ecart_proche_ms"])) for r in selected
                            if cat=="ensemble" or r["position"]==cat])
    write_csv("transfert.csv",["test","sous_ensemble","calibration",*FIELDS],summary)
    for row in summary:
        print(*row)
    intervals = []
    for a,b in zip(selected,selected[1:]):
        if a["prise"]==b["prise"]:
            assert int(b["index"])==int(a["index"])+1
            keep = a["apparie"]==b["apparie"]=="1"
            gap = int(b["repere_ms"])-int(a["repere_ms"])
            delta = int(b["ecart_proche_ms"])-int(a["ecart_proche_ms"])
            intervals.append([a["prise"],a["index"],gap,gap+delta if keep else "",
                              delta if keep else "",int(keep)])
    assert len(intervals)==42
    write_csv("intervalles.csv",["prise","debut","intervalle_visuel_ms","intervalle_mesure_ms",
                                 "ecart_ms","apparie"],intervals)
    print("Intervalles", *stats(np.array([r[4] for r in intervals if r[-1]])))
    for r in read("comparatif_melanges.csv"):
        if r["test"]=="injection_corrigee" and r["sous_ensemble"]=="ensemble":
            name = r["methode"]
            calibration = {row["prise_exclue"]:float(row[name]) for row in read("biais_injection.csv")}
            errors = np.array([int(m[name])-int(m["depart_echantillons_12k"])/12-calibration[m["prise"]]
                               for m in inj if m["type"]=="injecte"])
            assert len(errors)==846
            # Contrôle des seuils en demi-échantillons entiers (1/24 ms).
            ticks = np.rint(np.abs(errors)*24).astype(int)
            assert np.isclose(100*np.mean(ticks<=120),float(r["pct_5ms_ou_moins"]),atol=.00051)
            assert np.isclose(100*np.mean(ticks>240),float(r["pct_plus_de_10ms"]),atol=.00051)
            assert np.isclose(np.median(abs(errors)),float(r["mediane_abs_ms"]),atol=.00051)
            assert np.isclose(np.percentile(abs(errors),90),float(r["p90_ms"]),atol=.00051)
    print("Contrôles OK")


if __name__=="__main__":
    main()
