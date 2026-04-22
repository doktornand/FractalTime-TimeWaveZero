#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 TIMEWAVE-PICHON EXPERIMENTAL SUITE - TARDIS EDITION (Version Debug)
Une plateforme unifiée pour explorer toutes les dimensions du temps.
"""

import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# 1. MOTEUR TEMPOREL CONFIGURABLE (Simplifié)
# ============================================================================

class TemporalEngine:
    """
    Moteur unifié de calcul temporel - version simplifiée et robuste.
    """
    
    def __init__(self):
        print("🔧 Initialisation du moteur temporel...")
        
        # Configuration Timewave
        self.tw_zero_date = datetime(2012, 12, 21)
        self.tw_novelty_table = self._get_default_novelty_table()
        self.tw_fractal_scales = [1, 64, 4096]  # Simplifié
        self.tw_scale_weights = [1.0, 0.7, 0.3]
        self.tw_sinusoidal_period = 67.29
        self.tw_sinusoidal_amplitude = 2.0
        
        # Configuration Pichon
        self.pichon_zero_date = datetime(1, 1, 1)
        self.pichon_major_cycle = 2140
        self.pichon_minor_cycle = 1070
        self.pichon_major_transition = 100
        self.pichon_minor_transition = 50
        
        print("✅ Moteur temporel initialisé")
    
    def _get_default_novelty_table(self):
        """Table de nouveauté simplifiée"""
        return [
            0, -3, -1, -6, 8, 1, -7, -4, -2, -1, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2
        ]
    
    def compute_timewave(self, start_date, end_date, zero_date=None, num_points=1000):
        """Calcule la courbe Timewave de manière robuste"""
        print(f"📈 Calcul Timewave: {start_date.date()} → {end_date.date()}")
        
        if zero_date is None:
            zero_date = self.tw_zero_date
        
        # Limiter le nombre de points pour éviter les crashs
        num_points = min(num_points, 5000)
        total_days = (end_date - start_date).days
        
        if total_days <= 0:
            raise ValueError("La période doit être positive")
        
        step = max(1, total_days // num_points)
        
        results = []
        current = start_date
        
        # Calcul itératif pour limiter la mémoire
        while current <= end_date:
            days_from_zero = (zero_date - current).days
            
            # Composante fractale simplifiée
            novelty = 0.0
            for scale in self.tw_fractal_scales:
                index = abs(days_from_zero // scale) % 64
                if index < len(self.tw_novelty_table):
                    novelty += self.tw_novelty_table[index] / len(self.tw_fractal_scales)
            
            # Composante sinusoïdale
            if self.tw_sinusoidal_amplitude > 0:
                phase = (days_from_zero / self.tw_sinusoidal_period) * 2 * np.pi
                novelty += np.sin(phase) * self.tw_sinusoidal_amplitude
            
            results.append({
                'datetime': current,
                'novelty': novelty
            })
            
            current += timedelta(days=step)
        
        print(f"✅ Timewave calculé: {len(results)} points")
        return pd.DataFrame(results).set_index('datetime')
    
    def compute_pichon_cycles(self, start_date, end_date, zero_date=None):
        """Calcule les cycles de Pichon"""
        print(f"🔄 Calcul cycles Pichon: {start_date.date()} → {end_date.date()}")
        
        if zero_date is None:
            zero_date = self.pichon_zero_date
        
        cycles = []
        
        # Calculer à partir de la date zéro
        current_date = zero_date
        
        # Aller au début de la période
        while current_date > start_date:
            current_date -= timedelta(days=int(self.pichon_major_cycle * 365.25))
        
        # Avancer pour couvrir la période
        phase_asc = True
        while current_date < end_date:
            if phase_asc:
                # Phase ascendante
                cycle_days = int(self.pichon_minor_cycle * 365.25)
                cycle_end = current_date + timedelta(days=cycle_days)
                
                cycles.append({
                    'type': 'ascendant',
                    'start': max(current_date, start_date),
                    'end': min(cycle_end, end_date),
                    'description': 'Phase ascendante'
                })
                
                current_date = cycle_end
                phase_asc = False
            else:
                # Phase descendante
                cycle_days = int(self.pichon_major_cycle * 365.25)
                cycle_end = current_date + timedelta(days=cycle_days)
                
                cycles.append({
                    'type': 'descendant',
                    'start': max(current_date, start_date),
                    'end': min(cycle_end, end_date),
                    'description': 'Phase descendante'
                })
                
                current_date = cycle_end
                phase_asc = True
        
        print(f"✅ Cycles Pichon calculés: {len(cycles)} cycles")
        return cycles

# ============================================================================
# 2. INTERFACE TARDIS (Version ultra-simplifiée et robuste)
# ============================================================================

class TardisInterface:
    """
    Interface TARDIS - Version debug et stable.
    """
    
    def __init__(self, root):
        print("🎨 Initialisation de l'interface...")
        self.root = root
        self.root.title("🌀 TARDIS TEMPORAL LAB")
        self.root.geometry("1200x800")
        
        # Initialisation du moteur
        self.engine = TemporalEngine()
        
        # Données
        self.timewave_data = None
        self.pichon_cycles = []
        self.events_data = pd.DataFrame()
        
        # Variables d'interface
        self.start_date = tk.StringVar(value="1900-01-01")
        self.end_date = tk.StringVar(value="2100-12-31")
        self.tw_zero_date = tk.StringVar(value="2012-12-21")
        
        # Configuration visuelle
        self.colors = {
            'bg': '#f0f0f0',
            'timewave': 'blue',
            'events': 'red',
            'ascendant': 'lightgreen',
            'descendant': 'orange'
        }
        
        try:
            self.setup_ui()
            print("✅ Interface initialisée")
            
            # Premier calcul
            self.safe_compute()
            
        except Exception as e:
            print(f"❌ Erreur initialisation: {e}")
            messagebox.showerror("Erreur", f"Erreur d'initialisation:\n{e}")
    
    def setup_ui(self):
        """Configuration de l'interface utilisateur simplifiée"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill='both', expand=True)
        
        # ===== PANEL DE CONTRÔLE =====
        control_frame = ttk.LabelFrame(main_frame, text="Contrôles", padding="10")
        control_frame.pack(side='left', fill='y', padx=(0, 10))
        
        # Dates
        ttk.Label(control_frame, text="Période d'analyse:").pack(anchor='w', pady=5)
        
        dates_frame = ttk.Frame(control_frame)
        dates_frame.pack(fill='x', pady=5)
        ttk.Label(dates_frame, text="Début:").pack(side='left')
        ttk.Entry(dates_frame, textvariable=self.start_date, width=12).pack(side='left', padx=5)
        
        dates_frame2 = ttk.Frame(control_frame)
        dates_frame2.pack(fill='x', pady=5)
        ttk.Label(dates_frame2, text="Fin:").pack(side='left')
        ttk.Entry(dates_frame2, textvariable=self.end_date, width=12).pack(side='left', padx=5)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill='x', pady=10)
        
        # Date zéro Timewave
        ttk.Label(control_frame, text="Date Zéro Timewave:").pack(anchor='w', pady=5)
        date_frame = ttk.Frame(control_frame)
        date_frame.pack(fill='x', pady=5)
        ttk.Entry(date_frame, textvariable=self.tw_zero_date, width=12).pack(side='left', padx=5)
        ttk.Button(date_frame, text="📅", width=3,
                  command=lambda: self.set_date('tw_zero')).pack(side='left')
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill='x', pady=10)
        
        # Boutons d'action
        ttk.Button(control_frame, text="📂 Charger Événements", 
                  command=self.load_events, width=20).pack(pady=5)
        ttk.Button(control_frame, text="🔄 Calculer", 
                  command=self.safe_compute, width=20).pack(pady=5)
        ttk.Button(control_frame, text="📸 Exporter Graphique", 
                  command=self.export_plot, width=20).pack(pady=5)
        ttk.Button(control_frame, text="📊 Statistiques", 
                  command=self.show_stats, width=20).pack(pady=5)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill='x', pady=10)
        
        # Options d'affichage
        self.show_tw = tk.BooleanVar(value=True)
        self.show_pichon = tk.BooleanVar(value=True)
        self.show_events = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(control_frame, text="Afficher Timewave", 
                       variable=self.show_tw).pack(anchor='w', pady=2)
        ttk.Checkbutton(control_frame, text="Afficher Cycles Pichon", 
                       variable=self.show_pichon).pack(anchor='w', pady=2)
        ttk.Checkbutton(control_frame, text="Afficher Événements", 
                       variable=self.show_events).pack(anchor='w', pady=2)
        
        # ===== ZONE DE GRAPHIQUE =====
        graph_frame = ttk.Frame(main_frame)
        graph_frame.pack(side='right', fill='both', expand=True)
        
        # Note: On va créer le canvas matplotlib après pour éviter les crashs
        self.graph_frame = graph_frame
        self.setup_plot()
    
    def setup_plot(self):
        """Initialise la zone de graphique matplotlib"""
        print("🎨 Initialisation du graphique...")
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure
            
            # Créer une figure simple
            self.fig = Figure(figsize=(10, 6), dpi=100)
            self.ax = self.fig.add_subplot(111)
            
            # Canvas
            self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
            self.canvas.get_tk_widget().pack(fill='both', expand=True)
            
            # Configuration de base
            self.ax.set_xlabel("Date")
            self.ax.set_ylabel("Nouveauté")
            self.ax.set_title("🌀 TIMEWAVE ZERO + CYCLES PICHON")
            self.ax.grid(True, alpha=0.3)
            
            print("✅ Graphique initialisé")
            
        except Exception as e:
            print(f"❌ Erreur initialisation graphique: {e}")
            # Fallback: Afficher un message
            error_label = ttk.Label(self.graph_frame, text=f"Graphique non disponible:\n{e}", 
                                   foreground='red')
            error_label.pack(expand=True)
    
    def safe_compute(self):
        """Calcul sécurisé avec gestion d'erreurs"""
        print("🧮 Début du calcul sécurisé...")
        try:
            self.compute_all()
        except Exception as e:
            print(f"❌ Erreur calcul: {e}")
            messagebox.showerror("Erreur de calcul", f"Impossible de calculer:\n{e}")
    
    def compute_all(self):
        """Calcule toutes les séries temporelles"""
        print("🔢 Calcul en cours...")
        
        # Valider les dates
        try:
            start_dt = self.parse_date(self.start_date.get())
            end_dt = self.parse_date(self.end_date.get())
            zero_dt = self.parse_date(self.tw_zero_date.get())
            
            if start_dt >= end_dt:
                raise ValueError("La date de début doit être avant la date de fin.")
            
            # Limiter la période pour éviter les crashs
            max_days = 365 * 1000  # 1000 ans max
            if (end_dt - start_dt).days > max_days:
                messagebox.showwarning("Attention", 
                    f"Période trop longue ({max_days//365} ans max). Limité à 1000 ans.")
                end_dt = start_dt + timedelta(days=max_days)
                self.end_date.set(end_dt.strftime('%Y-%m-%d'))
            
            # Calcul Timewave
            print("📈 Calcul Timewave...")
            self.timewave_data = self.engine.compute_timewave(
                start_dt, end_dt, zero_dt, num_points=1000
            )
            
            # Calcul Cycles Pichon
            print("🔄 Calcul cycles Pichon...")
            self.pichon_cycles = self.engine.compute_pichon_cycles(
                start_dt, end_dt, self.engine.pichon_zero_date
            )
            
            # Mise à jour graphique
            print("🎨 Mise à jour graphique...")
            self.update_plot()
            
            print("✅ Calcul terminé avec succès")
            
        except ValueError as e:
            raise e
        except Exception as e:
            print(f"❌ Erreur dans compute_all: {e}")
            raise
    
    def parse_date(self, date_str):
        """Parse une date de manière robuste"""
        try:
            # Formats supportés: YYYY-MM-DD
            parts = date_str.split('-')
            if len(parts) != 3:
                raise ValueError(f"Format invalide: {date_str}")
            
            year = int(parts[0])
            month = int(parts[1])
            day = int(parts[2])
            
            # Limites raisonnables
            if not (-10000 <= year <= 10000):
                raise ValueError(f"Année {year} hors limites")
            if not (1 <= month <= 12):
                raise ValueError(f"Mois {month} invalide")
            if not (1 <= day <= 31):
                raise ValueError(f"Jour {day} invalide")
            
            return datetime(year, month, day)
            
        except Exception as e:
            raise ValueError(f"Date invalide '{date_str}': {e}")
    
    def update_plot(self):
        """Met à jour le graphique principal"""
        if self.timewave_data is None:
            print("⚠️ Pas de données à afficher")
            return
        
        print("🎨 Mise à jour du plot...")
        try:
            # Nettoyer l'axe
            self.ax.clear()
            
            # Récupérer les dates limites
            start_dt = self.parse_date(self.start_date.get())
            end_dt = self.parse_date(self.end_date.get())
            
            # Timewave
            if self.show_tw.get() and not self.timewave_data.empty:
                self.ax.plot(self.timewave_data.index, self.timewave_data['novelty'],
                           color=self.colors['timewave'], linewidth=1.5, 
                           label="Timewave Zero", alpha=0.8)
            
            # Événements
            if self.show_events.get() and not self.events_data.empty:
                # Filtrer les événements dans la période
                mask = (self.events_data['datetime'] >= start_dt) & \
                       (self.events_data['datetime'] <= end_dt)
                events_in_range = self.events_data[mask]
                
                if not events_in_range.empty:
                    # Pour chaque événement, trouver la nouveauté la plus proche
                    event_dates = []
                    event_novelty = []
                    
                    for _, event in events_in_range.iterrows():
                        # Trouver le point Timewave le plus proche
                        closest_idx = (abs(self.timewave_data.index - event['datetime'])).argmin()
                        event_dates.append(event['datetime'])
                        event_novelty.append(self.timewave_data.iloc[closest_idx]['novelty'])
                    
                    self.ax.scatter(event_dates, event_novelty,
                                  color=self.colors['events'], s=50,
                                  alpha=0.7, edgecolors='white',
                                  linewidth=1, zorder=5,
                                  label=f"Événements ({len(events_in_range)})")
            
            # Cycles Pichon
            if self.show_pichon.get():
                for cycle in self.pichon_cycles:
                    color = self.colors['ascendant'] if cycle['type'] == 'ascendant' else self.colors['descendant']
                    alpha = 0.2 if cycle['type'] == 'ascendant' else 0.3
                    
                    self.ax.axvspan(cycle['start'], cycle['end'],
                                   color=color, alpha=alpha, zorder=0)
            
            # Configuration finale
            self.ax.set_xlim(start_dt, end_dt)
            self.ax.set_xlabel("Date")
            self.ax.set_ylabel("Niveau de Nouveauté")
            
            title = "🌀 TIMEWAVE ZERO"
            if not self.events_data.empty:
                title += f" | {len(self.events_data)} événements"
            self.ax.set_title(title, fontsize=14, pad=20)
            
            self.ax.grid(True, linestyle='--', alpha=0.3)
            
            # Légende seulement si on a quelque chose à afficher
            handles, labels = self.ax.get_legend_handles_labels()
            if handles:
                self.ax.legend(loc='upper left', fontsize=10)
            
            # Format des dates
            self.fig.autofmt_xdate()
            self.fig.tight_layout()
            
            # Mettre à jour le canvas
            self.canvas.draw()
            
            print("✅ Plot mis à jour")
            
        except Exception as e:
            print(f"❌ Erreur mise à jour plot: {e}")
            # Afficher un message d'erreur simple
            self.ax.clear()
            self.ax.text(0.5, 0.5, f"Erreur d'affichage:\n{e}", 
                        ha='center', va='center', transform=self.ax.transAxes,
                        fontsize=12, color='red')
            self.canvas.draw()
    
    def load_events(self):
        """Charge les événements depuis un fichier JSON"""
        print("📂 Chargement événements...")
        
        filepath = filedialog.askopenfilename(
            title="Charger les événements historiques",
            filetypes=[("JSON files", "*.json"), ("Tous les fichiers", "*.*")]
        )
        
        if not filepath:
            print("❌ Aucun fichier sélectionné")
            return
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"📖 Fichier JSON chargé: {len(data)} entrées")
            
            # Convertir en DataFrame
            events_list = []
            loaded_count = 0
            error_count = 0
            
            for item in data:
                try:
                    if 'date_debut' in item and item['date_debut']:
                        # Nettoyer la date
                        dt_str = item['date_debut'].split('T')[0] if 'T' in item['date_debut'] else item['date_debut']
                        
                        # Ignorer les dates vides ou trop anciennes
                        if dt_str.startswith('-'):
                            # Pour l'instant, ignorer les dates avant JC pour simplifier
                            error_count += 1
                            continue
                        
                        dt = self.parse_date(dt_str)
                        weight = item.get('delta_estime', {}).get('pendant', 0.5)
                        
                        events_list.append({
                            'datetime': dt,
                            'name': item.get('nom', 'Sans nom'),
                            'weight': float(weight),
                            'description': item.get('description', '')[:100]  # Limiter
                        })
                        loaded_count += 1
                        
                except Exception as e:
                    error_count += 1
                    continue
            
            if events_list:
                self.events_data = pd.DataFrame(events_list)
                print(f"✅ {loaded_count} événements chargés, {error_count} erreurs")
                
                # Trier par date
                self.events_data = self.events_data.sort_values('datetime')
                
                messagebox.showinfo("Succès", 
                    f"{loaded_count} événements chargés\n"
                    f"Période: {self.events_data['datetime'].min().year} - "
                    f"{self.events_data['datetime'].max().year}\n"
                    f"({error_count} entrées ignorées)")
                
                # Mettre à jour l'affichage
                self.update_plot()
            else:
                messagebox.showwarning("Attention", "Aucun événement valide trouvé")
                print("⚠️ Aucun événement valide")
            
        except json.JSONDecodeError as e:
            messagebox.showerror("Erreur JSON", f"Fichier JSON invalide:\n{e}")
            print(f"❌ Erreur JSON: {e}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger les événements:\n{e}")
            print(f"❌ Erreur chargement: {e}")
    
    def set_date(self, date_type):
        """Définit une date via une boîte de dialogue"""
        current = self.tw_zero_date.get() if date_type == 'tw_zero' else ""
        
        new_date = simpledialog.askstring("Date", 
                                         "Entrez la date (YYYY-MM-DD):",
                                         initialvalue=current)
        
        if new_date:
            try:
                # Valider
                self.parse_date(new_date)
                
                if date_type == 'tw_zero':
                    self.tw_zero_date.set(new_date)
                
                # Recalculer
                self.safe_compute()
                
            except ValueError as e:
                messagebox.showerror("Erreur", f"Date invalide:\n{e}")
    
    def export_plot(self):
        """Exporte le graphique courant"""
        if self.timewave_data is None:
            messagebox.showwarning("Attention", "Aucun graphique à exporter")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("PDF Document", "*.pdf")],
            title="Exporter le graphique"
        )
        
        if filepath:
            try:
                self.fig.savefig(filepath, dpi=150, bbox_inches='tight')
                messagebox.showinfo("Succès", f"Graphique exporté:\n{filepath}")
                print(f"✅ Graphique exporté: {filepath}")
            except Exception as e:
                messagebox.showerror("Erreur", f"Export impossible:\n{e}")
                print(f"❌ Erreur export: {e}")
    
    def show_stats(self):
        """Affiche les statistiques"""
        if self.timewave_data is None:
            messagebox.showinfo("Info", "Calculez d'abord une courbe")
            return
        
        try:
            stats = self.timewave_data['novelty'].describe()
            
            stats_text = f"""
📊 STATISTIQUES TIMEWAVE
{'='*40}

Points calculés: {len(self.timewave_data):,}
Période: {self.timewave_data.index.min().date()} → {self.timewave_data.index.max().date()}
Durée: {(self.timewave_data.index.max() - self.timewave_data.index.min()).days} jours

📈 Distribution nouveauté:
  Moyenne: {stats['mean']:.3f}
  Écart-type: {stats['std']:.3f}
  Min: {stats['min']:.3f}
  Max: {stats['max']:.3f}
  25%: {stats['25%']:.3f}
  50%: {stats['50%']:.3f}
  75%: {stats['75%']:.3f}

📅 Données supplémentaires:
  Événements: {len(self.events_data):,}
  Cycles Pichon: {len(self.pichon_cycles):,}
  Date Zéro: {self.tw_zero_date.get()}
            """
            
            # Fenêtre de statistiques
            stats_window = tk.Toplevel(self.root)
            stats_window.title("📊 Statistiques")
            stats_window.geometry("500x400")
            
            text_widget = scrolledtext.ScrolledText(stats_window, 
                                                   font=('Courier', 10),
                                                   wrap=tk.WORD)
            text_widget.pack(fill='both', expand=True, padx=10, pady=10)
            text_widget.insert('1.0', stats_text)
            text_widget.config(state='disabled')
            
            ttk.Button(stats_window, text="Fermer", 
                      command=stats_window.destroy).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Statistiques impossibles:\n{e}")

# ============================================================================
# 3. LANCEMENT SÉCURISÉ
# ============================================================================

def main():
    """Fonction principale avec gestion d'erreurs robuste"""
    print("="*60)
    print("🌀 DÉMARRAGE TARDIS TEMPORAL LABORATORY")
    print("="*60)
    
    # Vérifier les dépendances
    try:
        import numpy as np
        print("✅ NumPy chargé")
    except ImportError:
        print("❌ NumPy requis: pip install numpy")
        return
    
    try:
        import pandas as pd
        print("✅ pandas chargé")
    except ImportError:
        print("❌ pandas requis: pip install pandas")
        return
    
    try:
        import matplotlib
        matplotlib.use('TkAgg')  # Forcer le backend TkAgg
        print("✅ matplotlib configuré")
    except ImportError:
        print("❌ matplotlib requis: pip install matplotlib")
        return
    
    # Créer l'interface
    try:
        root = tk.Tk()
        app = TardisInterface(root)
        
        # Gérer la fermeture propre
        def on_closing():
            print("\n👋 Fermeture de TARDIS...")
            root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        print("\n✅ TARDIS prêt! Utilisez l'interface pour explorer.")
        print("="*60)
        
        root.mainloop()
        
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {e}")
        print("="*60)
        
        # Fallback: interface textuelle simple
        fallback_interface()

def fallback_interface():
    """Interface de fallback en mode texte"""
    print("\n🔄 Lancement en mode console...")
    
    engine = TemporalEngine()
    
    while True:
        print("\n" + "="*40)
        print("TARDIS - MODE CONSOLE")
        print("="*40)
        print("1. Calculer Timewave")
        print("2. Afficher statistiques")
        print("3. Quitter")
        
        choice = input("\nChoix (1-3): ").strip()
        
        if choice == '1':
            try:
                start = input("Date début (YYYY-MM-DD) [1900-01-01]: ") or "1900-01-01"
                end = input("Date fin (YYYY-MM-DD) [2100-12-31]: ") or "2100-12-31"
                zero = input("Date zéro (YYYY-MM-DD) [2012-12-21]: ") or "2012-12-21"
                
                start_dt = datetime.strptime(start, "%Y-%m-%d")
                end_dt = datetime.strptime(end, "%Y-%m-%d")
                zero_dt = datetime.strptime(zero, "%Y-%m-%d")
                
                print("📈 Calcul en cours...")
                data = engine.compute_timewave(start_dt, end_dt, zero_dt)
                
                print(f"✅ Calcul terminé: {len(data)} points")
                print(f"📊 Statistiques:")
                print(f"  Min: {data['novelty'].min():.2f}")
                print(f"  Max: {data['novelty'].max():.2f}")
                print(f"  Moy: {data['novelty'].mean():.2f}")
                
                # Sauvegarder
                save = input("Sauvegarder en CSV? (o/n): ").lower()
                if save == 'o':
                    filename = f"timewave_{start}_{end}.csv"
                    data.to_csv(filename, index=True)
                    print(f"💾 Sauvegardé: {filename}")
                    
            except Exception as e:
                print(f"❌ Erreur: {e}")
                
        elif choice == '2':
            if engine:
                print(f"\n⚙️ Configuration actuelle:")
                print(f"  Date zéro Timewave: {engine.tw_zero_date.date()}")
                print(f"  Date zéro Pichon: {engine.pichon_zero_date.date()}")
                print(f"  Cycle majeur: {engine.pichon_major_cycle} ans")
                print(f"  Cycle mineur: {engine.pichon_minor_cycle} ans")
            else:
                print("❌ Moteur non initialisé")
                
        elif choice == '3':
            print("👋 Au revoir!")
            break
            
        else:
            print("❌ Choix invalide")

if __name__ == "__main__":
    main()
