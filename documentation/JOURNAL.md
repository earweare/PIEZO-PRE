# Journal de recherche — état au 30 décembre 2026

## Intention
Conserver la vibration instrumentale plutôt que lui imposer un caractère. La transparence inclut une réponse mesurable, une réserve dynamique pour les impacts, une faible contribution électronique, une bonne immunité aux parasites, et une construction réparable. Ce ne sont pas encore des spécifications commerciales.

## Chronologie des études
| Version | Apport | Réserve principale |
|---|---|---|
| 0.1 M | Première architecture analogique et maquette | Étude initiale |
| 0.2 M | Composants, 90 liaisons, câblage et gabarits | Cosses réelles à identifier, pas de PCB définitif |
| 0.3 M / A0 | Miniaturisation et carte mono 60×34 mm, modes V/Q | Puissance et charge non routées |
| 0.4 DUO | Deux A0 et deux modules de régulation, architecture rechargeable | Layout HF des régulateurs et autonomie non qualifiés |
| 0.5 PRO / P1 | Double canal sur une carte 102×46 mm ; comparaison ±9/12/15 V | LDO, découpage et routage à éprouver |
| 0.6 PRO / P2 | Carte 120×52 mm plus robuste, ±12 V nominal, protections et rails | Auxiliaire non routé ; aucune validation physique |
| Revue P2→P3 | Audit strict PCB et trois distributions mécaniques | Ce ne sont pas trois nouveaux PCB routés |
| 0.7 LAB | Comparaison Mudhar, PURE FET, PRO V/Q ; 7 975 cas | Modèles petit signal et bruit, valeurs typiques |
| 0.7 HYBRIDE | Deux modules d'atelier OPA1656, une architecture commune, 8 140 cas | Pas de PCB routé, ni recharge intégrée ni essais physiques |

## Ce que l'on retient du circuit Mudhar
Le schéma de Richard Mudhar introduit une topologie simple, un étage non inverseur, un gain fixe et une polarisation à mi-alimentation. Il sert de point de comparaison, pas de schéma copié dans le dépôt. Le NE5534 à entrée bipolaire, son réseau de polarisation de 1 MΩ et le condensateur de liaison donnent des compromis différents des entrées FET et rails symétriques du projet. Les sources du modèle ne reproduisent pas une image tierce.

## Tension V versus charge Q
Modèle de source : charge générée par le transducteur, capacité propre Cp en parallèle, capacité de câble Cc, pertes et parasitages idéalisés. En tension, Cc et les capacités d'entrée peuvent atténuer la tension absolue, même si la courbe normalisée paraît plate. L'impédance de polarisation fixe avec les capacités l'atténuation basse fréquence. En charge, Cf fixe principalement le rapport Q/Cf ; Rf reconstitue le point de fonctionnement et le pôle basse fréquence. Une résistance série de protection trop élevée peut limiter l'aigu pour un grand Cp. Le mode charge inverse la polarité. La réponse mécanique du système capteur/instrument demeure en dehors du modèle.

Réglages de départ HYBRIDE : Cp 0,1–0,47 nF → Q/Cf 470 pF/Rf 100 MΩ (gain adapté aux transitoires) ; Cp 1 nF → Q/Cf 1 nF/Rf 47 MΩ ; Cp 2,2 nF → V/22 MΩ ; Cp 4,7–100 nF → V/10 MΩ. Mesurer Cp et le câble, et vérifier la marge de crête. Les très hautes résistances imposent propreté et contrôle de fuite : un nanoampère à 100 MΩ produit 100 mV.

## Référence numérique commune (non mesurée)
Cp 10 nF, Cc 100 pF, gain d'étage nominal 20 dB (~20,8 dB pour Mudhar), 20 Hz–20 kHz :
| Modèle | Réponse relative à 20 Hz | EIN source RMS |
|---|---:|---:|
| Mudhar, NE5534 | −2,25 dB | 6,85 µV |
| 0.6 PRO V, rails ±12 V | −0,038 dB | 1,55 µV |
| 0.7 HYBRIDE V, rails ±8,5 V modélisés | −0,027 dB | 1,47 µV |

Ce petit avantage numérique HYBRIDE ne prouve pas une supériorité audible. La 0.6 vise une dynamique supérieure ; la 0.7 privilégie simplicité et isolement des causes de bruit. La 0.7 utilise un OPA1656 par canal et les paramètres typiques apparentés de l'OPA1655 ; offset, fuites réelles, diodes non linéaires, stabilité, distorsion, bruit du convertisseur et couplage mécanique ne sont pas validés. Les 16 115 configurations sont des cas numériques entre LAB et HYBRIDE, pas autant de prototypes. Le test de régression compare 960 cas communs avec la 0.6 (écart max observé 0,00005 dB gain et 20 Hz, 0,00876 µV EIN).

## Blindage et alimentation
Jacks d'entrée TS isolés, écran sur boîtier métallique, retour signal local et étoile unique. Sortie TRS à impédance symétrisée (pas de signal inversé sur ring). TVS proche du jack et retour châssis court ; secondaire faible fuite. Ne pas prétendre à une protection ESD ni phantom avant test. La protection est un compromis capacité/fuite/robustesse ; elle ne doit pas être supprimée sans qualification. Ne pas relier la garde V à la sortie amplifiée.

Les piles offrent une référence sans convertisseur. Un moyen externe symétrique isolé peut être testé séparément. La recharge lithium et le convertisseur font partie d'une étape ultérieure : qualifier rendement, bruit, température, protection, seuil de décharge, séparation charge/marche et montage réel. La 0.5 comparait ±9, ±12, ±15 V mais ±15 V n'est pas une configuration réalisable avec les modules de puissance choisis. Ne pas confondre comparaison de rails et alimentation validée.

## Décisions ouvertes
- Capacité réelle, niveau de crête, mode et longueur de câble pour chaque capteur.
- Mesures V/Q à gain réel égal, avec source et interface de mesure caractérisées.
- Offset DC, oscillations, réponse, bruit, THD+N, IMD, diaphonie, récupération transitoire, boucle de masse et microphonie.
- Vérification mécanique sur composants physiques et intégration dans les instruments ; séparer tête de contact et alimentation si pertinent.
- Concevoir un PCB compact seulement quand les choix et protections de la version atelier sont qualifiés.
- Définir licence et politique de publication avec le propriétaire du projet.

Sources techniques utiles : [TI OPA1656](https://www.ti.com/product/OPA1656), [TI NE5534](https://www.ti.com/product/NE5534), [Nexperia BAS116](https://www.nexperia.com/product/BAS116), [Nexperia PESD15VL1BA](https://www.nexperia.com/product/PESD15VL1BA). Les valeurs et références des anciennes nomenclatures sont historiques ; stock, prix, révisions et dimensions doivent être revérifiés avant achat.

## Reprise du dépôt GitHub — 2026-12-30
Les 21 livrables générés retrouvés sont préservés octet pour octet ; leurs SHA-256 sont indexés dans les archives. Au moment de l'import, le code 0.7 a été relancé depuis les sources copiées sous prototype-0.7 : calcul LAB et HYBRIDE, régénération des deux HTML, comparaison binaire avec les HTML d'origine (identiques), vérification de 960 cas communs avec la 0.6 et tests des commandes JavaScript (sur DOM/canvas simulés). Ces vérifications sont reproductibles ; aucune mesure sur appareil ni inspection visuelle des pages dans un navigateur n'a été effectuée pendant cet import.
