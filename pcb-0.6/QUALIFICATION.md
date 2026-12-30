# Qualification P2 — critères de classe professionnelle
Le modèle simule le transfert linéaire et le bruit référé à la source ; il ne mesure ni THD, ni intermodulation, ni microphonie, ni CEM. Le modèle d'enveloppe ne certifie pas la stabilité LDO ou la sécurité du pack. Ne pas passer en fabrication série ni annoncer de spécification commerciale avant mesures.
 
| Étape | Essai | Critère de passage / cible |
|---|---|---|
| 1 | Inspection composants, polarités, DNP, continuité et isolation boîtier, étoile unique | 100% conformité schéma ; pas de court-circuit |
| 2 | Alimentation labo limitée, module aux charges fictives 25/35/50mA par rail, Vin 3,3/3,7/4,2/5V | Régime stable, pas de décrochage, marge régulateurs à vérifier |
| 3 | Mesurer tension et capacité effective des CIN/COUT/CSET sous polarisation | CIN ≥10µF cible ; paire COUT ≥10µF ; CSET ≥4,7µF ; vérifier oscillation et température |
| 4 | Test ARM/STOP, quatre PG séparément interrompus, batterie basse, perte brutale source, reconnexion | Relais ouverts au défaut ; pas de restart sans ARM ; pas de claquement audible ; ordre chronologique sur oscillo |
| 5 | Sinus 20Hz–20kHz, 0/10/20/30dB, Cp 0,1 à 100nF et Cc 0 à 1000pF | Réponse dans ±0,2dB si configuration adaptée ; relever gain absolu et coupures, pas seulement 1kHz |
| 6 | Mesure bruit 20Hz–20kHz non pondéré, sources capacitives blindées, entrée sans capteur et avec capteur | ≤2µV RMS référé source pour référence 10nF, 100pF, 10M, 20dB ; chaîne de mesure suffisamment silencieuse |
| 7 | THD+N et IMD à +4dBu (et à plusieurs niveaux, charges 2k/10k), 20Hz/1kHz/20kHz | Cible THD+N ≤0,003% à +4dBu/1kHz ; IMD à publier ; mesurer plancher interface seule |
| 8 | Niveau avant écrêtage 10k TRS, marge thermiques aux rails | Cible ≥+19dBu à 1kHz avec THD ≤0,1% ; aucune oscillation sur 10m câble |
| 9 | Diaphonie A/B pilotage alternative, canal voisin faible signal, TRS puis TS | Cible ≤−90dB à 1kHz, mesurer également 20kHz ; configuration sortie spécifiée |
| 10 | Spectre jusqu'à quelques MHz, perturbation 50Hz, téléphone, Wi-Fi, alimentation externe, batterie | Documenter raies, aucun bruit audible/mesurable anormal ; vérifier cage ouverte/fermée |
| 11 | Impulsions piézo contrôlées : charges, récupération, transitoires de rails | Protection et récupération vérifiées sur source d'essai limitée ; ESD normalisée en laboratoire, pas de test improvisé sur instrument |
| 12 | Tapotement boîtier, jacks, câbles, condensateurs, fixation capteurs | Pas de microphonie parasite significative ; comparer fixation externe/interne isolée mécaniquement |
| 13 | Autonomie réelle sur batterie, cycles charge, température, NTC et arrêt bas | Pas de gonflement ni échauffement excessif ; autonomie mesurée, chargeur conforme fiche pack |
| 14 | Cotations réelles, montage à blanc, traction et mouvement, vibrations transport | Pas de pincement, batterie démontable, aucune pièce sous contrainte ; gabarit vérifié par impression |
| 15 | Écoute et enregistrement aveugle A/B sur Kotamo, daxophone, petits disques, plaques et contact très faible | Évaluer transparence, bruits mécaniques, saturation et rendu des transitoires ; contrôle par prises non normalisées puis égalisées en niveau |
 
RME Fireface 802 : entrée ligne, gain réglé/étalonné, pas de 48V ; vérifier loopback indépendamment. Pour bruit très faible, analyseur à étage indépendant faible bruit et blindage ; les capacités de la Fireface ne suffisent pas forcément à démontrer les cibles. Ne pas confondre résidu interface et bruit du préampli. Références de mesure, température, charge et impédance de capteur à archiver.
