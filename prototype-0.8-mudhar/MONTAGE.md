# PIEZO 0.8 MUDHAR — banc externe, deux voies
Étude dérivée de la topologie de Richard Mudhar (articles référencés ci-dessous), pas reproduction de sa carte. Pas de mesures physiques. Trois configurations de la même platine à pastilles individuelles, une seule à monter par canal. NE5532P (version DIP8) ou OPA1656ID sur adaptateur SOIC8→DIP8, brochage double standard. Un circuit double suffit pour deux voies identiques. Pour A/B simultané entre technologies : deux platines indépendantes, une moitié active par puce, moitié libre en suiveur entrée + à AGND, entrée − à sortie. Remplacement hors tension, après décharge. Vérifier orientation et brochage exacts.

## Alimentation
Banc dual régulé, isolé du secteur par son fabricant ; aucun secteur dans le boîtier. Trois conducteurs VP / STAR 0V / VN, détrompés et repérés. Première mise sous tension ±12 V mesurés au circuit, limite 30 mA par rail pour une platine stéréo (ajuster après mesure). Comparer ±9 et ±15 V ; pour NE5532 la limite recommandée TI est ±15 V, ne jamais dépasser même transitoirement ; rail nominal réglé un peu en dessous si tolérance. Ne pas utiliser deux sorties non isolées en série sans autorisation du constructeur. Utiliser uniquement basse tension à l'intérieur du boîtier. Pas de recharge. Connecteur final à choisir ; au banc borniers isolés, alimentation coupée pendant connexion. Ne jamais utiliser jack TRS audio pour alimentation.

Si l'on souhaite une protection de polarité au banc : diode Schottky 1N5819 sur chaque rail, VP source→anode, cathode→VP local ; VN source→cathode, anode→VN local. 0V directement STAR. Mesurer les rails APRÈS diodes. Fusible adapté par rail et courant limité ; ces diodes ne sont pas une protection complète contre erreur de câblage. 47µF/35V + 100nF par rail vers STAR ; localement 10µF/35V + 100nF par rail au plus près broches 8/4. Polarité : condensateurs VP→AGND + VP ; AGND→VN + AGND. STAR à châssis une seule fois, retour AGND court. Pas de masse virtuelle.

## Un canal : mode BJT (NE5532P) ou FET (OPA1656ID)
J IN TS isolé, sleeve→AGND, TIP→RAW. TVS PESD15VL1BA (nominal 16 pF) entre RAW et châssis au jack. RAW→4,7k→IN+ ; Rbias IN+→AGND (BJT 330k ou 1M ; FET 5,1M/10M/22M). Deux BAS116, D+ anode IN+, cathode VP ; D− anode VN, cathode IN+. Courant et énergie des coups piézo, fuites et mise hors tension à qualifier. Ne pas utiliser de plaque d'essais à ressorts pour haute Z. Pin3 A+, pin2 A−, pin1 Aout ; pin5 B+, pin6 B−, pin7 Bout, pin8 VP, pin4 VN.
Rf entre OUT et IN− : 2,15k (10 dB), 9,09k (20 dB), 30,1k (30 dB). Rg 1k de IN− vers nœud Cg ; Cg 100µF bipolaire/35V vers AGND : gain DC = 1, gain AC variable. À 0dB Rg/Cg retirés et Rf pontée. NE5532 et OPA1656 compensés à gain unité ; NE5534 seul n'est pas proposé comme substitution simple (brochage simple et compensation).
OUT → 100Ω → condensateur 47µF **bipolaire** /35V → TIP sortie TRS. AGND → 100Ω → même type/valeur de condensateur bipolaire → RING. TIP et RING chacun 100k vers AGND après condensateur. SLEEVE→châssis. Impédances de sortie nominalement symétrisées; tolérances, ESR et impédance de sortie réelle à vérifier. Utiliser une entrée ligne TRS, jamais phantom 48V. TS compatible (ring relié sleeve).
À 1M, NE5532 : courant de polarisation typ 200nA ≈200mV d'écart DC à l'entrée ; max 800nA, donc ≈800mV avant prise en compte des autres erreurs. Le condensateur de sortie est donc maintenu. Ne pas excéder 1M en BJT pour le premier montage; les valeurs supérieures sont des scénarios de stress. En FET, 10pA typ sur 10M ≈0,1mV mais la contamination, le flux et la fuite des clamps peuvent dominer. Condensateurs bipolaires Cg et Csortie nécessaires : polarité DC non garantie en alimentation symétrique.

## Variante DIRECT (OPA1656 exclusivement)
Cgs retiré/remplacé par pont (Rg 1k directement AGND), les deux condensateurs de sortie pontés, résistances 100Ω et 100k conservées. Pas de condensateur dans le trajet. Gain DC = gain AC ; surveiller l'offset à chaque gain et avec capteur. Ne jamais connecter interface si offset >20mV (cible de banc, pas une norme). Réduire gain et nettoyer si échec; le cas stress 1nA dans 10M amplifié ×10 dépasse déjà la cible. La version FET couplée est plus sûre pour la première écoute. 

## Construction
Platine à pastilles individuelles (réserve 82×40 mm, pas PCB routé), boîtier métallique env. 120×80×35 mm pour deux voies et quatre gros jacks. Cotes indicatives, pas de gabarit à percer ; vérifier les quatre jacks, condensateurs bipolaires, câblage et connecteur avant conception mécanique. Coax très court du jack au nœud RAW, ne pas croiser rails et entrées. Rbias/diodes près des entrées, propreté et isolement. Pas de commutateur sur nœud haute Z au premier montage. Pas de liaison masse-châssis multiple. 
## Tests
1. Inspection/polarité, mesure continuité, courant limité, tension rail, référence étoile. Sans interface, oscillo haute bande et sonde courte pour vérifier oscillations. 
2. Offset OUT **avant et après** Csortie, à chaque gain. Attendre la stabilisation, couper monitoring à la mise sous/hors tension.
3. Injecter une tension connue à travers des condensateurs de test 0,1–100nF, noter capacité câble réelle. Comparer à 1kHz, 20Hz, 20kHz, bruit RMS 20Hz–20kHz. Mesurer le loopback RME Fireface 802 sur entrée ligne sans 48V. 
4. Mesurer THD+N et IMD à +4dBu et la crête avant écrêtage aux rails 9/12/15 (rails locaux mesurés), avec charge 10k et 2k. 
5. Comparer BJT et FET à gain réel égal sur Kotamo et daxophone. Mesurer bruit mécanique, diaphonie, oscillation, RF/EMI, fuites/humidité et récupération sur impulsions contrôlées. Pas de test ESD improvisé.
6. Si résultats satisfaisants, réaliser un routage PCB et affiner le boîtier. Aucun montage validé actuellement.

## Sources
- Richard Mudhar, low noise amplifier : https://www.richardmudhar.com/piezo-contact-microphone-hi-z-amplifier-low-noise-version/
- Version stéréo et mesures : https://www.richardmudhar.com/blog/piezo-contact-mic-amplifier-measurements/
- TI NE5532 : https://www.ti.com/lit/ds/symlink/ne5532.pdf ; TI NE5534 : https://www.ti.com/lit/ds/symlink/ne5534.pdf
- TI OPA1656 : https://www.ti.com/lit/ds/symlink/opa1655.pdf
- Nexperia PESD15VL1BA : https://www.nexperia.com/product/PESD15VL1BA ; BAS116 : https://www.nexperia.com/product/BAS116
