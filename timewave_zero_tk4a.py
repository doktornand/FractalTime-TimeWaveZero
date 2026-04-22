# timewave_zero_expert_edition.py
# Timewave Zero + Base de Données Ontique + Mode Expert Complet
# Version 2.0 - Edition Professionnelle

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import json
from collections import defaultdict
import os

# --- 1. Configuration Expert (Paramètres modifiables) ---
class ExpertConfig:
    """Classe de configuration des paramètres expert"""
    def __init__(self):
        # Table de King Wen (64 valeurs)
        self.novelty_diffs = [
            0, -3, -1, -6, 8, 1, -7, -4, -2, -1, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2
        ]
        
        # Paramètres temporels
        self.fundamental_period = 67.29  # Jours
        self.sin_amplitude = 2.0
        
        # Échelles fractales et poids
        self.scales = [1, 64, 64**2, 64**3]
        self.scale_weights = [1.0, 1.0, 1.0, 1.0]
        
        # Optimiseur
        self.optimizer_threshold = 90  # Percentile
        self.match_algorithm = "rectangular"  # rectangular, gaussian, exponential
        
        # BDO Filters
        self.bdo_filter_classes = []  # Vide = toutes
        self.bdo_filter_risk_min = 1
        self.bdo_filter_risk_max = 5
        
        # Normalisation
        self.normalization_mode = "weighted_average"  # sum, weighted_average, max
        
        # Profil actif
        self.profile_name = "Défaut (McKenna)"
    
    def to_dict(self):
        """Export configuration en dictionnaire"""
        return {
            "profile_name": self.profile_name,
            "novelty_diffs": self.novelty_diffs,
            "fundamental_period": self.fundamental_period,
            "sin_amplitude": self.sin_amplitude,
            "scales": self.scales,
            "scale_weights": self.scale_weights,
            "optimizer_threshold": self.optimizer_threshold,
            "match_algorithm": self.match_algorithm,
            "bdo_filter_classes": self.bdo_filter_classes,
            "bdo_filter_risk_min": self.bdo_filter_risk_min,
            "bdo_filter_risk_max": self.bdo_filter_risk_max,
            "normalization_mode": self.normalization_mode
        }
    
    def from_dict(self, data):
        """Import configuration depuis dictionnaire"""
        self.profile_name = data.get("profile_name", "Custom")
        self.novelty_diffs = data.get("novelty_diffs", self.novelty_diffs)
        self.fundamental_period = data.get("fundamental_period", 67.29)
        self.sin_amplitude = data.get("sin_amplitude", 2.0)
        self.scales = data.get("scales", [1, 64, 4096, 262144])
        self.scale_weights = data.get("scale_weights", [1.0, 1.0, 1.0, 1.0])
        self.optimizer_threshold = data.get("optimizer_threshold", 90)
        self.match_algorithm = data.get("match_algorithm", "rectangular")
        self.bdo_filter_classes = data.get("bdo_filter_classes", [])
        self.bdo_filter_risk_min = data.get("bdo_filter_risk_min", 1)
        self.bdo_filter_risk_max = data.get("bdo_filter_risk_max", 5)
        self.normalization_mode = data.get("normalization_mode", "weighted_average")
    
    def save_to_file(self, filepath):
        """Sauvegarder profil dans fichier JSON"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de sauvegarder:\n{e}")
            return False
    
    def load_from_file(self, filepath):
        """Charger profil depuis fichier JSON"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.from_dict(data)
            return True
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger:\n{e}")
            return False

# --- 2. Timewave Core (version paramétrable) ---
def compute_timewave(start_date: datetime, end_date: datetime, zero_date: datetime,
                     num_points=500, config=None):
    """Calcul de la courbe Timewave avec configuration expert"""
    if config is None:
        config = ExpertConfig()
    
    total_days = (end_date - start_date).days
    step = max(1, total_days // num_points)
    results = []
    
    # Normalisation des poids
    total_weight = sum(config.scale_weights)
    norm_weights = [w / total_weight for w in config.scale_weights]
    
    for i in range(0, total_days + 1, step):
        current = start_date + timedelta(days=i)
        days_from_zero = (zero_date - current).days
        
        # Composante fractale
        novelty = 0.0
        for scale, weight in zip(config.scales, norm_weights):
            index = abs(days_from_zero // scale) % 64
            if index < len(config.novelty_diffs):
                if config.normalization_mode == "weighted_average":
                    novelty += config.novelty_diffs[index] * weight
                elif config.normalization_mode == "sum":
                    novelty += config.novelty_diffs[index]
                elif config.normalization_mode == "max":
                    novelty = max(novelty, config.novelty_diffs[index])
        
        # Composante sinusoïdale
        phase = (days_from_zero / config.fundamental_period) * 2 * np.pi
        novelty += np.sin(phase) * config.sin_amplitude
        
        results.append({
            'date': current.strftime('%Y-%m-%d'),
            'datetime': current,
            'novelty': novelty
        })
    
    return results

# --- 3. Ontic DB Loader (version avec filtres) ---
class OnticDB:
    def __init__(self, config=None):
        self.anomalies = []
        self.date_index = defaultdict(list)
        self.loaded = False
        self.config = config or ExpertConfig()

    def load(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                raw = json.load(f)
                if isinstance(raw, dict) and "anomalies" in raw:
                    self.anomalies = raw["anomalies"]
                else:
                    self.anomalies = raw
                self._build_index()
                self.loaded = True
                return True
        except Exception as e:
            messagebox.showerror("Erreur BDO", f"Impossible de charger la BDO:\n{e}")
            return False

    def _build_index(self):
        """Construction de l'index avec filtres appliqués"""
        self.date_index.clear()
        for anom in self.anomalies:
            # Appliquer filtres
            if not self._passes_filters(anom):
                continue
            
            dates = set()
            for key in ['derniere_observation', 'date_debut', 'date_fin']:
                if key in anom and anom[key]:
                    try:
                        d = datetime.strptime(anom[key], "%Y-%m-%d").date()
                        # Validation temporelle
                        if -20000 <= d.year <= 3000:
                            dates.add(d)
                    except:
                        continue
            for d in dates:
                self.date_index[d].append(anom)
    
    def _passes_filters(self, anom):
        """Vérifier si une anomalie passe les filtres configurés"""
        # Filtre par classe taxonomique
        if self.config.bdo_filter_classes:
            classe = anom.get("taxonomie", {}).get("classe_principale", "")
            if classe not in self.config.bdo_filter_classes:
                return False
        
        # Filtre par niveau de risque
        risque = anom.get("risque", 3)
        if not (self.config.bdo_filter_risk_min <= risque <= self.config.bdo_filter_risk_max):
            return False
        
        return True

    def get_all_ontic_dates(self):
        return sorted(set(self.date_index.keys()))

    def get_anomalies_around(self, target_date: datetime, radius_days=7, algorithm="rectangular"):
        """Récupération pondérée des anomalies selon algorithme"""
        target = target_date.date()
        anomalies_weighted = []
        
        for delta in range(-radius_days, radius_days + 1):
            d = target + timedelta(days=delta)
            anoms = self.date_index.get(d, [])
            
            # Calcul du poids selon algorithme
            if algorithm == "rectangular":
                weight = 1.0
            elif algorithm == "gaussian":
                sigma = radius_days / 3.0
                weight = np.exp(-(delta**2) / (2 * sigma**2))
            elif algorithm == "exponential":
                weight = np.exp(-abs(delta) / radius_days)
            else:
                weight = 1.0
            
            for anom in anoms:
                anomalies_weighted.append((anom, weight))
        
        return anomalies_weighted

# --- 4. Optimizer Engine (version améliorée) ---
def optimize_zero_date(ontic_dates, start_year=1800, end_year=2030, 
                       search_start="2000-01-01", search_end="2040-12-31", 
                       step_days=7, radius=3, config=None, progress_callback=None):
    """Optimiseur avec callback de progression"""
    if config is None:
        config = ExpertConfig()
    
    start = datetime.strptime(search_start, "%Y-%m-%d")
    end = datetime.strptime(search_end, "%Y-%m-%d")
    best_score = -1
    best_date = None
    
    total_steps = (end - start).days // step_days
    current_step = 0
    
    current = start
    while current <= end:
        curve_start = datetime(start_year, 1, 1)
        curve_end = datetime(end_year, 12, 31)
        data = compute_timewave(curve_start, curve_end, current, num_points=2000, config=config)
        
        novelty_vals = [item['novelty'] for item in data]
        threshold = np.percentile(novelty_vals, config.optimizer_threshold)
        
        high_novelty_set = set()
        for item in data:
            if item['novelty'] >= threshold:
                for delta in range(-radius, radius + 1):
                    high_novelty_set.add((item['datetime'] + timedelta(days=delta)).date())
        
        score = sum(1 for d in ontic_dates if d in high_novelty_set)
        
        if score > best_score:
            best_score = score
            best_date = current
        
        current += timedelta(days=step_days)
        current_step += 1
        
        if progress_callback:
            progress_callback(current_step, total_steps)
    
    return best_date, best_score

# --- 5. Expert Settings Dialog ---
class ExpertSettingsDialog:
    def __init__(self, parent, config, on_apply_callback):
        self.config = config
        self.on_apply = on_apply_callback
        
        self.window = tk.Toplevel(parent)
        self.window.title("⚙️ Paramètres Expert - Timewave Zero")
        self.window.geometry("700x750")
        self.window.resizable(False, False)
        
        # Notebook pour organiser les onglets
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Onglet 1: Table de Nouveauté
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text="📊 Table NOVELTY")
        self._create_novelty_tab(tab1)
        
        # Onglet 2: Paramètres Temporels
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text="⏱️ Temporel")
        self._create_temporal_tab(tab2)
        
        # Onglet 3: Échelles Fractales
        tab3 = ttk.Frame(notebook)
        notebook.add(tab3, text="🔬 Fractales")
        self._create_fractal_tab(tab3)
        
        # Onglet 4: Optimiseur
        tab4 = ttk.Frame(notebook)
        notebook.add(tab4, text="🎯 Optimiseur")
        self._create_optimizer_tab(tab4)
        
        # Onglet 5: Filtres BDO
        tab5 = ttk.Frame(notebook)
        notebook.add(tab5, text="🗂️ Filtres BDO")
        self._create_filters_tab(tab5)
        
        # Boutons de contrôle
        self._create_control_buttons()
    
    def _create_novelty_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="Table NOVELTY_DIFFS (64 valeurs séparées par virgules):",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        
        ttk.Label(frame, text="Cette table définit les variations de nouveauté selon le I-Ching.\n"
                  "Valeurs typiques: -16 à +16. Modifiez avec précaution.",
                  foreground="gray").pack(anchor="w", pady=2)
        
        self.novelty_text = scrolledtext.ScrolledText(frame, height=8, width=70, wrap=tk.WORD)
        self.novelty_text.pack(pady=5, fill="both", expand=True)
        self.novelty_text.insert("1.0", ",".join(map(str, self.config.novelty_diffs)))
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Valider syntaxe", 
                   command=self._validate_novelty).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Réinitialiser (McKenna)", 
                   command=self._reset_novelty).pack(side="left", padx=5)
    
    def _create_temporal_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill="both", expand=True)
        
        # Période fondamentale
        ttk.Label(frame, text="Période sinusoïdale fondamentale (jours):",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        ttk.Label(frame, text="Valeur originale McKenna: 67.29 jours (≈ 1/64 de 4300 jours)",
                  foreground="gray").pack(anchor="w")
        
        period_frame = ttk.Frame(frame)
        period_frame.pack(anchor="w", pady=5)
        self.period_var = tk.DoubleVar(value=self.config.fundamental_period)
        ttk.Spinbox(period_frame, from_=0.1, to=1000, increment=0.01, 
                    textvariable=self.period_var, width=15).pack(side="left", padx=5)
        ttk.Label(period_frame, text="jours").pack(side="left")
        
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Amplitude
        ttk.Label(frame, text="Amplitude de la composante sinusoïdale:",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        ttk.Label(frame, text="Contrôle l'importance de l'oscillation périodique (0 = désactivée)",
                  foreground="gray").pack(anchor="w")
        
        amp_frame = ttk.Frame(frame)
        amp_frame.pack(anchor="w", pady=5)
        self.amplitude_var = tk.DoubleVar(value=self.config.sin_amplitude)
        self.amplitude_scale = ttk.Scale(amp_frame, from_=0, to=10, variable=self.amplitude_var,
                                         orient="horizontal", length=300)
        self.amplitude_scale.pack(side="left", padx=5)
        self.amplitude_label = ttk.Label(amp_frame, text=f"{self.config.sin_amplitude:.2f}")
        self.amplitude_label.pack(side="left", padx=5)
        
        self.amplitude_var.trace_add("write", lambda *_: 
            self.amplitude_label.config(text=f"{self.amplitude_var.get():.2f}"))
    
    def _create_fractal_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="Échelles fractales (séparées par virgules):",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        ttk.Label(frame, text="Exemple: 1,64,4096,262144 (64⁰, 64¹, 64², 64³)",
                  foreground="gray").pack(anchor="w")
        
        self.scales_entry = ttk.Entry(frame, width=50)
        self.scales_entry.pack(pady=5, anchor="w")
        self.scales_entry.insert(0, ",".join(map(str, self.config.scales)))
        
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=15)
        
        ttk.Label(frame, text="Poids par échelle (même nombre de valeurs):",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        ttk.Label(frame, text="Permet de pondérer différemment chaque niveau fractal",
                  foreground="gray").pack(anchor="w")
        
        self.weights_entry = ttk.Entry(frame, width=50)
        self.weights_entry.pack(pady=5, anchor="w")
        self.weights_entry.insert(0, ",".join(map(str, self.config.scale_weights)))
        
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=15)
        
        ttk.Label(frame, text="Mode de normalisation:",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        
        self.norm_var = tk.StringVar(value=self.config.normalization_mode)
        ttk.Radiobutton(frame, text="Moyenne pondérée (recommandé)", 
                        variable=self.norm_var, value="weighted_average").pack(anchor="w")
        ttk.Radiobutton(frame, text="Somme simple", 
                        variable=self.norm_var, value="sum").pack(anchor="w")
        ttk.Radiobutton(frame, text="Maximum absolu", 
                        variable=self.norm_var, value="max").pack(anchor="w")
    
    def _create_optimizer_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="Seuil de détection des pics (percentile):",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        ttk.Label(frame, text="Seuls les N% supérieurs de nouveauté sont considérés comme pics",
                  foreground="gray").pack(anchor="w")
        
        thresh_frame = ttk.Frame(frame)
        thresh_frame.pack(anchor="w", pady=5)
        self.threshold_var = tk.IntVar(value=self.config.optimizer_threshold)
        ttk.Spinbox(thresh_frame, from_=50, to=99, textvariable=self.threshold_var, 
                    width=10).pack(side="left", padx=5)
        ttk.Label(thresh_frame, text="% (90 = top 10%)").pack(side="left")
        
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=15)
        
        ttk.Label(frame, text="Algorithme de correspondance temporelle:",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        
        self.match_var = tk.StringVar(value=self.config.match_algorithm)
        ttk.Radiobutton(frame, text="Rectangulaire (±N jours, poids constant)", 
                        variable=self.match_var, value="rectangular").pack(anchor="w")
        ttk.Radiobutton(frame, text="Gaussienne (poids décroissant, σ=N/3)", 
                        variable=self.match_var, value="gaussian").pack(anchor="w")
        ttk.Radiobutton(frame, text="Exponentielle (décroissance exponentielle)", 
                        variable=self.match_var, value="exponential").pack(anchor="w")
    
    def _create_filters_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="Filtrer les anomalies BDO par classe taxonomique:",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        ttk.Label(frame, text="Laisser tout décoché = toutes les classes actives",
                  foreground="gray").pack(anchor="w")
        
        classes_frame = ttk.Frame(frame)
        classes_frame.pack(anchor="w", pady=5)
        
        self.class_vars = {}
        for classe in ["IR", "RM", "ESC", "VMO", "Omega", "EOR"]:
            var = tk.BooleanVar(value=(classe in self.config.bdo_filter_classes))
            self.class_vars[classe] = var
            ttk.Checkbutton(classes_frame, text=classe, variable=var).pack(anchor="w")
        
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=15)
        
        ttk.Label(frame, text="Filtrer par niveau de risque:",
                  font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
        
        risk_frame = ttk.Frame(frame)
        risk_frame.pack(anchor="w", pady=5)
        ttk.Label(risk_frame, text="Min:").pack(side="left", padx=5)
        self.risk_min_var = tk.IntVar(value=self.config.bdo_filter_risk_min)
        ttk.Spinbox(risk_frame, from_=1, to=5, textvariable=self.risk_min_var, 
                    width=5).pack(side="left", padx=5)
        ttk.Label(risk_frame, text="Max:").pack(side="left", padx=5)
        self.risk_max_var = tk.IntVar(value=self.config.bdo_filter_risk_max)
        ttk.Spinbox(risk_frame, from_=1, to=5, textvariable=self.risk_max_var, 
                    width=5).pack(side="left", padx=5)
    
    def _create_control_buttons(self):
        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="✓ Appliquer", 
                   command=self.apply_settings, width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="↺ Réinitialiser tout", 
                   command=self.reset_all, width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="✖ Annuler", 
                   command=self.window.destroy, width=15).pack(side="left", padx=5)
    
    def _validate_novelty(self):
        try:
            text = self.novelty_text.get("1.0", "end-1c")
            values = [float(x.strip()) for x in text.split(",") if x.strip()]
            if len(values) != 64:
                messagebox.showwarning("Validation", f"Attendu: 64 valeurs, trouvé: {len(values)}")
            else:
                messagebox.showinfo("Validation", "✓ Syntaxe valide (64 valeurs)")
        except Exception as e:
            messagebox.showerror("Erreur", f"Syntaxe invalide:\n{e}")
    
    def _reset_novelty(self):
        default = [
            0, -3, -1, -6, 8, 1, -7, -4, -2, -1, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2,
            16, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2
        ]
        self.novelty_text.delete("1.0", "end")
        self.novelty_text.insert("1.0", ",".join(map(str, default)))
    
    def apply_settings(self):
        try:
            # Table NOVELTY
            text = self.novelty_text.get("1.0", "end-1c")
            self.config.novelty_diffs = [float(x.strip()) for x in text.split(",") if x.strip()]
            if len(self.config.novelty_diffs) != 64:
                raise ValueError(f"Table NOVELTY doit contenir 64 valeurs (trouvé: {len(self.config.novelty_diffs)})")
            
            # Temporel
            self.config.fundamental_period = self.period_var.get()
            self.config.sin_amplitude = self.amplitude_var.get()
            
            # Fractales
            self.config.scales = [int(x.strip()) for x in self.scales_entry.get().split(",") if x.strip()]
            self.config.scale_weights = [float(x.strip()) for x in self.weights_entry.get().split(",") if x.strip()]
            if len(self.config.scales) != len(self.config.scale_weights):
                raise ValueError("Nombre d'échelles et de poids doit être identique")
            self.config.normalization_mode = self.norm_var.get()
            
            # Optimiseur
            self.config.optimizer_threshold = self.threshold_var.get()
            self.config.match_algorithm = self.match_var.get()
            
            # Filtres BDO
            self.config.bdo_filter_classes = [k for k, v in self.class_vars.items() if v.get()]
            self.config.bdo_filter_risk_min = self.risk_min_var.get()
            self.config.bdo_filter_risk_max = self.risk_max_var.get()
            
            messagebox.showinfo("Succès", "Configuration appliquée avec succès!")
            self.on_apply()
            self.window.destroy()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'appliquer la configuration:\n{e}")
    
    def reset_all(self):
        if messagebox.askyesno("Confirmation", 
                               "Réinitialiser tous les paramètres aux valeurs par défaut ?"):
            self.config.__init__()
            self.window.destroy()
            self.on_apply()

# --- 6. Progress Dialog ---
class ProgressDialog:
    def __init__(self, parent, title="Optimisation en cours..."):
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("400x120")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        ttk.Label(self.window, text=title, font=("Arial", 11, "bold")).pack(pady=10)
        
        self.progress = ttk.Progressbar(self.window, length=350, mode='determinate')
        self.progress.pack(pady=10)
        
        self.label = ttk.Label(self.window, text="Initialisation...")
        self.label.pack()
    
    def update(self, current, total):
        progress_pct = (current / total) * 100
        self.progress['value'] = progress_pct
        self.label.config(text=f"Étape {current}/{total} ({progress_pct:.1f}%)")
        self.window.update()
    
    def close(self):
        self.window.destroy()

# --- 7. Main Application ---
class TimewaveApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌀 Timewave Zero — Expert Edition v2.0")
        self.root.geometry("1400x850")
        self.root.configure(bg='#0f0f1b')
        
        # Configuration expert
        self.config = ExpertConfig()
        
        # Variables UI
        self.start_var = tk.StringVar(value="1900-01-01")
        self.end_var = tk.StringVar(value="2026-12-31")
        self.zero_var = tk.StringVar(value="2012-12-21")
        self.points_var = tk.IntVar(value=800)
        self.scales_var = tk.StringVar(value="1,64,4096")
        self.radius_var = tk.IntVar(value=7)
        self.mode_var = tk.StringVar(value="quantitatif")
        self.expert_enabled = tk.BooleanVar(value=False)
        
        # Base de données ontique
        self.ontic_db = OnticDB(self.config)
        self.data = []
        
        # Statistiques
        self.stats_text = ""
        
        self.create_widgets()
        self.compute_and_plot()
    
    def create_widgets(self):
        # Frame principal avec scrollbar
        main_container = ttk.Frame(self.root)
        main_container.pack(fill="both", expand=True)
        
        # Panneau de contrôle
        control_frame = ttk.Frame(main_container, padding="10")
        control_frame.pack(fill="x", padx=10, pady=5)
        
        # Ligne 1: Dates de base
        row1 = ttk.Frame(control_frame)
        row1.pack(fill="x", pady=5)
        
        ttk.Label(row1, text="Début:").pack(side="left", padx=5)
        ttk.Entry(row1, textvariable=self.start_var, width=12).pack(side="left")
        ttk.Label(row1, text="Fin:").pack(side="left", padx=5)
        ttk.Entry(row1, textvariable=self.end_var, width=12).pack(side="left")
        ttk.Label(row1, text="Date Zéro:").pack(side="left", padx=5)
        ttk.Entry(row1, textvariable=self.zero_var, width=12).pack(side="left")
        
        # Ligne 2: Paramètres de base
        row2 = ttk.Frame(control_frame)
        row2.pack(fill="x", pady=5)
        
        ttk.Label(row2, text="Points:").pack(side="left", padx=5)
        ttk.Scale(row2, from_=100, to=2000, variable=self.points_var,
                  orient="horizontal", length=150).pack(side="left")
        self.points_label = ttk.Label(row2, text=str(self.points_var.get()))
        self.points_label.pack(side="left", padx=5)
        self.points_var.trace_add("write", lambda *_: 
            self.points_label.config(text=str(int(self.points_var.get()))))
        
        ttk.Label(row2, text="Rayon (jours):").pack(side="left", padx=5)
        ttk.Scale(row2, from_=1, to=30, variable=self.radius_var,
                  orient="horizontal", length=100).pack(side="left")
        self.radius_label = ttk.Label(row2, text=str(self.radius_var.get()))
        self.radius_label.pack(side="left", padx=5)
        self.radius_var.trace_add("write", lambda *_: 
            self.radius_label.config(text=str(int(self.radius_var.get()))))
        
        # Ligne 3: BDO et Mode
        row3 = ttk.Frame(control_frame)
        row3.pack(fill="x", pady=5)
        
        ttk.Button(row3, text="📂 Charger BDO", 
                   command=self.load_ontic_db).pack(side="left", padx=5)
        
        mode_frame = ttk.LabelFrame(row3, text="Mode d'affichage", padding="5")
        mode_frame.pack(side="left", padx=10)
        ttk.Radiobutton(mode_frame, text="Quantitatif", variable=self.mode_var,
                        value="quantitatif").pack(side="left", padx=5)
        ttk.Radiobutton(mode_frame, text="Qualitatif", variable=self.mode_var,
                        value="qualitatif").pack(side="left", padx=5)
        
        # Ligne 4: Mode Expert
        expert_frame = ttk.LabelFrame(control_frame, text="🔬 Mode Expert", padding="5")
        expert_frame.pack(fill="x", pady=10)
        
        ttk.Checkbutton(expert_frame, text="Activer paramètres avancés",
                        variable=self.expert_enabled).pack(side="left", padx=5)
        
        self.expert_btn = ttk.Button(expert_frame, text="⚙️ Configurer...",
                                     command=self.open_expert_settings)
        self.expert_btn.pack(side="left", padx=5)
        
        self.profile_label = ttk.Label(expert_frame, 
                                       text=f"Profil: {self.config.profile_name}",
                                       foreground="#00aaff")
        self.profile_label.pack(side="left", padx=10)
        
        ttk.Button(expert_frame, text="💾 Sauvegarder profil",
                   command=self.save_profile).pack(side="left", padx=5)
        ttk.Button(expert_frame, text="📁 Charger profil",
                   command=self.load_profile).pack(side="left", padx=5)
        
        # Ligne 5: Actions
        action_frame = ttk.Frame(control_frame)
        action_frame.pack(fill="x", pady=10)
        
        ttk.Button(action_frame, text="🔄 Calculer", 
                   command=self.compute_and_plot).pack(side="left", padx=5)
        ttk.Button(action_frame, text="🎯 Optimiser Date Zéro", 
                   command=self.optimize_zero).pack(side="left", padx=5)
        ttk.Button(action_frame, text="📊 Statistiques", 
                   command=self.show_statistics).pack(side="left", padx=5)
        ttk.Button(action_frame, text="💾 Exporter PNG", 
                   command=self.export_png).pack(side="left", padx=5)
        ttk.Button(action_frame, text="📄 Exporter CSV", 
                   command=self.export_csv).pack(side="left", padx=5)
        ttk.Button(action_frame, text="ℹ️ Info", 
                   command=self.show_info).pack(side="right", padx=5)
        
        # Graphique
        self.fig, self.ax = plt.subplots(figsize=(14, 7))
        self.fig.patch.set_facecolor('#0f0f1b')
        self.ax.set_facecolor('#1a1a2e')
        self.canvas = FigureCanvasTkAgg(self.fig, master=main_container)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)
    
    def load_ontic_db(self):
        path = filedialog.askopenfilename(
            title="Charger Base de Données Ontique",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            # Mettre à jour la config dans la DB
            self.ontic_db.config = self.config
            if self.ontic_db.load(path):
                messagebox.showinfo("Succès", 
                    f"BDO chargée: {len(self.ontic_db.anomalies)} anomalies totales\n"
                    f"Après filtres: {len(self.ontic_db.date_index)} dates indexées")
                self.compute_and_plot()
    
    def open_expert_settings(self):
        ExpertSettingsDialog(self.root, self.config, self.on_config_changed)
    
    def on_config_changed(self):
        """Callback quand la config expert change"""
        self.profile_label.config(text=f"Profil: {self.config.profile_name}")
        # Recharger la BDO avec les nouveaux filtres
        if self.ontic_db.loaded:
            self.ontic_db.config = self.config
            self.ontic_db._build_index()
        self.compute_and_plot()
    
    def save_profile(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Profile", "*.json")],
            title="Sauvegarder profil expert"
        )
        if path:
            if self.config.save_to_file(path):
                messagebox.showinfo("Succès", f"Profil sauvegardé:\n{path}")
    
    def load_profile(self):
        path = filedialog.askopenfilename(
            title="Charger profil expert",
            filetypes=[("JSON Profile", "*.json")]
        )
        if path and self.config.load_from_file(path):
            messagebox.showinfo("Succès", f"Profil chargé:\n{self.config.profile_name}")
            self.on_config_changed()
    
    def parse_date(self, s):
        return datetime.strptime(s, "%Y-%m-%d")
    
    def compute_and_plot(self):
        try:
            start = self.parse_date(self.start_var.get())
            end = self.parse_date(self.end_var.get())
            zero = self.parse_date(self.zero_var.get())
            points = self.points_var.get()
            
            if start >= end:
                raise ValueError("La date de début doit être avant la date de fin.")
            
            # Calcul avec config expert
            self.data = compute_timewave(start, end, zero, num_points=points, config=self.config)
            
            # Calcul des statistiques
            self._compute_statistics()
            
            # Visualisation
            self.ax.clear()
            dates = [item['datetime'] for item in self.data]
            novelty = [item['novelty'] for item in self.data]
            
            if self.ontic_db.loaded and self.mode_var.get() == "quantitatif":
                radius = self.radius_var.get()
                densities = []
                for item in self.data:
                    anoms_weighted = self.ontic_db.get_anomalies_around(
                        item['datetime'], radius, self.config.match_algorithm
                    )
                    densities.append(sum(w for _, w in anoms_weighted))
                
                max_density = max(densities) if max(densities) > 0 else 1
                for i in range(len(dates) - 1):
                    d_norm = min(1.0, densities[i] / max_density)
                    color = (d_norm, 0.1, 0.1, 0.8)
                    self.ax.plot(dates[i:i+2], novelty[i:i+2], color=color, linewidth=2.0)
                self.ax.plot([], [], color='red', linewidth=2.0, label="Densité Ontique")
                
            else:
                self.ax.plot(dates, novelty, color='cyan', linewidth=1.5, label="Nouveauté")
                
                if self.ontic_db.loaded and self.mode_var.get() == "qualitatif":
                    qual_colors = {
                        "blanc": "#ffffff",
                        "gris": "#aaaaaa",
                        "noir": "#000000",
                        "NC": "#ff00ff"
                    }
                    radius = self.radius_var.get()
                    for item in self.data:
                        anoms_weighted = self.ontic_db.get_anomalies_around(
                            item['datetime'], radius, self.config.match_algorithm
                        )
                        if not anoms_weighted:
                            continue
                        
                        coeurs = [a.get("coeur_dominant", "NC") for a, _ in anoms_weighted]
                        color_key = "NC"
                        if "noir" in coeurs:
                            color_key = "noir"
                        elif "blanc" in coeurs:
                            color_key = "blanc"
                        elif "gris" in coeurs:
                            color_key = "gris"
                        
                        color = qual_colors.get(color_key, "#ff00ff")
                        self.ax.scatter(item['datetime'], item['novelty'],
                                       color=color, s=40, edgecolors='white', 
                                       linewidth=0.3, alpha=0.8)
            
            self.ax.set_title(
                f"Onde de Nouveauté Temporelle — Timewave Zero Expert\n"
                f"Profil: {self.config.profile_name}",
                color='white', fontsize=12
            )
            self.ax.set_ylabel("Niveau de nouveauté", color='lightgray')
            self.ax.tick_params(colors='lightgray')
            self.ax.grid(True, linestyle='--', alpha=0.3)
            self.ax.legend(loc='upper right', facecolor='#1a1a2e', 
                          edgecolor='cyan', labelcolor='white')
            self.canvas.draw()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de générer la courbe:\n{e}")
    
    def _compute_statistics(self):
        """Calcul des statistiques sur la courbe"""
        if not self.data:
            return
        
        novelty_vals = [d['novelty'] for d in self.data]
        
        stats = {
            'min': min(novelty_vals),
            'max': max(novelty_vals),
            'mean': np.mean(novelty_vals),
            'std': np.std(novelty_vals),
            'median': np.median(novelty_vals),
            'p10': np.percentile(novelty_vals, 10),
            'p90': np.percentile(novelty_vals, 90)
        }
        
        # Détection des pics
        threshold = np.percentile(novelty_vals, 90)
        peaks = [d for d in self.data if d['novelty'] >= threshold]
        
        # Corrélation avec BDO si chargée
        correlation = "N/A"
        if self.ontic_db.loaded:
            ontic_dates = self.ontic_db.get_all_ontic_dates()
            radius = self.radius_var.get()
            high_novelty_set = set()
            for item in self.data:
                if item['novelty'] >= threshold:
                    for delta in range(-radius, radius + 1):
                        high_novelty_set.add((item['datetime'] + timedelta(days=delta)).date())
            
            matches = sum(1 for d in ontic_dates if d in high_novelty_set)
            total_dates = len(ontic_dates)
            if total_dates > 0:
                correlation = f"{matches}/{total_dates} ({100*matches/total_dates:.1f}%)"
        
        self.stats_text = f"""
═══════════════════════════════════════════
   STATISTIQUES TIMEWAVE ZERO
═══════════════════════════════════════════

📊 STATISTIQUES DESCRIPTIVES
────────────────────────────────────────────
  Minimum          : {stats['min']:.3f}
  Maximum          : {stats['max']:.3f}
  Moyenne          : {stats['mean']:.3f}
  Écart-type       : {stats['std']:.3f}
  Médiane          : {stats['median']:.3f}
  10e percentile   : {stats['p10']:.3f}
  90e percentile   : {stats['p90']:.3f}

🎯 DÉTECTION DES PICS
────────────────────────────────────────────
  Seuil (P90)      : {threshold:.3f}
  Nombre de pics   : {len(peaks)}
  
🔗 CORRÉLATION AVEC BDO
────────────────────────────────────────────
  Correspondances  : {correlation}
  Rayon utilisé    : ±{self.radius_var.get()} jours
  Algorithme       : {self.config.match_algorithm}

⚙️ CONFIGURATION ACTIVE
────────────────────────────────────────────
  Profil           : {self.config.profile_name}
  Période (sin)    : {self.config.fundamental_period:.2f} jours
  Amplitude (sin)  : {self.config.sin_amplitude:.2f}
  Échelles         : {len(self.config.scales)} niveaux
  Normalisation    : {self.config.normalization_mode}

═══════════════════════════════════════════
"""
    
    def show_statistics(self):
        if not self.stats_text:
            messagebox.showinfo("Info", "Calculez d'abord une courbe pour voir les statistiques.")
            return
        
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📊 Statistiques détaillées")
        stats_window.geometry("500x600")
        
        text = scrolledtext.ScrolledText(stats_window, font=("Courier", 10), 
                                         wrap=tk.WORD, bg='#1a1a2e', fg='#00ff00')
        text.pack(fill="both", expand=True, padx=10, pady=10)
        text.insert("1.0", self.stats_text)
        text.config(state="disabled")
        
        ttk.Button(stats_window, text="Fermer", 
                   command=stats_window.destroy).pack(pady=5)
    
    def optimize_zero(self):
        if not self.ontic_db.loaded:
            messagebox.showwarning("Avertissement", 
                                  "Veuillez charger une BDO avant d'optimiser.")
            return
        
        self.root.config(cursor="watch")
        self.root.update()
        
        # Créer dialog de progression
        progress_dialog = ProgressDialog(self.root, "Optimisation de la Date Zéro...")
        
        def progress_callback(current, total):
            progress_dialog.update(current, total)
        
        try:
            ontic_dates = self.ontic_db.get_all_ontic_dates()
            if not ontic_dates:
                raise ValueError("Aucune date valide trouvée dans la BDO.")
            
            best_date, score = optimize_zero_date(
                ontic_dates,
                start_year=int(self.start_var.get()[:4]),
                end_year=int(self.end_var.get()[:4]),
                search_start="2000-01-01",
                search_end="2040-12-31",
                step_days=7,
                radius=self.radius_var.get(),
                config=self.config,
                progress_callback=progress_callback
            )
            
            progress_dialog.close()
            
            self.zero_var.set(best_date.strftime("%Y-%m-%d"))
            messagebox.showinfo("Optimisation réussie",
                f"Nouvelle date zéro optimale trouvée:\n\n"
                f"📅 {best_date.strftime('%Y-%m-%d')}\n"
                f"🎯 Score: {score} anomalies alignées\n\n"
                f"Algorithme: {self.config.match_algorithm}\n"
                f"Seuil: P{self.config.optimizer_threshold}")
            
            self.compute_and_plot()
            
        except Exception as e:
            progress_dialog.close()
            messagebox.showerror("Erreur", f"Échec de l'optimisation:\n{e}")
        finally:
            self.root.config(cursor="")
    
    def export_png(self):
        if not self.data:
            messagebox.showwarning("Avertissement", "Aucune donnée à exporter.")
            return
        
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
            title="Exporter graphique PNG"
        )
        if path:
            self.fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='#0f0f1b')
            messagebox.showinfo("Succès", f"PNG sauvegardé:\n{path}")
    
    def export_csv(self):
        if not self.data:
            messagebox.showwarning("Avertissement", "Aucune donnée à exporter.")
            return
        
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv")],
            title="Exporter données CSV"
        )
        if path:
            import csv
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['date', 'novelty'])
                writer.writeheader()
                for row in self.data:
                    writer.writerow({'date': row['date'], 'novelty': f"{row['novelty']:.6f}"})
            messagebox.showinfo("Succès", f"CSV sauvegardé:\n{path}")
    
    def show_info(self):
        info = """
🌀 TIMEWAVE ZERO — EXPERT EDITION v2.0
═══════════════════════════════════════════════

📖 DESCRIPTION
Cette application implémente la théorie Timewave Zero
de Terence McKenna avec des fonctionnalités avancées
pour la recherche et l'analyse ontique.

🎯 FONCTIONNALITÉS
• Calcul de la courbe de nouveauté temporelle
• Superposition de la Base de Données Ontique (BDO)
• Optimisation automatique de la Date Zéro
• Mode Expert avec paramètres configurables
• Export PNG/CSV haute résolution
• Statistiques détaillées

🔬 MODE EXPERT
Le mode Expert permet de modifier :
  ✓ Table NOVELTY_DIFFS (64 valeurs I-Ching)
  ✓ Période et amplitude sinusoïdale
  ✓ Échelles fractales et pondérations
  ✓ Algorithmes d'optimisation
  ✓ Filtres taxonomiques BDO
  ✓ Modes de normalisation

📊 MODES D'AFFICHAGE
• Quantitatif : Densité d'anomalies (gradient rouge)
• Qualitatif : Cœurs dominants (noir/gris/blanc)

💾 PROFILS
Sauvegardez et chargez vos configurations
personnalisées pour une reproductibilité totale.

═══════════════════════════════════════════════
Développé avec 🧬 pour la recherche ontique
"""
        messagebox.showinfo("À propos", info)

# --- 8. Launch ---
if __name__ == "__main__":
    root = tk.Tk()
    app = TimewaveApp(root)
    root.mainloop()