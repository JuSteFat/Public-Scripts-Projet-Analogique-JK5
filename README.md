# Annexe - Scripts Python du Projet Analogique

Ce dépôt contient les scripts Python utilisés pour l'analyse des données et la génération de graphiques dans le cadre du projet d'électronique analogique "Liaison Optique Infrarouge", dont le rapport de référence est `rapport.tex`.

## Description des Scripts

Les codes listés ci-dessous ont permis de traiter les données issues des simulations (PSpice) et des mesures expérimentales (oscilloscope) afin de valider les performances des différents étages de l'émetteur.

### 1. `Analyse_potentiometre/analyse_potentio.py`

Ce script analyse les données de simulation PSpice concernant la plage de réglage du VCO.

**Fonctionnement :**
- Il lit un fichier `.csv` exporté depuis une simulation PSpice de type "Parametric Sweep" où la position du potentiomètre de réglage est variée.
- Pour chaque position, il calcule la fréquence d'oscillation du signal de sortie.
- Il affiche en console la plage de fréquence obtenue ($f_{min}$, $f_{max}$) et la plage d'ajustement en pourcentage, permettant de valider la spécification du cahier des charges.

### 2. `fft/trace_fft.py`

Ce script est dédié à l'analyse spectrale du signal FM généré par le VCO.

**Fonctionnement :**
- Il lit un fichier `.csv` contenant les données d'une analyse FFT exportées depuis un oscilloscope.
- Il détecte automatiquement la fréquence de la porteuse ($f_0$) et les pics des bandes latérales.
- Il calcule l'espacement entre les bandes latérales pour vérifier la fréquence de modulation ($f_m$).
- Il génère et sauvegarde un graphique (`graphique_analyse_fft_fm.png`) qui superpose le spectre mesuré, les pics détectés et les fréquences harmoniques théoriques ($f_0 \pm n \cdot f_m$), offrant une validation visuelle de la modulation FM.

### 3. `tps_commu_bipolaire/calcul_tps_commut.py`

Ce script a été utilisé pour analyser les performances de commutation du transistor bipolaire commandant la diode électroluminescente (DEL).

**Fonctionnement :**
- Il lit un fichier `.csv` issu d'une simulation PSpice du circuit de commande.
- Il analyse le courant de collecteur (`Ic`) en réponse à un signal de commande en tension (`Vin`).
- Il calcule les temps de commutation caractéristiques du transistor :
    - Temps de montée ($t_r$) et temps de retard à l'allumage ($t_d$).
    - Temps de descente ($t_f$) et temps de stockage ($t_s$).
- Il génère des graphiques détaillés pour visualiser les phases de "Turn-ON" et "Turn-OFF".

## Dépendances

Pour exécuter ces scripts, les bibliothèques Python suivantes sont nécessaires :
- `pandas`
- `numpy`
- `matplotlib`
- `scipy`

Elles peuvent être installées via la commande suivante :
```bash
pip install pandas numpy matplotlib scipy
```
