# Réglages de départ pour capteurs passifs

Modèle linéaire : câble 100pF, charge TRS 10kΩ, gain étage 20dB, ±12V. Le gain total varie en Q en fonction de Cp/Cf; il faut choisir le gain et Cf en fonction de la tension de crête, pas seulement du bruit. Mesurer Cp et le niveau crête réels. 100MΩ demande un contrôle des fuites et de l’humidité; Q inverse la polarité.

|Cp (nF)|Mode|R entrée MΩ / Cf nF|Écart max (dB)|EIN µV RMS|Crête source V|
|---:|:---:|---:|---:|---:|---:|
|0.1|Q|1|0.134|11.796|9.922|
|0.22|Q|1|0.134|5.512|4.510|
|0.47|V|100|0.093|2.154|1.223|
|1|Q|1|0.134|1.485|0.992|
|2.2|Q|1|0.134|0.918|0.451|
|4.7|Q|1|0.134|0.702|0.211|
|10|V|10|0.038|1.553|1.003|
|22|V|10|0.017|1.539|0.998|
|47|V|10|0.013|1.534|0.995|
|100|V|10|0.012|1.532|0.994|

Valeurs-guides, ni réglage universel ni preuve matérielle. Un très petit capteur exige une minimisation de Cc et des capacités parasites, et ne satisfait pas nécessairement la cible EIN de 2µV.
