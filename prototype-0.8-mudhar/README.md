# PIEZO-PRE 0.8 MUDHAR — alimentation externe
Piste parallèle au 0.7 HYBRIDE, inspirée de la version stéréo NE5532 de Richard Mudhar, adaptée à des rails symétriques et grands jacks. Externe isolée et régulée ; première mise sous tension ±12 V locaux, comparaison ±9/12/15 V (NE5532 ±15 V maximum recommandé, vérifier après protection et tolérances).
- MONTAGE.md : schéma par réseaux, brochages, précautions, alimentation et procédure.
- CABLAGE.csv : liste de connexions ; BOM.csv : achats sans prix ni vérification stock.
- PIEZO-PRE-0.8-MUDHAR.html : simulateur autonome interactif, 9955 cas AC / 29700 scénarios rail.
- resultats.csv : résultats détaillés ; simulation.txt et verification.txt : résultats / tests.
- model.py/pro_reference.py : modèles hérités 0.7 ; mudhar_lab.py : nouvelles simulations utilisant le même moteur de calcul. Modèle NE5532 fondé sur courbes/valeurs typiques TI, pas macro-modèle SPICE. Les capacités des protections et de montage sont estimées, pas des mesures.
- Les valeurs de headroom sont des enveloppes conservatrices, pas des limites d'écrêtage mesurées. Le scénario DC utilise une fuite 1nA arbitraire de stress ainsi que le courant de polarisation max à 25°C; DIRECT exige mesure d'offset. Pas de validation THD, CEM, stabilité ou sécurité impulsion.
- Les fichiers de simulation ne sont pas un nouveau PCB routé ni un bon à fabriquer. Dimensions indicatives ; les composants réels restent à mesurer.

## Reproduire
Python 3, NumPy 2, Node.js (tests de l'interface sur DOM/canvas simulés). 
```sh
python mudhar_lab.py
python verify.py
python build_html.py
node verify-ui.js
```
Le dossier ne publie pas l'image originale du schéma de Mudhar. Références dans MONTAGE.md.
