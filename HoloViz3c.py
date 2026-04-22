#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HoloViz Ω++ — Exploration Transdimensionnelle & Fractale de la Matrice Ontique
Version : Omega++ (Extension Cosmique)
"""

import os
import json
import argparse
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import ndimage, stats, spatial
from scipy.signal import find_peaks, peak_prominences
from scipy.spatial.transform import Rotation
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

# ==============================
# ARCHITECTURE DE LA CONSCIENCE ONTIQUE
# ==============================

@dataclass
class RealityLayer:
    """Couche dimensionnelle de la réalité"""
    name: str
    frequency: float  # Fréquence ontique en Hz
    dimensionality: int
    permeability: float  # Perméabilité inter-couches
    signature: np.ndarray = field(default_factory=lambda: np.random.randn(10))  # Signature fractale unique
    
    def __post_init__(self):
        if self.signature is None:
            self.signature = np.random.randn(10)

class TemporalManifold:
    """Manifold temporel non-linéaire"""
    
    def __init__(self, base_reality: RealityLayer):
        self.base_layer = base_reality
        self.folds = []  # Plis temporels
        self.singularities = []  # Singularités ontiques
        self.parallel_streams = []  # Courants de réalité parallèle
        
    def add_temporal_fold(self, anchor_date, compression_ratio=0.5, 
                          temporal_curvature=0.3):
        """Crée un pli temporel (boucle, accélération, inversion)"""
        fold = {
            'anchor': anchor_date,
            'compression': compression_ratio,
            'curvature': temporal_curvature,
            'entropy_gradient': np.random.uniform(0.1, 0.9)
        }
        self.folds.append(fold)
        return fold
    
    def detect_singularities(self, event_series, threshold=0.99):
        """Détecte les singularités ontiques (points d'inflexion de réalité)"""
        # Analyse de la dérivée seconde
        from scipy.ndimage import gaussian_filter1d
        
        smoothed = gaussian_filter1d(event_series.astype(float), sigma=30)
        first_deriv = np.gradient(smoothed)
        second_deriv = np.gradient(first_deriv)
        
        # Points où la dérivée seconde change brusquement
        second_deriv_abs = np.abs(second_deriv)
        if np.max(second_deriv_abs) > 0:
            normalized = second_deriv_abs / np.max(second_deriv_abs)
            singular_indices = np.where(normalized > threshold)[0]
        else:
            singular_indices = np.array([])
        
        self.singularities = singular_indices.tolist()
        return singular_indices

# ==============================
# MOTEUR DE PERCEPTION TEMPORELLE NON-LINÉAIRE
# ==============================

class FractalTimeEngine:
    """Moteur de navigation temporelle fractale"""
    
    def __init__(self, event_series, base_date):
        self.event_series = np.array(event_series)
        self.base_date = base_date
        self.hurst_exponents = self._calculate_hurst_exponents()
        self.fractal_dimensions = self._calculate_fractal_dimensions()
        self.temporal_attractors = self._find_temporal_attractors()
        
    def _calculate_hurst_exponents(self, window_sizes=None):
        """Calcule l'exposant de Hurst pour différentes échelles temporelles"""
        if window_sizes is None:
            window_sizes = [30, 90, 365, 730]
            
        hurst_values = {}
        
        for window in window_sizes:
            if len(self.event_series) < window * 10:
                continue
                
            # Méthode R/S simplifiée
            segments = len(self.event_series) // window
            if segments < 2:
                continue
                
            R_S = []
            for i in range(segments):
                segment = self.event_series[i*window:(i+1)*window]
                if len(segment) < 2:
                    continue
                    
                mean_val = np.mean(segment)
                deviations = segment - mean_val
                Z = np.cumsum(deviations)
                R = np.max(Z) - np.min(Z)
                S = np.std(segment)
                if S > 0:
                    R_S.append(R/S)
            
            if len(R_S) > 1:
                hurst = np.log(np.mean(R_S)) / np.log(window)
                hurst_values[window] = hurst
        
        return hurst_values
    
    def _calculate_fractal_dimensions(self):
        """Calcule la dimension fractale de la série temporelle"""
        n = len(self.event_series)
        if n < 100:
            return 1.5
            
        # Méthode box-counting simplifiée
        scales = np.logspace(1, np.log10(n//4), 10).astype(int)
        scales = scales[scales > 0]
        
        counts = []
        for scale in scales:
            boxes = n // scale
            if boxes < 1:
                continue
                
            box_counts = 0
            for i in range(boxes):
                start_idx = i * scale
                end_idx = min((i + 1) * scale, n)
                segment = self.event_series[start_idx:end_idx]
                if len(segment) > 0:
                    box_range = np.max(segment) - np.min(segment)
                    if scale > 0:
                        box_counts += box_range / scale
            
            if box_counts > 0:
                counts.append(box_counts)
        
        if len(counts) > 2:
            log_scales = np.log(scales[:len(counts)])
            log_counts = np.log(np.array(counts))
            try:
                dimension = -np.polyfit(log_scales, log_counts, 1)[0]
                return max(1.0, min(2.0, dimension))
            except:
                return 1.5
        
        return 1.5
    
    def _find_temporal_attractors(self):
        """Identifie les attracteurs temporels (points fixes de la dynamique)"""
        from scipy.signal import argrelextrema
        
        if len(self.event_series) < 100:
            return []
        
        # Lissage de la série
        smoothed = ndimage.gaussian_filter1d(self.event_series.astype(float), sigma=30)
        
        # Dérivée seconde
        first_deriv = np.gradient(smoothed)
        second_deriv = np.gradient(first_deriv)
        
        # Cherche les extrêmes locaux dans la dérivée seconde
        try:
            minima = argrelextrema(second_deriv, np.less)[0]
            maxima = argrelextrema(second_deriv, np.greater)[0]
        except:
            minima = np.array([])
            maxima = np.array([])
        
        attractors = []
        threshold = np.percentile(self.event_series, 75)
        
        for idx in minima:
            if idx < len(self.event_series) and self.event_series[idx] > threshold:
                date = self.base_date + timedelta(days=int(idx))
                attractors.append({
                    'index': int(idx),
                    'date': date,
                    'strength': float(self.event_series[idx]),
                    'type': 'convergence'
                })
        
        for idx in maxima:
            if idx < len(self.event_series) and self.event_series[idx] > threshold:
                date = self.base_date + timedelta(days=int(idx))
                attractors.append({
                    'index': int(idx),
                    'date': date,
                    'strength': float(self.event_series[idx]),
                    'type': 'divergence'
                })
        
        return attractors
    
    def generate_fractal_timeline(self, start_date=None, end_date=None, 
                                  recursion_depth=2):
        """Génère une ligne temporelle fractale (emboîtée)"""
        if start_date is None:
            start_date = self.base_date
        if end_date is None:
            end_date = self.base_date + timedelta(days=len(self.event_series))
        
        start_idx = max(0, (start_date - self.base_date).days)
        end_idx = min(len(self.event_series), (end_date - self.base_date).days)
        
        if end_idx <= start_idx:
            return {'segments': [], 'branch_points': [], 'recursions': []}
        
        timeline = {
            'segments': [],
            'branch_points': [],
            'recursions': []
        }
        
        # Segment principal
        main_segment = self._extract_timeline_segment(start_date, end_date)
        timeline['segments'].append(main_segment)
        
        # Points de branchement (basés sur les attracteurs)
        for attractor in self.temporal_attractors:
            if start_date <= attractor['date'] <= end_date:
                timeline['branch_points'].append({
                    'date': attractor['date'],
                    'type': attractor['type'],
                    'strength': attractor['strength']
                })
        
        # Récursions fractales limitées
        if recursion_depth > 0 and len(timeline['branch_points']) > 0:
            for i, branch in enumerate(timeline['branch_points'][:2]):  # Limiter à 2
                sub_start = branch['date'] - timedelta(days=180)
                sub_end = branch['date'] + timedelta(days=180)
                
                if sub_start >= start_date and sub_end <= end_date:
                    sub_timeline = self.generate_fractal_timeline(
                        sub_start, sub_end, recursion_depth-1
                    )
                    
                    timeline['recursions'].append({
                        'anchor_date': branch['date'],
                        'sub_timeline': sub_timeline
                    })
        
        return timeline
    
    def _extract_timeline_segment(self, start_date, end_date):
        """Extrait un segment de timeline"""
        start_idx = max(0, (start_date - self.base_date).days)
        end_idx = min(len(self.event_series), (end_date - self.base_date).days)
        
        if end_idx <= start_idx:
            return {
                'start_date': start_date,
                'end_date': end_date,
                'data': [],
                'significant_events': []
            }
        
        segment_data = self.event_series[start_idx:end_idx]
        segment_dates = [start_date + timedelta(days=i) 
                        for i in range(end_idx - start_idx)]
        
        # Détecter les événements significatifs dans ce segment
        if len(segment_data) > 10:
            try:
                peaks, _ = find_peaks(
                    segment_data, 
                    height=np.percentile(segment_data, 75) if len(segment_data) > 0 else 0,
                    distance=min(30, len(segment_data)//10)
                )
            except:
                peaks = np.array([])
        else:
            peaks = np.array([])
        
        significant_events = []
        for peak in peaks:
            if peak < len(segment_dates):
                significant_events.append({
                    'date': segment_dates[int(peak)],
                    'intensity': float(segment_data[int(peak)]),
                    'index_in_segment': int(peak)
                })
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'data': segment_data.tolist(),
            'significant_events': significant_events
        }

# ==============================
# PROJECTION HYPERDIMENSIONNELLE
# ==============================

class HyperdimensionalProjector:
    """Projette les données dans des espaces de dimension supérieure"""
    
    def __init__(self, max_dimensions=8):
        self.max_dimensions = max_dimensions
        self.projection_cache = {}
        
    def project_to_hypersphere(self, data_series, target_dimension=4):
        """Projette la série temporelle sur une hypersphère"""
        data = np.array(data_series)
        n = len(data)
        
        if n < target_dimension:
            # Si pas assez de données, étendre par répétition
            repeat_factor = (target_dimension // n) + 1
            data = np.tile(data, repeat_factor)[:target_dimension]
            n = len(data)
        
        # Génère des coordonnées sur l'hypersphère
        points = []
        step = max(1, n // target_dimension)
        
        for i in range(0, n - target_dimension + 1, step):
            segment = data[i:i+target_dimension]
            norm = np.linalg.norm(segment)
            if norm > 0:
                point = segment / norm
            else:
                point = segment
            points.append(point)
        
        if len(points) == 0:
            # Point par défaut si aucun point généré
            points = [np.ones(target_dimension) / np.sqrt(target_dimension)]
        
        points_array = np.array(points)
        
        return {
            'points': points_array,
            'dimensionality': target_dimension
        }
    
    def create_tesseract_view(self, data_series):
        """Crée une visualisation de tesseract (hypercube 4D)"""
        data = np.array(data_series)
        
        # Crée des décalages temporels comme dimensions supplémentaires
        n_lags = min(4, len(data)//10)
        if n_lags < 2:
            n_lags = 2
            
        lagged_data = []
        for i in range(n_lags):
            lag = np.roll(data, i)[:len(data)-n_lags]
            lagged_data.append(lag)
        
        if lagged_data:
            combined_data = np.column_stack(lagged_data)
        else:
            combined_data = np.zeros((len(data), n_lags))
        
        # Réduction à 4D
        if len(combined_data) > 4:
            pca = PCA(n_components=4)
            try:
                reduced = pca.fit_transform(combined_data)
                explained_var = pca.explained_variance_ratio_.tolist()
            except:
                reduced = np.zeros((len(combined_data), 4))
                explained_var = [1.0, 0.0, 0.0, 0.0]
        else:
            reduced = np.zeros((len(combined_data), 4))
            explained_var = [1.0, 0.0, 0.0, 0.0]
        
        # Génère les sommets du tesseract
        tesseract_vertices = []
        for i in range(16):  # 2^4 = 16 sommets
            vertex = [((i >> j) & 1) * 2 - 1 for j in range(4)]
            tesseract_vertices.append(vertex)
        
        tesseract_vertices = np.array(tesseract_vertices)
        
        # Projette en 3D pour visualisation
        try:
            rotation = Rotation.from_euler('xyz', [45, 45, 0], degrees=True)
            rotated_3d = rotation.apply(tesseract_vertices[:, :3])
        except:
            rotated_3d = tesseract_vertices[:, :3]
        
        return {
            'vertices_4d': tesseract_vertices,
            'vertices_3d': rotated_3d,
            'data_projection': reduced,
            'explained_variance': explained_var
        }

# ==============================
# NAVIGATEUR PSYCHÉDÉLIQUE
# ==============================

class PsychedelicNavigator:
    """Interface de navigation psychédélique à travers les réalités"""
    
    def __init__(self, fractal_engine, hyper_projector):
        self.fractal_engine = fractal_engine
        self.hyper_projector = hyper_projector
        self.current_reality_layer = 0
        self.temporal_perspective = "linear"
        self.consciousness_amplification = 1.0
        
    def toggle_reality_layer(self, layer_shift=1):
        """Passe à une autre couche de réalité"""
        self.current_reality_layer = (self.current_reality_layer + layer_shift) % 5
        layers = ["Physique", "Éthérique", "Astral", "Mental", "Causal"]
        return layers[self.current_reality_layer]
    
    def set_temporal_perspective(self, perspective):
        """Change la perspective temporelle"""
        valid_perspectives = ["linear", "fractal", "simultaneous", "holonomic"]
        if perspective in valid_perspectives:
            self.temporal_perspective = perspective
            return True
        return False
    
    def amplify_consciousness(self, factor):
        """Amplifie la perception consciente"""
        self.consciousness_amplification = max(0.1, min(5.0, float(factor)))
        return self.consciousness_amplification
        
    def generate_psych_portal(self, center_date, radius_days=180):
        """Génère un portail psychédélique centré sur une date"""
        center_idx = (center_date - self.fractal_engine.base_date).days
        start_idx = max(0, center_idx - radius_days)
        end_idx = min(len(self.fractal_engine.event_series), 
                     center_idx + radius_days)
        
        if end_idx <= start_idx:
            return {
                'center_date': center_date,
                'radius_days': radius_days,
                'original_data': [],
                'transformed_data': [],
                'temporal_vortex_strength': 0.0,
                'reality_permeability': 0.5
            }
        
        portal_data = self.fractal_engine.event_series[start_idx:end_idx]
        
        # Applique des transformations psychédéliques
        transformed = self._apply_psychedelic_transforms(portal_data)
        
        return {
            'center_date': center_date,
            'radius_days': radius_days,
            'original_data': portal_data.tolist(),
            'transformed_data': transformed.tolist(),
            'temporal_vortex_strength': self._calculate_vortex_strength(portal_data),
            'reality_permeability': np.random.uniform(0.3, 0.9)
        }
    
    def _apply_psychedelic_transforms(self, data):
        """Applique des transformations visuelles psychédéliques"""
        if len(data) == 0:
            return np.array([])
            
        transformed = np.array(data, dtype=float)
        
        # 1. Normalisation
        if np.max(transformed) > np.min(transformed):
            transformed = (transformed - np.min(transformed)) / (np.max(transformed) - np.min(transformed))
        
        # 2. Ondulation sinusoïdale
        x = np.linspace(0, 4*np.pi, len(transformed))
        transformed = transformed * (1 + 0.3 * np.sin(x * 2))
        
        # 3. Ajout d'harmoniques
        for freq in [1, 2, 3]:
            harmonic = np.sin(x * freq) * 0.1
            transformed += harmonic
        
        return transformed
    
    def _calculate_vortex_strength(self, data):
        """Calcule la force du vortex temporel"""
        if len(data) < 10:
            return 0.0
        
        # Calcul d'entropie simplifié
        normalized = (data - np.min(data)) / (np.max(data) - np.min(data) + 1e-10)
        discretized = (normalized * 10).astype(int)
        
        unique, counts = np.unique(discretized, return_counts=True)
        probs = counts / len(discretized)
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        
        max_entropy = np.log2(len(unique) + 1) if len(unique) > 0 else 1
        vortex_strength = entropy / max_entropy if max_entropy > 0 else 0
        
        return min(1.0, float(vortex_strength))

# ==============================
# VISUALISATION COSMIQUE AVANCÉE
# ==============================

def generate_cosmic_visualization(fractal_engine, hyper_projector, navigator, 
                                 output_file="cosmic_hologram.html"):
    """Génère une visualisation cosmique interactive"""
    
    print("🌌 Génération de la visualisation cosmique...")
    
    # Crée une figure avec des sous-graphiques
    fig = make_subplots(
        rows=2, cols=2,
        specs=[
            [{"type": "scatter3d"}, {"type": "scatter"}],
            [{"type": "heatmap"}, {"type": "scatter"}]
        ],
        subplot_titles=(
            "Projection Tesseract", 
            "Fractale Temporelle",
            "Carte de Chaleur Ontique",
            "Attracteurs Temporels"
        ),
        vertical_spacing=0.1,
        horizontal_spacing=0.1
    )
    
    # 1. Projection Tesseract 3D
    tesseract = hyper_projector.create_tesseract_view(fractal_engine.event_series)
    
    # Trace les arêtes du tesseract
    edges = [
        (0,1),(0,2),(0,4),(1,3),(1,5),(2,3),(2,6),
        (3,7),(4,5),(4,6),(5,7),(6,7),(8,9),(8,10),
        (8,12),(9,11),(9,13),(10,11),(10,14),(11,15),
        (12,13),(12,14),(13,15),(14,15),(0,8),(1,9),
        (2,10),(3,11),(4,12),(5,13),(6,14),(7,15)
    ]
    
    for edge in edges[:20]:  # Limiter le nombre d'arêtes pour la performance
        fig.add_trace(
            go.Scatter3d(
                x=tesseract['vertices_3d'][list(edge), 0],
                y=tesseract['vertices_3d'][list(edge), 1],
                z=tesseract['vertices_3d'][list(edge), 2],
                mode='lines',
                line=dict(color='cyan', width=1),
                showlegend=False
            ),
            row=1, col=1
        )
    
    # 2. Fractale temporelle
    dates = [fractal_engine.base_date + timedelta(days=i) 
             for i in range(len(fractal_engine.event_series))]
    
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=fractal_engine.event_series,
            mode='lines',
            line=dict(color='magenta', width=1),
            name='Intensité Ontique'
        ),
        row=1, col=2
    )
    
    # Marque les attracteurs
    if fractal_engine.temporal_attractors:
        attractor_dates = [a['date'] for a in fractal_engine.temporal_attractors]
        attractor_strengths = [a['strength'] for a in fractal_engine.temporal_attractors]
        
        fig.add_trace(
            go.Scatter(
                x=attractor_dates,
                y=attractor_strengths,
                mode='markers',
                marker=dict(size=8, color='yellow', symbol='star'),
                name='Attracteurs'
            ),
            row=1, col=2
        )
    
    # 3. Carte de chaleur ontique
    series = fractal_engine.event_series
    days_per_year = 365
    n_years = len(series) // days_per_year
    
    if n_years > 0:
        heatmap_data = series[:n_years * days_per_year].reshape(n_years, days_per_year)
        
        fig.add_trace(
            go.Heatmap(
                z=heatmap_data,
                colorscale='Viridis',
                showscale=True,
                name='Densité Ontique'
            ),
            row=2, col=1
        )
    
    # 4. Portails de réalité (exemple)
    if len(dates) > 5:
        sample_indices = np.linspace(0, len(dates)-1, 3, dtype=int)
        portal_dates = [dates[i] for i in sample_indices]
        portal_strengths = [0.7, 0.5, 0.8]  # Exemple
        
        fig.add_trace(
            go.Scatter(
                x=portal_dates,
                y=[1.0] * len(portal_dates),  # Position fixe sur l'axe Y
                mode='markers',
                marker=dict(
                    size=[s * 20 for s in portal_strengths],
                    color=portal_strengths,
                    colorscale='Rainbow',
                    showscale=True
                ),
                text=[f"Portal {i+1}" for i in range(len(portal_dates))],
                name='Portails'
            ),
            row=2, col=2
        )
    
    # Mise en page
    fig.update_layout(
        title=dict(
            text="🌌 HOLOVIZ Ω++ — CARTOGRAPHIE COSMIQUE",
            font=dict(size=20, color='white'),
            x=0.5
        ),
        height=900,
        template="plotly_dark",
        showlegend=True
    )
    
    fig.write_html(output_file)
    print(f"✨ Visualisation cosmique sauvegardée : {output_file}")
    
    return fig

# ==============================
# INTERFACE DE CONTRÔLE COSMIQUE
# ==============================

class CosmicControlInterface:
    """Interface de contrôle pour l'exploration cosmique"""
    
    def __init__(self, fractal_engine, hyper_projector, navigator):
        self.engine = fractal_engine
        self.projector = hyper_projector
        self.navigator = navigator
        self.reality_parameters = {
            'temporal_elasticity': 0.7,
            'dimensional_permeability': 0.5,
            'consciousness_coherence': 0.9,
            'quantum_entanglement': 0.3
        }
        
    def display_dashboard(self):
        """Affiche un tableau de bord cosmique"""
        print("\n" + "="*60)
        print("🌌 TABLEAU DE BORD COSMIQUE — HOLOVIZ Ω++")
        print("="*60)
        
        print(f"\n📊 MÉTRIQUES TEMPORELLES:")
        print(f"  • Dimension fractale: {self.engine.fractal_dimensions:.3f}")
        if self.engine.hurst_exponents:
            avg_hurst = np.mean(list(self.engine.hurst_exponents.values()))
            print(f"  • Exposant de Hurst moyen: {avg_hurst:.3f}")
        print(f"  • Attracteurs détectés: {len(self.engine.temporal_attractors)}")
        
        print(f"\n🌀 ÉTAT DE LA RÉALITÉ:")
        for param, value in self.reality_parameters.items():
            bar = "█" * int(value * 20) + "░" * (20 - int(value * 20))
            print(f"  • {param.replace('_', ' ').title():25} [{bar}] {value:.2f}")
        
        print(f"\n🔮 NAVIGATION:")
        current_layer = self.navigator.toggle_reality_layer(0)  # Get current without changing
        print(f"  • Couche actuelle: {current_layer}")
        print(f"  • Perspective temporelle: {self.navigator.temporal_perspective}")
        print(f"  • Amplification consciente: {self.navigator.consciousness_amplification}x")
        
        print(f"\n✨ COMMANDES DISPONIBLES:")
        print("  • layer [n]       : Change la couche de réalité")
        print("  • perspective [p] : Change la perspective temporelle")
        print("  • amplify [x]     : Amplifie la conscience")
        print("  • portal [date]   : Ouvre un portail à une date")
        print("  • visualize       : Génère une visualisation")
        print("  • quit            : Quitte l'exploration")
        
        print("\n" + "="*60)
    
    def process_command(self, command):
        """Traite une commande de l'utilisateur"""
        parts = command.strip().split()
        if not parts:
            return False
        
        cmd = parts[0].lower()
        
        if cmd == "layer" and len(parts) > 1:
            try:
                layer = int(parts[1])
                new_layer = self.navigator.toggle_reality_layer(layer)
                print(f"🌀 Passage à la couche: {new_layer}")
            except:
                print("⚠️ Utilisation: layer [0-4]")
                
        elif cmd == "perspective" and len(parts) > 1:
            perspective = parts[1]
            if self.navigator.set_temporal_perspective(perspective):
                print(f"⏳ Perspective changée: {perspective}")
            else:
                print("⚠️ Perspectives valides: linear, fractal, simultaneous, holonomic")
                
        elif cmd == "amplify" and len(parts) > 1:
            try:
                factor = float(parts[1])
                new_amp = self.navigator.amplify_consciousness(factor)
                print(f"🔮 Amplification: {new_amp}x")
            except:
                print("⚠️ Utilisation: amplify [0.1-5.0]")
                
        elif cmd == "portal" and len(parts) > 1:
            try:
                date_str = " ".join(parts[1:])
                portal_date = datetime.strptime(date_str, "%Y-%m-%d")
                portal = self.navigator.generate_psych_portal(portal_date)
                print(f"🌀 Portail ouvert: force={portal['temporal_vortex_strength']:.3f}")
            except:
                print("⚠️ Utilisation: portal YYYY-MM-DD")
                
        elif cmd == "visualize":
            print("🌌 Génération de la visualisation cosmique...")
            return "visualize"
            
        elif cmd == "quit":
            print("👋 Retour à la réalité consensuelle...")
            return "quit"
            
        elif cmd == "help":
            self.display_dashboard()
            
        else:
            print("❌ Commande non reconnue. Tapez 'help' pour la liste des commandes.")
        
        return True

# ==============================
# POINT D'ENTRÉE COSMIQUE
# ==============================

def cosmic_main():
    """Point d'entrée principal étendu"""
    
    parser = argparse.ArgumentParser(
        description="HoloViz Ω++ : Exploration Transdimensionnelle de la Réalité"
    )
    
    parser.add_argument("--input", "-i", default="DBO2.json.txt", 
                       help="Chemin vers la base de données ontique (JSON)")
    parser.add_argument("--output", "-o", default="cosmic_hologram.html", 
                       help="Fichier HTML de sortie")
    parser.add_argument("--interactive", action="store_true", 
                       help="Lancer l'interface interactive")
    parser.add_argument("--dimensions", type=int, default=4, 
                       help="Dimensions pour la projection hyperdimensionnelle")
    
    args = parser.parse_args()

    print("🚀 LANCEMENT DE HOLOVIZ Ω++")
    print("🌌 INITIALISATION DE L'EXPLORATION TRANSDIMENSIONNELLE")
    
    # Import de la fonction de chargement originale
    import sys
    import os
    
    # Ajoute le chemin du script original si nécessaire
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        # Essaye d'importer depuis HoloViz3a
        from HoloViz3a import load_dbo2_data
        base_date, event_series, taxonomies, coordinates, raw_events = load_dbo2_data(args.input)
    except ImportError:
        # Fallback: charge directement si la fonction n'existe pas
        print("⚠️ Impossible d'importer HoloViz3a, chargement direct...")
        if os.path.exists(args.input):
            with open(args.input, 'r', encoding='utf-8') as f:
                raw_events = json.load(f)
            # Conversion simplifiée
            event_series = np.ones(len(raw_events))
            base_date = datetime(1900, 1, 1)
        else:
            print(f"❌ Fichier {args.input} non trouvé.")
            return
    
    # Initialise les moteurs cosmiques
    print("🌀 Initialisation du moteur temporel fractal...")
    fractal_engine = FractalTimeEngine(event_series, base_date)
    
    print("🔮 Initialisation du projecteur hyperdimensionnel...")
    hyper_projector = HyperdimensionalProjector(max_dimensions=args.dimensions)
    
    print("🧠 Activation du navigateur psychédélique...")
    navigator = PsychedelicNavigator(fractal_engine, hyper_projector)
    
    # Affiche les métriques initiales
    print("\n📊 DIAGNOSTIQUE INITIAL:")
    print(f"  • Événements chargés: {len(raw_events)}")
    print(f"  • Période: {base_date.year} à {base_date.year + len(event_series)//365}")
    print(f"  • Dimension fractale: {fractal_engine.fractal_dimensions:.3f}")
    print(f"  • Attracteurs: {len(fractal_engine.temporal_attractors)}")
    
    if args.interactive:
        # Mode interactif
        print("\n🎮 MODE INTERACTIF ACTIVÉ")
        print("Tapez 'help' pour les commandes disponibles")
        
        control = CosmicControlInterface(fractal_engine, hyper_projector, navigator)
        
        while True:
            control.display_dashboard()
            try:
                command = input("\n🌠 Commande > ")
            except (EOFError, KeyboardInterrupt):
                print("\n👋 Sortie de l'interface interactive.")
                break
            
            result = control.process_command(command)
            
            if result == "visualize":
                generate_cosmic_visualization(
                    fractal_engine, hyper_projector, navigator,
                    output_file=args.output
                )
                print(f"✅ Visualisation sauvegardée: {args.output}")
            elif result == "quit":
                break
                
    else:
        # Mode automatique
        print("\n🤖 MODE AUTOMATIQUE")
        generate_cosmic_visualization(
            fractal_engine, hyper_projector, navigator,
            output_file=args.output
        )
        print(f"✅ Visualisation générée: {args.output}")
    
    print("\n" + "="*60)
    print("🎉 EXPLORATION COSMIQUE TERMINÉE")
    print("="*60)

if __name__ == "__main__":
    cosmic_main()
