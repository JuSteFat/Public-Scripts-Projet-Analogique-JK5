import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

CSV_FILE = 'simu_commutation_upgrade_precis.csv' 
COL_TIME = 'Time'
COL_IC = 'I(Q6:c)'
COL_VIN = 'V(E:+)' 

def calculate_switching_times(file_path):
    try:
        data = pd.read_csv(file_path, header=0)
        data.columns = [col.strip() for col in data.columns]
        data.rename(columns={
            data.columns[0]: 'Time',
            data.columns[1]: 'Ic',
            data.columns[2]: 'Vin'
        }, inplace=True)

        print("Les 5 premières lignes des données chargées :")
        print(data.head())
        print("\nInformation sur les colonnes :", data.columns)


        ic_max = data['Ic'].max()
        ic_min = data['Ic'].min()
        vin_max = data['Vin'].max()
        
        ic_10_percent = ic_min + 0.1 * (ic_max - ic_min)
        ic_90_percent = ic_min + 0.9 * (ic_max - ic_min)
        vin_50_percent = 0.5 * vin_max

        print(f"\n--- Niveaux détectés ---")
        print(f"Courant Collecteur Max (I_on): {ic_max*1e3:.2f} mA")
        print(f"Seuil 10% Ic: {ic_10_percent*1e3:.2f} mA")
        print(f"Seuil 90% Ic: {ic_90_percent*1e3:.2f} mA")
        print(f"Seuil 50% Vin: {vin_50_percent:.2f} V")
        print("--------------------------\n")

        # 3. Trouver les instants des transitions
        
        rising_edge_indices = data.index[(data['Vin'] < vin_50_percent) & (data['Vin'].shift(-1) > vin_50_percent)]
        falling_edge_indices = data.index[(data['Vin'] > vin_50_percent) & (data['Vin'].shift(-1) < vin_50_percent)]
        
        if falling_edge_indices.empty or rising_edge_indices.empty:
            print("Erreur : Impossible de trouver les fronts montants/descendants. Vérifiez les données.")
            return

        t_off_start = data['Time'][falling_edge_indices[0]]
        t_on_start = data['Time'][rising_edge_indices[0]]

        t_90_off_data = data[(data['Time'] > t_off_start) & (data['Ic'] < ic_90_percent)]
        t_90_off = t_90_off_data['Time'].iloc[0]
        t_s = t_90_off - t_off_start

        t_10_off_data = data[(data['Time'] > t_90_off) & (data['Ic'] < ic_10_percent)]
        t_10_off = t_10_off_data['Time'].iloc[0]
        t_f = t_10_off - t_90_off

        t_off_total = t_s + t_f
        
        t_10_on_data = data[(data['Time'] > t_on_start) & (data['Ic'] > ic_10_percent)]
        t_10_on = t_10_on_data['Time'].iloc[0]
        t_d = t_10_on - t_on_start

        t_90_on_data = data[(data['Time'] > t_10_on) & (data['Ic'] > ic_90_percent)]
        t_90_on = t_90_on_data['Time'].iloc[0]
        t_r = t_90_on - t_10_on

        t_on_total = t_d + t_r

        print("--- Résultats des Temps de Commutation ---")
        print(f"Temps d'extinction (Turn-OFF):")
        print(f"  Temps de stockage (t_s): {t_s * 1e9:.2f} ns")
        print(f"  Temps de descente (t_f): {t_f * 1e9:.2f} ns")
        print(f"  TOTAL T_off: {t_off_total * 1e9:.2f} ns\n")
        
        print(f"Temps d'allumage (Turn-ON):")
        print(f"  Temps de retard (t_d): {t_d * 1e9:.2f} ns")
        print(f"  Temps de montée (t_r): {t_r * 1e9:.2f} ns")
        print(f"  TOTAL T_on: {t_on_total * 1e9:.2f} ns")
        print("------------------------------------------")

        fig_on, ax1_on = plt.subplots(figsize=(10, 7))
        
        # Tracer les signaux
        ax1_on.plot(data['Time'] * 1e6, data['Ic'] * 1e3, label='Courant de Collecteur Ic (mA)', color='dodgerblue')
        ax1_on.set_xlabel('Temps (µs)')
        ax1_on.set_ylabel('Courant de Collecteur (mA)', color='dodgerblue')
        ax1_on.tick_params(axis='y', labelcolor='dodgerblue')
        ax1_on.grid(True)
        
        ax2_on = ax1_on.twinx()
        ax2_on.plot(data['Time'] * 1e6, data['Vin'], label='Tension de commande Vin (V)', color='red', linestyle='--')
        ax2_on.set_ylabel('Tension de Commande (V)', color='red')
        ax2_on.tick_params(axis='y', labelcolor='red')

        ax1_on.axhline(y=ic_10_percent*1e3, color='grey', linestyle=':', label='Seuil 10% Ic')
        ax1_on.axhline(y=ic_90_percent*1e3, color='black', linestyle=':', label='Seuil 90% Ic')
        
        ax1_on.axvline(x=t_on_start*1e6, color='green', linestyle='--')
        ax1_on.axvline(x=t_10_on*1e6, color='green', linestyle='--')
        ax1_on.axvline(x=t_90_on*1e6, color='green', linestyle='--')
        
        y_pos_td = ic_10_percent*1e3 * 0.5 
        y_pos_tr = (ic_10_percent + ic_90_percent)*1e3 / 2 
        ax1_on.annotate(f't_d = {t_d*1e9:.1f} ns', xy=((t_on_start + t_10_on)/2*1e6, y_pos_td), color='green', ha='center')
        ax1_on.annotate(f't_r = {t_r*1e9:.1f} ns', xy=((t_10_on + t_90_on)/2*1e6, y_pos_tr), color='green', ha='center')
        
        margin_on = t_on_total * 0.5 
        ax1_on.set_xlim((t_on_start - margin_on) * 1e6, (t_90_on + margin_on) * 1e6)
        ax1_on.set_ylim(ic_min * 1e3 * 1.1, ic_max * 1e3 * 1.1)
        
        plt.title('Analyse de la Commutation (Turn-ON)')
        ax1_on.legend(loc='upper left')
        ax2_on.legend(loc='upper right')

        fig_off, ax1_off = plt.subplots(figsize=(10, 7))

        ax1_off.plot(data['Time'] * 1e6, data['Ic'] * 1e3, label='Courant de Collecteur Ic (mA)', color='dodgerblue')
        ax1_off.set_xlabel('Temps (µs)')
        ax1_off.set_ylabel('Courant de Collecteur (mA)', color='dodgerblue')
        ax1_off.tick_params(axis='y', labelcolor='dodgerblue')
        ax1_off.grid(True)
        
        ax2_off = ax1_off.twinx()
        ax2_off.plot(data['Time'] * 1e6, data['Vin'], label='Tension de commande Vin (V)', color='red', linestyle='--')
        ax2_off.set_ylabel('Tension de Commande (V)', color='red')
        ax2_off.tick_params(axis='y', labelcolor='red')

        ax1_off.axhline(y=ic_10_percent*1e3, color='grey', linestyle=':', label='Seuil 10% Ic')
        ax1_off.axhline(y=ic_90_percent*1e3, color='black', linestyle=':', label='Seuil 90% Ic')
        
        ax1_off.axvline(x=t_off_start*1e6, color='orange', linestyle='--')
        ax1_off.axvline(x=t_90_off*1e6, color='orange', linestyle='--')
        ax1_off.axvline(x=t_10_off*1e6, color='orange', linestyle='--')
        
        y_pos_ts = ic_90_percent*1e3 * 1.05 
        y_pos_tf = (ic_10_percent + ic_90_percent)*1e3 / 2 
        ax1_off.annotate(f't_s = {t_s*1e9:.1f} ns', xy=((t_off_start + t_90_off)/2*1e6, y_pos_ts), color='orange', ha='center')
        ax1_off.annotate(f't_f = {t_f*1e9:.1f} ns', xy=((t_90_off + t_10_off)/2*1e6, y_pos_tf), color='orange', ha='center')

        margin_off = t_off_total * 0.5 
        ax1_off.set_xlim((t_off_start - margin_off) * 1e6, (t_10_off + margin_off) * 1e6)
        ax1_off.set_ylim(ic_min * 1e3 * 1.1, ic_max * 1e3 * 1.1)
        
        plt.title('Analyse de la Commutation (Turn-OFF)')
        ax1_off.legend(loc='upper left')
        ax2_off.legend(loc='upper right')
        
        plt.show()

    except FileNotFoundError:
        print(f"Erreur : Le fichier '{file_path}' n'a pas été trouvé.")
    except Exception as e:
        print(f"Une erreur est survenue : {e}")

if __name__ == '__main__':
    calculate_switching_times(CSV_FILE)