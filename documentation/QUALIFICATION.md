# Programme de qualification — avant un nouveau PCB

Les seuils sont des objectifs de développement, pas des spécifications garanties. Conserver les données brutes et les conditions réelles. Voir aussi les protocoles détaillés dans le dossier 0.6.

| Ordre | Test | Critère de passage / relevé |
|---:|---|---|
| 0 | Identification de chaque piézo et câble (déconnecté, LCR, fréquence de mesure, tension d'essai) | Cp/Cc documentés, configuration choisie |
| 1 | Inspection hors tension : soudures, polarités, points haute Z, étoile, isolation jack | Aucun court-circuit ou erreur de connexion |
| 2 | Alimentation symétrique isolée limitée en courant | Rails stables, courant cohérent, absence d'échauffement anormal |
| 3 | Offset et bruit avec source capacitive blindée, gain 0 puis 20 dB | Offset de sortie cible <20 mV avant raccordement ; plancher de mesure connu |
| 4 | Balayage 20 Hz–20 kHz aux gains adaptés | ±0,2 dB autour de 1 kHz comme cible pour un réglage adapté ; rapporter aussi gain absolu |
| 5 | Bruit 20 Hz–20 kHz non pondéré | Cible ≤2 µV RMS référé source 10 nF/100 pF/10 MΩ, gain 20 dB ; instrument de mesure suffisamment silencieux |
| 6 | THD+N et IMD à différents niveaux, charges et fréquences | Cible PRO ≤0,003 % THD+N à +4 dBu/1 kHz, à confirmer ; pas de claim HYBRIDE |
| 7 | Crête d'entrée, écrêtage, offset, récupération et stabilité HF | Mesure par rail ; ne pas supposer que le calcul d'enveloppe démontre l'absence de surcharge |
| 8 | Diaphonie A/B et boucles de masse TS/TRS | Cible PRO ≤−90 dB à 1 kHz, préciser charge, signal et résultat |
| 9 | Susceptibilité RF/50 Hz, microphonie et mouvement de câble | Comparer écran ouvert/fermé et les configurations réelles |
| 10 | Impulsions piézo avec source contrôlée ; ESD normalisée en laboratoire | Récupération et absence de dommage ; aucune décharge improvisée sur instrument |
| 11 | A/B d'écoute égalisé en niveau sur Kotamo et daxophone | Captures non traitées, prise mécanique comparable, comparaison aveugle |
| 12 | Ajustement mécanique et fixation, impression 1:1, montage à blanc | Cotes pièces et câble vérifiées, gabarit contrôlé, pas de contrainte sur pile |
| 13 | Étape ultérieure : charge, batterie, convertisseur et LDO | Qualification électrique et thermique, ne pas intégrer tant que non validés |

Point de départ audio : deux canaux indépendants ; monter V sur A (10 MΩ, gain nominal 20 dB), Q sur B (470 pF / 100 MΩ ou 1 nF / 47 MΩ selon Cp). Le réglage se fait hors tension. Commencer par une source et un signal faibles, vérifier au banc avant connexion à une interface. RME Fireface 802 : entrée ligne, sans phantom, mesurer son loopback ; ne pas attribuer le bruit de chaîne au seul préampli.

## Tableau de relevé à remplir
Date, version, canal, mode V/Q, capteur, montage, Cp nF (fréquence), câble, Cc pF, R/Cf, gain réglé, gain mesuré à 1 kHz, rails, charge, offset DC, EIN, écart 20 Hz/20 kHz, THD+N, crête, diaphonie, conditions, instruments, fichier brut et observations. Indiquer « non mesuré » pour toute colonne non caractérisée.
