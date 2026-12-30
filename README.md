# PIEZO-PRE

Préamplificateur analogique pour microphones de contact piézoélectriques — recherche et prototypage d'atelier.

Le projet vise une captation transparente, peu bruyante et fiable des vibrations de corps solides : Kotamo, daxophone, cordes, lames, membranes et autres instruments expérimentaux. La capacité du capteur et celle du câble font partie de la chaîne de mesure ; le préampli ne doit pas imposer une coloration non choisie.

**Statut : recherche en cours. Aucun prototype physique caractérisé, aucun bon à fabriquer en série.** Les résultats numériques sont des calculs de transfert petit signal et de bruit ; ils ne sont ni des mesures de THD+N ni des preuves de conformité CEM, ESD ou de sûreté batterie.

## Point de départ recommandé
- [0.7 HYBRIDE — montage à deux modules](prototype-0.7/HYBRIDE-MONTAGE.md) : OPA1656, mode tension ou charge configuré par soudure, jacks 6,35 mm, alimentation symétrique de référence sur deux piles 9 V. Pas de recharge lithium intégrée à ce stade.
- [Schémas V/Q](prototype-0.7/HYBRIDE-SCHEMAS.svg), [câblage](prototype-0.7/HYBRIDE-CABLAGE.csv), [nomenclature](prototype-0.7/HYBRIDE-BOM.csv) et [gabarit de fond](prototype-0.7/HYBRIDE-GABARIT-FOND.svg).
- [Reproduire les calculs et les pages HTML](prototype-0.7/README.md).

## Deux pistes complémentaires

| Piste | But | État |
|---|---|---|
| 0.7 HYBRIDE | Banc de référence réparable, fabrication à la main | Modèles AC/bruit, câblage et réserves mécaniques ; essais physiques à faire |
| 0.6 PRO/P2 | Carte double mono 4 couches, intégration et recharge futures | PCB audio routé, rapports ERC/DRC archivés ; auxiliaire et validation réelle incomplets |

[Sources KiCad 0.6](pcb-0.6/) · [Journal de recherche](documentation/JOURNAL.md) · [Plan de qualification](documentation/QUALIFICATION.md) · [Archives historiques](archives/README.md)

## Précautions

Ne pas connecter une sortie à une entrée avec alimentation fantôme 48 V. Utiliser une entrée ligne, vérifier la composante continue avant branchement, couper le monitoring lors des mises sous/hors tension. Pas de circuit de charge Li-ion improvisé. Confirmer polarités, dimensions physiques, brochages et valeurs avant soudure/perçage. Ne pas traiter les gabarits comme des plans de pièces fabricants vérifiés.

Ce dépôt conserve les résultats et les hypothèses, y compris les impasses. Les documents originaux sont archivés par version ; une proposition plus récente ne prouve pas automatiquement qu'une précédente est obsolète. La licence de réutilisation n'est pas définie à ce stade.
