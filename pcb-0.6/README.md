# 0.6 PRO/P2 — carte audio de recherche

Projet KiCad 10 et scripts historiques extraits du dossier d'origine. Ouvrir `pcb/PIEZO-PRE-0.6-PRO.kicad_pro`. Voir `LISEZ-MOI.txt`, `CABLAGE.txt`, `AUXILIARY.md`, `QUALIFICATION.md`, `RISQUES.csv`, les rapports `pcb/DRC-final.txt` / `pcb/ERC.txt` et les résultats sous `tests/`.

Le PCB double mono 120×52 mm à quatre couches est une étude routée et vérifiée numériquement. Le rapport DRC final annonce zéro violation/non-connecté/erreur d'empreinte selon les contrôles activés ; lire les règles ignorées. La revue P2→P3 séparée contient l'audit PCB strict ; les contrôles ERC ignorés restent à considérer. Pas de validation électrique, mécanique ou CEM réelle ; le module auxiliaire et la recharge ne sont pas un sous-ensemble routé complet.

Les éléments de revue volumineux (HTML, SVG de carte et schéma, export XML) sont conservés dans le [dossier 0.6 original](../archives/PIEZO-PRE-0.6-PRO-Dossier.zip). Aucun changement de routage à ce dépôt. Les scripts historiques étaient adaptés à leur environnement KiCad et peuvent nécessiter des chemins locaux différents ; les rapports ne doivent pas être interprétés comme des nouveaux tests effectués lors de l'import.
