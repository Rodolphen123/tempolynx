# TempoLynx — Cahier des charges

**Version 0.9.4 — 19/12/2026 · Premier prototype PC pour piano acoustique**

> **TempoLynx · Votre jeu à la loupe.**

### Présentation de l’application

Vous accélérez en fin de gamme ? La sixième note d’un motif ressort moins que les autres ? TempoLynx écoute vos exercices au micro et vous montre où ces écarts se répètent.

Jouez avec ou sans métronome, sans partition à charger ni instrument à brancher. Pendant l’exercice, une jauge vous aide à garder le rythme. Après la prise, le bilan montre comment évoluent le tempo et l’intensité des notes, passage par passage. Vous savez alors quoi retravailler à la prochaine répétition.

### Description courte pour le dépôt Git

Nom de travail **TempoLynx** · Dépôt suggéré `tempolynx` · Licence GPLv3

**Français**

> TempoLynx est une application libre d’entraînement musical qui analyse au micro la régularité du rythme, la stabilité du tempo et l’intensité des notes. Premier prototype pour piano acoustique.

**English**

> TempoLynx is an open-source music practice app that uses your microphone to show where you speed up, slow down or play some notes louder than others. The first prototype focuses on acoustic piano.

### Choix techniques du prototype

**Décision de conception.** LogFlux date les attaques en direct et au bilan. Les autres méthodes peuvent signaler une mesure incertaine sans déplacer la note. Le pianiste peut jouer à une ou deux mains. La mesure du décalage entre les mains est suspendue.

Le [bilan des essais sur les six prises](../tests/banc_attaques/Bilan.md) motive ce choix. Le § 3.2.7 décrit les contrôles, le § 3.5.5 leurs effets sur les scores et le § 6 les tests du prototype. L’[annexe D](<Annexe D — Maquette et principes d'interface.md>) décrit les écrans.

**Légende des statuts**
- ✅ **Validé** : décision prise
- 🧪 **À valider sur corpus** : décision de principe prise, faisabilité ou valeurs à confirmer par des enregistrements réels
- ❓ **À définir** : reste à trancher ou à confirmer

---

## 1. Contexte, Licence et Objectif du Projet

Développer une application **100 % libre et open source, sous licence GPLv3 ✅** (ce qui autorise l'usage de bibliothèques GPLv3 comme *Aubio* ou *Qt Charts* ; *Essentia*, sous AGPLv3, est à éviter), compatible avec l'édition open source de Qt 6, et multiplateforme (**Desktop PC d'abord, puis portage Android**).

L’application analyse au microphone le jeu régulier sur piano acoustique, notamment les exercices de Hanon. Le pianiste joue à une ou deux mains sans fournir de partition ni déclarer son débit. Il suit une jauge indicative en jouant, puis consulte le bilan de référence.

1. **Rythme.** Distinguer régularité des intervalles, synchronisation avec le métronome interne et stabilité du tempo.
2. **Égalité dynamique.** Repérer les écarts d’intensité récurrents à une position du motif. Le pianiste fait lui-même le lien avec son doigté.

### 1.1. Évolution vers d’autres instruments

TempoLynx a vocation à accompagner les musiciens qui travaillent des exercices réguliers. Hanon est le premier répertoire d’essai au piano. Les gammes de guitare jouées note à note et les arpèges en aller-retour ou aux doigts sont des pistes pour une prochaine étape.

Avant d’annoncer la prise en charge d’un instrument, tester sur des enregistrements dédiés la détection des attaques, l’effet des résonances et la mesure de l’intensité. Pour la guitare, comparer notamment les attaques au médiator et aux doigts. Les paramètres propres au piano, dont le cycle de huit notes et le barème « Équilibré Hanon », restent à évaluer pour chaque nouvel usage.

---

## 2. Périmètre

### 2.1. Dans le périmètre (MVP)
- Analyse du rythme et de la puissance à partir du **seul microphone**.
- Jeu à une main ou à deux mains, sans déclaration préalable.
- Débits reconnus : noire, croche, triolet, double-croche, avec changement possible en cours de prise (voir 3.3).
- **Métronome interne facultatif.** L’application génère elle-même le clic lissé à cadence constante. Cette cadence connue permet de limiter la recherche du clic à une fenêtre temporelle. Le MVP fonctionne aussi sans métronome et n’utilise aucun métronome externe (§ 3.1).
- **Analyse spectrale grossière** (indicateur de registre : centroïde spectral et énergie par bandes), sans identification des notes. **Toutes les bandes du piano restent < 3,5 kHz** (ne pas inclure de bande `4–8 kHz` qui capterait le clic interne).
- **Cycle de 8 notes** dans le prototype. Prévoir 16 notes parmi les longueurs réglables en phase 3 si l’analyse par position est concluante.
- **LogFlux** fournit seul l’instant des attaques. Au bilan, chaque événement porte des indications distinctes sur la fiabilité du rythme et de la puissance.
- Retour en direct (jauge indicative) et **bilan post-exercice de référence**.
- Suivi de progression optionnel.

### 2.2. Hors périmètre ✅
- **Détection de la hauteur des notes** (pas de reconnaissance de note, de fausse note, ni de doigté). **Analyse fréquentielle autorisée** (regarder les fréquences, sans nommer les notes, sans juger la justesse).
- Le métronome mécanique externe est reporté en phase 5 par choix de priorité.
- La mesure du décalage entre les mains est suspendue, y compris au bilan. Les observations antérieures sont conservées en C.6.
- La fusion des estimations temporelles reste une piste de recherche, soumise à une comparaison avec LogFlux seul (§ 6).
- **Changement de tempo du métronome en cours de prise** : le tempo du métronome est supposé constant pendant une prise (voir le garde-fou en 3.2.2). Cette limite ne concerne pas le jeu : sans métronome, une accélération ou un ralentissement reste une dérive mesurée par la stabilité du tempo, et un changement de débit (noire → croche, etc.) reste possible.
- Le premier prototype se limite au piano acoustique. Le piano numérique, le MIDI, la polyphonie complexe et les autres instruments, dont la guitare (§ 1.1), restent hors du MVP.
- Débits autres que noire, croche, triolet, double-croche (affichés « indéterminé »).
- Mesure d'une **intensité absolue** : la puissance n'est exploitable qu'en **relatif** au sein d'une séance (elle dépend du micro, de sa position et du volume de jeu, donc non comparable d'une séance à l'autre).

---

## 3. Périmètre Fonctionnel (MVP — Version 1)

### 3.1. Gestion du Métronome

* Le tempo se règle de **40 à 144 BPM**, avec un objectif de fonctionnement validé jusqu’à 120 BPM. Signaler toute consigne hors plage. À 144 BPM en doubles croches, deux événements consécutifs sont espacés d’environ 104 ms.
* Le clic démarre sans décompte obligatoire. Un repère visuel de pulsation est facultatif. L’analyse musicale commence avec les premières notes.
* **Sortie sur haut-parleur intégré ou filaire uniquement.** Casque et Bluetooth exclus. Le microphone capte le piano et le clic dans le même flux. L’application utilise le clic entendu pour la mesure. L’instant de commande du haut-parleur sert à orienter sa recherche.
* La porteuse se situe entre **4,8 et 5,5 kHz**. Une enveloppe de Hann de 5 à 8 ms vise un résidu négligeable sous 3,5 kHz. Les marteaux peuvent produire des transitoires au-dessus de 4,5 kHz. La séparation repose sur un passe-bande étroit et la cadence connue (§ 3.2.3).
* Aucune calibration manuelle obligatoire. Vérifier la restitution du clic sur le haut-parleur et sa recapture avec le piano sur PC puis Android. Signaler un clic faible. Le métronome mécanique sera étudié en phase 5.

### 3.2. Module Capture et Traitement Audio (DSP)

#### 3.2.1. Deux passes ✅
**En direct**, LogFlux traite le flux au fil de son arrivée. Le moteur estime les intervalles et alimente la jauge lissée. Le vumètre utilise le niveau RMS du microphone. L’écran garde le bouton Démarrer/Arrêter accessible.

**Au bilan**, l’état « Analyse en cours » précède le retraitement de la prise complète. LogFlux peut réexaminer ses propres pics avec le contexte avant et après chaque attaque. Les contrôleurs évaluent ensuite les événements retenus. Les cartes et les graphiques utilisent cette seconde passe.

| Traitement | Direct indicatif | Bilan de référence |
|---|---|---|
| Clic interne | Recherche autour de la cadence émise | Ajustement global sur les clics observés |
| Horodatage du piano | LogFlux causal | LogFlux sur la prise entière |
| Contrôle acoustique | Niveau, saturation, clic faible | Confiance temporelle et dynamique par événement |
| Rythme | Jauge lissée | Valeurs, scores et couverture par critère |
| Puissance | Vumètre micro | Intensité relative, tendance centrée sur ±4 notes, cycle de 8 |

La prise reste en mémoire pendant l’analyse (environ 6 Mo/min en mono 48 kHz, 16 bits). La sauvegarde du son exige le consentement explicite prévu au § 3.9. La durée maximale reste à définir.

#### 3.2.2. Acquisition et détection
Le microphone fournit un flux mono à 44,1 ou 48 kHz, en 16 ou 24 bits. La taille des tampons est imposée par la plateforme. Le moteur calcule ses fenêtres indépendamment de ces tampons, en utilisant la fréquence réelle du flux.

Désactiver, lorsque la plateforme le permet, l’annulation d’écho (AEC), la réduction de bruit et le gain automatique (AGC). Ces traitements peuvent retirer le clic, atténuer les attaques ou comprimer la dynamique. Si le mode brut est indisponible ou inconnu, le signaler avant la prise et contrôler la qualité effective des mesures.

**LogFlux** recherche le début de la montée sonore. Le moteur compare deux spectres espacés de 10 ms, après compression logarithmique des amplitudes. Il additionne les augmentations positives par fréquence et recherche les pics de cette courbe. Toutes les bandes de détection du piano restent strictement sous 3,5 kHz. Les réglages du banc figurent en C.3.

En direct, les fenêtres, le niveau de référence et le seuil adaptatif utilisent uniquement les échantillons déjà reçus. Un pic peut être confirmé avec retard. Conserver son instant dans le signal indépendamment de l’heure de confirmation et de l’affichage. En bilan, les fenêtres peuvent être centrées. Aucune soustraction forfaitaire de 5 ms, aucun déplacement vers la grille et aucun affinage temporel par pente RMS.

#### 3.2.3. Clic recouvert par une note

Rechercher le clic autour de la porteuse avec un seuil lié au bruit et une fenêtre centrée sur la cadence attendue. Estimer la phase et la période à partir des clics captés, en continu puis sur la prise complète. Vérifier la stabilité entre clics consécutifs fiables (§ C.2). Distinguer un clic absent d’un changement de tempo.

Un clic masqué ou ambigu entraîne un avertissement et rend la synchronisation indisponible pour les subdivisions privées de référence. Le moteur ne crée aucun clic de remplacement. La régularité, la stabilité et la puissance restent exploitables si les mesures correspondantes sont valides. Une coïncidence avec le clic ne suffit jamais à déclasser une attaque.

#### 3.2.4. Regroupement des attaques en événements

Regrouper les attaques LogFlux très rapprochées selon le § 3.4 avant de calculer les intervalles. Ce regroupement acoustique est distinct de la fusion d’estimations issues de plusieurs détecteurs, écartée pour le prototype.

#### 3.2.5. Analyse spectrale grossière (indicateur de registre) ✅
* Une FFT supplémentaire par événement fournit le centroïde spectral et l’énergie par grandes bandes pour l’indicateur de registre (C.4). Elle est distincte des FFT successives nécessaires à LogFlux.
* En passe de bilan, la fenêtre d'analyse peut aller jusqu'à l'attaque suivante (et non 30 à 60 ms fixes).
* Le registre sert à corriger la tendance d’intensité et à repérer ses changements brusques.
* **Limites :** sur 30 à 60 ms, la résolution fréquentielle est d'environ 20 à 30 Hz ; elle est insuffisante dans les graves (où l'énergie est souvent dans les harmoniques) et les deux mains se mélangent. L'indicateur est donc **grossier** : il situe l'énergie, il ne nomme pas la note.

#### 3.2.6. Intensité et tendance locale
* L’intensité de l’événement correspond au niveau RMS relatif en dB des deux mains confondues sur les 40 ms suivant son instant LogFlux. Une résonance antérieure peut affecter cette mesure. Vérifier la validité de la fenêtre indépendamment de l’horodatage (§ 3.2.7).
* Tester au bilan des durées ou des pondérations différentes (annexe B). Recalibrer la tolérance de l’indicateur et le barème de puissance si la méthode de mesure change.
* **Filtrage :** seuil de sensibilité (Noise Gate) pour ignorer les bruits ambiants.
* **Équilibrage graves / aiguës ✅ :** assuré **uniquement par la correction par l'indicateur de registre**, qui s'adapte au micro utilisé. Il n'y a pas de courbe de compensation fréquentielle fixe en plus.
* **Tendance locale ✅ :** les intensités sont comparées à une **moyenne glissante robuste** (médiane), et non à une moyenne globale, pour ne pas confondre « note aiguë ou grave » et « doigt faible ».
  * **Correction par l'indicateur de registre** (3.2.5).
  * **Détection des sauts :** un saut brutal est confirmé sur **2 notes consécutives** (pour éviter les faux resets) et réinitialise la tendance, comme pour les paliers de débit (seuils dans C.4). En passe de bilan, la fenêtre est **centrée** (regarde avant et après).

#### 3.2.7. Confiance par événement et par mesure

**Règle du prototype ✅** — Une fois la liste des événements LogFlux établie au bilan, les contrôleurs ne peuvent ni ajouter, ni supprimer, ni déplacer une attaque. Leur activation doit laisser les identifiants, les positions dans le cycle et les instants LogFlux inchangés. Ils renseignent la qualité de la mesure. L’écart à la grille, l’avance ou le retard du pianiste, le score, une note faible et la position supposée d’un doigt ne sont jamais des critères de confiance.

**Contrôle temporel proposé 🧪**

1. Commencer par la **nouveauté spectrale**. Chercher son pic correspondant dans le voisinage acoustique de l’événement. Limiter la recherche par les milieux des intervalles avec les événements voisins. Un même pic ne peut servir deux fois. Une absence ou plusieurs candidats indiscernables donnent le motif « contrôle indisponible ».
2. Pour une correspondance unique, comparer les instants après compensation de leurs biais relatifs connus. Calculer `désaccord = abs((t_controle − b_controle) − (t_logflux − b_logflux))`. Ces biais proviennent d’une calibration versionnée sur d’autres prises. Ils servent exclusivement à la comparaison. L’instant publié reste `t_logflux`. Sans calibration applicable, conserver le motif « contrôle indisponible ».
3. Essayer une alerte pour un désaccord **strictement supérieur à 5 ms** (C.8). Cette limite est expérimentale. Un accord entre méthodes n’exclut pas une erreur commune. Examiner aussi le contraste du pic, les pics concurrents, le rapport signal/bruit et les résonances.
4. Comparer ensuite le flux spectral à 12 ms, la pente RMS, les harmoniques et le résidu LPC. Ajouter un contrôleur seulement si les essais sur données inédites montrent qu’il repère davantage d’erreurs à couverture comparable, sans excès de fausses alertes. Aucun vote majoritaire automatique.

**Qualité dynamique.** Examiner séparément l’écrêtage, la présence de signal et la disponibilité des échantillons de la fenêtre RMS. Une attaque difficile à dater peut conserver une puissance exploitable. Une fenêtre saturée peut rendre la puissance inutilisable alors que le départ est net. Un clic douteux affecte d’abord la référence de synchronisation (§ 3.2.3).

| État de la mesure | Condition de départ | Effet dans le prototype |
|---|---|---|
| Exploitable | Mesure disponible et contrôles applicables sans alerte | Valeur conservée à poids normal |
| À vérifier | Désaccord, mesure ambiguë ou contrôle indisponible | Valeur signalée, conservée à poids normal avec le motif |
| Non mesurable | Données manquantes ou mesure inutilisable pour le critère, par exemple fenêtre RMS écrêtée | Exclusion du seul calcul concerné, événement toujours visible |

Chaque événement conserve en mémoire son identifiant, son instant LogFlux, son palier, sa position si connue, son intensité si mesurable, les deux états de confiance, les motifs et la disponibilité de la référence de synchronisation. Les données de diagnostic comprennent le désaccord et la version des paramètres. Les règles de conservation du § 3.9 s’appliquent.

**Évolution possible 🧪** — Pour l’horodatage, la probabilité recherchée est celle d’une erreur absolue ≤ 5 ms face à une référence indépendante. Tant que la calibration sur des prises inédites ne le permet pas, afficher des états qualitatifs. Les seuils de 90 % et 60 % évoqués pour trois niveaux, la sous-pondération et l’exclusion probabiliste restent des hypothèses. La dynamique nécessitera sa propre référence en dB. La couverture affichée est une proportion mesurée, distincte de ces probabilités.

### 3.3. Module d'Analyse Libre (Auto-détection du Débit)

L'utilisateur joue librement, **sans avoir à déclarer le débit à l'avance**, et peut en changer en cours d'exercice.

* **Débits reconnus ✅ :** au minimum **noire** (1 note par clic), **croche** (2), **triolet** (3) et **double-croche** (4). Tout autre débit est marqué **« indéterminé »**.
* **Auto-inférence de la subdivision :** avec métronome, la période du clic et le nombre de notes par clic donnent le débit et l'alignement des temps forts. Quand l'ambiguïté subsiste, l'état « indéterminé » est affiché avec un **indice de confiance**, plutôt qu'une réponse forcée.
* **Analyse sans métronome ✅ :** si aucun métronome n'est détecté, la référence est l'**intervalle glissant** entre notes consécutives (valeur médiane sur une fenêtre glissante), et l'affichage en direct est **lissé sur plusieurs notes**. Tailles des fenêtres à fixer dans les specs.
* **Changement de débit ✅ :** l'exercice est **segmenté en paliers de débit**. Sans métronome, une transition se reconnaît à un rapport d'intervalles correspondant aux débits reconnus (×2 de noire à croche, ×1,5 de croche à triolet, ×1,33 de triolet à double-croche, etc.).
  * La **stabilité du tempo** est calculée sur la **pulsation** (intervalle × nombre de notes par clic), **par palier**, **transitions exclues**.
  * La **régularité** (coefficient de variation) et la **synchronisation** sont également calculées **par palier** (agrégation : voir 3.5.5).
* **Égalité dynamique.** Signaler les événements dont l’écart à la tendance locale dépasse une tolérance de ±2,5 à ±3,0 dB à calibrer. Le seuil de 4 dB concerne la conversion de dispersion en score (C.5). Un événement hors tolérance peut être parfaitement mesuré.
* **Cycle de 8 notes.** Comparer les écarts moyens à chaque position, en indiquant le nombre d’observations exploitables. Garder la position d’un événement écarté d’un calcul. Si une note semble manquer et que l’alignement devient incertain, suspendre l’analyse par position jusqu’à une reprise identifiable. Prévoir en phase 3 les cycles 4, 6, 8, 12, 16 et 18, sous réserve de validation.

### 3.4. Jeu à une main ou à deux mains

Le pianiste choisit librement une ou deux mains et peut en changer en cours de prise. Le moteur analyse le jeu global, sans déclaration préalable ni reconnaissance de hauteur ou de main.

Les attaques LogFlux dans une courte fenêtre ouverte par la première attaque forment un seul événement. Conserver l’instant de cette première attaque et l’intensité globale. Essayer 37 ms (plage de 30 à 50 ms), très en dessous des 104 ms séparant deux doubles croches à 144 BPM. Vérifier les doubles pics liés à la résonance.

La mesure du décalage entre les mains est suspendue. Le prototype ne calcule ni le nombre de mains, ni une main en avance, ni un score de coordination. Les travaux exploratoires restent documentés en C.6.

### 3.5. Scores et valeurs mesurées

#### 3.5.1. Principes ✅
* Chaque critère est présenté sous **deux formes** : les **valeurs mesurées** (unités physiques : ms, %, dB, BPM par minute), qui disent *ce qui s'est passé*, et le **score** (0 à 100 %), qui dit *où l'on en est* et sert au suivi de progression.
* Les trois notions du rythme sont **séparées et présentées à égalité** : **Régularité**, **Synchronisation**, **Stabilité du tempo**. Il n'y a pas de score rythmique unique mis en avant. *(❓ Un indicateur global rythme est-il utile uniquement pour la vue Historique ? À trancher plus tard.)*
* Un score est **monotone** (moins d'erreur = meilleur score), **robuste** (statistiques médianes, pauses et hésitations marquées exclues) et **déterministe** (à valeurs brutes égales et pour une même version des constantes de calibration, le score est le même).
* Forme de conversion mesure → score : **linéaire**, 100 % pour une erreur nulle, décroissance jusqu'à 0 % à un **seuil d'erreur** propre à chaque critère (voir C.5).
* **Barème provisoire gelé.** Réévaluer les seuils de C.5 après validation de l’horodatage, de la couverture et des exclusions. La dispersion du jeu enregistrée mélange la variabilité humaine et les erreurs de mesure.

#### 3.5.2. Rythme : trois sous-scores ✅

| Sous-score | Question | Valeur mesurée affichée | Base du score |
|---|---|---|---|
| **Régularité** | Les intervalles entre notes sont-ils constants ? | Coefficient de variation des intervalles (écart-type ÷ intervalle moyen), en %, par palier | Ce coefficient (relatif au tempo, donc comparable d'un tempo à l'autre) |
| **Synchronisation** | Les notes tombent-elles sur le clic ? | **Biais** (avance ou retard moyen, signé, en ms) et **dispersion** (en ms) | La **dispersion** de l'écart à la grille, normalisée par la période de la subdivision. Le biais, constant, est affiché mais **non noté** (relève du style, pas de la technique) |
| **Stabilité du tempo** | Accélère-t-on ou ralentit-on ? | Pente de dérive de la pulsation, en BPM par minute (ou %/min), par palier | La valeur absolue de cette pente |

* **Synchronisation non applicable sans métronome** : affichage « — » dans les deux modes d'affichage (Scores et Valeurs), jamais 0 %.
* La **régularité** et la **stabilité** restent calculables sans métronome (intervalles glissants, voir 3.3).

#### 3.5.3. Puissance (égalité dynamique) ✅

* **Valeur mesurée :** dispersion (écart-type) des intensités en **dB** autour de la **tendance locale** (ex. « ± 1,8 dB »). Aucun niveau sonore absolu n'est affiché (voir 2.2).
* **Score :** conversion de cette dispersion selon 3.5.1.
* **Indicateur complémentaire :** nombre d'événements hors plage de tolérance (3.3), affiché à côté mais **non utilisé comme score** (effet d'escalier quand un événement franchit le seuil).

#### 3.5.4. Affichage : valeurs ou scores ✅
* Un **interrupteur global** bascule tout l'affichage entre **Scores** et **Valeurs**. Il ne modifie que la présentation.
* **Mode par défaut : Scores.**
* **Le choix de l'utilisateur est mémorisé** et réappliqué à l'ouverture suivante.
* Un appui sur une carte de score ou de valeur peut afficher l'autre version en détail, pour ne jamais être limité à un seul mode.
* La vue Historique (3.9) respecte le mode choisi.

#### 3.5.5. Agrégation, exclusions et couverture

Calculer chaque sous-score par palier, puis pondérer les scores par le nombre d’événements utilisables du palier pour le critère concerné. Tester un minimum de 8 événements par palier. Exclure les pauses, faux départs et transitions selon les règles musicales des § 3.3 et 3.7, indépendamment des contrôles acoustiques.

| Critère | Unité de couverture | Règle si une donnée manque |
|---|---|---|
| Régularité et stabilité | Intervalles consécutifs du même palier | Un intervalle exige deux dates utilisables. Ne jamais enjamber un événement écarté. Calculer la dérive sur les pulsations exploitables. |
| Synchronisation | Événements sous métronome | Exiger un horodatage utilisable, une subdivision déterminée et une référence de clic fiable. Sans métronome, afficher « — ». |
| Puissance | Événements du passage joué | Utiliser les intensités valides avec tendance calculable. Écarter les fenêtres invalides de la médiane locale et du compteur hors tolérance. |

**Couverture** = nombre d’unités utilisées / nombre d’unités candidates avant exclusions de qualité. Le dénominateur est établi après les exclusions musicales, en incluant les unités ensuite perdues pour insuffisance de données ou de longueur du palier. Il se rapporte aux événements détectés. Il ne mesure pas le rappel du détecteur. Les mesures « à vérifier » comptent dans les unités utilisées et sont dénombrées séparément.

Afficher le rapport utilisé/total par critère. Si aucun calcul n’est possible, afficher « — » et le motif. Pour la synchronisation, masquer également le score si la couverture est inférieure à 50 % (seuil provisoire). Ne jamais convertir l’absence de donnée en 0 %. Comparer systématiquement les exclusions sur les temps et entre les temps pour détecter un biais de sélection.

**Exemple.** Pour trois attaques A, B et C, si l’instant de B est non mesurable, écarter A–B et B–C sans fabriquer A–C. Si sa puissance est exploitable, B reste dans l’analyse dynamique. Si B est seulement « à vérifier », les deux intervalles restent pris en compte.

### 3.6. Interface Utilisateur (Temps Réel & Bilan)

* **Écran d'enregistrement (Live) ✅ :** **simplifié à la jauge seule** (CDC § 3.2.1 : le bilan fait foi). Contient :
  * Bouton Démarrer / Arrêter.
  * **Vumètre d'entrée micro** (remplace le simple ● Signal OK ; l'indicateur de qualité du signal est **uniquement en pré-prise**, § 3.8).
  * **Jauge de calage (indicative) :** barre horizontale centrée sur un repère médian (0 ms = calage parfait). Elle s'étire **vers la gauche** en cas de **retard** et **vers la droite** en cas d'**avance**, avec un code couleur (vert près du centre, orange/rouge en cas de dérive). La valeur affichée est **lissée sur plusieurs notes** (illisible sinon à une dizaine de notes par seconde).
  * **Contenu selon le mode :** avec métronome, la jauge montre l'écart au clic et s'intitule **« Synchronisation »** ; sans métronome, elle montre l'écart à l'intervalle glissant médian et s'intitule **« Régularité »**.
  * Les valeurs de la jauge en direct peuvent différer légèrement du bilan, qui fait foi (3.2.1).
  * **Bandeau d’avertissements** sous la barre d’état pour un tempo non constant, hors plage ou un clic faible. Les couvertures définitives figurent au bilan.
  * **Pas de scores, pas de cartes, pas de graphes en live** : ils sont réservés au bilan.
* **Écran de bilan (Post-exercice) ✅ :**
  * Quatre cartes de même importance affichent **Régularité**, **Synchronisation**, **Stabilité du tempo** et **Puissance**, avec les effectifs exploités (§ 3.5.5). La carte Synchronisation indique le biais, la dispersion et la couverture.
  * Le graphique rythmique situe les événements en ms autour de la grille, avec des repères de clic. Le graphique de puissance montre les écarts en dB à la tendance locale, la tolérance paramétrée et le compteur hors plage.
  * Chaque graphique indique la qualité de sa propre mesure. Utiliser un point ou une barre pleine pour une mesure exploitable, un contour pour « à vérifier », un losange sur l’axe du temps pour « non mesurable » et une croix pour une pause. Afficher la légende et les motifs. Une valeur manquante ne doit pas être tracée à zéro. Détailler les effectifs signalés et exclus sans attribuer une faute au pianiste.
  * **Graphique par position dans le cycle** (phase 3).
  * **Interaction :** toucher un point d'un graphique pour voir sa valeur et, si l'audio est conservé, le réécouter (phase 3).

### 3.7. Cas réels ✅

* **Début et fin automatiques** de l'exercice (rognage du silence avant et après). **Durée active et axe des graphiques bornés sur les événements détectés** (avec le dernier clic isolé en borne), **jamais** sur la durée brute du conteneur WAV (silence numérique en queue, ex. −240 dBFS sur 261215_*).
* **Pauses, hésitations, faux départs :** exclus des statistiques et **marqués** sur les graphiques. Principe de détection : un intervalle supérieur à *k* fois l'intervalle médian est une pause ou une hésitation (*k* proposé : 1,85, voir C.3).
* **Changement de débit** en cours d'exercice géré par segmentation en paliers (voir 3.3).

### 3.8. Aide à la mise en place ✅

* Guide de placement du micro.
* Indicateur de qualité du signal (niveau, bruit ambiant) avant le démarrage. **Cet indicateur est affiché uniquement en pré-prise** (pas en live, où le vumètre suffit).
* 🧪 Contrôle de la marge entre le clic et le piano dans la bande de détection du clic (clic trop faible : avertissement).

### 3.9. Suivi de la Progression (Optionnel)

* **Activation à la demande :** interrupteur pour activer ou désactiver la sauvegarde des sessions (entraînement libre sans trace vs mode suivi).
* Si l’historique est activé, conserver date, durée, tempo, note libre, valeurs brutes par palier, effectifs utilisés et candidats, nombres signalés et exclus par critère, versions du détecteur et des règles de confiance. Recalculer les scores à l’affichage selon le barème en vigueur. Signaler une différence de version de détection. Recalculer un score à partir des mesures sauvegardées ne remplace pas une nouvelle analyse audio.
* **Vue Historique :** graphique d'évolution des scores (ou des valeurs, selon 3.5.4) et de la montée en tempo au fil des séances.
* **Conservation de l'audio brut (option) ✅ :** pour réécouter, ré-analyser quand l'algorithme progresse, et constituer un corpus de test. Désactivée par défaut, activée par **consentement explicite**, stockée **localement uniquement**, avec une fonction de **suppression**.

---

## 4. Définitions et Conventions

| Terme | Définition |
|---|---|
| **Attaque** | Transitoire percussif détecté dans le signal, horodaté en ms. **Repère = début de la montée** (pas le sommet). |
| **Événement** | Regroupement d’attaques proches (§ 3.4). Unité des calculs de rythme et d’intensité. |
| **Clic** | Attaque du métronome interne. |
| **Clic recouvert** | Clic simultané d’une attaque. Vérifier sa recapture même en mode interne. |
| **Pulsation** | Un clic du métronome ; sans métronome, l'équivalent est déduit de l'intervalle glissant. |
| **Subdivision / débit** | Nombre de notes par pulsation (1, 2, 3 ou 4). |
| **Palier** | Segment continu de l'exercice joué au même débit. |
| **Cycle** | Groupe de notes qui se répète dans l'exercice. **Cycle fixe 8 en MVP** (double-croches Hanon), réglable en phase 3. |
| **Grille** | Instants théoriques des notes, déduits des clics et du débit (ou, sans métronome, de l'intervalle glissant). |
| **Instant de référence d'un événement** | La première attaque de l'événement. |
| **Écart de synchronisation** | Instant de la grille − instant de l'événement. **Positif = en avance**, négatif = en retard (cohérent avec la jauge : avance à droite, retard à gauche). |
| **Biais / dispersion** | Moyenne signée / écart-type des écarts de synchronisation. |
| **Couverture** | Proportion d’unités candidates effectivement utilisées pour un critère (§ 3.5.5). |
| **LogFlux** | Flux spectral logarithmique. Seul détecteur qui date les attaques du prototype. |
| **Contrôleur** | Méthode auxiliaire qui signale une incertitude sur une mesure sans modifier l’instant LogFlux. |
| **Confiance** | État qualitatif propre à la mesure temporelle ou dynamique, distinct de la performance musicale. |
| **Erreur d’horodatage** | Instant estimé moins instant de référence indépendant. Une erreur positive correspond à une détection tardive. |
| **Intervalle (IOI)** | Durée entre deux événements consécutifs. |
| **Indicateur de registre** | Centroïde spectral et énergie par grandes bandes d'un événement (3.2.5) ; ne désigne aucune note. **Toutes les bandes < 3,5 kHz.** |
| **Tendance locale** | Moyenne glissante robuste des intensités (en dB), corrigée du registre, servant de référence ; réinitialisée en cas de saut. |
| **Passe en direct / passe de bilan** | Analyse légère pendant le jeu (indicative) / retraitement complet de la prise à l'arrêt (fait foi). |
| **Tempo constant** | Hypothèse : le tempo du métronome ne change pas pendant une prise. |
| **Décalage entre les mains** | Étude suspendue. Convention historique en C.6. |
| **Unités** | Temps en ms **réels**, fréquences en Hz **réels**, intensité en dB, tempo en BPM, dérive en BPM/min. |

---

## 5. Limites Connues

* **Pas de hauteur de note :** pas de fausse note, de doigté ni de distinction des mains par la note jouée. **Analyse fréquentielle autorisée** (regarder les fréquences, sans nommer les notes, sans juger la justesse).
* **Résolution spectrale limitée** (20 à 30 Hz sur 30 à 60 ms) : insuffisante dans les graves ; les deux mains, à une octave d'écart, se mélangent. L'indicateur de registre reste grossier.
* **Intensité relative uniquement :** non comparable d'une séance à l'autre en absolu.
* **Précision.** Les mesures sur des mélanges à départ imposé et les repères visuels sur un piano réel répondent à deux questions différentes. La référence acoustique reste incertaine, en particulier lors de montées lentes ou d’attaques simultanées. Les 17 à 23 ms observées sur le premier corpus ne permettent pas d’isoler l’erreur du détecteur.
* **Accord trompeur.** Les contrôleurs partagent une partie de l’information acoustique. Plusieurs peuvent se tromper dans le même sens. Conserver les alertes et leur motif (§ 3.2.7).
* **Métronome.** Une mauvaise recapture dégrade la synchronisation. Une variation du tempo du métronome en cours de prise déclenche un avertissement.
* **Deux mains.** La puissance est globale. Des résonances peuvent créer des attaques apparentes et deux attaques rapprochées peuvent se confondre.
* **Débits limités** à noire, croche, triolet, double-croche ; les autres sont « indéterminés ».
* **Notes rapides :** jusqu'à environ 10 notes par seconde dans la plage de tempo prévue.
* **Métronome interne :** nécessite le **haut-parleur filaire ou intégré** (casque et Bluetooth exclus) ; son efficacité dépend du volume et de l'acoustique de la pièce. **Point de vigilance 🧪 :** le **haut-parleur** (PC ou smartphone) **reproduit-il** correctement le 4,8–5,5 kHz ? (Les petits HP de smartphone **coupent** souvent vers 4–5 kHz.) **À tester** en phase 2/4.
* **Capture micro brute :** AEC/noise/AGC **désactivés** côté OS/navigateur. **Indispensable** pour préserver la séparation des bandes et la dynamique d'attaque.
* **Piano qui résonne :** les résonances d'un piano ancien peuvent produire de fausses détections d'attaque.
* **Jauge en direct indicative :** le bilan fait foi. **Le live est simplifié à la jauge seule** (pas de scores en direct).
* **Qualité dépendante du micro** et de son placement.
* Le métronome mécanique est reporté en phase 5. Les tests sur WAV utilisant un autre clic ne valident pas la recapture du futur clic interne.

---

## 6. Critères d'Acceptation 🧪 (valeurs provisoires, à ajuster après la phase 1)

Distinguer les tests fonctionnels du prototype et les objectifs de performance à confirmer sur des prises inédites. Les chiffres ci-dessous proviennent du [banc du 19 décembre](../tests/banc_attaques/Bilan.md) et de C.8.

| Fonction | Critère provisoire | État (corpus exploratoire) |
|---|---|---|
| Détection libre à une main à 80 BPM | Rappel et précision ≥ 95 % sur séquences annotées | À confirmer sur un lot dédié. Les 48 notes toutes conditions confondues donnent 46 appariements, 3 pics en trop et 2 manques après atténuation du clic. |
| Horodatage sur mélanges | Médiane des erreurs absolues ≤ 5 ms. Publier aussi P90, P95 et taux au-delà de 10 ms. | Sur 846 essais, LogFlux donne 5,00 ms avant et 3,96 ms après calibration par prise exclue. P90 corrigé de 8,00 ms. Résultat exploratoire limité à ce protocole. |
| Horodatage acoustique | Comparer avec un repère indépendant, par tempo et nombre de mains | Sur 141 repères visuels, écart médian brut de 2 ms. La précision absolue sur piano reste à vérifier. |
| Clic interne | Viser 100 % des clics retrouvés sur le corpus de référence, mesurer le résidu et les faux positifs | À vérifier en recapture réelle, y compris pour des attaques simultanées. |
| Biais de sélection | Comparer alertes, exclusions et qualité des mesures sur les temps et entre les temps | Contrôler aussi les passages irréguliers et les notes faibles. |
| Tempo détecté | Erreur ≤ 2 % | Non évalué (clic : période constante à 0,1 ms près) |
| Débit reconnu | ≥ 90 % de bonnes réponses, le reste « indéterminé » plutôt que faux | Non évalué |
| Indicateur de registre | Globalement croissant sur une gamme montante puis décroissante sur la descente | Non évalué |
| Latence de la jauge | Objectif de prototype inférieur à 100 ms entre attaque et mise à jour, à mesurer de bout en bout | Le coût du seul calcul LogFlux ne suffit pas à valider cet objectif. |
| Cohérence direct / bilan | Corrélation ≥ 0,8 entre la série d'écarts de la jauge en direct et celle du bilan | Non évalué |
| Garde-fou « tempo constant » | Avertissement déclenché sur une prise avec saut de tempo volontaire, et sur aucune prise à tempo constant | Non évalué |
| Calibration des scores | Prise régulière > 80 % et prise volontairement dégradée < 20 % sur le critère travaillé | Compléter les exemples de référence, notamment en dynamique. |

### 6.1. Tests fonctionnels du prototype

| Essai | Résultat attendu |
|---|---|
| Activer puis désactiver les contrôleurs sur le même bilan LogFlux | Même liste ordonnée d’événements, mêmes dates et positions de cycle. Seuls changent les diagnostics et leurs compteurs. |
| Décaler uniquement la grille de référence, en conservant le signal analysé | Les écarts musicaux changent. La confiance acoustique et les instants restent identiques. |
| Régler le seuil d’essai à 5 ms et injecter des désaccords de 5 puis 6 ms | À 5 ms, aucune alerte de désaccord. À 6 ms, « à vérifier », instant intact et poids normal. |
| Rendre le contrôleur indisponible | LogFlux continue. Le motif reste accessible. Aucun pourcentage de confiance inventé. |
| Écrêter la fenêtre d’intensité d’une attaque bien datée | Puissance non mesurable. Rythme conservé si sa propre mesure reste valide. |
| Rendre inutilisable l’instant de B entre A et C | Les intervalles A–B et B–C sont exclus. Aucun intervalle A–C artificiel. La position de C dans le motif est inchangée. |
| Retirer la référence de clic ou jouer sans métronome | Aucune synchronisation fictive. Les autres critères restent disponibles selon leur qualité. |
| Jouer à deux mains et changer de débit | Un événement par groupe d’attaques proches, segmentation par palier et aucune mesure de décalage entre mains. |

### 6.2. Validation des contrôleurs et évolution du détecteur

Évaluer d’abord LogFlux seul, puis ajouter les contrôleurs un par un sur les mêmes extraits. Compter les erreurs supérieures à 10 ms repérées et manquées, les détections correctes à ±5 ms signalées à tort, les non-mesurables et la couverture. Vérifier également l’effet des exclusions sur les scores. Réserver des prises entières inédites au test final, sans réutiliser leurs fragments pour régler les seuils.

Une fusion adaptative pourra être réexaminée si elle améliore nettement et de façon reproductible l’horodatage face à LogFlux seul. Fixer avant l’essai le gain minimal attendu et comparer médiane, P90, taux de grandes erreurs, précision de détection, rappel et couverture sur les mêmes signaux. Garder LogFlux seul tant que le bénéfice global reste incertain.

---

## 7. Stack Technique Cible (100 % Open Source) — *inchangé, hors revue pour l'instant*

* **Langage principal :** C++ (C++17 ou C++20) pour la logique métier, le DSP et la gestion mémoire.
* **Framework UI & Audio :** Qt 6 (édition Open Source LGPLv3/GPLv3 — Qt Quick / QML pour une interface adaptative PC/Android, `Qt Multimedia` pour l'acquisition et la lecture audio).
* **Traitement du signal (DSP) :** implémentation personnalisée en C++ (enveloppe RMS, détection de transitoires, flux spectral, FFT) ou bibliothèque C++ open source portable (ex. *Aubio* sous GPLv3 ; *Essentia* sous AGPLv3 à éviter, voir 1).
* **Stockage local (optionnel) :** SQLite (via `Qt SQL`) ou fichier JSON pour l'historique des sessions.

---

## 8. Contraintes techniques et préparation au portage Android

* **Compatibilité des licences :** projet sous GPLv3 (voir 1).
* **Séparation stricte UI / Moteur :** le moteur d'analyse (`AudioEngine`, `OnsetDetector`, `SessionAnalyzer`) en C++ pur (ou Qt Core), sans dépendance à l'interface, compilable à l'identique sur Desktop et Android (NDK). Il expose deux modes : analyse en flux (passe en direct) et analyse de prise complète (passe de bilan).
* **Fluidité temps réel (DSP → QML) :** communication asynchrone (signaux/slots Qt ou ring-buffer lock-free) entre le thread audio et l'interface.
* **Interface responsive (QML) :** dispositions flexibles PC et écran vertical de smartphone.
* **Permissions Android :** demande asynchrone d'accès au microphone prévue dès l'architecture.
* Vérifier les traitements audio effectivement désactivables sur chaque plateforme (§ 3.2.2). Mesurer la restitution du clic et le délai complet sur chaque appareil cible.
* **Cohérence des fréquences d'échantillonnage ✅ :** l'application travaille sur la fréquence **réelle** du flux d'entrée ; un contrôle de cohérence (période d'un clic interne connu mesurée dans le flux) sert de test de santé (voir C.1).
* La prise reste en mémoire pendant le bilan. Fixer la durée maximale selon les essais mémoire. Les contrôleurs travaillent sur une liste d’événements en lecture seule et renvoient des diagnostics séparés. Aucune opération de bilan ne doit bloquer l’acquisition.

---

## 9. Feuille de Route (Phases de Développement)

1. **Phase 1 — Prototype PC.** Acquérir le signal, générer le clic interne facultatif et porter LogFlux. Comparer les résultats du moteur au banc Python sur les mêmes WAV. Tester le bilan avec la nouveauté spectrale comme premier contrôleur et les deux états de confiance. Vérifier les cas du § 6.1.
2. **Phase 2 — Direct et validation.** Valider le débit automatique, la jauge lissée et sa latence. Étendre le corpus à 30–50 prises. Comparer les contrôleurs puis les fenêtres d’intensité. Vérifier les couvertures et calibrer les scores sur des prises contrastées.
3. **Phase 3 — Interface complète.** Finaliser le bilan QML, les graphiques interactifs, l’historique local facultatif et les réglages. Si les essais du cycle sont concluants, proposer les longueurs 4, 6, 8, 12, 16 et 18 et le graphique par position.
4. **Phase 4 — Android.** Vérifier les permissions, le mode de capture, la mémoire, la latence et la reproduction du clic par le haut-parleur du téléphone.
5. **Phase 5 — Métronome mécanique externe.** Étudier la détection et l’alternance des clics. Choisir la méthode après essais. La mesure du décalage entre les mains reste suspendue sans échéance.

---

## Annexe A — Corpus de référence et procédure d'enregistrement

### A.1. Corpus
* **Ordre de grandeur :** quelques dizaines de prises (ex. 30 à 50), de 30 s à 2 min.
* **Tempos :** par exemple 60, 80, 100 et 120 BPM (plage d'usage du Hanon), avec quelques prises plus rapides (jusqu'à 144 BPM) pour tester les limites.
* **Conditions croisées :** une main / deux mains (médium et aigu) ; métronome interne / absent (mécanique en phase 5) ; micro de PC / de smartphone ; avec et sans changement de débit (noire, croche, triolet, double-croche).
* **Niveaux de jeu :** prises régulières **et** prises volontairement dégradées (accélération, irrégularités, doigt faible), idéalement par plusieurs pianistes, pour calibrer les scores.
* **Prise « Pro » (référence très régulière) :** CV ≤ 3 %, σ_sync ≤ ±10 ms à 60 BPM, score > 80 %.
* **Prise « bancale en rythme » :** `prise_2_moches` (déjà là, score 0 % régularité, 11 % sync).
* **Prise « bancale en dynamique » :** **manque** (à créer). `prise_2_moches` reste à ±2,30 dB comme `prise_4_propre` et obtient le même score 42 % en Puissance.
* **Références.** Dater les attaques, les clics et les changements de débit sur des séquences complètes. Distinguer une lecture visuelle incertaine d’une référence indépendante. Pour les mélanges, varier les sources, les durées de montée et les queues qui se recouvrent. Les répétitions identiques servent au contrôle de fonctionnement.
* **Corpus disponibles.** Distinguer les prises historiques des prises du 19 décembre (C.1 et C.8). Les clics des enregistrements existants permettent de tester le banc. Le prototype doit aussi être évalué avec son propre clic recapté dans la pièce.

### A.2. Procédure d'enregistrement ✅ (Audacity sur PC)
* **Fréquence du projet réglée à 48000 Hz avant d'enregistrer** (en bas à gauche), et *Édition > Préférences > Périphériques audio > Qualité* : 48000 Hz par défaut. Sous Windows, format du micro réglé à 48000 Hz (*Propriétés > Avancé*).
* Mono, 16 bits, niveau d'entrée avec des pics vers −12 à −6 dB, **aucun effet** ni normalisation, **gain automatique et suppression de bruit désactivés**.
* **Contrôle ✅ :** un métronome numérique réglé à 60 BPM doit donner **1000 ms** entre clics dans le fichier.
* Silence de 2 à 3 secondes au début et à la fin ; même micro, même position et même niveau pour tout le lot.
* Fichiers nommés avec le tempo, le nombre de mains et le type de clic.
* **Rognage** : durée active et axe des graphiques bornés sur les événements détectés (avec le dernier clic isolé en borne), **jamais** sur la durée brute du conteneur WAV (silence numérique en queue).

---

## Annexe B — À traiter dans les specs

* Seuil de **saut brutal** (dB, centroïde) et fenêtre de confirmation (valeurs proposées en C.4).
* **Durée maximale d'une prise** (6 Mo/min : 10 min = 60 Mo, à valider sur Android).
* **Taille minimale d'un palier** pour que la pente et le coefficient de variation soient fiables.
* Qualité du clic réellement capté, couverture minimale par critère et règles de disponibilité des sous-divisions.
* **Seuil de variation de la période** déclenchant l'avertissement « tempo non constant » (proposé : 3,5 %).
* Largeur de la fenêtre de recherche des pics au bilan et durée du regroupement acoustique.
* **FFT par événement** : taille de fenêtre, fenêtrage, lissage ; bornes des bandes de fréquences.
* **Tailles des fenêtres** de l'intervalle glissant et de la tendance locale.
* **Lissage de la jauge** en direct (nombre de notes).
* **Fenêtre RMS** : tester les améliorations en bilan (glissante 10 ms pas 1 ms, pondération exponentielle ~10 ms, fenêtre démarrant 2 ms avant l'attaque, adaptative plafonnée, double échelle, multi-bandes). **Re-calibrer les seuils 0 % si changement.**
* Profils de calibration des biais relatifs par contrôleur, seuil de désaccord et conditions de mesure indisponible. Valider les seuils sans corriger le jeu (§ 3.2.7).
* Recapture de l’impulsion interne lissée sur PC et smartphone avec différents niveaux de sortie et placements du microphone.
* Délai de confirmation des pics LogFlux, correspondance direct/bilan, seuils adaptatifs et prévention des doublons aux débits rapides.
* Référence indépendante pour les attaques naturelles et contrôle de la calibration par classes de confiance. La fusion reste soumise au § 6.2.

---

## Annexe C — Constantes DSP et Seuils Préconisés (provisoires)

Les paramètres historiques, les réglages du banc et les choix du prototype sont distingués ci-dessous. Les durées et fréquences suivent l’axe réel du signal. Le barème provisoire « Équilibré Hanon » reste gelé.

### C.1. Axe du temps des fichiers du corpus exploratoire ✅

Les fichiers du **premier corpus** (Appli60_*) sont **étirés d'un facteur K = 1,0884 (= 48 000 ÷ 44 100)** :
* un métronome numérique réglé à 60 BPM est mesuré à **1088,4 ms** entre clics (σ 0,03 ms) au lieu de 1000 ms (55,13 BPM) ;
* un métronome mécanique réglé à 66 BPM est mesuré à environ 60,6 BPM, avec le même rapport ;
* le ronflement du secteur (50 Hz) apparaît à **46,1 Hz** (50 × 0,919).

L’écart entre 44,1 et 48 kHz est une hypothèse expliquant cet étirement. Sur le premier corpus concerné, les durées se divisent par 1,0884 et les fréquences se multiplient par ce facteur. Vérifier chaque fichier séparément avant toute correction.

**Exception dans le lot du 15 décembre.** Le fichier `261215_prise 1.wav` déclare 48 kHz mais présente des clics espacés d’environ 1 088 ms et un ronflement vers 46 Hz. L’isoler pour les mesures temporelles. Les prises 2, 3 et 4 donnent environ 1 000 ms à 60 BPM. Ne jamais corriger globalement le lot. Les six WAV stéréo du 19 décembre à 48 kHz sont identifiés dans [corpus.py](../tests/banc_attaques/corpus.py).

### C.2. Détection et séparation Clic Métronome / Piano

| Paramètre | Valeur préconisée | Justification |
|---|---|---|
| Clic interne | Porteuse 4,8–5,5 kHz, Hann 5–8 ms | Recherche par passe-bande étroit et fenêtre temporelle autour du clic attendu. Vérifier la marge sur le bruit et les attaques simultanées. |
| Seuil adaptatif | Tester 10 à 15 fois la médiane de l’enveloppe | Ajuster sur des captures avec clic faible. |
| Tempo constant | Écart de période de 3,5 % à tester | Comparer uniquement des clics consécutifs fiables. |
| Couverture de synchronisation | Minimum proposé de 50 % | Sous ce seuil, afficher « — » et le nombre d’événements utilisables. |
| Pistes historiques du mode mécanique, phase 5 | Passe-haut vers 4 kHz, gabarit de 18–20 ms, corrélation 0,55 sur ±14 ms | Options de recherche à comparer à la détection directe, hors MVP. |

**Signature du clic numérique** (fréquences réelles) : pic vers 870 Hz, environ 45 % de l'énergie entre 270 Hz et 1,1 kHz, 41 % entre 2,7 et 5,4 kHz, 11 % au-dessus de 5,4 kHz ; niveau crête de −34,6 dBFS. **Clic mécanique :** large bande de 270 Hz à 11 kHz, centroïde vers 3 kHz, durée d'environ 15 ms à −20 dB, crête vers −26 dBFS (mode mécanique, phase 5).

### C.3. LogFlux, regroupement des attaques et rythme

| Paramètre | Valeur préconisée | Rôle |
|---|---|---|
| Prétraitement du banc | Mono, 12 kHz après rééchantillonnage, passe-bande 110–3 300 Hz | Le filtrage aller-retour du banc est réservé au bilan. Valider le filtre causal et son retard pour le direct. |
| LogFlux | FFT de 20 ms, Hann, pas de 1 ms, fréquences de 150 à 3 450 Hz | Somme des hausses positives de log(1 + amplitude normalisée) entre deux trames distantes de 10 ms. |
| Niveau de référence | RMS sur 280 ms dans le banc | Fenêtre passée en direct. Prévoir un démarrage et un plancher de bruit. |
| Recherche de pics | Seuil de 1,6 ou 2,2 fois la médiane locale et espacement de 110 ms dans l’essai continu | Valeurs expérimentales. Un espacement fixe de 110 ms manquerait des notes à 144 BPM en doubles croches. |
| Suppression des doublons | Tester 0,55 × intervalle médian, borné entre 73 et 133 ms | Appliquer après le regroupement des pics très proches. Préserver la date du premier pic retenu. |
| Regroupement acoustique | Environ 37 ms | Un événement pour des attaques rapprochées à une ou deux mains. |
| Seuil de bruit historique | −46 dBFS | À vérifier selon l’appareil et la position du micro. |
| **Facteur de pause *k*** | **1,85 × IOI médian** | Isole les hésitations longues sans biaiser le CV. |

Le biais musical historique de +1 à +6 ms et la dispersion de 17 à 23 ms mêlent le jeu et la détection. Ils ne justifient aucune correction automatique. Un compte moyen de quatre notes par clic ne suffit pas à prouver le rappel ni la précision. Les résultats actuels figurent en C.8.

### C.4. Dynamique locale et registre

| Paramètre | Valeur préconisée | Justification |
|---|---|---|
| Fenêtre d’intensité | 40 ms RMS après l’attaque au bilan | Mesure initiale à comparer aux variantes glissantes et adaptatives. Le vumètre en direct suit le niveau du micro. |
| FFT de registre par événement | Environ 39 ms, Hann, à partir de l’attaque | Tester trois bandes sous 3,5 kHz, délimitées par 270 Hz et 1,1 kHz, avec centroïde spectral. |
| Médiane glissante | ±4 notes, fenêtre de 9 positions au bilan | Ignorer les intensités invalides sans décaler le cycle. |
| **Saut brutal** | **2 notes consécutives** avec écart > **6,5 dB** ou rapport de centroïde > **1,80** | Le seuil de 1 note créait 22 à 26 % de faux resets ; le seuil confirmé les ramène sous 1 %. |
| **Tolérance d'égalité** | **±2,5 à ±3,0 dB** 🧪 | Indicateur hors-plage uniquement (n'entre pas dans le calcul du score Puissance). À ±1,8 dB, 40 à 45 % des notes étaient signalées ; à ±4 dB, presque plus aucune. **La valeur ±4,0 dB est le seuil 0 % du score Puissance (C.5), pas la tolérance de l'indicateur.** |
| Cycle | 8 positions dans le prototype | Conserver les positions malgré les exclusions. Prévoir notamment 16 positions en phase 3. |

### C.5. Barème « Équilibré Hanon » (0–100 %) — **seuils gelés**

Formule linéaire : `score = clamp(0, 100, round(100 × (1 − erreur ÷ seuil_0%)))`

| Critère | Grandeur | Seuil 0 % | Remarque |
|---|---|---|---|
| **Régularité** | CV des IOI propres | 15,0 % | |
| **Synchronisation** | σ_sync ÷ période de la subdivision | 20,0 % | 50 ms à 60 BPM en doubles-croches ; ≈ 21 ms à 144 BPM. Éventuel plancher absolu de 25 à 30 ms au-dessus de 120 BPM. |
| **Stabilité du tempo** | pente absolue (BPM/min) | 10,0 | |
| **Puissance** | σ autour de la médiane (dB) | ± 4,0 dB | |

**Calibration à compléter.** Les prises exploratoires ne couvrent pas encore les deux extrêmes pour chaque critère. Garder les seuils provisoires du § 3.5.1 jusqu’à validation de la mesure. Pour chaque critère, comparer une prise régulière et une prise volontairement dégradée, vérifier les bornes de 80 % et 20 % puis documenter les éventuels ajustements.

### C.6. Archives de l’étude suspendue du décalage entre les mains

Ces mesures historiques sont conservées pour une éventuelle reprise. L’ancienne convention était « instant main droite moins instant main gauche », positif si la main gauche précédait la droite. Ces calculs sont hors prototype.

Médiane de toutes les notes, en ms réels (une mesure par note) :

| Prise | Notes | Montée 20 → 80 % | Largeur à mi-hauteur | Aire ÷ hauteur | Décalage grave → médium (valeur absolue) |
|---|---|---|---|---|---|
| 1 main médium | 149 | 29,7 | 32,3 | 16,5 | 3,5 |
| 1 main aiguë | 138 | 27,3 | 32,0 | 16,4 | 4,7 |
| 2 mains | 246 | 31,6 | 32,3 | 16,8 | 6,0 |

* La **forme de l'enveloppe** (aire, largeur du plateau) est **identique** dans les trois prises : une attaque de piano dure environ 30 ms, ce qui noie un décalage de 5 à 15 ms.
* Le **décalage grave/médium** est un peu plus grand à deux mains, mais la différence entre les deux prises à une main est aussi grande : **inconclusif**.
* **Doubles pics** détectés (bande 800 Hz–3,7 kHz, séparation de 5 à 40 ms) : 6,6 % (1 main médium), 22,3 % (1 main aiguë), 9,7 % (2 mains). Les prises à une main en produisent autant, voire plus : la méthode actuelle ne distingue pas les deux cas.
* **Détection harmonique 1/2 mains** (Gemini) : 6/6 exact sur le corpus (ratio P/I), estimation signée par bandes de Goertzel (médiane sur la prise). **À valider** sur les prises de test à désynchronisation volontaire (A.1).
* Si l’étude reprend, enregistrer à 60 BPM trois prises de référence, mains ensemble, main gauche puis main droite volontairement en avance de 30 à 50 ms. Les résultats sur six prises n’établissent aucune capacité de généralisation.

### C.7. Décisions et points ouverts

| Sujet | État |
|---|---|
| Horodatage du piano | ✅ LogFlux seul dans les deux passes. Pente RMS et fusion hors du chemin d’horodatage. |
| Contrôle au bilan | ✅ Diagnostics distincts rythme et puissance. 🧪 Nouveauté spectrale en premier, seuil et biais à valider. |
| Précision sur le jeu réel | 🧪 Référence indépendante, contrôles sur le temps et entre les temps. |
| Métronome | ✅ Interne facultatif, sortie intégrée ou filaire. 🧪 Recapture à tester. Externe reporté en phase 5. |
| Jeu | ✅ Une ou deux mains sans déclaration. Décalage suspendu. Cycle initial de 8 notes. |
| Affichage | ✅ Jauge et vumètre en direct. Quatre cartes, graphiques et couverture au bilan (annexe D). |
| À calibrer | 🧪 Fenêtre d’intensité, seuils de mesure et règles de couverture. Barème gelé. |

### C.8. Éléments de décision du 19 décembre 2026

Le [bilan détaillé](../tests/banc_attaques/Bilan.md) compare douze variantes. Les 846 mélanges réutilisent 141 extraits de six prises avec trois montées artificielles et deux niveaux de résonance. Le départ de la rampe est connu. Les extraits d’une même prise ne constituent pas des observations indépendantes.

| Observation | Portée pour le prototype |
|---|---|
| LogFlux donne 5,00 ms de médiane brute et 3,96 ms après calibration hors prise. 585 essais sur 846 sont à ±5 ms après correction. | L’objectif médian est atteint sur ce banc. Il reste à établir la précision acoustique réelle. |
| Le P90 corrigé atteint 8 ms. La montée artificielle de 30 ms donne une médiane corrigée de 6,29 ms. | Surveiller les grandes erreurs et les attaques lentes. |
| Sur 48 notes consécutives réparties entre six passages, 37 repères visuels sont à ±5 ms du pic le plus proche après atténuation du clic. | La correction apprise sur les mélanges abaisse ce taux de 77,1 à 47,9 %. Conserver les instants LogFlux bruts. |
| La fusion testée donne 4,58 ms de médiane corrigée. | Aucun avantage démontré sur LogFlux seul. |

**Désaccord expérimental entre LogFlux et la nouveauté spectrale.** La comparaison des estimations utilise les biais hors prise (§ 3.2.7). Pour les mélanges, l’erreur LogFlux est corrigée selon le protocole du banc. Pour les notes jouées, on compare l’instant LogFlux brut au repère visuel. Les données proviennent des [mélanges](../tests/banc_attaques/resultats/melanges.csv) et des [observations visuelles](../tests/banc_attaques/resultats/observations.csv).

| Référence | Écarts absolus > 10 ms si désaccord ≤ 5 ms | Écarts absolus > 10 ms si désaccord > 5 ms |
|---|---:|---:|
| Départ imposé | 35 sur 806 (4,3 %) | 13 sur 40 (32,5 %) |
| Lecture visuelle | 4 sur 105 (3,8 %) | 8 sur 36 (22,2 %) |

Sur les 40 alertes obtenues dans les mélanges, 18 estimations étaient à ±5 ms de la référence. Un simple désaccord justifie donc un signalement. Une exclusion automatique supprimerait aussi de bonnes mesures. Ces fréquences de groupe ne sont pas des probabilités individuelles.
