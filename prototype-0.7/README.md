# 0.7 HYBRIDE / LAB — sources reproductibles

Ne pas confondre les maquettes d'implantation avec un PCB routé. Deux modules à pastilles indépendantes ; ouvrir HYBRIDE-MONTAGE.md et HYBRIDE-CABLAGE.csv avant de câbler. Les gabarits SVG sont dimensionnés physiquement en mm, avec étalon à vérifier.

## Générer les simulateurs HTML hors ligne

Python 3 et NumPy 2 (fonction trapezoid), Node.js pour la vérification d'interface simulée.
Depuis ce répertoire :
```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python model.py
python hybrid_run.py
python build_html.py
python verify.py ../pcb-0.6/tests/sweep_rails.csv
node verify-ui.js
node verify-hybrid-ui.js
python mechanical.py
python create_schematic.py
```
Si le CSV de la 0.6 n'est pas extrait, lancer `python verify.py` sans argument : tests de cohérence réalisés, mais pas de régression historique. Les HTML produits sont autonomes ; ouvrir via Firefox/Safari. Les scripts Node utilisent un DOM/canvas simulé, pas un vrai navigateur.

Le fichier pro_reference.py reprend le modèle linéaire issu de la 0.6 ; model.py compare Mudhar, PURE FET et PRO V/Q ; hybrid_run.py adapte le modèle au montage d'atelier. resultats.csv et hybride-resultats.csv contiennent les valeurs calculées ; les fichiers JSON alimentent les pages. Le calcul ne reproduit pas de macromodèle transistor, THD, capteurs mécaniques, ni la stabilité d'alimentation. Les rapports d'exécution initiaux sont conservés.
