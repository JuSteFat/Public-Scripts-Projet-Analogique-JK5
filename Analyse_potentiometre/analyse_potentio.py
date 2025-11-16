import pandas as pd
import numpy as np

NOM_DU_FICHIER_CSV = 'calcul_avec_potentio_config_2_de_0_a_1_AVEC_C1U.csv'
SEUIL_TENSION = 1.65

def calculer_frequence(temps, tension):
    try:
        indices_fronts = np.where(
            (tension[:-1] < SEUIL_TENSION) & (tension[1:] >= SEUIL_TENSION)
        )[0]
        
        temps_des_fronts = temps[indices_fronts + 1]
        
        if len(temps_des_fronts) < 3:
            print(f"  Alerte: Pas assez de fronts détectés ({len(temps_des_fronts)}).")
            return np.nan
        
        t_front_2 = temps_des_fronts[1]
        t_front_3 = temps_des_fronts[2]
        
        periode = t_front_3 - t_front_2
        
        if periode <= 0:
            print("  Alerte: Période invalide.")
            return np.nan
            
        frequence = 1.0 / periode
        return frequence
        
    except Exception as e:
        print(f"  Erreur lors du calcul: {e}")
        return np.nan

print(f"Lecture du fichier '{NOM_DU_FICHIER_CSV}'...")
try:
    data = pd.read_csv(NOM_DU_FICHIER_CSV, skipinitialspace=True)
except FileNotFoundError:
    print(f"ERREUR: Fichier '{NOM_DU_FICHIER_CSV}' non trouvé.")
    print("Veuillez vérifier le nom du fichier à la ligne 6 du script.")
    exit()
except Exception as e:
    print(f"ERREUR inattendue lors de la lecture du CSV: {e}")
    exit()

data.columns = data.columns.str.strip()

valeurs_setpos = np.linspace(0, 1, 11)

try:
    temps_data = data['Time'].values
except KeyError:
    print("ERREUR: Impossible de trouver la colonne 'Time' après nettoyage.")
    print(f"Colonnes détectées: {list(data.columns)}")
    print("Vérifiez le fichier CSV.")
    exit()


resultats = []

print("Analyse des 11 simulations...")
for i in range(1, 12):
    nom_colonne = f'(V(Vout))@{i}'
    set_pos_actuel = valeurs_setpos[i-1]
    
    print(f"  Calcul pour SetPos = {set_pos_actuel:.1f} (colonne '{nom_colonne}')...")
    
    try:
        tension_data = data[nom_colonne].values
    except KeyError:
        print(f"  ERREUR: Colonne '{nom_colonne}' non trouvée.")
        print("  Arrêt de l'analyse.")
        break
    
    freq = calculer_frequence(temps_data, tension_data)
    
    if not np.isnan(freq):
        resultats.append(freq)
        print(f"    -> Fréquence = {freq / 1000:.2f} kHz")
    else:
        print("    -> Échec du calcul de fréquence.")

if resultats:
    f0min = min(resultats)
    f0max = max(resultats)
    
    print("\n" + "="*30)
    print("      RÉSULTATS FINAUX")
    print("="*30)
    print(f"f0min: {f0min / 1000:.2f} kHz")
    print(f"f0max: {f0max / 1000:.2f} kHz")
    
    f0_centre_estimee = np.mean(resultats)
    plage_ajustement = (f0max - f0min) / f0_centre_estimee
    print(f"\nPlage d'ajustement: {plage_ajustement * 100:.1f}%")
    
    if plage_ajustement >= 0.5:
        print("✅ Objectif de plage d'ajustement (+/- 25%) atteint.")
    else:
        print("❌ Objectif de plage d'ajustement (+/- 25%) NON atteint.")
else:
    print("\n" + "!"*30)
    print("  ERREUR: Aucun calcul de fréquence n'a réussi.")
    print("  Vérifiez votre simulation ou le seuil de tension dans le script.")
    print("!"*30)
