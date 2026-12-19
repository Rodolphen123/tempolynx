# Hanon · Peut-on dater une attaque à 5 ms près ?

**Le flux spectral logarithmique (LogFlux) atteint 3,96 ms d’erreur absolue médiane sur les mélanges à départ imposé, après calibration.** Sur 846 essais, 585 sont à 5 ms ou moins et 48 dépassent 10 ms. La précision absolue sur le piano acoustique reste à établir. Pour le prochain prototype, retenir LogFlux et conserver la détection de nouveauté spectrale comme point de comparaison.

## Ce que signifient les 5 ms

Le cahier des charges fixe un objectif de **médiane des erreurs absolues ≤ 5 ms** sur mélanges. Cela demande qu’au moins la moitié des écarts absolus soient proches de ce seuil ou inférieurs. Une garantie sur 90 % des attaques serait plus exigeante. Aucune variante testée ici ne satisfait ce second objectif. Le P90 indique l’écart en dessous duquel se trouvent 90 % des essais.

Sur les mélanges, LogFlux donne 5,00 ms de médiane brute, avec 426 essais sur 846 à ±5 ms. Après correction du retard médian, le P90 passe de 13,13 à 8,00 ms. L’écart-type signé reste voisin de 5,16 ms. Enlever une constante déplace la distribution sans réduire sa dispersion dans une prise.

## Comparaison des douze variantes

Toutes utilisent la même piste mono issue des deux canaux. Les valeurs sont en millisecondes, sauf la colonne de pourcentages. Dans les quatre premières colonnes de résultats, le début du son ajouté est connu à l’échantillon près à 12 kHz. La dernière colonne compare les estimations brutes aux repères visuels sur les enregistrements originaux.

| Méthode | Médiane brute | Médiane corrigée | P90 corrigé | À ±5 ms après correction | Écart médian aux repères visuels |
|---|---:|---:|---:|---:|---:|
| **Flux logarithmique** | **5,00** | **3,96** | **8,00** | **69,1 %** | **2** |
| Nouveauté spectrale | 6,92 | 4,13 | 8,48 | 60,8 % | 6 |
| Fusion des indices | 7,08 | 4,58 | 8,58 | 55,4 % | 5 |
| Nouveauté harmonique | 9,00 | 5,21 | 12,33 | 49,1 % | 10 |
| Flux spectral à 12 ms | 8,25 | 5,33 | 10,58 | 48,2 % | 9 |
| Pente de l’enveloppe RMS | 9,58 | 5,65 | 13,56 | 44,8 % | 10 |
| Kurtosis | 6,75 | 5,83 | 47,19 | 43,7 % | 14 |
| NMF locale | 10,75 | 6,25 | 22,08 | 41,4 % | 11 |
| Flux spectral à 4 ms | 9,29 | 6,42 | 15,42 | 39,5 % | 10 |
| Flux à 4 ms puis pente RMS | 10,17 | 7,08 | 17,25 | 38,5 % | 11 |
| Résidu LPC, ordre 16 | 37,96 | 7,46 | 36,71 | 35,2 % | 40 |
| Retard de groupe par bandes | 16,17 | 31,96 | 73,75 | 13,1 % | 42 |

Le facteur décisif ici est la compression logarithmique des amplitudes. Elle donne davantage de poids aux composantes qui apparaissent dans le spectre lorsque des cordes résonnent encore. Les résultats concernent les implémentations de [methodes.py](methodes.py). Un autre prédicteur, un autre classement des pics de phase ou une NMF entraînée sur d’autres données pourraient donner des résultats différents.

### Résultats de LogFlux par prise

| Enregistrement | Mélanges | Médiane corrigée | P90 corrigé | Repères visuels | Écart médian brut aux repères |
|---|---:|---:|---:|---:|---:|
| Main droite, 60 BPM | 144 | 3,83 ms | 6,83 ms | 24 | 2,5 ms |
| Main gauche, 60 BPM | 144 | 3,92 ms | 8,00 ms | 24 | 3,0 ms |
| Deux mains, 60 BPM | 144 | 4,50 ms | 6,94 ms | 24 | 5,0 ms |
| Une main, 80 BPM | 144 | 4,00 ms | 8,00 ms | 24 | 2,5 ms |
| Pleyel, deux mains, 70 BPM | 132 | 3,88 ms | 9,24 ms | 22 | 2,0 ms |
| Pleyel, une main, 70 BPM | 138 | 3,75 ms | 8,88 ms | 23 | 1,0 ms |

Les essais réutilisent des extraits de six performances. Les 846 mélanges ont 141 sources, avec six conditions par source. Les différences de quelques dixièmes de milliseconde entre méthodes ou prises restent à confirmer.

### Attaques lentes et résonance

La durée de la montée artificielle change fortement le résultat après correction.

| Durée de montée | Médiane | P90 | À ±5 ms |
|---|---:|---:|---:|
| 6 ms | 4,42 ms | 5,46 ms | 73,0 % |
| 15 ms | 1,00 ms | 2,58 ms | 98,9 % |
| 30 ms | 6,29 ms | 11,67 ms | 35,5 % |

Pour tester la résonance sur les sons naturels, une autre expérience conserve la montée d’origine, ajoute une résonance et mesure de combien bouge la détection. Le déplacement médian de LogFlux est de 1 ms à −12 dB et de 2 ms à −6 dB. Les P90 sont de 7 et 13 ms. Cette mesure renseigne sur la répétabilité. L’instant physique initial reste inconnu.

## Vérification sur le jeu réel

**Entre les clics.** Sur 144 cases choisies avant comparaison, 87 débuts de montée sont lisibles sur les spectrogrammes, 54 sont incertains et 3 sont illisibles. Les 54 repères incertains comptent dans le résultat principal. Sur les 141 repères utilisables, LogFlux sans correction tombe à ±5 ms dans 108 cas avec une fenêtre de recherche et dans 109 cas en détection libre au seuil 1,6. La médiane en fenêtre est de 2 ms et le P90 de 10 ms. La médiane vaut 2 ms sur les 87 repères lisibles et 4 ms sur les 54 incertains.

**Passages complets.** Un second contrôle porte sur deux pulsations consécutives par prise, soit 48 notes distinctes de la première sélection. Le clic est atténué par soustraction d’un modèle estimé sur les clics avant le jeu. Les pics sont recherchés sur la piste entière sans imposer leurs instants. Le seuil 2,2 a été retenu après examen de la densité de pics du corpus. Ce contrôle reste exploratoire, avec 14 repères incertains.

| Contrôle | Repères | Pics à ±5 ms | Médiane de l’écart au pic le plus proche |
|---|---:|---:|---:|
| Notes entre les clics | 36 | 31 | 1,5 ms |
| Notes prévues sur le temps | 12 | 6 | 8,5 ms |
| Total | 48 | 37 | 2,0 ms |

Le pic le plus proche est apparié si la distance est ≤ 50 ms, sans réutilisation. Sur 49 pics, 46 sont appariés, 3 sont en trop et 2 notes sont manquées. La précision de détection est donc de 93,9 % et le rappel de 95,8 % sur cet extrait. Les deux manques et les trois pics en trop se situent dans le passage Pleyel à deux mains. Les écarts au pic le plus proche incluent les deux manques. Le P90 de l’ensemble atteint 24,1 ms.

Sans atténuation du clic, une seule des 12 notes prévues sur le temps tombe à ±5 ms du repère visuel. Ces WAV contiennent un clic différent de celui prévu dans l’application. Six des douze repères sur le temps sont eux-mêmes incertains. Il serait prématuré d’extrapoler ces proportions au futur métronome interne.

**Conséquence pour le score de régularité.** Sur 39 des 42 intervalles dont les deux extrémités ont été appariées, la médiane des écarts absolus aux intervalles visuels est de 4 ms, le P90 de 23,6 ms. Une correction constante s’annule dans une différence d’instants. L’intérêt principal est de réduire les grandes erreurs et les fausses détections avant de modifier le barème.

**Transfert de la correction.** Appliquer directement au jeu le retard appris sur les mélanges fait passer la proportion à ±5 ms de 77,1 % à 47,9 % sur les 48 notes. Conserver les données brutes et éviter une soustraction universelle de 5 ms.

## Protocole et limites

- Les WAV stéréo 48 kHz, 16 bits restent intacts. Le signal est rééchantillonné à 12 kHz puis filtré hors ligne de 110 à 3 300 Hz, dans les deux sens. La FFT utilise une fenêtre de Hann de 20 ms, un pas de 1 ms et les fréquences de 150 à 3 450 Hz. Les autres indices temporels utilisent le signal filtré. Ces essais ne mesurent pas la latence en direct.
- Les clics servent à découper le corpus. Le comparatif en fenêtres suppose quatre événements par temps et impose un candidat par fenêtre de ±90 à ±100 ms dans le jeu réel, ±70 ms dans les mélanges. Le tempo théorique ne sert jamais de vérité terrain pour dater une note. La recherche libre est testée séparément.
- Les [repères visuels](reperes.txt) ont été estimés par l’assistant sur des spectrogrammes des deux canaux, sans marqueurs des nouvelles méthodes. Fenêtre de 12 ms, pas de 0,5 ms et, pour la prise Pleyel à deux mains, une seconde vue de 16 ms. L’étalement temporel et le choix du début visible limitent la précision. Il s’agit d’une seule lecture visuelle, sans capteur de marteau ni annotation externe indépendante. Les deux mains contribuent à un événement commun.
- Chaque mélange introduit un extrait pris 15 ms après le repère visuel, déjà en vibration, par une demi-cosinus de 6, 15 ou 30 ms. Le départ est aléatoire sur ±25 ms. La référence est le début mathématique de la rampe imposée. L’extrait peut inclure d’autres cordes. Son attaque acoustique originelle a été remplacée. Le fond est pris dans une autre prise parmi 93 fragments de résonance présumée, entre 35 et 235 ms après une attaque suivie d’un intervalle d’au moins 250 ms. Niveau du fond à −12 ou −6 dB par rapport aux 80 premières millisecondes de la cible. Les deux niveaux d’une paire utilisent le même fond.
- Pour chaque méthode et chaque prise, la correction est la médiane signée mesurée sur les mélanges où le WAV testé n’intervient ni comme source ni comme fond. Les corrections visuelles facultatives du CSV sont calculées séparément sur les repères lisibles des autres WAV. Une estimation positive arrive après le repère. Les deux canaux stéréo ne constituent pas une référence absolue.
- LogFlux additionne les augmentations positives de log(1 + amplitude) à 10 ms d’intervalle. La nouveauté spectrale compare les composantes à un maximum local passé. La fusion combine cinq courbes normalisées. La NMF locale emploie cinq composantes et 24 itérations. La variante de retard de groupe adapte le vote par passages ascendants de la pente de phase décrit par [Holzapfel et Stylianou, ISMIR 2008](https://www.csd.uoc.gr/~hannover/MMILab-Andre_files/ISMIR2008.pdf).
- La prochaine validation utile est un lot inédit avec des attaques acoustiques repérées indépendamment et le futur clic recapté par le micro. Suivre la médiane, le P90, les erreurs au-delà de 10 ms et les notes manquées, en distinguant les positions sur le temps.

## Reproduire les mesures

Avec Python 3.12, NumPy, SciPy, SoundFile et Matplotlib, depuis ce dossier, exécuter dans cet ordre les commandes suivantes. Seuls les résultats du banc sont réécrits.

```powershell
python -B banc.py
python -B melanges.py
python -B continu.py
python -B controle.py
python -B verifier.py
```

Les commandes facultatives `python -B corpus.py` et `python -B controle.py planches` régénèrent les spectrogrammes. Les annotations restent dans [reperes.txt](reperes.txt) et [passages.txt](passages.txt).

Les CSV donnent les [résultats sur les mélanges](resultats/comparatif_melanges.csv), les [mesures réelles et stéréo](resultats/comparatif.csv), les [pics et notes manquées](resultats/audit_detection.csv), le [transfert du biais](resultats/transfert.csv) et les [intervalles](resultats/intervalles.csv). Les colonnes de temps des [observations](resultats/observations.csv) sont relatives à la colonne `centre_ms`. Dans [melanges.csv](resultats/melanges.csv), diviser le départ en échantillons par 12 pour comparer aux estimations en ms.
