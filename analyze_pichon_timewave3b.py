#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANALYSEUR CYCLES PICHON-TIMEWAVE - ÉDITION AVANCÉE
Version 3.1 - Signatures de fonctions corrigées
"""

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from datetime import datetime, timedelta
import argparse
import sys
import os
from tqdm import tqdm
from colorama import init, Fore, Back, Style
import warnings
warnings.filterwarnings('ignore')

# Import local modules
try:
    from timewave_zero_tk4a import compute_timewave
    TW_AVAILABLE = True
except ImportError:
    print(f"{Fore.YELLOW}⚠️ Module timewave_zero_tk4a non trouvé. Mode Timewave désactivé.{Style.RESET_ALL}")
    TW_AVAILABLE = False

# Initialisation Colorama pour couleurs console
init(autoreset=True)

# ============================================================================
# 🎨 CONFIGURATION DES COULEURS ET STYLES
# ============================================================================
class ColorConsole:
    """Classe pour affichage coloré et animé dans la console"""
    
    @staticmethod
    def print_header(text):
        print(f"\n{Back.CYAN}{Fore.BLACK}{'='*80}{Style.RESET_ALL}")
        print(f"{Back.CYAN}{Fore.BLACK}{text:^80}{Style.RESET_ALL}")
        print(f"{Back.CYAN}{Fore.BLACK}{'='*80}{Style.RESET_ALL}\n")
    
    @staticmethod
    def print_step(step_num, total_steps, text):
        progress = f"[{step_num}/{total_steps}]"
        print(f"{Fore.GREEN}▶ {progress} {Fore.CYAN}{text}{Style.RESET_ALL}")
    
    @staticmethod
    def print_success(text):
        print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")
    
    @staticmethod
    def print_warning(text):
        print(f"{Fore.YELLOW}⚠ {text}{Style.RESET_ALL}")
    
    @staticmethod
    def print_error(text):
        print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")
    
    @staticmethod
    def print_info(text):
        print(f"{Fore.BLUE}ℹ {text}{Style.RESET_ALL}")
    
    @staticmethod
    def progress_bar(iterable, desc="", total=None):
        """Barre de progression stylée"""
        return tqdm(iterable, desc=f"{Fore.MAGENTA}{desc}{Style.RESET_ALL}", 
                   bar_format="{l_bar}{bar:40}{r_bar}", 
                   ncols=80, ascii=" █")
    
    @staticmethod
    def print_ascii_art():
        art = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════════════════╗
{Fore.CYAN}║{Fore.MAGENTA}                    CYCLO-ANALYSEUR PICHON 3.1                    {Fore.CYAN}║
{Fore.CYAN}║{Fore.YELLOW}           Analyse des cycles historiques de Jean-Charles Pichon     {Fore.CYAN}║
{Fore.CYAN}╚══════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
        """
        print(art)

# ============================================================================
# 📊 FONCTIONS DE CHARGEMENT ET PRÉTRAITEMENT
# ============================================================================
def load_ontic_events(json_path):
    """Charge les événements historiques depuis un fichier JSON"""
    ColorConsole.print_info(f"Chargement des données depuis: {json_path}")
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        events = []
        skipped = 0
        
        for item in ColorConsole.progress_bar(data, "Analyse des événements"):
            if 'date_debut' in item and item['date_debut']:
                try:
                    dt_str = item['date_debut'].split('T')[0]
                    if dt_str.startswith('-'):
                        skipped += 1
                        continue
                    
                    dt = datetime.fromisoformat(dt_str)
                    if not (1 <= dt.year <= 9999):
                        skipped += 1
                        continue
                    
                    delta = item.get('delta_estime', {}).get('pendant', 0.5)
                    weight = item.get('importance', 1.0)
                    
                    # Extraire des métadonnées supplémentaires
                    metadata = {
                        'nom': item.get('nom', 'Inconnu'),
                        'categorie': item.get('categorie', 'Non catégorisé'),
                        'description': item.get('description', ''),
                        'importance': float(weight)
                    }
                    
                    events.append((dt, float(delta), metadata))
                except Exception as e:
                    skipped += 1
                    continue
        
        events = sorted(events, key=lambda x: x[0])
        
        ColorConsole.print_success(f"{len(events)} événements chargés ({skipped} ignorés)")
        
        # Statistiques
        if events:
            years = [e[0].year for e in events]
            ColorConsole.print_info(f"Période couverte: {min(years)} - {max(years)}")
            ColorConsole.print_info(f"Événements par siècle: {len(events) / ((max(years) - min(years)) / 100):.1f}")
        
        return events
        
    except Exception as e:
        ColorConsole.print_error(f"Erreur lors du chargement: {e}")
        return []

def generate_pichon_cycles(zero_date, T_major=2140, T_minor=1070, 
                          delta_major=100, delta_minor=50, 
                          start_year=1, end_year=2200):
    """Génère les cycles de Pichon"""
    ColorConsole.print_info("Génération des cycles de Pichon...")
    
    cycles = []
    current = zero_date
    
    with ColorConsole.progress_bar(range(100), "Calcul des phases") as pbar:
        while current.year <= end_year:
            # Calcul des limites de phase
            asc_end = current + timedelta(days=int((T_minor - delta_minor) * 365.25))
            desc_end = current + timedelta(days=int((T_major + delta_major) * 365.25))
            
            # Création des phases
            asc_phase = {
                "type": "ascendant",
                "nom": "Phase Spirituelle",
                "start": max(current, datetime(start_year, 1, 1)),
                "end": min(asc_end, datetime(end_year, 12, 31)),
                "transition": current,
                "cycle_num": len(cycles) // 2 + 1
            }
            
            desc_phase = {
                "type": "descendant",
                "nom": "Phase Matérielle",
                "start": max(asc_end, datetime(start_year, 1, 1)),
                "end": min(desc_end, datetime(end_year, 12, 31)),
                "transition": asc_end,
                "cycle_num": len(cycles) // 2 + 1
            }
            
            # Ajout des phases valides
            if asc_phase["start"] < asc_phase["end"]:
                cycles.append(asc_phase)
            
            if desc_phase["start"] < desc_phase["end"]:
                cycles.append(desc_phase)
            
            # Passage au cycle suivant
            current = desc_end
            
            if current.year > 9999:
                break
            
            pbar.update(1)
    
    # Filtrage final
    cycles = [c for c in cycles if 1 <= c["start"].year <= 9999 and 1 <= c["end"].year <= 9999]
    
    ColorConsole.print_success(f"{len(cycles)} phases générées ({len(cycles)//2} cycles complets)")
    
    # Statistiques des cycles
    if cycles:
        durations = [(c['end'] - c['start']).days / 365.25 for c in cycles]
        ColorConsole.print_info(f"Durée moyenne phase: {np.mean(durations):.1f} ans")
        ColorConsole.print_info(f"Durée totale couverte: {(cycles[-1]['end'] - cycles[0]['start']).days / 365.25:.1f} ans")
    
    return cycles

def compute_timewave_data(start_dt, end_dt, zero_date, num_points=2000):
    """Calcule les données Timewave"""
    if not TW_AVAILABLE:
        ColorConsole.print_warning("Timewave non disponible - génération de données simulées")
        
        # Génération de données simulées pour test
        total_days = (end_dt - start_dt).days
        dates = [start_dt + timedelta(days=int(i)) 
                for i in np.linspace(0, total_days, num_points)]
        
        # Pattern cyclique simulé
        days_from_zero = [(zero_date - d).days for d in dates]
        novelty = np.sin(np.array(days_from_zero) / 67.29 * 2 * np.pi) * 2
        novelty += np.sin(np.array(days_from_zero) / 365.25 * 2 * np.pi) * 0.5
        novelty += np.random.normal(0, 0.2, len(novelty))
        
        return pd.DataFrame({
            'datetime': dates,
            'novelty': novelty
        }).set_index('datetime')
    
    ColorConsole.print_info("Calcul de la Timewave Zero...")
    
    try:
        with ColorConsole.progress_bar(range(100), "Génération Timewave") as pbar:
            data = compute_timewave(start_dt, end_dt, zero_date, num_points=num_points)
            pbar.update(100)
        
        valid_data = [d for d in data if 1 <= d['datetime'].year <= 9999]
        df = pd.DataFrame(valid_data).set_index('datetime')
        
        ColorConsole.print_success(f"Timewave calculée: {len(df)} points")
        ColorConsole.print_info(f"Nouveauté min: {df['novelty'].min():.3f}, max: {df['novelty'].max():.3f}")
        
        return df
        
    except Exception as e:
        ColorConsole.print_error(f"Erreur Timewave: {e}")
        return pd.DataFrame()

# ============================================================================
# 📈 FONCTIONS DE VISUALISATION MULTIPLES (SIGNATURES CORRIGÉES)
# ============================================================================
def plot_combined_timeline(timewave_df, events, cycles, start_dt, end_dt, output_dir="output"):
    """Graphique combiné: Timewave + Cycles + Événements"""
    ColorConsole.print_step(1, 8, "Création de la timeline combinée")
    
    fig, axes = plt.subplots(2, 1, figsize=(16, 10), 
                            gridspec_kw={'height_ratios': [3, 1]}, 
                            constrained_layout=True)
    
    # --- Graphique principal (Timewave) ---
    ax1 = axes[0]
    
    # Courbe Timewave
    if not timewave_df.empty:
        ax1.plot(timewave_df.index, timewave_df['novelty'], 
                color='#4A90E2', linewidth=2, label="Nouveauté (Timewave Zero)", 
                alpha=0.8, zorder=5)
    
    # Événements avec taille selon importance
    event_dates = []
    event_values = []
    event_sizes = []
    event_colors = []
    
    for ev_date, weight, meta in events:
        if start_dt <= ev_date <= end_dt:
            event_dates.append(ev_date)
            if not timewave_df.empty and ev_date in timewave_df.index:
                event_values.append(timewave_df.loc[ev_date, 'novelty'])
            else:
                event_values.append(0)
            
            # Taille selon importance
            importance = meta.get('importance', 1)
            size = 30 + importance * 50
            event_sizes.append(size)
            
            # Couleur selon catégorie
            cat = meta.get('categorie', 'Autre')
            color_map = {
                'Politique': '#FF6B6B',
                'Militaire': '#C44569',
                'Culturel': '#786FA6',
                'Scientifique': '#63CDDA',
                'Religieux': '#F8A5C2',
                'Autre': '#778CA3'
            }
            event_colors.append(color_map.get(cat, '#778CA3'))
    
    if event_dates:
        scatter = ax1.scatter(event_dates, event_values, 
                             s=event_sizes, c=event_colors, 
                             alpha=0.7, zorder=10, edgecolors='white', 
                             linewidth=1, label="Événements")
    
    # Cycles de Pichon
    for cycle in cycles:
        if cycle["end"] < start_dt or cycle["start"] > end_dt:
            continue
        
        color = '#2ECC71' if cycle["type"] == "ascendant" else '#E67E22'
        alpha = 0.15 if cycle["type"] == "ascendant" else 0.1
        ax1.axvspan(cycle["start"], cycle["end"], 
                   color=color, alpha=alpha, zorder=0)
    
    # Transitions
    for cycle in cycles:
        t = cycle["transition"]
        if start_dt <= t <= end_dt:
            ax1.axvline(t, color='gray', linestyle='--', 
                       linewidth=1, alpha=0.6, zorder=1)
    
    ax1.set_title("Timewave Zero + Cycles de Pichon + Événements Historiques", 
                 fontsize=16, fontweight='bold', pad=20)
    ax1.set_ylabel("Niveau de Nouveauté", fontsize=12)
    ax1.grid(True, linestyle='--', alpha=0.3, zorder=0)
    ax1.set_xlim(start_dt, end_dt)
    ax1.margins(x=0)
    
    # Légende personnalisée
    from matplotlib.patches import Patch
    legend_elements = [
        plt.Line2D([0], [0], color='#4A90E2', lw=2, label='Timewave Zero'),
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#FF6B6B', 
                  markersize=10, label='Événements (taille = importance)'),
        Patch(facecolor='#2ECC71', alpha=0.15, label='Phase Ascendante (Spirituelle)'),
        Patch(facecolor='#E67E22', alpha=0.1, label='Phase Descendante (Matérielle)'),
        plt.Line2D([0], [0], color='gray', linestyle='--', lw=1, label='Transition')
    ]
    ax1.legend(handles=legend_elements, loc='upper left', 
              frameon=True, facecolor='white', framealpha=0.95, 
              fontsize=10, ncol=2)
    
    # --- Graphique inférieur (Densité d'événements) ---
    ax2 = axes[1]
    
    # Histogramme temporel des événements
    event_years = [e[0].year for e in events if start_dt <= e[0] <= end_dt]
    if event_years:
        years_range = range(start_dt.year, end_dt.year + 1)
        year_counts = {year: 0 for year in years_range}
        for year in event_years:
            if year in year_counts:
                year_counts[year] += 1
        
        ax2.bar(years_range, [year_counts[y] for y in years_range], 
               color='#3498DB', alpha=0.7, width=0.8)
        
        # Lissage
        from scipy.ndimage import gaussian_filter1d
        smoothed = gaussian_filter1d([year_counts[y] for y in years_range], sigma=2)
        ax2.plot(years_range, smoothed, color='#2980B9', linewidth=2, alpha=0.9)
    
    ax2.set_xlabel("Année", fontsize=12)
    ax2.set_ylabel("Nombre d'événements", fontsize=12)
    ax2.grid(True, linestyle='--', alpha=0.2)
    ax2.set_xlim(start_dt.year, end_dt.year)
    
    # Sauvegarde
    output_path = os.path.join(output_dir, "01_timeline_combinee.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    ColorConsole.print_success(f"Timeline sauvegardée: {output_path}")
    return output_path

def plot_cycle_analysis(timewave_df, events, cycles, start_dt, end_dt, output_dir="output"):
    """Analyse détaillée des cycles"""
    ColorConsole.print_step(2, 8, "Analyse des cycles")
    
    fig = plt.figure(figsize=(18, 12))
    
    # --- 1. Durée des cycles ---
    ax1 = plt.subplot(2, 3, 1)
    asc_durations = []
    desc_durations = []
    
    for cycle in cycles:
        duration = (cycle['end'] - cycle['start']).days / 365.25
        if cycle['type'] == 'ascendant':
            asc_durations.append(duration)
        else:
            desc_durations.append(duration)
    
    bars = ax1.bar(['Ascendants', 'Descendants'], 
                  [np.mean(asc_durations), np.mean(desc_durations)],
                  color=['#2ECC71', '#E67E22'], alpha=0.8)
    
    # Ajout des valeurs
    for bar, dur in zip(bars, [np.mean(asc_durations), np.mean(desc_durations)]):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                f'{dur:.1f} ans', ha='center', va='bottom', fontweight='bold')
    
    ax1.set_title("Durée moyenne des phases", fontweight='bold')
    ax1.set_ylabel("Années")
    ax1.grid(True, alpha=0.3, axis='y')
    
    # --- 2. Événements par phase ---
    ax2 = plt.subplot(2, 3, 2)
    
    events_by_phase = {'ascendant': 0, 'descendant': 0}
    importance_by_phase = {'ascendant': [], 'descendant': []}
    
    for ev_date, _, meta in events:
        for cycle in cycles:
            if cycle['start'] <= ev_date <= cycle['end']:
                events_by_phase[cycle['type']] += 1
                importance_by_phase[cycle['type']].append(meta.get('importance', 1))
                break
    
    bars = ax2.bar(list(events_by_phase.keys()), list(events_by_phase.values()),
                  color=['#2ECC71', '#E67E22'], alpha=0.8)
    
    for bar, count in zip(bars, events_by_phase.values()):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f'{count}', ha='center', va='bottom', fontweight='bold')
    
    ax2.set_title("Nombre d'événements par type de phase", fontweight='bold')
    ax2.set_ylabel("Nombre d'événements")
    ax2.grid(True, alpha=0.3, axis='y')
    
    # --- 3. Importance moyenne des événements ---
    ax3 = plt.subplot(2, 3, 3)
    
    avg_importance = {
        'ascendant': np.mean(importance_by_phase['ascendant']) if importance_by_phase['ascendant'] else 0,
        'descendant': np.mean(importance_by_phase['descendant']) if importance_by_phase['descendant'] else 0
    }
    
    bars = ax3.bar(list(avg_importance.keys()), list(avg_importance.values()),
                  color=['#2ECC71', '#E67E22'], alpha=0.8)
    
    for bar, imp in zip(bars, avg_importance.values()):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                f'{imp:.2f}', ha='center', va='bottom', fontweight='bold')
    
    ax3.set_title("Importance moyenne des événements", fontweight='bold')
    ax3.set_ylabel("Importance (1-5)")
    ax3.grid(True, alpha=0.3, axis='y')
    
    # --- 4. Distribution des événements dans le cycle ---
    ax4 = plt.subplot(2, 3, 4)
    
    positions = []
    for ev_date, _, meta in events:
        for cycle in cycles:
            if cycle['start'] <= ev_date <= cycle['end']:
                cycle_duration = (cycle['end'] - cycle['start']).days
                position = (ev_date - cycle['start']).days / cycle_duration
                positions.append(position)
                break
    
    if positions:
        ax4.hist(positions, bins=20, color='#3498DB', alpha=0.7, edgecolor='black')
        ax4.axvline(0.5, color='red', linestyle='--', alpha=0.7, label='Milieu du cycle')
        ax4.set_xlabel("Position relative dans le cycle (0=début, 1=fin)")
        ax4.set_ylabel("Nombre d'événements")
        ax4.legend()
    ax4.set_title("Distribution des événements dans les cycles", fontweight='bold')
    ax4.grid(True, alpha=0.3)
    
    # --- 5. Cycles à travers l'histoire ---
    ax5 = plt.subplot(2, 3, 5)
    
    for i, cycle in enumerate(cycles[-20:]):  # 20 derniers cycles
        y_pos = i % 2
        color = '#2ECC71' if cycle['type'] == 'ascendant' else '#E67E22'
        ax5.barh(y_pos, (cycle['end'] - cycle['start']).days / 365.25,
                left=cycle['start'].year, color=color, alpha=0.7,
                height=0.4)
    
    ax5.set_xlabel("Année")
    ax5.set_yticks([0, 1])
    ax5.set_yticklabels(['Ascendant', 'Descendant'])
    ax5.set_title("Derniers cycles historiques", fontweight='bold')
    ax5.grid(True, alpha=0.3, axis='x')
    
    # --- 6. Corrélation cycle-événements ---
    ax6 = plt.subplot(2, 3, 6)
    
    # Préparation des données pour heatmap
    cycle_events = {}
    for cycle in cycles:
        key = f"Cycle {cycle['cycle_num']} {cycle['type'][:3]}"
        count = sum(1 for ev_date, _, _ in events 
                   if cycle['start'] <= ev_date <= cycle['end'])
        cycle_events[key] = count
    
    if cycle_events:
        cycles_list = list(cycle_events.keys())[-10:]  # 10 derniers cycles
        counts = [cycle_events[c] for c in cycles_list]
        
        colors = ['#2ECC71' if 'asc' in c else '#E67E22' for c in cycles_list]
        bars = ax6.barh(range(len(cycles_list)), counts, color=colors, alpha=0.8)
        
        ax6.set_yticks(range(len(cycles_list)))
        ax6.set_yticklabels(cycles_list, fontsize=9)
        ax6.set_xlabel("Nombre d'événements")
        
        # Ajout des valeurs
        for bar, count in zip(bars, counts):
            ax6.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                    f'{count}', va='center', fontsize=9)
    
    ax6.set_title("Événements par cycle (10 derniers)", fontweight='bold')
    ax6.grid(True, alpha=0.3, axis='x')
    
    plt.suptitle("ANALYSE STATISTIQUE DES CYCLES DE PICHON", 
                fontsize=18, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, "02_analyse_cycles.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    ColorConsole.print_success(f"Analyse cycles sauvegardée: {output_path}")
    return output_path

def plot_spectral_analysis(timewave_df, events, cycles, start_dt, end_dt, output_dir="output"):
    """Analyse spectrale et fréquentielle"""
    ColorConsole.print_step(3, 8, "Analyse spectrale")
    
    if timewave_df.empty or len(timewave_df) < 100:
        ColorConsole.print_warning("Données insuffisantes pour l'analyse spectrale")
        return None
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # --- 1. Transformée de Fourier ---
    ax1 = axes[0, 0]
    
    # Échantillonnage régulier
    novelty = timewave_df['novelty'].values
    N = len(novelty)
    
    # FFT
    yf = np.fft.fft(novelty)
    xf = np.fft.fftfreq(N, d=1)[:N//2]
    
    # Affichage des 20 premières fréquences significatives
    significant_idx = np.argsort(np.abs(yf[:N//2]))[::-1][:20]
    
    ax1.stem(xf[significant_idx], np.abs(yf[significant_idx])[:20], 
            basefmt=" ", use_line_collection=True)
    ax1.set_xlabel("Fréquence (cycles/point)")
    ax1.set_ylabel("Amplitude")
    ax1.set_title("Transformée de Fourier - 20 fréquences dominantes", fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # --- 2. Autocorrélation ---
    ax2 = axes[0, 1]
    
    from statsmodels.tsa.stattools import acf
    
    nlags = min(100, len(novelty)//4)
    autocorr = acf(novelty, nlags=nlags, fft=True)
    
    ax2.plot(range(len(autocorr)), autocorr, color='#3498DB', linewidth=2)
    ax2.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
    ax2.fill_between(range(len(autocorr)), autocorr, alpha=0.3, color='#3498DB')
    
    # Détection des périodicités
    peaks = np.where((autocorr[1:-1] > autocorr[:-2]) & 
                    (autocorr[1:-1] > autocorr[2:]))[0] + 1
    
    for peak in peaks[:5]:  # 5 premiers pics
        ax2.axvline(x=peak, color='red', linestyle='--', alpha=0.5)
        ax2.text(peak, autocorr[peak], f'{peak}', ha='center', 
                va='bottom', color='red', fontweight='bold')
    
    ax2.set_xlabel("Décalage (lags)")
    ax2.set_ylabel("Autocorrélation")
    ax2.set_title("Autocorrélation de la série temporelle", fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # --- 3. Spectrogramme ---
    ax3 = axes[1, 0]
    
    from scipy import signal
    
    # Calcul du spectrogramme
    f, t, Sxx = signal.spectrogram(novelty, fs=1.0, nperseg=min(256, N//4))
    
    im = ax3.pcolormesh(t, f, np.log10(Sxx + 1e-10), shading='gouraud', cmap='viridis')
    plt.colorbar(im, ax=ax3, label='Log10(Puissance)')
    
    ax3.set_xlabel("Temps (points)")
    ax3.set_ylabel("Fréquence (Hz)")
    ax3.set_title("Spectrogramme (évolution fréquentielle)", fontweight='bold')
    
    # --- 4. Distribution de la nouveauté ---
    ax4 = axes[1, 1]
    
    # Histogramme avec courbe de densité
    sns.histplot(novelty, kde=True, ax=ax4, color='#3498DB', alpha=0.7)
    
    # Lignes statistiques
    mean_val = np.mean(novelty)
    median_val = np.median(novelty)
    std_val = np.std(novelty)
    
    ax4.axvline(mean_val, color='red', linestyle='-', label=f'Moyenne: {mean_val:.3f}')
    ax4.axvline(median_val, color='green', linestyle='--', label=f'Médiane: {median_val:.3f}')
    ax4.axvline(mean_val + std_val, color='orange', linestyle=':', alpha=0.7)
    ax4.axvline(mean_val - std_val, color='orange', linestyle=':', alpha=0.7,
                label=f'±1σ: {std_val:.3f}')
    
    ax4.set_xlabel("Valeur de nouveauté")
    ax4.set_ylabel("Densité")
    ax4.set_title("Distribution statistique de la nouveauté", fontweight='bold')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.suptitle("ANALYSE SPECTRALE ET STATISTIQUE", 
                fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, "03_analyse_spectrale.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    ColorConsole.print_success(f"Analyse spectrale sauvegardée: {output_path}")
    return output_path

def plot_event_clustering(timewave_df, events, cycles, start_dt, end_dt, output_dir="output"):
    """Analyse de clustering des événements"""
    ColorConsole.print_step(4, 8, "Analyse de clustering")
    
    if not events:
        ColorConsole.print_warning("Aucun événement pour le clustering")
        return None
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Préparation des données
    event_dates = [e[0] for e in events]
    event_years = [d.year for d in event_dates]
    event_importance = [e[2].get('importance', 1) for e in events]
    
    # Convertir en jours depuis une date de référence
    ref_date = min(event_dates)
    days_from_ref = [(d - ref_date).days for d in event_dates]
    
    # --- 1. Dendrogramme ---
    ax1 = axes[0, 0]
    
    from scipy.cluster.hierarchy import dendrogram, linkage
    
    try:
        # Création de la matrice de distances (périodicité)
        Z = linkage(np.array(days_from_ref).reshape(-1, 1), method='ward')
        
        # Dendrogramme
        dendrogram(Z, ax=ax1, truncate_mode='lastp', p=30,
                  leaf_rotation=90, leaf_font_size=8)
        
        ax1.set_xlabel("Événements")
        ax1.set_ylabel("Distance")
        ax1.set_title("Dendrogramme des événements (clustering hiérarchique)", 
                     fontweight='bold', pad=20)
        ax1.grid(True, alpha=0.3, axis='y')
        
    except Exception as e:
        ax1.text(0.5, 0.5, f"Erreur dendrogramme:\n{e}", 
                ha='center', va='center', transform=ax1.transAxes)
        ax1.set_title("Dendrogramme (erreur)", fontweight='bold')
    
    # --- 2. K-means clustering ---
    ax2 = axes[0, 1]
    
    from sklearn.cluster import KMeans
    
    try:
        # Préparation des données 2D (année, importance)
        X = np.array(list(zip(event_years, event_importance)))
        
        # K-means avec 3 clusters
        kmeans = KMeans(n_clusters=min(5, len(X)), random_state=42)
        labels = kmeans.fit_predict(X)
        
        # Visualisation
        scatter = ax2.scatter(event_years, event_importance, c=labels, 
                            cmap='viridis', s=50, alpha=0.7, edgecolors='black')
        
        # Centroïdes
        centers = kmeans.cluster_centers_
        ax2.scatter(centers[:, 0], centers[:, 1], c='red', s=200, 
                   alpha=0.8, marker='X', label='Centroïdes')
        
        ax2.set_xlabel("Année")
        ax2.set_ylabel("Importance")
        ax2.set_title("Clustering K-means (année vs importance)", fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
    except Exception as e:
        ax2.text(0.5, 0.5, f"Erreur K-means:\n{e}", 
                ha='center', va='center', transform=ax2.transAxes)
        ax2.set_title("K-means (erreur)", fontweight='bold')
    
    # --- 3. Heatmap temporelle ---
    ax3 = axes[1, 0]
    
    # Création d'une heatmap par siècle
    centuries = list(range(min(event_years)//100*100, max(event_years)//100*100+100, 100))
    century_counts = {c: 0 for c in centuries}
    
    for year in event_years:
        century = (year // 100) * 100
        if century in century_counts:
            century_counts[century] += 1
    
    # Matrice pour heatmap
    heatmap_data = []
    for century in centuries:
        heatmap_data.append([century_counts[century]])
    
    im = ax3.imshow(heatmap_data, cmap='YlOrRd', aspect='auto')
    
    # Étiquettes
    ax3.set_xticks([])
    ax3.set_yticks(range(len(centuries)))
    ax3.set_yticklabels([f"{c}s" for c in centuries])
    
    # Valeurs dans les cellules
    for i, century in enumerate(centuries):
        ax3.text(0, i, f"{century_counts[century]}", 
                ha='center', va='center', color='black' if century_counts[century] < np.max(list(century_counts.values()))/2 else 'white',
                fontweight='bold')
    
    ax3.set_title("Densité d'événements par siècle", fontweight='bold')
    plt.colorbar(im, ax=ax3, label="Nombre d'événements")
    
    # --- 4. Analyse des intervalles ---
    ax4 = axes[1, 1]
    
    # Calcul des intervalles entre événements
    sorted_dates = sorted(event_dates)
    intervals = []
    
    for i in range(1, len(sorted_dates)):
        interval = (sorted_dates[i] - sorted_dates[i-1]).days
        intervals.append(interval)
    
    if intervals:
        # Histogramme des intervalles
        ax4.hist(intervals, bins=50, color='#3498DB', alpha=0.7, edgecolor='black')
        ax4.set_xlabel("Intervalle entre événements (jours)")
        ax4.set_ylabel("Fréquence")
        ax4.set_title("Distribution des intervalles temporels", fontweight='bold')
        
        # Ligne pour la médiane
        median_interval = np.median(intervals)
        ax4.axvline(median_interval, color='red', linestyle='--',
                   label=f'Médiane: {median_interval:.0f} jours')
        
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # Statistiques dans un texte
        stats_text = f"""
        Statistiques des intervalles:
        • Moyenne: {np.mean(intervals):.0f} jours
        • Médiane: {median_interval:.0f} jours
        • Écart-type: {np.std(intervals):.0f} jours
        • Min: {np.min(intervals):.0f} jours
        • Max: {np.max(intervals):.0f} jours
        """
        
        ax4.text(0.02, 0.98, stats_text, transform=ax4.transAxes,
                verticalalignment='top', fontsize=9,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.suptitle("ANALYSE DE CLUSTERING ET DISTRIBUTION DES ÉVÉNEMENTS", 
                fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, "04_clustering_evenements.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    ColorConsole.print_success(f"Clustering sauvegardé: {output_path}")
    return output_path

def plot_predictive_analysis(timewave_df, events, cycles, start_dt, end_dt, output_dir="output"):
    """Analyse prédictive et projections"""
    ColorConsole.print_step(5, 8, "Analyse prédictive")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # --- 1. Projection des cycles futurs ---
    ax1 = axes[0, 0]
    
    # Trouver le dernier cycle
    last_cycle = max(cycles, key=lambda x: x['end'])
    
    # Générer 3 cycles futurs
    future_cycles = []
    current = last_cycle['end']
    
    for i in range(3):
        asc_end = current + timedelta(days=int(1070 * 365.25))
        desc_end = asc_end + timedelta(days=int(2140 * 365.25))
        
        future_cycles.append({
            'type': 'ascendant',
            'start': current,
            'end': asc_end,
            'nom': f'Phase A{i+1}'
        })
        
        future_cycles.append({
            'type': 'descendant',
            'start': asc_end,
            'end': desc_end,
            'nom': f'Phase D{i+1}'
        })
        
        current = desc_end
    
    # Affichage historique + futur
    all_cycles = cycles[-10:] + future_cycles
    
    for i, cycle in enumerate(all_cycles):
        y_pos = i % 3
        color = '#2ECC71' if cycle['type'] == 'ascendant' else '#E67E22'
        alpha = 0.7 if i < 10 else 0.4  # Futur plus transparent
        
        ax1.barh(y_pos, (cycle['end'] - cycle['start']).days / 365.25,
                left=cycle['start'].year, color=color, alpha=alpha,
                height=0.4, edgecolor='black' if i < 10 else 'gray')
        
        # Annotation pour les cycles futurs
        if i >= 10:
            mid_year = cycle['start'].year + (cycle['end'].year - cycle['start'].year) / 2
            ax1.text(mid_year, y_pos, cycle['nom'][-2:], 
                    ha='center', va='center', fontweight='bold')
    
    ax1.set_xlabel("Année")
    ax1.set_yticks([0, 1, 2])
    ax1.set_yticklabels(['Cycle N-2', 'Cycle N-1', 'Cycle N + Futur'])
    ax1.set_title("Projection des cycles futurs (3 cycles)", fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='x')
    
    # Ligne de séparation présent/futur
    current_year = datetime.now().year
    ax1.axvline(current_year, color='red', linestyle='--', alpha=0.7,
               label=f'Présent ({current_year})')
    ax1.legend()
    
    # --- 2. Régression et tendance ---
    ax2 = axes[0, 1]
    
    if not timewave_df.empty and len(timewave_df) > 10:
        # Extraire les données
        dates_num = np.array([d.timestamp() for d in timewave_df.index])
        novelty = timewave_df['novelty'].values
        
        # Régression polynomiale
        coeffs = np.polyfit(dates_num, novelty, 3)
        poly = np.poly1d(coeffs)
        
        # Prévision
        future_dates = pd.date_range(start=timewave_df.index[-1], 
                                    periods=100, freq='D')
        future_timestamps = np.array([d.timestamp() for d in future_dates])
        future_pred = poly(future_timestamps)
        
        # Graphique
        ax2.plot(timewave_df.index, novelty, 'b-', alpha=0.7, label='Données réelles')
        ax2.plot(timewave_df.index, poly(dates_num), 'r--', linewidth=2, 
                label='Régression polynomiale (deg 3)')
        ax2.plot(future_dates, future_pred, 'g:', linewidth=2, 
                label='Projection')
        
        ax2.set_xlabel("Date")
        ax2.set_ylabel("Nouveauté")
        ax2.set_title("Régression et projection de tendance", fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
    
    # --- 3. Analyse des résidus ---
    ax3 = axes[1, 0]
    
    if not timewave_df.empty and len(timewave_df) > 10:
        # Calcul des résidus (différence entre valeur et moyenne mobile)
        window = min(30, len(timewave_df)//10)
        moving_avg = timewave_df['novelty'].rolling(window=window, center=True).mean()
        residuals = timewave_df['novelty'] - moving_avg
        
        # Graphique des résidus
        ax3.plot(timewave_df.index, residuals, 'gray', alpha=0.7, linewidth=0.5)
        ax3.fill_between(timewave_df.index, 0, residuals, 
                        where=(residuals > 0), color='green', alpha=0.3, label='Positif')
        ax3.fill_between(timewave_df.index, 0, residuals, 
                        where=(residuals < 0), color='red', alpha=0.3, label='Négatif')
        
        # Moyenne mobile des résidus
        res_moving_avg = residuals.rolling(window=window, center=True).mean()
        ax3.plot(timewave_df.index, res_moving_avg, 'blue', linewidth=1.5, 
                label='Moyenne mobile')
        
        ax3.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        ax3.set_xlabel("Date")
        ax3.set_ylabel("Résidus (écart à la tendance)")
        ax3.set_title("Analyse des résidus (anomalies locales)", fontweight='bold')
        ax3.legend(loc='upper right')
        ax3.grid(True, alpha=0.3)
    
    # --- 4. Carte de phase (si données cycliques) ---
    ax4 = axes[1, 1]
    
    if not timewave_df.empty and len(timewave_df) > 10:
        # Préparation pour diagramme de phase
        novelty = timewave_df['novelty'].values
        
        # Dérivée numérique (vitesse de changement)
        derivative = np.gradient(novelty)
        
        # Diagramme de phase
        ax4.plot(novelty[:-1], derivative[:-1], 'b-', alpha=0.5, linewidth=0.5)
        
        # Points colorés par densité
        from scipy.stats import gaussian_kde
        
        if len(novelty) > 100:
            # Calcul de la densité
            xy = np.vstack([novelty[:-1], derivative[:-1]])
            z = gaussian_kde(xy)(xy)
            
            # Tri par densité pour meilleur affichage
            idx = z.argsort()
            ax4.scatter(novelty[:-1][idx], derivative[:-1][idx], c=z[idx], 
                       s=20, alpha=0.6, cmap='viridis')
        
        ax4.set_xlabel("Nouveauté")
        ax4.set_ylabel("Dérivée (vitesse de changement)")
        ax4.set_title("Diagramme de phase (état-vitesse)", fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        # Point de référence (dernière valeur)
        ax4.scatter(novelty[-1], derivative[-1], color='red', s=100, 
                   marker='X', label='État actuel', zorder=10)
        ax4.legend()
    
    plt.suptitle("ANALYSE PRÉDICTIVE ET PROJECTIONS", 
                fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, "05_analyse_predictive.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    ColorConsole.print_success(f"Analyse prédictive sauvegardée: {output_path}")
    return output_path

def plot_correlation_matrix(timewave_df, events, cycles, start_dt, end_dt, output_dir="output"):
    """Matrice de corrélation et analyse multivariée"""
    ColorConsole.print_step(6, 8, "Analyse de corrélation")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # --- 1. Corrélations croisées ---
    ax1 = axes[0, 0]
    
    # Préparation des séries temporelles
    if events and not timewave_df.empty:
        # Créer une série d'événements binaires
        event_dates = [e[0] for e in events]
        event_series = pd.Series(1, index=event_dates)
        
        # Rééchantillonner à la fréquence de la timewave
        event_series = event_series.reindex(timewave_df.index, fill_value=0)
        
        # Corrélation croisée
        from scipy import signal
        
        correlation = signal.correlate(timewave_df['novelty'].values, 
                                      event_series.values, mode='same')
        lags = np.arange(-len(correlation)//2, len(correlation)//2)
        
        ax1.plot(lags[:len(correlation)], correlation, 'b-', linewidth=1.5)
        ax1.axvline(x=0, color='red', linestyle='--', alpha=0.5, label='Lag 0')
        
        # Trouver les lags significatifs
        threshold = np.std(correlation) * 2
        significant_lags = np.where(np.abs(correlation) > threshold)[0]
        
        for lag in significant_lags[:5]:  # 5 premiers lags significatifs
            ax1.axvline(x=lags[lag], color='green', linestyle=':', alpha=0.5)
            ax1.text(lags[lag], correlation[lag], f'{lags[lag]}', 
                    ha='center', va='bottom', fontsize=8)
        
        ax1.set_xlabel("Décalage (lags)")
        ax1.set_ylabel("Corrélation croisée")
        ax1.set_title("Corrélation Timewave-Événements", fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
    
    # --- 2. Heatmap de corrélation ---
    ax2 = axes[0, 1]
    
    # Création d'une matrice de caractéristiques
    features = {}
    
    if not timewave_df.empty:
        features['Nouveauté'] = timewave_df['novelty'].values
    
    if events:
        # Nombre d'événements par période (par exemple par décennie)
        event_dates = [e[0] for e in events]
        event_years = [d.year for d in event_dates]
        
        if event_years:
            min_year = min(event_years)
            max_year = max(event_years)
            decades = list(range(min_year//10*10, max_year//10*10+10, 10))
            
            decade_counts = {d: 0 for d in decades}
            for year in event_years:
                decade = (year // 10) * 10
                if decade in decade_counts:
                    decade_counts[decade] += 1
            
            features['Événements/décennie'] = list(decade_counts.values())
    
    # Ajouter des caractéristiques cycliques
    if cycles:
        cycle_lengths = [(c['end'] - c['start']).days / 365.25 for c in cycles]
        features['Durée cycle'] = cycle_lengths
    
    # Création de la matrice de corrélation
    if len(features) >= 2:
        # Harmoniser les longueurs
        min_len = min(len(v) for v in features.values())
        feature_matrix = np.array([v[:min_len] for v in features.values()])
        
        # Calcul de la corrélation
        corr_matrix = np.corrcoef(feature_matrix)
        
        # Heatmap
        im = ax2.imshow(corr_matrix, cmap='coolwarm', vmin=-1, vmax=1, aspect='auto')
        plt.colorbar(im, ax=ax2, label="Coefficient de corrélation")
        
        # Étiquettes
        feature_names = list(features.keys())
        ax2.set_xticks(range(len(feature_names)))
        ax2.set_yticks(range(len(feature_names)))
        ax2.set_xticklabels(feature_names, rotation=45, ha='right')
        ax2.set_yticklabels(feature_names)
        
        # Valeurs dans les cellules
        for i in range(len(feature_names)):
            for j in range(len(feature_names)):
                ax2.text(j, i, f'{corr_matrix[i, j]:.2f}', 
                        ha='center', va='center', 
                        color='white' if abs(corr_matrix[i, j]) > 0.5 else 'black')
        
        ax2.set_title("Matrice de corrélation entre caractéristiques", fontweight="bold")
    
    # --- 3. ACP (Analyse en Composantes Principales) ---
    ax3 = axes[1, 0]
    
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    
    if len(features) >= 3:
        try:
            # Préparation des données
            min_len = min(len(v) for v in features.values())
            X = np.array([v[:min_len] for v in features.values()]).T
            
            # Standardisation
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # ACP
            pca = PCA(n_components=2)
            X_pca = pca.fit_transform(X_scaled)
            
            # Graphique
            scatter = ax3.scatter(X_pca[:, 0], X_pca[:, 1], alpha=0.7, edgecolors='black')
            
            # Flèches des composantes
            for i, (comp1, comp2) in enumerate(zip(pca.components_[0], pca.components_[1])):
                ax3.arrow(0, 0, comp1, comp2, color='r', alpha=0.5, 
                         head_width=0.05, head_length=0.05)
                ax3.text(comp1*1.15, comp2*1.15, feature_names[i], 
                        color='red', ha='center', va='center', fontsize=9)
            
            ax3.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)")
            ax3.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)")
            ax3.set_title("Analyse en Composantes Principales (ACP)", fontweight='bold')
            ax3.grid(True, alpha=0.3)
            ax3.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
            ax3.axvline(x=0, color='gray', linestyle='-', alpha=0.3)
            
        except Exception as e:
            ax3.text(0.5, 0.5, f"Erreur ACP:\n{e}", 
                    ha='center', va='center', transform=ax3.transAxes)
            ax3.set_title("ACP (erreur)", fontweight="bold")
    
    # --- 4. Variance expliquée ---
    ax4 = axes[1, 1]
    
    if len(features) >= 2:
        try:
            # ACP pour variance cumulative
            min_len = min(len(v) for v in features.values())
            X = np.array([v[:min_len] for v in features.values()]).T
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            pca_full = PCA()
            pca_full.fit(X_scaled)
            
            # Variance expliquée cumulative
            cumulative_variance = np.cumsum(pca_full.explained_variance_ratio_)
            
            ax4.bar(range(1, len(cumulative_variance)+1), 
                   pca_full.explained_variance_ratio_, 
                   alpha=0.7, color='skyblue', label='Variance individuelle')
            
            ax4.plot(range(1, len(cumulative_variance)+1), cumulative_variance, 
                    'ro-', linewidth=2, markersize=8, label='Variance cumulative')
            
            # Seuil 95%
            ax4.axhline(y=0.95, color='green', linestyle='--', alpha=0.7, 
                       label='95% variance')
            
            # Annotations
            for i, (indiv, cumul) in enumerate(zip(pca_full.explained_variance_ratio_, cumulative_variance)):
                ax4.text(i+1, indiv+0.01, f'{indiv*100:.1f}%', 
                        ha='center', va='bottom', fontsize=8)
                if i == len(cumulative_variance)-1:
                    ax4.text(i+1, cumul+0.01, f'{cumul*100:.1f}%', 
                            ha='center', va='bottom', fontsize=9, fontweight='bold')
            
            ax4.set_xlabel("Nombre de composantes principales")
            ax4.set_ylabel("Variance expliquée")
            ax4.set_title("Variance expliquée par les composantes", fontweight='bold')
            ax4.legend()
            ax4.grid(True, alpha=0.3, axis='y')
            ax4.set_xticks(range(1, len(cumulative_variance)+1))
            ax4.set_ylim(0, 1.1)
            
        except Exception as e:
            ax4.text(0.5, 0.5, f"Erreur variance:\n{e}", 
                    ha='center', va='center', transform=ax4.transAxes)
            ax4.set_title("Variance (erreur)", fontweight='bold')
    
    plt.suptitle("ANALYSE MULTIVARIÉE ET CORRÉLATIONS", 
                fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, "06_correlation_matrix.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    ColorConsole.print_success(f"Matrice de corrélation sauvegardée: {output_path}")
    return output_path

def plot_summary_report(timewave_df, events, cycles, start_dt, end_dt, output_dir="output", args=None):
    """Rapport de synthèse avec statistiques globales"""
    ColorConsole.print_step(7, 8, "Génération du rapport de synthèse")
    
    fig = plt.figure(figsize=(20, 15))
    
    # Disposition des sous-graphiques
    gs = fig.add_gridspec(4, 4, hspace=0.3, wspace=0.3)
    
    # --- 1. En-tête avec statistiques ---
    ax1 = fig.add_subplot(gs[0, :])
    ax1.axis('off')
    
    # Statistiques globales
    total_events = len(events) if events else 0
    total_cycles = len(cycles) if cycles else 0
    total_years = 0
    if events:
        event_years = [e[0].year for e in events]
        total_years = max(event_years) - min(event_years) if event_years else 0
    
    # Paramètres utilisés
    params_text = f"""
    PARAMÈTRES D'ANALYSE:
    • Période analysée: {start_dt.year} - {end_dt.year}
    • Date zéro Pichon: {args.pichon_zero if args else 'N/A'}
    • Cycles: {args.T_major if args else 2140}/{args.T_minor if args else 1070} ans (±{args.delta[0] if args else 100}/{args.delta[1] if args else 50} ans)
    • Événements chargés: {total_events}
    • Phases générées: {total_cycles}
    • Couverture temporelle: {total_years} ans
    """
    
    # Statistiques des cycles
    cycle_stats = ""
    if cycles:
        asc_cycles = [c for c in cycles if c['type'] == 'ascendant']
        desc_cycles = [c for c in cycles if c['type'] == 'descendant']
        
        asc_durations = [(c['end'] - c['start']).days / 365.25 for c in asc_cycles]
        desc_durations = [(c['end'] - c['start']).days / 365.25 for c in desc_cycles]
        
        cycle_stats = f"""
    STATISTIQUES DES CYCLES:
    • Phases ascendantes: {len(asc_cycles)} (moyenne: {np.mean(asc_durations):.1f} ans)
    • Phases descendantes: {len(desc_cycles)} (moyenne: {np.mean(desc_durations):.1f} ans)
    • Ratio A/D: {len(asc_cycles)/len(desc_cycles) if desc_cycles else 'N/A':.2f}
    • Durée cycle complet: {(np.mean(asc_durations) + np.mean(desc_durations)):.1f} ans
        """
    
    # Statistiques Timewave
    tw_stats = ""
    if not timewave_df.empty:
        novelty = timewave_df['novelty'].values
        tw_stats = f"""
    STATISTIQUES TIMEWAVE:
    • Points calculés: {len(timewave_df)}
    • Nouveauté moyenne: {np.mean(novelty):.3f} ± {np.std(novelty):.3f}
    • Minimum: {np.min(novelty):.3f}, Maximum: {np.max(novelty):.3f}
    • Skewness: {pd.Series(novelty).skew():.3f}, Kurtosis: {pd.Series(novelty).kurtosis():.3f}
        """
    
    # Texte complet
    full_text = f"""
    ╔══════════════════════════════════════════════════════════════════════════╗
    ║                    RAPPORT DE SYNTHÈSE - CYCLO-ANALYSEUR                 ║
    ║                    Version 3.1 • {datetime.now().strftime('%Y-%m-%d %H:%M')}                    ║
    ╚══════════════════════════════════════════════════════════════════════════╝
    
    {params_text}
    
    {cycle_stats}
    
    {tw_stats}
    
    ════════════════════════════════════════════════════════════════════════════
    """
    
    ax1.text(0.02, 0.98, full_text, transform=ax1.transAxes,
            verticalalignment='top', fontfamily='monospace', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.2))
    
    # --- 2. Calendrier cyclique ---
    ax2 = fig.add_subplot(gs[1, 0:2])
    
    if cycles:
        # Créer un calendrier des 10 derniers cycles
        recent_cycles = cycles[-10:]
        
        for i, cycle in enumerate(recent_cycles):
            y_pos = i
            color = '#2ECC71' if cycle['type'] == 'ascendant' else '#E67E22'
            
            ax2.barh(y_pos, (cycle['end'] - cycle['start']).days / 365.25,
                    left=cycle['start'].year, color=color, alpha=0.7,
                    height=0.6, edgecolor='black')
            
            # Annotation
            mid_year = cycle['start'].year + (cycle['end'].year - cycle['start'].year) / 2
            label = f"{cycle['type'][:3]}. {cycle['start'].year}-{cycle['end'].year}"
            ax2.text(mid_year, y_pos, label, ha='center', va='center', 
                    fontsize=8, fontweight='bold', color='white')
        
        ax2.set_xlabel("Année")
        ax2.set_yticks(range(len(recent_cycles)))
        ax2.set_yticklabels([f"Cycle {i+1}" for i in range(len(recent_cycles))])
        ax2.set_title("10 Derniers Cycles (Calendrier)", fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='x')
    
    # --- 3. Distribution des événements ---
    ax3 = fig.add_subplot(gs[1, 2:])
    
    if events:
        # Regrouper par siècle
        event_years = [e[0].year for e in events]
        centuries = list(range(min(event_years)//100*100, max(event_years)//100*100+100, 100))
        century_data = {c: [] for c in centuries}
        
        for ev_date, _, meta in events:
            century = (ev_date.year // 100) * 100
            if century in century_data:
                century_data[century].append(meta.get('importance', 1))
        
        # Boîtes à moustaches par siècle
        data_to_plot = [century_data[c] for c in centuries if century_data[c]]
        century_labels = [f"{c}s" for c in centuries if century_data[c]]
        
        if data_to_plot:
            bp = ax3.boxplot(data_to_plot, patch_artist=True)
            
            # Couleurs alternées
            colors = ['lightblue', 'lightgreen']
            for i, patch in enumerate(bp['boxes']):
                patch.set_facecolor(colors[i % 2])
                patch.set_alpha(0.7)
            
            ax3.set_xticklabels(century_labels, rotation=45, ha='right')
            ax3.set_ylabel("Importance des événements")
            ax3.set_title("Distribution de l'importance par siècle", fontweight='bold')
            ax3.grid(True, alpha=0.3, axis='y')
    
    # --- 4. Heatmap des corrélations cycliques ---
    ax4 = fig.add_subplot(gs[2, :2])
    
    if events and cycles:
        # Matrice événements vs cycles
        cycle_periods = []
        for cycle in cycles[-8:]:  # 8 derniers cycles
            cycle_periods.append((cycle['start'], cycle['end']))
        
        event_counts = []
        for start, end in cycle_periods:
            count = sum(1 for ev_date, _, _ in events if start <= ev_date <= end)
            event_counts.append(count)
        
        # Heatmap simple
        im = ax4.imshow([event_counts], cmap='YlOrRd', aspect='auto')
        plt.colorbar(im, ax=ax4, label="Nombre d'événements")
        
        ax4.set_yticks([0])
        ax4.set_yticklabels(['Événements'])
        ax4.set_xticks(range(len(cycle_periods)))
        ax4.set_xticklabels([f"C{i+1}" for i in range(len(cycle_periods))], rotation=0)
        
        # Valeurs dans les cellules
        for i, count in enumerate(event_counts):
            ax4.text(i, 0, str(count), ha='center', va='center', 
                    color='white' if count > max(event_counts)/2 else 'black',
                    fontweight='bold')
        
        ax4.set_title("Événements par cycle (8 derniers)", fontweight="bold")
    
    # --- 5. Évolution de la densité ---
    ax5 = fig.add_subplot(gs[2, 2:])
    
    if events:
        # Calcul de la densité glissante
        event_dates = sorted([e[0] for e in events])
        
        if len(event_dates) > 10:
            # Fenêtre de 50 ans
            window_years = 50
            years = range(min(event_dates).year, max(event_dates).year + 1)
            densities = []
            
            for year in years:
                window_start = datetime(year - window_years//2, 1, 1)
                window_end = datetime(year + window_years//2, 12, 31)
                count = sum(1 for d in event_dates if window_start <= d <= window_end)
                densities.append(count / window_years)  # Événements par an
            
            ax5.plot(years, densities, 'b-', linewidth=1.5, alpha=0.7)
            ax5.fill_between(years, 0, densities, alpha=0.3, color='blue')
            
            # Moyenne mobile
            window = min(100, len(densities)//10)
            if window > 1:
                moving_avg = pd.Series(densities).rolling(window=window, center=True).mean()
                ax5.plot(years, moving_avg, 'r-', linewidth=2, label=f'MM{window} ans')
            
            ax5.set_xlabel("Année centrale de la fenêtre")
            ax5.set_ylabel("Densité (événements/an)")
            ax5.set_title(f"Densité d'événements (fenêtre {window_years} ans)", fontweight='bold')
            ax5.legend()
            ax5.grid(True, alpha=0.3)
    
    # --- 6. Conclusions et insights ---
    ax6 = fig.add_subplot(gs[3, :])
    ax6.axis('off')
    
    # Générer des insights basés sur les données
    insights = []
    
    if events and cycles:
        # Insight 1: Corrélation phase-événements
        asc_events = sum(1 for ev_date, _, _ in events 
                        for c in cycles if c['type'] == 'ascendant' 
                        and c['start'] <= ev_date <= c['end'])
        desc_events = sum(1 for ev_date, _, _ in events 
                         for c in cycles if c['type'] == 'descendant' 
                         and c['start'] <= ev_date <= c['end'])
        
        if asc_events + desc_events > 0:
            asc_ratio = asc_events / (asc_events + desc_events)
            if asc_ratio > 0.6:
                insights.append("• Plus d'événements en phase ascendante (spirituelle)")
            elif asc_ratio < 0.4:
                insights.append("• Plus d'événements en phase descendante (matérielle)")
            else:
                insights.append("• Distribution équilibrée entre phases")
        
        # Insight 2: Régularité des cycles
        if len(cycles) >= 4:
            durations = [(c['end'] - c['start']).days / 365.25 for c in cycles]
            cv = np.std(durations) / np.mean(durations) if np.mean(durations) > 0 else 0
            if cv < 0.1:
                insights.append("• Cycles très réguliers (faible variance)")
            elif cv < 0.2:
                insights.append("• Cycles modérément réguliers")
            else:
                insights.append("• Cycles irréguliers (forte variance)")
    
    if not timewave_df.empty:
        # Insight 3: Tendance Timewave
        novelty = timewave_df['novelty'].values
        if len(novelty) > 10:
            from scipy import stats
            slope, _, _, _, _ = stats.linregress(range(len(novelty)), novelty)
            if slope > 0.001:
                insights.append("• Tendance Timewave: NOUVEAUTÉ CROISSANTE")
            elif slope < -0.001:
                insights.append("• Tendance Timewave: nouveauté décroissante")
            else:
                insights.append("• Tendance Timewave: stable")
    
    # Insight 4: Périodicité
    if events and len(events) > 100:
        event_years = [e[0].year for e in events]
        from collections import Counter
        year_counts = Counter(event_years)
        busy_years = [year for year, count in year_counts.items() if count >= 5]
        if len(busy_years) > 0:
            insights.append(f"• {len(busy_years)} année(s) très chargée(s) (≥5 événements)")
    
    # Texte des insights
    insights_text = "INSIGHTS ET CONCLUSIONS:\n\n" + "\n".join(insights) if insights else "Données insuffisantes pour générer des insights."
    
    # Ajouter une conclusion générale
    conclusion = """
    ════════════════════════════════════════════════════════════════════════════
    RECOMMANDATIONS:
    1. Vérifier la qualité des données d'entrée
    2. Considérer les incertitudes temporelles (±X ans)
    3. Comparer avec d'autres théories cycliques
    4. Recalculer avec différentes paramétrisations
    """
    
    full_insights = f"{insights_text}\n\n{conclusion}"
    
    ax6.text(0.02, 0.98, full_insights, transform=ax6.transAxes,
            verticalalignment='top', fontfamily='sans-serif', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.3))
    
    # Titre global
    plt.suptitle("RAPPORT COMPLET D'ANALYSE DES CYCLES DE PICHON", 
                fontsize=20, fontweight='bold', y=1.0)
    
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, "07_rapport_synthese.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    ColorConsole.print_success(f"Rapport de synthèse sauvegardé: {output_path}")
    return output_path

def generate_html_report(output_files, args, start_dt, end_dt, output_dir="output"):
    """Génère un rapport HTML interactif"""
    ColorConsole.print_step(8, 8, "Génération du rapport HTML")
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Rapport d'Analyse - Cycles de Pichon</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                border-radius: 10px;
                margin-bottom: 30px;
                text-align: center;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            .header h1 {{
                margin: 0;
                font-size: 2.5em;
            }}
            .header .subtitle {{
                font-size: 1.2em;
                opacity: 0.9;
            }}
            .section {{
                background: white;
                padding: 25px;
                margin-bottom: 25px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            }}
            .section h2 {{
                color: #4a5568;
                border-bottom: 2px solid #667eea;
                padding-bottom: 10px;
                margin-top: 0;
            }}
            .grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-top: 20px;
            }}
            .chart {{
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                overflow: hidden;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }}
            .chart:hover {{
                transform: translateY(-5px);
                box-shadow: 0 10px 20px rgba(0,0,0,0.1);
            }}
            .chart img {{
                width: 100%;
                height: 200px;
                object-fit: cover;
                border-bottom: 1px solid #e2e8f0;
            }}
            .chart .caption {{
                padding: 15px;
                background: #f7fafc;
            }}
            .chart .caption h3 {{
                margin: 0 0 10px 0;
                color: #2d3748;
            }}
            .chart .caption p {{
                margin: 0;
                color: #718096;
                font-size: 0.9em;
            }}
            .parameters {{
                background: #edf2f7;
                padding: 20px;
                border-radius: 8px;
                margin-bottom: 20px;
            }}
            .parameters h3 {{
                margin-top: 0;
            }}
            .parameters table {{
                width: 100%;
                border-collapse: collapse;
            }}
            .parameters td {{
                padding: 8px;
                border-bottom: 1px solid #cbd5e0;
            }}
            .parameters td:first-child {{
                font-weight: bold;
                color: #4a5568;
            }}
            .footer {{
                text-align: center;
                margin-top: 40px;
                padding: 20px;
                color: #718096;
                font-size: 0.9em;
                border-top: 1px solid #e2e8f0;
            }}
            .insights {{
                background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                color: white;
                padding: 20px;
                border-radius: 8px;
                margin-bottom: 20px;
            }}
            .insights h3 {{
                margin-top: 0;
            }}
            .badge {{
                display: inline-block;
                padding: 5px 10px;
                background: #48bb78;
                color: white;
                border-radius: 20px;
                font-size: 0.8em;
                margin-right: 5px;
                margin-bottom: 5px;
            }}
            @media print {{
                .no-print {{ display: none; }}
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🌀 Analyse des Cycles de Pichon</h1>
            <div class="subtitle">Rapport généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}</div>
            <div class="no-print" style="margin-top: 20px;">
                <span class="badge">Version 3.1</span>
                <span class="badge">Timewave {'✓' if TW_AVAILABLE else '✗'}</span>
                <span class="badge">Multi-graphiques</span>
            </div>
        </div>
        
        <div class="section">
            <h2>📋 Paramètres d'analyse</h2>
            <div class="parameters">
                <table>
                    <tr>
                        <td>Période analysée</td>
                        <td>{start_dt.year} - {end_dt.year}</td>
                    </tr>
                    <tr>
                        <td>Date zéro Pichon</td>
                        <td>{args.pichon_zero if hasattr(args, 'pichon_zero') else 'N/A'}</td>
                    </tr>
                    <tr>
                        <td>Cycles majeurs/mineurs</td>
                        <td>{args.T_major if hasattr(args, 'T_major') else 'N/A'}/{args.T_minor if hasattr(args, 'T_minor') else 'N/A'} ans</td>
                    </tr>
                    <tr>
                        <td>Tolérances (± ans)</td>
                        <td>{args.delta[0] if hasattr(args, 'delta') else 'N/A'}/{args.delta[1] if hasattr(args, 'delta') else 'N/A'}</td>
                    </tr>
                    <tr>
                        <td>Fichier d'entrée</td>
                        <td>{args.input_file if hasattr(args, 'input_file') else 'N/A'}</td>
                    </tr>
                    <tr>
                        <td>Répertoire de sortie</td>
                        <td>{args.output_dir if hasattr(args, 'output_dir') else 'N/A'}</td>
                    </tr>
                </table>
            </div>
        </div>
        
        <div class="section">
            <h2>📈 Visualisations générées</h2>
            <div class="grid">
    """
    
    # Description des graphiques
    chart_descriptions = {
        "01_timeline_combinee.png": "Timeline combinée: Timewave + Cycles + Événements",
        "02_analyse_cycles.png": "Analyse statistique détaillée des cycles",
        "03_analyse_spectrale.png": "Analyse spectrale et fréquentielle",
        "04_clustering_evenements.png": "Clustering et distribution des événements",
        "05_analyse_predictive.png": "Projections et analyse prédictive",
        "06_correlation_matrix.png": "Corrélations multivariées",
        "07_rapport_synthese.png": "Rapport de synthèse complet"
    }
    
    # Ajouter chaque graphique
    for i, output_file in enumerate(output_files):
        if os.path.exists(output_file) and output_file.endswith('.png'):
            filename = os.path.basename(output_file)
            desc = chart_descriptions.get(filename, "Graphique d'analyse")
            
            html_content += f"""
                <div class="chart">
                    <img src="{filename}" alt="{desc}">
                    <div class="caption">
                        <h3>Graphique {i+1}</h3>
                        <p>{desc}</p>
                    </div>
                </div>
            """
    
    html_content += """
            </div>
        </div>
        
        <div class="section">
            <h2>📊 Métriques clés</h2>
            <div class="insights">
                <h3>💡 Insights générés</h3>
                <p>• Analyse complète des cycles de 2140/1070 ans</p>
                <p>• Corrélations entre phases et événements historiques</p>
                <p>• Projections des cycles futurs</p>
                <p>• Tests statistiques de la théorie cyclique</p>
            </div>
        </div>
        
        <div class="section no-print">
            <h2>⚙️ Réutiliser cette analyse</h2>
            <pre style="background: #2d3748; color: #e2e8f0; padding: 15px; border-radius: 5px; overflow-x: auto;">
python analyze_pichon_advanced.py \\
  --input {args.input_file if hasattr(args, 'input_file') else 'BDO.json'} \\
  --start {start_dt.year} \\
  --end {end_dt.year} \\
  --pichon-zero {args.pichon_zero if hasattr(args, 'pichon_zero') else 1} \\
  --t-major {args.T_major if hasattr(args, 'T_major') else 2140} --t-minor {args.T_minor if hasattr(args, 'T_minor') else 1070} \\
  --output {args.output_dir if hasattr(args, 'output_dir') else 'output'}
            </pre>
        </div>
        
        <div class="footer">
            <p>Généré par Cyclo-Analyseur Pichon v3.1</p>
            <p>© 2024 - Outil d'analyse des théories cycliques historiques</p>
        </div>
    </body>
    </html>
    """
    
    # Sauvegarde du HTML
    html_path = os.path.join(output_dir, "rapport_analyse.html")
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    ColorConsole.print_success(f"Rapport HTML généré: {html_path}")
    return html_path

# ============================================================================
# 🎯 FONCTION PRINCIPALE (CORRIGÉE)
# ============================================================================
def main():
    """Fonction principale avec interface en ligne de commande"""
    
    # Affichage ASCII art
    ColorConsole.print_ascii_art()
    
    # Configuration du parser d'arguments
    parser = argparse.ArgumentParser(
        description='Analyse avancée des cycles de Pichon avec Timewave Zero',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  %(prog)s --input BDO.json --start 1800 --end 2100
  %(prog)s --input events.json --t-major 2140 --t-minor 1070 --delta 100 50
  %(prog)s --input data.json --pichon-zero 1 --all-graphs --output results/
        """
    )
    
    # Arguments obligatoires
    parser.add_argument('--input', dest='input_file', required=True,
                       help='Fichier JSON des événements historiques')
    
    # Arguments temporels
    parser.add_argument('--start', type=int, default=1800,
                       help='Année de début (défaut: 1800)')
    parser.add_argument('--end', type=int, default=2100,
                       help='Année de fin (défaut: 2100)')
    parser.add_argument('--pichon-zero', type=int, default=1,
                       help='Année zéro pour les cycles de Pichon (défaut: 1)')
    
    # Paramètres des cycles
    parser.add_argument('--t-major', type=int, default=2140,
                       help='Durée cycle majeur en années (défaut: 2140)')
    parser.add_argument('--t-minor', type=int, default=1070,
                       help='Durée cycle mineur en années (défaut: 1070)')
    parser.add_argument('--delta', nargs=2, type=int, default=[100, 50],
                       metavar=('MAJEUR', 'MINEUR'),
                       help='Tolérances en années (défaut: 100 50)')
    
    # Options Timewave
    parser.add_argument('--timewave-zero', type=str, default='2012-12-21',
                       help='Date zéro Timewave (défaut: 2012-12-21)')
    parser.add_argument('--no-timewave', action='store_true',
                       help='Désactiver le calcul Timewave')
    
    # Options de sortie
    parser.add_argument('--output', dest='output_dir', default='output',
                       help='Répertoire de sortie (défaut: ./output)')
    parser.add_argument('--dpi', type=int, default=300,
                       help='Résolution des images (défaut: 300)')
    parser.add_argument('--format', choices=['png', 'pdf', 'svg'], default='png',
                       help='Format de sortie (défaut: png)')
    
    # Options d'analyse
    parser.add_argument('--all-graphs', action='store_true',
                       help='Générer tous les types de graphiques')
    parser.add_argument('--quick', action='store_true',
                       help='Mode rapide (moins de graphiques)')
    parser.add_argument('--html-report', action='store_true',
                       help='Générer un rapport HTML interactif')
    
    # Options de débogage
    parser.add_argument('--verbose', '-v', action='count', default=0,
                       help='Verbositée accrue')
    parser.add_argument('--debug', action='store_true',
                       help='Mode débogage')
    
    args = parser.parse_args()
    
    # Vérification des arguments
    if args.start >= args.end:
        ColorConsole.print_error("L'année de début doit être inférieure à l'année de fin")
        sys.exit(1)
    
    if args.t_major <= args.t_minor:
        ColorConsole.print_error("Le cycle majeur doit être plus long que le cycle mineur")
        sys.exit(1)
    
    # Création du répertoire de sortie
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Affichage des paramètres
    ColorConsole.print_header("CONFIGURATION DE L'ANALYSE")
    print(f"{Fore.CYAN}📁 Fichier d'entrée:{Style.RESET_ALL} {args.input_file}")
    print(f"{Fore.CYAN}📅 Période analysée:{Style.RESET_ALL} {args.start} - {args.end}")
    print(f"{Fore.CYAN}🌀 Cycles Pichon:{Style.RESET_ALL} {args.t_major}/{args.t_minor} ans (±{args.delta[0]}/{args.delta[1]} ans)")
    print(f"{Fore.CYAN}🎯 Date zéro Pichon:{Style.RESET_ALL} {args.pichon_zero}")
    print(f"{Fore.CYAN}⚡ Timewave:{Style.RESET_ALL} {'Activée' if not args.no_timewave and TW_AVAILABLE else 'Désactivée'}")
    print(f"{Fore.CYAN}📊 Graphiques:{Style.RESET_ALL} {'Complets' if args.all_graphs else 'Rapides' if args.quick else 'Standards'}")
    print(f"{Fore.CYAN}📁 Sortie:{Style.RESET_ALL} {args.output_dir}\n")
    
    # Conversion des dates
    start_dt = datetime(args.start, 1, 1)
    end_dt = datetime(args.end, 12, 31)
    pichon_zero = datetime(args.pichon_zero, 1, 1)
    
    # 1. Chargement des événements
    events = load_ontic_events(args.input_file)
    if not events:
        ColorConsole.print_error("Aucun événement chargé. Arrêt.")
        sys.exit(1)
    
    # 2. Génération des cycles
    cycles = generate_pichon_cycles(
        zero_date=pichon_zero,
        T_major=args.t_major,
        T_minor=args.t_minor,
        delta_major=args.delta[0],
        delta_minor=args.delta[1],
        start_year=args.start,
        end_year=args.end
    )
    
    if not cycles:
        ColorConsole.print_error("Aucun cycle généré. Arrêt.")
        sys.exit(1)
    
    # 3. Calcul Timewave (si activé)
    timewave_df = pd.DataFrame()
    if not args.no_timewave and TW_AVAILABLE:
        timewave_zero = datetime.strptime(args.timewave_zero, '%Y-%m-%d')
        timewave_df = compute_timewave_data(start_dt, end_dt, timewave_zero)
    else:
        ColorConsole.print_info("Timewave désactivée ou non disponible")
    
    # Liste pour stocker les fichiers générés
    output_files = []
    
    # 4. Génération des graphiques
    ColorConsole.print_header("GÉNÉRATION DES VISUALISATIONS")
    
    # Déterminer quels graphiques générer
    if args.quick:
        # Mode rapide: seulement les essentiels
        graphs_to_generate = [
            plot_combined_timeline,
            plot_cycle_analysis,
            lambda tw, ev, cy, sd, ed, od: plot_summary_report(tw, ev, cy, sd, ed, od, args)
        ]
    elif args.all_graphs:
        # Mode complet: tous les graphiques
        graphs_to_generate = [
            plot_combined_timeline,
            plot_cycle_analysis,
            plot_spectral_analysis,
            plot_event_clustering,
            plot_predictive_analysis,
            plot_correlation_matrix,
            lambda tw, ev, cy, sd, ed, od: plot_summary_report(tw, ev, cy, sd, ed, od, args)
        ]
    else:
        # Mode standard
        graphs_to_generate = [
            plot_combined_timeline,
            plot_cycle_analysis,
            plot_event_clustering,
            lambda tw, ev, cy, sd, ed, od: plot_summary_report(tw, ev, cy, sd, ed, od, args)
        ]
    
    # Générer chaque graphique
    for i, graph_func in enumerate(graphs_to_generate):
        try:
            ColorConsole.print_step(i+1, len(graphs_to_generate), f"Création du graphique {i+1}")
            output_file = graph_func(timewave_df, events, cycles, start_dt, end_dt, args.output_dir)
            if output_file:
                output_files.append(output_file)
        except Exception as e:
            ColorConsole.print_error(f"Erreur lors de la génération: {e}")
            if args.debug:
                import traceback
                traceback.print_exc()
    
    # 5. Rapport HTML (si demandé)
    if args.html_report and output_files:
        html_file = generate_html_report(output_files, args, start_dt, end_dt, args.output_dir)
        output_files.append(html_file)
    
    # 6. Résumé final
    ColorConsole.print_header("ANALYSE TERMINÉE")
    print(f"\n{Fore.GREEN}✅ ANALYSE COMPLÉTÉE AVEC SUCCÈS{Style.RESET_ALL}\n")
    print(f"{Fore.CYAN}📊 Graphiques générés:{Style.RESET_ALL} {len([f for f in output_files if f.endswith('.png')])}")
    print(f"{Fore.CYAN}📁 Répertoire de sortie:{Style.RESET_ALL} {args.output_dir}")
    
    if output_files:
        print(f"\n{Fore.YELLOW}Fichiers créés:{Style.RESET_ALL}")
        for file in output_files:
            if os.path.exists(file):
                file_size = os.path.getsize(file) / 1024  # Taille en Ko
                print(f"  • {os.path.basename(file)} ({file_size:.1f} Ko)")
    
    # Statistiques finales
    print(f"\n{Fore.MAGENTA}📈 STATISTIQUES FINALES:{Style.RESET_ALL}")
    print(f"  • Événements analysés: {len(events)}")
    print(f"  • Cycles générés: {len(cycles)}")
    print(f"  • Période couverte: {(end_dt - start_dt).days / 365.25:.1f} ans")
    print(f"  • Phases ascendantes: {sum(1 for c in cycles if c['type'] == 'ascendant')}")
    print(f"  • Phases descendantes: {sum(1 for c in cycles if c['type'] == 'descendant')}")
    
    if not timewave_df.empty:
        print(f"  • Points Timewave: {len(timewave_df)}")
        print(f"  • Nouveauté moyenne: {timewave_df['novelty'].mean():.3f}")
    
    print(f"\n{Fore.GREEN}✨ Analyse terminée à {datetime.now().strftime('%H:%M:%S')}{Style.RESET_ALL}")
    
    # Ouverture automatique du rapport HTML si disponible et sous Windows
    if args.html_report and any(f.endswith('.html') for f in output_files) and sys.platform == 'win32':
        html_files = [f for f in output_files if f.endswith('.html')]
        if html_files:
            try:
                os.startfile(html_files[-1])
                ColorConsole.print_info("Rapport HTML ouvert automatiquement")
            except:
                pass

# ============================================================================
# POINT D'ENTRÉE
# ============================================================================
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠ Analyse interrompue par l'utilisateur.{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        ColorConsole.print_error(f"Erreur fatale: {e}")
        if '--debug' in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)
