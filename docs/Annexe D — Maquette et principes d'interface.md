# Annexe D — Maquette et principes d’interface (v3)

**Projet** — TempoLynx · Votre jeu à la loupe.

**Référence** — [CDC v0.9.4](CDC_Analyseur_Piano_Hanon.md), 19/12/2026

**Proposition pour le premier prototype PC.** En direct, le pianiste suit la jauge et le niveau micro. Le bilan sépare les performances musicales des réserves sur la mesure. L’implémentation QML complète est prévue en phase 3.

---

## 1. Principes directeurs

- **Paysage PC** : fenêtre 960×640 minimum, redimensionnable. Pas de mode portrait sur PC pour le MVP.
- **Thème sombre unique** : pas de bascule clair/sombre. Sobriété, pas d'ombres, bordures 1 px.
- **Quatre états** se succèdent dans la même fenêtre. Avant la prise, vérifier le micro et régler le métronome interne ou choisir le jeu libre. En direct, afficher uniquement les informations utiles au jeu. À l’arrêt, afficher « Analyse en cours » jusqu’au bilan.
- **Souris et clavier** sur PC. Prévoir des cibles d’au moins 44 px pour le portage Android.
- **Gros bouton central** : Démarrer/Arrêter, 72 px de diamètre, toujours visible, toujours à la même place. C'est le point d'ancrage tactile pour Android.
- **Une seule colonne, quatre zones.** Barre d’état fixe (48 px), bandeau d’avertissement conditionnel (32 px), contenu défilant et barre d’action fixe (72 px).
- **Cycle de 8 notes.** Les longueurs réglables, dont 16, sont prévues en phase 3 si l’analyse par position est validée.

---

## 2. Structure générale

    ┌──────────────────────────────────────────────────────────────────────────────┐
    │  ZONE 1 — Barre d'état (fixe, 48 px)                                         │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │  ZONE 1b — Bandeau d'avertissements (fixe, 32 px, si avertissement)          │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │                                                                              │
    │  ZONE 2 — Contenu principal (scrollable)                                     │
    │           Live (pendant l'enregistrement) ou Bilan (après l'arrêt)           │
    │                                                                              │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │  ZONE 3 — Barre d'action (fixe, 72 px)                                       │
    └──────────────────────────────────────────────────────────────────────────────┘

**Règle** : la zone 1, la zone 1b (si visible) et la zone 3 sont toujours visibles. La zone 2 est la seule à défiler. Le bouton central de la zone 3 est toujours à la même place (centre horizontal).

**Bandeau d'avertissements (zone 1b)** : visible seulement si un avertissement est actif. Contient un message court (ex. « Tempo non constant : bilan peu fiable », « Tempo hors plage », « Couverture sync < 50 % », « Clic faible »). Fond orange ou rouge selon gravité, texte blanc, 32 px de haut.

---

## 3. Écran Live (pendant l'enregistrement)

    ┌──────────────────────────────────────────────────────────────────────────────┐
    │  Hanon n°1                   60 BPM · Interne                Enregistrement  │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │  Clic faible · Synchronisation incertaine                                    │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │                                                                              │
    │   ┌──────────────────────────────────────────────────────────────┐           │
    │   │  Vumètre micro : ▁▂▃▅▆▇█▇▆▅▃▂▁  (niveau d'entrée, fin)       │           │
    │   └──────────────────────────────────────────────────────────────┘           │
    │                                                                              │
    │                        ┌──────────────────────────┐                          │
    │                        │      JAUGE DE CALAGE     │                          │
    │                        │   ◄───────●───────►      │                          │
    │                        │   retard   │   avance    │                          │
    │                        └──────────────────────────┘                          │
    │                                                                              │
    │                            Synchronisation                                   │
    │                         (ou Régularité sans métronome)                       │
    │                                                                              │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │                              ┌────────────────┐                              │
    │                              │    Arrêter     │                              │
    │                              └────────────────┘                              │
    └──────────────────────────────────────────────────────────────────────────────┘

### Détail des éléments (Live)

**Barre d’état (zone 1)**

- Nom de l’exercice, tempo et mode Interne ou Sans métronome. Afficher l’état d’enregistrement à droite.
- Réserver l’indicateur de qualité du signal à la préparation de la prise (§ 3.8). Pendant le jeu, le vumètre prend le relais. En mode libre, ne pas annoncer un tempo indéterminé comme une valeur mesurée.

**Bandeau d'avertissements (zone 1b) :**
- Visible seulement si un avertissement est actif.
- En direct, signaler notamment un tempo hors plage, un tempo non constant ou un clic faible. Au bilan, signaler une couverture de synchronisation insuffisante.
- Fond orange (avertissement) ou rouge (erreur), texte blanc, 32 px de haut.
- Disparaît quand l'avertissement est levé.

**Vumètre micro :**
- Barre horizontale, 400×32 px, niveau d'entrée en temps réel.
- Code couleur : vert (niveau correct), orange (proche écrêtage), rouge (écrêtage).
- Le niveau RMS du microphone est indépendant de la confiance accordée aux attaques.

**Jauge de calage :**
- Élément dominant, centré, 400×80 px.
- Lissée sur plusieurs notes (CDC § 3.6).
- Code couleur : vert près du centre, orange à ±25 ms, rouge au-delà.
- Avance à droite, retard à gauche (CDC § 4).

**Titre sous la jauge :**
- « Synchronisation » avec métronome, « Régularité » sans.
- Un seul mot, pas de phrase.

**Barre d’action (zone 3)**

Le bouton central reste fixe. Il permet de démarrer ou d’arrêter la prise. Pendant le traitement, désactiver son action et indiquer « Analyse en cours ». Réserver au bilan les scores, les cartes, les graphiques et la bascule Scores/Valeurs. Les contrôleurs de confiance n’affichent aucune alerte note par note pendant le jeu.

---

## 4. Écran Bilan (après l'arrêt)

    ┌──────────────────────────────────────────────────────────────────────────────┐
    │  Hanon n°1                 60 BPM · Interne                 Durée 0:30       │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │                                                                              │
    │   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐  │
    │   │  Régularité  │   │ Synchronis.  │   │  Stabilité   │   │  Puissance   │  │
    │   │     72 %     │   │     76 %     │   │     81 %     │   │     44 %     │  │
    │   │   CV 4,2 %   │   │ +4ms · σ12ms │   │ −1,9 BPM/min │   │  ±2,24 dB    │  │
    │   │   119/119    │   │ 115/120  96% │   │   119/119    │   │   118/120    │  │
    │   └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘  │
    │                                                                              │
    │   ┌──────────────────────────────────────────────────────────────┐           │
    │   │  Rythme — écart à la grille (ms)                             │           │
    │   │                                                              │           │
    │   │      ●  ●   ○   ●  ●   ●   ●      ●   ○   ●   ●              │           │
    │   │   ───┼──┼───┼───┼──┼───┼───┼──┼───┼───┼───┼───┼───           │           │
    │   │      ●  ●   ●   ●  ●   ●   ●      ●   ●   ●   ●              │           │
    │   │                              ◇                               │           │
    │   │   ● exploitable    ○ à vérifier    ◇ non mesurable           │           │
    │   │   × pause exclue   Repères verticaux du métronome            │           │
    │   └──────────────────────────────────────────────────────────────┘           │
    │                                                                              │
    │   ┌──────────────────────────────────────────────────────────────┐           │
    │   │  Puissance — écart à la tendance (dB)                        │           │
    │   │                                                              │           │
    │   │   ▁▂▃▅▆▇█▇▆▅▃▂▁  ▁▂▃▅▆▇█▇▆▅▃▂▁  ▁▂▃▅▆▇█▇▆▅▃▂▁                │           │
    │   │   ─────────────────────────────────────────────              │           │
    │   │   Tolérance ±2,5 dB · 7 / 118 hors plage                     │           │
    │   └──────────────────────────────────────────────────────────────┘           │
    │                                                                              │
    │   Synchronisation · 4 à vérifier · 5 sans référence de clic                  │
    │   Puissance · 2 mesures exclues pour saturation                              │
    │                                                                              │
    ├──────────────────────────────────────────────────────────────────────────────┤
    │                              ┌────────────────┐                              │
    │       [ Scores ]             │ Nouvelle prise │                              │
    │                              └────────────────┘                              │
    └──────────────────────────────────────────────────────────────────────────────┘

### Lecture du bilan

Exemple fictif d’une prise à 60 BPM en doubles croches, avec 120 événements et 119 intervalles. Les valeurs illustrent le barème C.5. Le mode Scores met le score au premier plan, le mode Valeurs privilégie les grandeurs physiques. L’effectif utilisé/total reste visible dans les deux modes.

- **Régularité et stabilité** affichent la couverture des intervalles. Si une date est inexploitable, écarter les deux intervalles voisins sans relier leurs extrémités.
- **Synchronisation** affiche le biais signé, la dispersion et la couverture. Dans cet exemple, 115 mesures sur 120 sont utilisables, dont quatre à vérifier. Les cinq références de clic manquantes n’affectent pas les dates LogFlux. Sans métronome, afficher « — ». Sous le seuil de couverture défini au § 3.5.5, masquer le score et afficher le motif.
- **Puissance** affiche l’écart à la tendance locale et la tolérance paramétrée. Le nombre de notes hors tolérance est rapporté aux seules intensités utilisables.
- **Graphiques.** Le rythme utilise des points, la puissance des barres. Distinguer une mesure exploitable (pleine), à vérifier (contour) ou non mesurable (losange sur l’axe du temps). Une croix signale une pause. Ne jamais tracer une mesure absente comme un zéro. Les formes et les libellés restent lisibles sans couleur.
- **Motifs.** Afficher les nombres de mesures signalées et exclues par critère, avec un motif court, par exemple « Attaque difficile à dater » ou « Micro saturé ». Le désaccord des détecteurs ne modifie ni l’instant ni le poids d’une mesure à vérifier. Aucun pourcentage individuel de confiance avant calibration.
- **Actions.** Le bouton central lance une nouvelle prise. Aucun affichage de décalage entre les mains. L’historique, les réglages et les interactions détaillées des graphiques sont prévus en phase 3.

---

## 5. Palette et typographie (MVP, thème sombre unique)

| Élément | Couleur | Usage |
|---|---|---|
| Fond | #121212 | Fond général |
| Surface | #1E1E1E | Cartes, barres |
| Surface élevée | #2A2A2A | Boutons, hover |
| Texte principal | #E0E0E0 | Titres, scores |
| Texte secondaire | #9E9E9E | Valeurs, légendes |
| Vert | #4CAF50 | Bon calage, score élevé, bouton Démarrer |
| Orange | #FF9800 | Dérive modérée, avertissement |
| Rouge | #F44336 | Dérive forte, bouton Arrêter, erreur |
| Bleu | #2196F3 | Éléments neutres (icônes, titres) |
| Bordure | #333333 | Séparateurs, contours |

**Typographie** : Inter (ou Roboto), **chiffres tabulaires** pour les scores et valeurs (alignement des colonnes). Tailles : titre 18 px, score 28 px, valeur 14 px, légende 12 px.

**Rayons** : cartes 8 px, boutons 8 px, bouton central 50 % (rond). **Pas d'ombres** (sobre), juste des bordures 1 px.

**Icônes** : **SVG monochromes** (pas d'emoji), couleur `#E0E0E0` ou `#9E9E9E`. Les icônes ⚙, 📊, ▶, ■, ↻ de la maquette ASCII sont des **placeholders** : en QML, utiliser des `Image` SVG ou des `Shape` monochromes.

---

## 6. Différences PC / Android (pour le portage futur)

| Élément | PC (paysage) | Android (portrait) |
|---|---|---|
| Largeur max du contenu | 720 px | 480 px (pleine largeur) |
| Barre d'état | 48 px, texte 14 px | 56 px, texte 16 px |
| Bandeau avertissements | 32 px | 40 px |
| Vumètre micro | 400×32 px | 320×32 px |
| Jauge | 400×80 px | 320×80 px |
| 4 cartes (Bilan) | 4 en ligne | 2×2 (ou 1+1+1+1 empilées) |
| Graphes | 600×120 px | 400×100 px |
| Barre d'action | 72 px | 72 px (zone tactile) |
| Interaction | Souris + clavier | Tactile (tap, swipe) |

**Même structure, tailles adaptées.** Pas de layout différent, pas de « desktop-only ».

---

## 7. Squelette QML (structure, pas style final)

Ce squelette montre la **structure des composants**, pas le style définitif. Il est destiné à être complété en phase 3. Les blocs sont en **texte brut indenté** (pas de triple backtick).

**Main.qml — structure 4 zones (barre d'état, bandeau, contenu, barre d'action) :**

    import QtQuick
    import QtQuick.Controls
    import QtQuick.Layouts

    ApplicationWindow {
        id: root
        width: 960; height: 640
        minimumWidth: 960; minimumHeight: 640
        color: "#121212"
        title: "TempoLynx"

        ColumnLayout {
            anchors.fill: parent
            spacing: 0

            StatusBar {
                Layout.fillWidth: true
                Layout.preferredHeight: 48
            }

            WarningBanner {
                Layout.fillWidth: true
                Layout.preferredHeight: visible ? 32 : 0
                visible: warningText !== ""
            }

            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true

                StackLayout {
                    id: contentStack
                    width: parent.width
                    currentIndex: ["ready", "live", "analysing", "summary"].indexOf(appState)

                    SetupScreen { }
                    LiveScreen { }
                    Label { text: "Analyse en cours…" }
                    SummaryScreen { }
                }
            }

            ActionBar {
                Layout.fillWidth: true
                Layout.preferredHeight: 72
            }
        }
    }

**LiveScreen.qml — contenu du live :**

    import QtQuick
    import QtQuick.Controls
    import QtQuick.Layouts

    Item {
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 24
            spacing: 16

            MicroLevelMeter {
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: 400
                Layout.preferredHeight: 32
            }

            CalibrationGauge {
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: 400
                Layout.preferredHeight: 80
            }

            Label {
                Layout.alignment: Qt.AlignHCenter
                text: hasMetronome ? "Synchronisation" : "Régularité"
                font.pixelSize: 18
                color: "#E0E0E0"
            }

            Item { Layout.fillHeight: true }
        }
    }

**SummaryScreen.qml — contenu du bilan :**

    import QtQuick
    import QtQuick.Controls
    import QtQuick.Layouts

    Item {
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 24
            spacing: 16

            RowLayout {
                Layout.fillWidth: true
                spacing: 16
                ScoreCard { title: "Régularité";  score: 72; value: "CV 4,2 %"; coverage: "119/119" }
                ScoreCard { title: "Synchronis."; score: 76; value: "+4 ms · σ 12 ms"; coverage: "115/120 · 96 %" }
                ScoreCard { title: "Stabilité";   score: 81; value: "−1,9 BPM/min"; coverage: "119/119" }
                ScoreCard { title: "Puissance";   score: 44; value: "±2,24 dB"; coverage: "118/120" }
            }

            RhythmChart {
                Layout.fillWidth: true
                Layout.preferredHeight: 120
            }

            PowerChart {
                Layout.fillWidth: true
                Layout.preferredHeight: 120
            }

            Label { text: "Synchronisation · 4 à vérifier · 5 sans référence de clic" }
            Label { text: "Puissance · 2 mesures exclues pour saturation" }

            Item { Layout.fillHeight: true }
        }
    }

**ActionBar.qml — barre d'action :**

    import QtQuick
    import QtQuick.Controls
    import QtQuick.Layouts

    Item {
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 12
            spacing: 16

            Button {
                visible: appState === "summary"
                text: displayMode === "scores" ? "Scores" : "Valeurs"
                onClicked: displayMode = (displayMode === "scores" ? "values" : "scores")
                Layout.preferredWidth: 120
                Layout.preferredHeight: 44
            }

            Item { Layout.fillWidth: true }

            Button {
                id: mainButton
                Layout.preferredWidth: 72
                Layout.preferredHeight: 72
                background: Rectangle {
                    radius: width / 2
                    color: appState === "live" ? "#F44336" : "#4CAF50"
                }
                enabled: appState !== "analysing"
                text: appState === "live" ? "■" : appState === "ready" ? "▶" : appState === "summary" ? "↻" : "…"
                font.pixelSize: 28
                onClicked: appState === "live" ? stopRecording() : startRecording()
            }

            Item { Layout.fillWidth: true }

            Item {
                visible: appState === "summary"
                Layout.preferredWidth: 120
            }
        }
    }

**Points d'attention :**

- Le contenu défile dans la zone centrale. La fenêtre PC minimale mesure 960 × 640 px.
- `WarningBanner` visible seulement si `warningText !== ""`, hauteur 0 sinon.
- `MicroLevelMeter` et `CalibrationGauge` suffisent en direct. `SetupScreen` regroupe le contrôle du micro avant la prise et le choix du métronome.
- Les quatre `ScoreCard` sont réservées au bilan. Les valeurs constantes du squelette illustrent la maquette. Les lier au modèle de bilan, y compris les motifs d’indisponibilité.
- `RhythmChart` et `PowerChart` utilisent la même chronologie et les états de confiance propres à chaque critère.
- Le bouton central est **rond** (72 px), toujours à la même place (centre de la barre d'action).
- **Pas de bouton Cycle** dans la barre d'action (cycle fixe 8 en MVP).
- **Icônes SVG monochromes** (pas d'emoji) : remplacer `■`, `↻`, `⚙`, `📊` par des `Image` SVG ou des `Shape`.

---

## 8. Ce qui n'est PAS dans le MVP visuel

À garder pour la phase 3 (ou plus tard) :

- **Graphique par position dans le cycle** (CDC § 3.6) → phase 3.
- **Réglage du cycle** (4, 6, 8, 12, 16, 18) → phase 3 (cycle fixe 8 en MVP).
- La mesure du décalage entre les mains est suspendue sans échéance.
- **Historique** → phase 3 (écran séparé, bouton dans la barre d'action).
- **Réglages** → phase 3 (menu séparé, icône ⚙ dans la barre d'état).
- **Bascule clair/sombre** → hors MVP.
- **Mode portrait PC** → hors MVP (le portrait est réservé à Android).
- **Gestes tactiles** (swipe, pinch) → hors MVP (souris uniquement).

---

## 9. Raccourcis clavier (MVP, PC)

| Touche | Action |
|---|---|
| Espace | Démarrer ou arrêter, sauf pendant l’édition du nom d’exercice ou l’analyse |
| Échap | Retour / Fermer |

**Raccourcis phase 3** (à ajouter plus tard) :

| Touche | Action |
|---|---|
| S | Basculer Scores / Valeurs |
| C | Changer le cycle |
| H | Historique |

---

## 10. Points à trancher (phase 3)

- Tailles des cartes du bilan et organisation sur smartphone en portrait.
- **Interaction sur les graphes** : tap sur un point pour voir la valeur + réécouter (CDC § 3.6). À implémenter en phase 3.
- **Animation** : transitions live ↔ bilan (fondu, glissement ?). Proposition : fondu 200 ms, sobre.
- **Accessibilité** : contraste, taille de police, navigation clavier. À traiter en phase 3.
- **Icônes SVG** : choisir le set (Feather, Material Symbols, ou custom) et la taille (16, 20, 24 px).

---

## 11. Références au CDC

- **§ 3.2.1 et 3.8** — Préparation, jauge indicative et bilan de référence.
- **§ 3.2.7 et 3.5.5** — États de confiance, motifs et effectifs utilisés par critère.
- **§ 3.4** — Jeu à une ou deux mains sans identification des mains.
- **§ 3.5 et 3.6** — Quatre cartes, modes Scores/Valeurs et graphiques.
- **§ 3.7 et 4** — Pauses exclues et convention de signe, avance à droite et retard à gauche.
