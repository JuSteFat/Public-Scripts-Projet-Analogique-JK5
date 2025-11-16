import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
import numpy as np



fichier_csv = 'scope_dbv.csv'


FM_THEORIQUE = 1000.0  # 1 kHz = 1000 Hz



MIN_PEAK_HEIGHT = -75


MIN_PEAK_DISTANCE = 20


try:
    df = pd.read_csv(fichier_csv, header=1)
    df['Hertz'] = pd.to_numeric(df['Hertz'])
    df['dBV'] = pd.to_numeric(df['dBV'])

    peaks, properties = find_peaks(df['dBV'], 
                                   height=MIN_PEAK_HEIGHT, 
                                   distance=MIN_PEAK_DISTANCE)
    
    peak_freqs = df['Hertz'].iloc[peaks]
    peak_amps = df['dBV'].iloc[peaks]

    if len(peaks) == 0:
        print("Erreur : Aucun pic détecté. Essayez d'abaisser 'MIN_PEAK_HEIGHT'.")
        exit()

    carrier_idx_loc = np.argmax(peak_amps)
    carrier_freq = peak_freqs.iloc[carrier_idx_loc]
    carrier_amp = peak_amps.iloc[carrier_idx_loc]

    print("--- Analyse du Spectre FM ---")
    print(f"Porteuse (f0) détectée à : {carrier_freq/1000:.3f} kHz ({carrier_amp:.2f} dBV)")

    print("\nBandes latérales détectées :")
    sideband_spacings = []
    
    for f, a in zip(peak_freqs, peak_amps):
        if f == carrier_freq:
            continue
            
        spacing = np.abs(f - carrier_freq)
        multiple_n = spacing / FM_THEORIQUE
        
        print(f"  - Pic à {f/1000:.3f} kHz ({a:.2f} dBV)")
        print(f"    -> Espacement : {spacing:.1f} Hz")
        print(f"    -> Multiple de fm : {multiple_n:.2f} (devrait être proche d'un entier)")
        
        if multiple_n > 0.5: 
             sideband_spacings.append(spacing / round(multiple_n))

    if sideband_spacings:
        fm_measured = np.mean(sideband_spacings)
        print(f"\nFréquence de modulation (fm) mesurée (moyenne) : {fm_measured:.2f} Hz")
        print(f"(Théorique : {FM_THEORIQUE} Hz)")
    
    
    
    plt.figure(figsize=(15, 8))
    
    plt.plot(df['Hertz'], df['dBV'], label='Données FFT (scope_dbv.csv)')
    
    plt.plot(peak_freqs, peak_amps, 'x', color='red', markersize=10, 
             label='Pics détectés')
    
    plt.annotate(f'Porteuse $f_0$
{carrier_freq/1000:.2f} kHz',
                 xy=(carrier_freq, carrier_amp),
                 xytext=(carrier_freq, carrier_amp + 5),
                 arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=8),
                 ha='center')

    max_n = int(np.ceil( (df['Hertz'].max() - carrier_freq) / FM_THEORIQUE ))
    min_n = int(np.floor( (df['Hertz'].min() - carrier_freq) / FM_THEORIQUE ))

    for n in range(min_n, max_n + 1):
        if n == 0: continue 
        
        freq_theorique = carrier_freq + n * FM_THEORIQUE
        plt.axvline(x=freq_theorique, color='gray', linestyle='--', linewidth=0.8,
                    label='Théorie $f_0 \pm n \cdot f_m$' if n == 1 else "")

    plt.legend()
    plt.title(f'Analyse FFT du Signal FM (f0={carrier_freq/1000:.2f} kHz, fm={FM_THEORIQUE/1000:.1f} kHz)')
    plt.xlabel('Fréquence (Hertz)')
    plt.ylabel('Amplitude (dBV)')
    
    plt.ticklabel_format(style='plain', axis='x')
    
    plt.grid(True, which='both', linestyle=':', linewidth=0.5)
    
    nom_fichier_plot = 'graphique_analyse_fft_fm.png'
    plt.savefig(nom_fichier_plot)
    print(f"\nGraphique d'analyse sauvegardé sous : {nom_fichier_plot}")


except FileNotFoundError:
    print(f"Erreur : Le fichier '{fichier_csv}' n'a pas été trouvé.")
except Exception as e:
    print(f"Une erreur est survenue : {e}")
