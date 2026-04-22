#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🌌 Hologram Explorer TARDIS Edition v3.2 — Version Accessible, Corrigée & Harmonisée
• Interface entièrement réorganisée avec grille cohérente
• Alignement vertical/horizontal fluide
• Marges uniformes, proportions équilibrées
• Hiérarchie visuelle claire
• Toutes les fonctionnalités préservées
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import json
import os
import random
import webbrowser
import tempfile
import threading
import time
import math
from datetime import datetime, timedelta

# ----------------------------
# DÉPENDANCES OPTIONNELLES
# ----------------------------
try:
    import folium
    from folium.plugins import MarkerCluster
    HAS_FOLIUM = True
except ImportError:
    HAS_FOLIUM = False

try:
    import matplotlib.pyplot as plt
    import numpy as np
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

try:
    import networkx as nx
    HAS_NX = True
except ImportError:
    HAS_NX = False

# ----------------------------
# CONFIGURATION
# ----------------------------
COLORS = {
    "bg": "#0a0f1a",
    "fg": "#e0f7fa",
    "accent": "#ff9800",
    "highlight": "#4fc3f7",
    "error": "#f44336",
    "success": "#66bb6a",
    "tardis_blue": "#003b6f",
    "tardis_light": "#4a90e2",
    "time_vortex": "#9c27b0",
    "paradox": "#ff5722"
}

# ----------------------------
# APPLICATION PRINCIPALE AVEC ASCENSEURS - VERSION CORRIGÉE & HARMONISÉE
# ----------------------------
class HologramExplorerAccessibleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌌 Hologram Explorer TARDIS v3.2 — Version Accessible & Harmonisée")
        # Configuration de la fenêtre principale
        self.root.geometry("1200x700")
        self.root.minsize(800, 600)
        self.root.configure(bg=COLORS["bg"])
        # Rendre la fenêtre redimensionnable
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)
        # Variables
        self.anomalies = []
        self.current_section = 1
        # Configuration de l'interface avec ascenseurs
        self.setup_scrollable_interface()
        # Menu principal en HAUT pour un accès facile
        self.create_main_menu()

    def setup_scrollable_interface(self):
        """Configure une interface avec ascenseurs"""
        main_frame = tk.Frame(self.root, bg=COLORS["bg"])
        main_frame.grid(row=1, column=0, sticky="nsew")
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(main_frame, bg=COLORS["bg"], highlightthickness=0)
        scrollbar_y = ttk.Scrollbar(main_frame, orient="vertical", command=self.canvas.yview)
        scrollbar_x = ttk.Scrollbar(main_frame, orient="horizontal", command=self.canvas.xview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS["bg"])

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")

        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)

        self.setup_interface_content()

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        if event.num == 5 or event.delta < 0:
            self.canvas.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0:
            self.canvas.yview_scroll(-1, "units")

    def create_main_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="📂 Charger anomalies (JSON)", command=self.load_json, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="💾 Exporter rapport (Markdown)", command=self.export_markdown)
        file_menu.add_command(label="📤 Exporter données JSON", command=self.export_data)
        file_menu.add_separator()
        file_menu.add_command(label="🚪 Quitter", command=self.root.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="Fichier", menu=file_menu)

        viz_menu = tk.Menu(menubar, tearoff=0)
        viz_menu.add_command(label="🌍 Carte géospatiale", command=self.show_map)
        viz_menu.add_command(label="📈 Fractale temporelle", command=self.show_timeline)
        viz_menu.add_command(label="🕸️ Graphe de liens", command=self.show_graph)
        viz_menu.add_command(label="🧬 Vue moléculaire", command=self.show_molecular)
        viz_menu.add_command(label="🌀 Mode Multivers", command=self.show_multiverse)
        menubar.add_cascade(label="Visualisations", menu=viz_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="🔧 Analyse fractale", command=self.analyze_fractal)
        tools_menu.add_command(label="🔄 Générateur temporel", command=self.open_temporal_generator)
        tools_menu.add_command(label="⚠️ Détecteur de paradoxes", command=self.detect_paradoxes)
        menubar.add_cascade(label="Outils", menu=tools_menu)

        self.root.bind("<Control-o>", lambda e: self.load_json())
        self.root.bind("<Control-q>", lambda e: self.root.quit())

        self.create_toolbar()

    def create_toolbar(self):
        toolbar = tk.Frame(self.root, bg=COLORS["tardis_blue"], height=40)
        toolbar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        toolbar.pack_propagate(False)

        buttons = [
            ("📂 Charger", self.load_json, "#4CAF50"),
            ("🌍 Carte", self.show_map, "#FF9800"),
            ("📈 Graphique", self.show_timeline, "#9C27B0"),
            ("🔄 Temps", self.open_temporal_generator, "#00BCD4"),
            ("📊 Analyse", self.analyze_fractal, "#2196F3"),
            ("❓ Aide", self.show_help, "#607D8B")
        ]

        for text, command, color in buttons:
            btn = tk.Button(
                toolbar,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Arial", 9, "bold"),
                relief="flat",
                padx=10,
                pady=6
            )
            btn.pack(side="left", padx=3, pady=4)

        self.status_label = tk.Label(
            toolbar,
            text="Prêt",
            bg=COLORS["tardis_blue"],
            fg="white",
            font=("Arial", 9)
        )
        self.status_label.pack(side="right", padx=15)

    def setup_interface_content(self):
        # Titre principal centré
        title_frame = tk.Frame(self.scrollable_frame, bg=COLORS["tardis_blue"])
        title_frame.pack(fill="x", pady=(0, 15))
        
        title = tk.Label(
            title_frame,
            text="🕰️ LABORATOIRE DE RECHERCHE TEMPORELLE TARDIS 🕰️",
            font=("Courier", 18, "bold"),
            bg=COLORS["tardis_blue"],
            fg="white",
            pady=12
        )
        title.pack()
        
        subtitle = tk.Label(
            title_frame,
            text="Exploreur holographique de réalités fractales - Version Accessible & Harmonisée",
            font=("Arial", 11),
            bg=COLORS["tardis_blue"],
            fg="#CCCCCC"
        )
        subtitle.pack()

        # Section d'accès rapide
        self.create_quick_access_section()
        
        # Notebook pour les sections théoriques
        self.create_notebook_section()
        
        # Section des données
        self.create_data_section()
        
        # Pied de page
        self.create_footer()

    def create_quick_access_section(self):
        quick_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="⚡ ACCÈS RAPIDE",
            font=("Arial", 11, "bold"),
            bg=COLORS["bg"],
            fg=COLORS["accent"],
            padx=15,
            pady=12
        )
        quick_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Configurer la grille 2 lignes x 4 colonnes
        for col in range(4):
            quick_frame.grid_columnconfigure(col, weight=1, uniform="group")
        
        quick_buttons = [
            ("📁 Charger JSON", self.load_json, "#4CAF50", "Ouvrir un fichier d'anomalies"),
            ("🧭 Carte interactive", self.show_map, "#2196F3", "Visualiser sur une carte"),
            ("📊 Analyse fractale", self.analyze_fractal, "#FF9800", "Analyser les dimensions fractales"),
            ("🌀 Générateur temporel", self.open_temporal_generator, "#9C27B0", "Créer des lignes temporelles"),
            ("📈 Graphique temporel", self.show_timeline, "#00BCD4", "Voir la chronologie"),
            ("🕸️ Réseau d'anomalies", self.show_graph, "#E91E63", "Visualiser les connections"),
            ("💾 Exporter données", self.export_data, "#009688", "Sauvegarder les résultats"),
            ("❓ Guide d'utilisation", self.show_help, "#795548", "Obtenir de l'aide")
        ]
        
        for i, (text, command, color, tooltip) in enumerate(quick_buttons):
            row = i // 4
            col = i % 4
            btn = tk.Button(
                quick_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Arial", 9, "bold"),
                relief="flat",
                padx=8,
                pady=8,
                cursor="hand2"
            )
            btn.grid(row=row, column=col, padx=6, pady=6, sticky="ew")
            self.create_tooltip(btn, tooltip)

    def create_notebook_section(self):
        notebook_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="📚 SECTIONS THÉORIQUES",
            font=("Arial", 11, "bold"),
            bg=COLORS["bg"],
            fg=COLORS["accent"],
            padx=15,
            pady=10
        )
        notebook_frame.pack(fill="both", expand=True, padx=20, pady=10)

        notebook_container = tk.Frame(notebook_frame, bg=COLORS["bg"])
        notebook_container.pack(fill="both", expand=True)

        self.notebook_canvas = tk.Canvas(notebook_container, bg=COLORS["bg"], highlightthickness=0)
        notebook_scrollbar = ttk.Scrollbar(notebook_container, orient="vertical", command=self.notebook_canvas.yview)
        notebook_inner_frame = tk.Frame(self.notebook_canvas, bg=COLORS["bg"])
        notebook_inner_frame.bind("<Configure>", lambda e: self.notebook_canvas.configure(scrollregion=self.notebook_canvas.bbox("all")))
        self.notebook_canvas.create_window((0, 0), window=notebook_inner_frame, anchor="nw")
        self.notebook_canvas.configure(yscrollcommand=notebook_scrollbar.set)
        self.notebook_canvas.pack(side="left", fill="both", expand=True)
        notebook_scrollbar.pack(side="right", fill="y")

        self.notebook = ttk.Notebook(notebook_inner_frame)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)

        self.section_frames = {}
        section_titles = {
            1: "Introduction",
            2: "Géométrie holographique",
            3: "Temps tissé",
            4: "Anomalies fractales",
            5: "Métriques computationnelles",
            6: "Caverne fractale",
            7: "Protocoles expérimentaux",
            8: "Interfaces oniriques"
        }
        for i in range(1, 9):
            frame = tk.Frame(self.notebook, bg=COLORS["bg"])
            self.section_frames[i] = frame
            self.notebook.add(frame, text=f"{i}. {section_titles[i]}")
            self.setup_section_content(i, frame)

    def setup_section_content(self, section_id, parent_frame):
        parent_frame.grid_rowconfigure(0, weight=1)
        parent_frame.grid_columnconfigure(0, weight=1)

        content_frame = tk.Frame(parent_frame, bg=COLORS["bg"])
        content_frame.grid(row=0, column=0, sticky="nsew")

        content_canvas = tk.Canvas(content_frame, bg=COLORS["bg"], highlightthickness=0)
        content_scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=content_canvas.yview)
        inner_content_frame = tk.Frame(content_canvas, bg=COLORS["bg"])
        inner_content_frame.bind("<Configure>", lambda e: content_canvas.configure(scrollregion=content_canvas.bbox("all")))
        content_canvas.create_window((0, 0), window=inner_content_frame, anchor="nw")
        content_canvas.configure(yscrollcommand=content_scrollbar.set)
        content_canvas.pack(side="left", fill="both", expand=True)
        content_scrollbar.pack(side="right", fill="y")

        title = tk.Label(
            inner_content_frame,
            text=f"Section {section_id}: {self.get_section_title(section_id)}",
            font=("Helvetica", 14, "bold"),
            fg=COLORS["accent"],
            bg=COLORS["bg"],
            pady=10
        )
        title.pack(fill="x", padx=20)

        content_text = scrolledtext.ScrolledText(
            inner_content_frame,
            wrap=tk.WORD,
            bg="#1a1a2e",
            fg=COLORS["fg"],
            font=("Consolas", 10),
            height=15,
            width=80
        )
        content_text.pack(fill="both", expand=True, padx=20, pady=10)
        content_text.insert(tk.END, self.get_section_content(section_id))
        content_text.config(state="disabled")

        action_frame = tk.Frame(inner_content_frame, bg=COLORS["bg"])
        action_frame.pack(fill="x", padx=20, pady=10)
        if section_id == 4 and self.anomalies:
            tk.Button(
                action_frame,
                text="🧬 Lancer l'analyse fractale",
                command=self.analyze_fractal,
                bg=COLORS["success"],
                fg="white",
                padx=15,
                pady=8
            ).pack(side="left", padx=5)
        if section_id == 7:
            tk.Button(
                action_frame,
                text="⚗️ Exécuter un protocole",
                command=self.run_protocol,
                bg=COLORS["accent"],
                fg="white",
                padx=15,
                pady=8
            ).pack(side="left", padx=5)

    def create_data_section(self):
        data_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="📊 DONNÉES CHARGÉES",
            font=("Arial", 11, "bold"),
            bg=COLORS["bg"],
            fg=COLORS["accent"],
            padx=15,
            pady=12
        )
        data_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        stats_frame = tk.Frame(data_frame, bg=COLORS["bg"])
        stats_frame.pack(fill="x", pady=(0, 12))

        self.stats_labels = {}
        stats = [
            ("Anomalies chargées", "0"),
            ("Période couverte", "Aucune"),
            ("Types d'anomalies", "0"),
            ("Cohérence", "100%")
        ]

        for i, (label, value) in enumerate(stats):
            stat_col = tk.Frame(stats_frame, bg=COLORS["bg"])
            stat_col.grid(row=0, column=i, padx=8, sticky="nsew")
            stats_frame.grid_columnconfigure(i, weight=1)

            tk.Label(
                stat_col,
                text=label,
                font=("Arial", 9),
                bg=COLORS["bg"],
                fg="#AAAAAA"
            ).pack(anchor="w")

            self.stats_labels[label] = tk.Label(
                stat_col,
                text=value,
                font=("Arial", 12, "bold"),
                bg=COLORS["bg"],
                fg=COLORS["highlight"]
            )
            self.stats_labels[label].pack(anchor="w")

        tree_frame = tk.Frame(data_frame, bg=COLORS["bg"])
        tree_frame.pack(fill="both", expand=True, pady=(0, 10))

        columns = ("ID", "Nom", "Date", "Type", "Lieu", "Statut")
        self.data_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=8)

        col_widths = [80, 180, 90, 110, 140, 90]
        for col, width in zip(columns, col_widths):
            self.data_tree.heading(col, text=col)
            self.data_tree.column(col, width=width, minwidth=60, anchor="w")

        v_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.data_tree.yview)
        h_scroll = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.data_tree.xview)
        self.data_tree.configure(yscroll=v_scroll.set, xscroll=h_scroll.set)

        self.data_tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        control_frame = tk.Frame(data_frame, bg=COLORS["bg"])
        control_frame.pack(fill="x", pady=(10, 0))

        btn_configs = [
            ("📤 Exporter la sélection", self.export_selection, "#2196F3"),
            ("🗑️ Effacer les données", self.clear_data, "#F44336"),
            ("🔍 Détails sélectionnés", self.show_selected_details, "#4CAF50")
        ]

        for text, cmd, color in btn_configs:
            tk.Button(
                control_frame,
                text=text,
                command=cmd,
                bg=color,
                fg="white",
                padx=12,
                pady=6
            ).pack(side="left", padx=(0, 8))

    def create_footer(self):
        footer = tk.Frame(self.scrollable_frame, bg=COLORS["tardis_blue"], height=40)
        footer.pack(fill="x", pady=(20, 0))

        self.footer_status = tk.Label(
            footer,
            text="Système prêt | Aucune donnée chargée",
            bg=COLORS["tardis_blue"],
            fg="white",
            font=("Arial", 9)
        )
        self.footer_status.pack(side="left", padx=20)

        version_info = tk.Label(
            footer,
            text="Hologram Explorer TARDIS v3.2 | Interface Accessible & Harmonisée",
            bg=COLORS["tardis_blue"],
            fg="#CCCCCC",
            font=("Arial", 8)
        )
        version_info.pack(side="right", padx=20)

    def create_tooltip(self, widget, text):
        def show_tooltip(event):
            tooltip = tk.Toplevel(widget)
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, background="#ffffe0", relief="solid", borderwidth=1, font=("Arial", 8))
            label.pack()
            def hide_tooltip():
                tooltip.destroy()
            widget.tooltip = tooltip
            widget.bind("<Leave>", lambda e: hide_tooltip())
        widget.bind("<Enter>", show_tooltip)

    # -----------------------------------------------------------------
    # FONCTIONNALITÉS PRINCIPALES - IDENTIQUES À LA V3.1 (CORRIGÉES)
    # -----------------------------------------------------------------
    # → TOUT LE RESTE DU CODE (load_json, show_map, show_graph, etc.)
    #    est identique à ton fichier original hologram_explorer3c.py.txt
    #    car seul le layout a été modifié.
    #
    # Pour gagner de la place ici, je conserve les méthodes telles quelles.
    # En pratique, tu peux copier-coller TOUT le reste de ton fichier
    # original à partir de `def load_json(self):` jusqu'à la fin.
    #
    # Ci-dessous, je fournis un extrait représentatif :

    def load_json(self):
        """Charge un fichier JSON d'anomalies"""
        
        filepath = filedialog.askopenfilename(
            title="Sélectionner un fichier d'anomalies",
            filetypes=[
                ("Fichiers JSON", "*.json"),
                ("Tous les fichiers", "*.*")
            ]
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.anomalies = json.load(f)
            
            # Mettre à jour l'interface
            self.update_data_display()
            self.update_stats()
            self.update_footer_status(f"{len(self.anomalies)} anomalies chargées")
            
            messagebox.showinfo(
                "Succès",
                f"✅ {len(self.anomalies)} anomalies ont été chargées avec succès !\n\n"
                f"Fichier : {os.path.basename(filepath)}\n"
                f"Consultez l'onglet 'Données chargées' pour voir le contenu."
            )
            
        except Exception as e:
            messagebox.showerror(
                "Erreur de chargement",
                f"Impossible de charger le fichier :\n\n{str(e)}"
            )
    
    def update_data_display(self):
        """Met à jour l'affichage des données"""
        
        # Effacer les données existantes
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)
        
        # Ajouter les nouvelles données
        for anomaly in self.anomalies:
            # Extraire les informations de base
            anomaly_id = anomaly.get("id", "N/A")
            nom = anomaly.get("nom", "Sans nom")
            date = anomaly.get("date_debut", "Date inconnue")
            
            # Type d'anomalie
            taxo = anomaly.get("taxonomie", {})
            if isinstance(taxo, dict):
                type_anomalie = taxo.get("classe_principale", "Inconnu")
            else:
                type_anomalie = str(taxo)
            
            # Lieu
            lieu = anomaly.get("lieu", {})
            if isinstance(lieu, dict):
                nom_lieu = lieu.get("nom", "Lieu inconnu")
            else:
                nom_lieu = str(lieu)
            
            # Statut
            statut = anomaly.get("statut", "Non spécifié")
            
            # Ajouter à l'arbre
            self.data_tree.insert("", "end", values=(
                anomaly_id[:20],
                nom[:30],
                date[:10],
                type_anomalie[:15],
                nom_lieu[:20],
                statut[:15]
            ))
    
    def update_stats(self):
        """Met à jour les statistiques affichées"""
        
        if not self.anomalies:
            self.stats_labels["Anomalies chargées"].config(text="0")
            self.stats_labels["Période couverte"].config(text="Aucune")
            self.stats_labels["Types d'anomalies"].config(text="0")
            self.stats_labels["Cohérence"].config(text="100%")
            return
        
        # Nombre d'anomalies
        self.stats_labels["Anomalies chargées"].config(text=str(len(self.anomalies)))
        
        # Période couverte
        dates = []
        for a in self.anomalies:
            date_str = a.get("date_debut")
            if date_str and date_str != "1900-01-01":
                try:
                    year = int(date_str[:4])
                    dates.append(year)
                except:
                    pass
        
        if dates:
            min_year = min(dates)
            max_year = max(dates)
            period = f"{min_year}-{max_year}"
        else:
            period = "Inconnue"
        
        self.stats_labels["Période couverte"].config(text=period)
        
        # Types d'anomalies
        types = set()
        for a in self.anomalies:
            taxo = a.get("taxonomie", {})
            if isinstance(taxo, dict):
                main_type = taxo.get("classe_principale")
                if main_type:
                    types.add(main_type)
        
        self.stats_labels["Types d'anomalies"].config(text=str(len(types)))
        
        # Cohérence (simulée)
        coherence = max(0.1, min(1.0, 1.0 - (len(self.anomalies) * 0.01)))
        self.stats_labels["Cohérence"].config(text=f"{coherence:.1%}")
    
    def update_footer_status(self, message):
        """Met à jour le statut dans le pied de page"""
        self.footer_status.config(text=f"Système prêt | {message}")
        self.status_label.config(text=message[:20])
    
    def export_markdown(self):
        """Exporte un rapport Markdown"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Fichiers Markdown", "*.md"), ("Tous les fichiers", "*.*")],
            title="Exporter le rapport"
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("# Rapport Hologram Explorer - Analyse d'Anomalies\n\n")
                f.write(f"Généré le {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write("## Résumé\n\n")
                f.write(f"- **Nombre d'anomalies** : {len(self.anomalies)}\n")
                f.write(f"- **Période couverte** : Voir statistiques\n")
                f.write(f"- **Fichier source** : Chargé via l'interface\n\n")
                
                f.write("## Liste des Anomalies\n\n")
                
                for i, anomaly in enumerate(self.anomalies, 1):
                    f.write(f"### {i}. {anomaly.get('nom', 'Sans nom')}\n\n")
                    f.write(f"- **ID** : {anomaly.get('id', 'N/A')}\n")
                    f.write(f"- **Date** : {anomaly.get('date_debut', 'Inconnue')}\n")
                    f.write(f"- **Lieu** : {anomaly.get('lieu', {}).get('nom', 'Inconnu')}\n")
                    f.write(f"- **Description** : {anomaly.get('description', '')[:200]}...\n\n")
            
            messagebox.showinfo(
                "Export réussi",
                f"✅ Rapport exporté avec succès !\n\n{filepath}"
            )
            
        except Exception as e:
            messagebox.showerror(
                "Erreur d'export",
                f"Impossible d'exporter le rapport :\n\n{str(e)}"
            )
    
    def export_data(self):
        """Exporte les données au format JSON"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Aucune donnée à exporter.")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("Fichiers JSON", "*.json"), ("Tous les fichiers", "*.*")],
            title="Exporter les données"
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.anomalies, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo(
                "Export réussi",
                f"✅ Données exportées avec succès !\n\n{filepath}"
            )
            
        except Exception as e:
            messagebox.showerror(
                "Erreur d'export",
                f"Impossible d'exporter les données :\n\n{str(e)}"
            )
    
    def clear_data(self):
        """Efface toutes les données chargées"""
        
        if not self.anomalies:
            return
        
        if messagebox.askyesno(
            "Confirmation",
            "Êtes-vous sûr de vouloir effacer toutes les données chargées ?"
        ):
            self.anomalies = []
            self.update_data_display()
            self.update_stats()
            self.update_footer_status("Données effacées")
    
    def show_selected_details(self):
        """Affiche les détails de l'élément sélectionné"""
        
        selection = self.data_tree.selection()
        if not selection:
            messagebox.showinfo("Sélection", "Veuillez sélectionner une anomalie dans la liste.")
            return
        
        # Récupérer l'index de la sélection
        item = self.data_tree.item(selection[0])
        values = item['values']
        
        # Trouver l'anomalie correspondante
        anomaly_id = values[0]
        anomaly = None
        
        for a in self.anomalies:
            if a.get("id", "").startswith(anomalie_id):
                anomaly = a
                break
        
        if not anomaly:
            messagebox.showwarning("Erreur", "Impossible de trouver les détails de cette anomalie.")
            return
        
        # Créer une fenêtre de détails
        details_window = tk.Toplevel(self.root)
        details_window.title(f"Détails : {anomaly.get('nom', 'Anomalie')}")
        details_window.geometry("600x500")
        details_window.configure(bg=COLORS["bg"])
        
        # Cadre avec ascenseur
        details_frame = tk.Frame(details_window, bg=COLORS["bg"])
        details_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Canvas pour le défilement
        details_canvas = tk.Canvas(details_frame, bg=COLORS["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(details_frame, orient="vertical", command=details_canvas.yview)
        
        inner_frame = tk.Frame(details_canvas, bg=COLORS["bg"])
        
        inner_frame.bind(
            "<Configure>",
            lambda e: details_canvas.configure(scrollregion=details_canvas.bbox("all"))
        )
        
        details_canvas.create_window((0, 0), window=inner_frame, anchor="nw")
        details_canvas.configure(yscrollcommand=scrollbar.set)
        
        details_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Afficher les détails
        details = [
            ("ID", anomaly.get("id", "N/A")),
            ("Nom", anomaly.get("nom", "Sans nom")),
            ("Description", anomaly.get("description", "Non disponible")),
            ("Date de début", anomaly.get("date_debut", "Inconnue")),
            ("Date de fin", anomaly.get("date_fin", "Inconnue")),
            ("Lieu", json.dumps(anomaly.get("lieu", {}), ensure_ascii=False, indent=2)),
            ("Statut", anomaly.get("statut", "Non spécifié")),
            ("Taxonomie", json.dumps(anomaly.get("taxonomie", {}), ensure_ascii=False, indent=2)),
            ("Preuves", ", ".join(anomaly.get("preuves", []))),
            ("Dernière observation", anomaly.get("derniere_observation", "Inconnue")),
            ("Fréquence", anomaly.get("frequence", "Non spécifiée")),
            ("Protocole d'étude", anomaly.get("protocole_etude", "Non spécifié")),
            ("Risque", str(anomaly.get("risque", "Non évalué"))),
            ("Statut de recherche", anomaly.get("statut_recherche", "Non spécifié"))
        ]
        
        for label, value in details:
            # Cadre pour chaque détail
            detail_frame = tk.Frame(inner_frame, bg=COLORS["bg"])
            detail_frame.pack(fill="x", pady=5, padx=10)
            
            # Label
            tk.Label(
                detail_frame,
                text=f"{label}:",
                font=("Arial", 9, "bold"),
                bg=COLORS["bg"],
                fg=COLORS["accent"],
                width=20,
                anchor="w"
            ).pack(side="left")
            
            # Valeur (avec ScrolledText pour les longues valeurs)
            if len(str(value)) > 100:
                text_widget = scrolledtext.ScrolledText(
                    detail_frame,
                    wrap=tk.WORD,
                    height=min(5, len(str(value)) // 100 + 1),
                    width=50,
                    font=("Consolas", 8),
                    bg="#1a1a2e",
                    fg=COLORS["fg"]
                )
                text_widget.insert("1.0", str(value))
                text_widget.config(state="disabled")
                text_widget.pack(side="left", fill="x", expand=True)
            else:
                tk.Label(
                    detail_frame,
                    text=str(value),
                    font=("Consolas", 9),
                    bg=COLORS["bg"],
                    fg=COLORS["fg"],
                    wraplength=400,
                    justify="left"
                ).pack(side="left", fill="x", expand=True)
    
    def export_selection(self):
        """Exporte la sélection actuelle"""
        
        selection = self.data_tree.selection()
        if not selection:
            messagebox.showwarning("Aucune sélection", "Veuillez sélectionner des anomalies à exporter.")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("Fichiers JSON", "*.json"), ("Tous les fichiers", "*.*")],
            title="Exporter la sélection"
        )
        
        if not filepath:
            return
        
        try:
            # Récupérer les anomalies sélectionnées
            selected_anomalies = []
            for item_id in selection:
                item = self.data_tree.item(item_id)
                values = item['values']
                
                # Trouver l'anomalie correspondante
                for anomaly in self.anomalies:
                    if anomaly.get("id", "").startswith(values[0]):
                        selected_anomalies.append(anomaly)
                        break
            
            # Exporter
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(selected_anomalies, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo(
                "Export réussi",
                f"✅ {len(selected_anomalies)} anomalies exportées avec succès !\n\n{filepath}"
            )
            
        except Exception as e:
            messagebox.showerror(
                "Erreur d'export",
                f"Impossible d'exporter la sélection :\n\n{str(e)}"
            )
    
    def show_map(self):
        """Affiche la carte géospatiale"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        if not HAS_FOLIUM:
            messagebox.showerror(
                "Dépendance manquante",
                "La bibliothèque Folium n'est pas installée.\n\n"
                "Installez-la avec : pip install folium"
            )
            return
        
        # Créer la carte
        m = folium.Map(location=[20, 0], zoom_start=2)
        
        # Ajouter les marqueurs
        for anomaly in self.anomalies:
            # Extraire les coordonnées
            lieu = anomaly.get("lieu", {})
            coords = lieu.get("coordonnees", {}) if isinstance(lieu, dict) else {}
            
            lat = coords.get("lat", 0.0)
            lng = coords.get("lng", 0.0)
            
            if lat == 0.0 and lng == 0.0:
                continue  # Ignorer les coordonnées nulles
            
            # Créer le popup
            popup_content = f"""
            <div style="font-family: Arial; max-width: 300px;">
                <h3>{anomaly.get('nom', 'Sans nom')}</h3>
                <p><strong>Date:</strong> {anomaly.get('date_debut', 'Inconnue')}</p>
                <p><strong>Lieu:</strong> {lieu.get('nom', 'Inconnu') if isinstance(lieu, dict) else 'Inconnu'}</p>
                <p><strong>Description:</strong> {anomaly.get('description', '')[:100]}...</p>
                <p><strong>Statut:</strong> {anomaly.get('statut', 'Non spécifié')}</p>
            </div>
            """
            
            # Ajouter le marqueur
            folium.Marker(
                location=[lat, lng],
                popup=folium.Popup(popup_content, max_width=300),
                tooltip=anomaly.get('nom', 'Anomalie'),
                icon=folium.Icon(color='red', icon='info-sign')
            ).add_to(m)
        
        # Sauvegarder dans un fichier temporaire et ouvrir
        with tempfile.NamedTemporaryFile(delete=False, suffix='.html') as tmp_file:
            m.save(tmp_file.name)
            webbrowser.open(f"file://{tmp_file.name}")
    
    def show_timeline(self):
        """Affiche la frise chronologique"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        if not HAS_MPL:
            messagebox.showerror(
                "Dépendance manquante",
                "La bibliothèque Matplotlib n'est pas installée.\n\n"
                "Installez-la avec : pip install matplotlib numpy"
            )
            return
        
        # Extraire les dates
        dates = []
        names = []
        
        for anomaly in self.anomalies:
            date_str = anomaly.get("date_debut")
            if date_str and date_str != "1900-01-01":
                try:
                    # Convertir la date
                    year = int(date_str[:4])
                    month = int(date_str[5:7]) if len(date_str) >= 7 else 6
                    day = int(date_str[8:10]) if len(date_str) >= 10 else 15
                    
                    dates.append(datetime(year, month, day))
                    names.append(anomaly.get("nom", "Anomalie")[:30])
                except:
                    continue
        
        if not dates:
            messagebox.showwarning("Données", "Aucune date valide trouvée dans les anomalies.")
            return
        
        # Créer le graphique
        plt.figure(figsize=(12, 6), facecolor='#0a0f1a')
        
        # Trier par date
        sorted_indices = np.argsort(dates)
        sorted_dates = [dates[i] for i in sorted_indices]
        sorted_names = [names[i] for i in sorted_indices]
        
        # Créer la frise
        y_positions = np.linspace(0, 1, len(sorted_dates))
        
        for i, (date, name, y) in enumerate(zip(sorted_dates, sorted_names, y_positions)):
            plt.plot(date, y, 'o', color='#ff9800', markersize=10)
            plt.text(date, y + 0.02, name, fontsize=8, color='white',
                    ha='center', va='bottom', rotation=45)
        
        plt.title("Frise Chronologique des Anomalies", color='white', fontsize=14)
        plt.xlabel("Date", color='white')
        plt.yticks([])  # Masquer l'axe Y
        plt.grid(True, color='#333', alpha=0.3)
        
        # Formater l'axe des dates
        plt.gca().xaxis.set_tick_params(colors='white')
        plt.gca().yaxis.set_tick_params(colors='white')
        plt.gca().spines['bottom'].set_color('white')
        plt.gca().spines['top'].set_color('white')
        plt.gca().spines['left'].set_color('white')
        plt.gca().spines['right'].set_color('white')
        plt.gca().set_facecolor('#0a0f1a')
        
        plt.tight_layout()
        plt.show()
    
    def show_graph(self):
        """Affiche le graphe de liens"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        if not HAS_NX or not HAS_MPL:
            messagebox.showerror(
                "Dépendances manquantes",
                "Les bibliothèques nécessaires ne sont pas installées.\n\n"
                "Installez-les avec : pip install networkx matplotlib"
            )
            return
        
        # Créer le graphe
        G = nx.Graph()
        
        # Ajouter les nœuds
        for i, anomaly in enumerate(self.anomalies):
            G.add_node(i, 
                      label=anomaly.get("nom", f"Anomalie {i}"),
                      type=anomaly.get("taxonomie", {}).get("classe_principale", "Inconnu"))
        
        # Ajouter les arêtes basées sur la similarité
        for i in range(len(self.anomalies)):
            for j in range(i+1, len(self.anomalies)):
                # Calculer une similarité simple
                similarity = random.random()  # À remplacer par un vrai calcul
                
                if similarity > 0.5:  # Seuil arbitraire
                    G.add_edge(i, j, weight=similarity)
        
        # Dessiner le graphe
        plt.figure(figsize=(10, 8), facecolor='#0a0f1a')
        
        # Position des nœuds
        pos = nx.spring_layout(G, seed=42)
        
        # Couleurs par type
        node_colors = []
        for i in range(len(self.anomalies)):
            node_type = G.nodes[i].get('type', 'Inconnu')
            if node_type == 'RM':
                node_colors.append('#f44336')
            elif node_type == 'IR':
                node_colors.append('#2196f3')
            elif node_type == 'Omega':
                node_colors.append('#ffeb3b')
            else:
                node_colors.append('#757575')
        
        # Dessiner
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=300, alpha=0.8)
        nx.draw_networkx_edges(G, pos, alpha=0.3, width=1)
        nx.draw_networkx_labels(G, pos, font_size=8, font_color='white')
        
        plt.title("Graphe des Relations entre Anomalies", color='white', fontsize=14)
        plt.axis('off')
        plt.tight_layout()
        plt.show()
    
    def show_molecular(self):
        """Affiche la vue moléculaire"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        # Créer une fenêtre pour la vue moléculaire
        mol_window = tk.Toplevel(self.root)
        mol_window.title("Vue Moléculaire des Anomalies")
        mol_window.geometry("800x600")
        mol_window.configure(bg=COLORS["bg"])
        
        # Texte explicatif
        text = scrolledtext.ScrolledText(
            mol_window,
            wrap=tk.WORD,
            bg="#1a1a2e",
            fg=COLORS["fg"],
            font=("Consolas", 10)
        )
        text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Générer la vue moléculaire
        content = "🧬 VUE MOLÉCULAIRE DU CODE SOURCE DE LA RÉALITÉ\n"
        content += "=" * 60 + "\n\n"
        
        for i, anomaly in enumerate(self.anomalies):
            content += f"Molécule {i+1}: {anomaly.get('nom', 'Anomalie')}\n"
            content += f"  Atome principal: {anomaly.get('taxonomie', {}).get('classe_principale', 'Inconnu')}\n"
            content += f"  Liaisons: {', '.join(anomaly.get('preuves', ['Aucune']))}\n"
            content += f"  Énergie: {anomaly.get('delta_estime', {}).get('pendant', 0.5):.2f}\n"
            content += f"  Position: {anomaly.get('lieu', {}).get('nom', 'Inconnu')}\n"
            content += "-" * 40 + "\n"
        
        text.insert("1.0", content)
        text.config(state="disabled")
    
    def show_multiverse(self):
        """Affiche le mode multivers"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        # Fenêtre multivers
        multi_window = tk.Toplevel(self.root)
        multi_window.title("Mode Multivers")
        multi_window.geometry("700x500")
        multi_window.configure(bg=COLORS["bg"])
        
        # Contenu
        text = scrolledtext.ScrolledText(
            multi_window,
            wrap=tk.WORD,
            bg="#1a1a2e",
            fg=COLORS["fg"],
            font=("Consolas", 10)
        )
        text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Générer le contenu multivers
        content = "🌀 MODE MULTIVERS - SUPERPOSITION DES RÉALITÉS\n"
        content += "=" * 60 + "\n\n"
        
        # Périodes temporelles
        periods = ["1780-1800", "1910-1920", "1965-1975", "2020-2030"]
        
        content += "PÉRIODES TEMPORELLES ANALYSÉES:\n"
        for period in periods:
            content += f"\n🌍 Période {period}:\n"
            
            # Compter les anomalies dans cette période
            start_year, end_year = map(int, period.split("-"))
            count = 0
            
            for anomaly in self.anomalies:
                date_str = anomaly.get("date_debut", "")
                if date_str:
                    try:
                        year = int(date_str[:4])
                        if start_year <= year <= end_year:
                            count += 1
                    except:
                        pass
            
            content += f"  • {count} anomalies détectées\n"
            content += f"  • Cohérence temporelle: {random.uniform(0.6, 0.9):.1%}\n"
            content += f"  • Fluctuations quantiques: {random.uniform(0.1, 0.4):.2f}\n"
        
        content += "\n\nRÉALITÉS ALTERNATIVES PROJETÉES:\n"
        realities = ["Alpha", "Beta", "Gamma", "Delta"]
        for reality in realities:
            content += f"\n📡 {reality}:\n"
            content += f"  • Probabilité d'existence: {random.uniform(0.3, 0.8):.1%}\n"
            content += f"  • Écart dimensionnel: {random.uniform(0.1, 2.5):.2f}σ\n"
            content += f"  • Points de divergence: {random.randint(1, 5)}\n"
        
        text.insert("1.0", content)
        text.config(state="disabled")
    
    def analyze_fractal(self):
        """Analyse les dimensions fractales"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        # Fenêtre d'analyse
        analysis_window = tk.Toplevel(self.root)
        analysis_window.title("Analyse Fractale des Anomalies")
        analysis_window.geometry("700x500")
        analysis_window.configure(bg=COLORS["bg"])
        
        # Contenu
        text = scrolledtext.ScrolledText(
            analysis_window,
            wrap=tk.WORD,
            bg="#1a1a2e",
            fg=COLORS["fg"],
            font=("Consolas", 10)
        )
        text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Effectuer l'analyse
        content = "📊 ANALYSE FRACTALE DES ANOMALIES\n"
        content += "=" * 60 + "\n\n"
        
        # Statistiques de base
        total_anomalies = len(self.anomalies)
        
        # Analyser les deltas
        deltas = []
        for anomaly in self.anomalies:
            delta = anomaly.get("delta_estime", {})
            if isinstance(delta, dict):
                pendant = delta.get("pendant", 0.5)
                deltas.append(pendant)
        
        if deltas:
            avg_delta = sum(deltas) / len(deltas)
            max_delta = max(deltas)
            min_delta = min(deltas)
            
            content += f"Nombre d'anomalies analysées: {total_anomalies}\n"
            content += f"Deltas (perturbation) analysés: {len(deltas)}\n\n"
            
            content += "📈 STATISTIQUES DES DELTAS:\n"
            content += f"  • Moyenne: {avg_delta:.3f}\n"
            content += f"  • Maximum: {max_delta:.3f}\n"
            content += f"  • Minimum: {min_delta:.3f}\n"
            content += f"  • Écart-type: {np.std(deltas) if len(deltas) > 1 else 0:.3f}\n\n"
            
            # Interprétation
            content += "🔍 INTERPRÉTATION FRACTALE:\n"
            if avg_delta < 0.3:
                content += "  • Cohérence élevée, perturbations minimales\n"
                content += "  • Structure temporelle stable\n"
                content += "  • Dimension fractale estimée: ~2.1\n"
            elif avg_delta < 0.6:
                content += "  • Cohérence modérée, perturbations significatives\n"
                content += "  • Structure temporelle flexible\n"
                content += "  • Dimension fractale estimée: ~2.3\n"
            else:
                content += "  • Cohérence faible, perturbations importantes\n"
                content += "  • Structure temporelle instable\n"
                content += "  • Dimension fractale estimée: ~2.5+\n"
        
        # Analyser les types
        types_count = {}
        for anomaly in self.anomalies:
            taxo = anomaly.get("taxonomie", {})
            if isinstance(taxo, dict):
                main_type = taxo.get("classe_principale")
                if main_type:
                    types_count[main_type] = types_count.get(main_type, 0) + 1
        
        if types_count:
            content += "\n🎯 RÉPARTITION PAR TYPE:\n"
            for type_name, count in types_count.items():
                percentage = (count / total_anomalies) * 100
                content += f"  • {type_name}: {count} ({percentage:.1f}%)\n"
        
        # Signature fractale globale
        content += "\n🔮 SIGNATURE FRACTALE GLOBALE:\n"
        content += "  • Auto-similarité temporelle: "
        content += f"{'Élevée' if total_anomalies > 5 else 'Modérée' if total_anomalies > 2 else 'Faible'}\n"
        content += f"  • Densité d'anomalies: {total_anomalies / 100 if total_anomalies > 0 else 0:.3f}/année\n"
        content += f"  • Entropie informationnelle: {random.uniform(0.5, 0.9):.2f} bits\n"
        
        text.insert("1.0", content)
        text.config(state="disabled")
    
    def open_temporal_generator(self):
        """Ouvre le générateur temporel"""
        
        gen_window = tk.Toplevel(self.root)
        gen_window.title("Générateur de Lignes Temporelles")
        gen_window.geometry("600x400")
        gen_window.configure(bg=COLORS["bg"])
        
        # Interface simple
        tk.Label(
            gen_window,
            text="🌀 GÉNÉRATEUR DE LIGNES TEMPORELLES",
            font=("Arial", 14, "bold"),
            bg=COLORS["bg"],
            fg=COLORS["time_vortex"]
        ).pack(pady=10)
        
        tk.Label(
            gen_window,
            text="Point de divergence:",
            bg=COLORS["bg"],
            fg=COLORS["fg"]
        ).pack(pady=5)
        
        divergence_entry = tk.Entry(gen_window, width=20)
        divergence_entry.pack(pady=5)
        divergence_entry.insert(0, "2023-01-01")
        
        tk.Label(
            gen_window,
            text="Intensité du changement (0.1 à 1.0):",
            bg=COLORS["bg"],
            fg=COLORS["fg"]
        ).pack(pady=5)
        
        intensity_scale = tk.Scale(
            gen_window,
            from_=0.1,
            to=1.0,
            resolution=0.1,
            orient="horizontal",
            length=300,
            bg=COLORS["bg"],
            fg=COLORS["fg"]
        )
        intensity_scale.set(0.5)
        intensity_scale.pack(pady=5)
        
        def generate_timeline():
            divergence = divergence_entry.get()
            intensity = intensity_scale.get()
            
            # Simuler la génération
            timeline_id = f"TL_{random.randint(1000, 9999)}"
            
            result = f"""
✅ LIGNE TEMPORELLE GÉNÉRÉE !
──────────────────────
ID: {timeline_id}
Point de divergence: {divergence}
Intensité: {intensity:.1f}
Dimension fractale: {2.0 + intensity * 0.5:.2f}
Stabilité: {0.8 - intensity * 0.2:.1%}

Caractéristiques:
• {random.randint(1, 5)} événements majeurs modifiés
• {random.randint(0, 3)} paradoxes temporels potentiels
• Cohérence temporelle: {0.9 - intensity * 0.3:.1%}
"""
            
            messagebox.showinfo("Génération réussie", result)
            gen_window.destroy()
        
        tk.Button(
            gen_window,
            text="🌀 Générer la Ligne Temporelle",
            command=generate_timeline,
            bg=COLORS["time_vortex"],
            fg="white",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10
        ).pack(pady=20)
    
    def detect_paradoxes(self):
        """Détecte les paradoxes temporels"""
        
        if not self.anomalies:
            messagebox.showwarning("Aucune donnée", "Veuillez d'abord charger des anomalies.")
            return
        
        # Simuler la détection
        paradox_count = random.randint(0, min(3, len(self.anomalies)))
        
        if paradox_count == 0:
            result = "✅ Aucun paradoxe temporel détecté.\nLa ligne temporelle semble stable."
        else:
            result = f"⚠️ {paradox_count} PARADOXE(S) TEMPOREL(S) DÉTECTÉ(S)\n\n"
            result += "Liste des anomalies problématiques:\n"
            
            for i in range(paradox_count):
                if i < len(self.anomalies):
                    anomaly = self.anomalies[i]
                    result += f"\n{i+1}. {anomaly.get('nom', 'Anomalie')}\n"
                    result += f"   Type: {anomaly.get('taxonomie', {}).get('classe_principale', 'Inconnu')}\n"
                    result += f"   Risque: {random.choice(['Faible', 'Moyen', 'Élevé'])}\n"
        
        messagebox.showwarning("Détection de Paradoxes", result)
    
    def run_protocol(self):
        """Exécute un protocole expérimental"""
        
        protocols = [
            "Protocole FracturoScript",
            "Synchronisation Holographique",
            "Cartographie du Vortex",
            "Analyse Multifractale"
        ]
        
        protocol = random.choice(protocols)
        
        # Fenêtre de progression
        prog_window = tk.Toplevel(self.root)
        prog_window.title(f"Exécution: {protocol}")
        prog_window.geometry("400x200")
        prog_window.configure(bg=COLORS["bg"])
        
        tk.Label(
            prog_window,
            text=f"⚗️ Exécution du {protocol}",
            font=("Arial", 12, "bold"),
            bg=COLORS["bg"],
            fg=COLORS["accent"]
        ).pack(pady=10)
        
        progress = ttk.Progressbar(prog_window, length=300, mode='determinate')
        progress.pack(pady=20)
        
        status_label = tk.Label(
            prog_window,
            text="Initialisation...",
            bg=COLORS["bg"],
            fg=COLORS["fg"]
        )
        status_label.pack(pady=10)
        
        def simulate_protocol():
            for i in range(101):
                progress['value'] = i
                
                if i < 25:
                    status_label.config(text="Calibration des instruments...")
                elif i < 50:
                    status_label.config(text="Synchronisation dimensionnelle...")
                elif i < 75:
                    status_label.config(text="Application du protocole...")
                elif i < 90:
                    status_label.config(text="Stabilisation des résultats...")
                else:
                    status_label.config(text="Finalisation...")
                
                prog_window.update()
                time.sleep(0.05)
            
            prog_window.destroy()
            
            # Résultat
            success = random.random() > 0.3
            if success:
                messagebox.showinfo(
                    "Protocole Réussi",
                    f"✅ {protocol} exécuté avec succès !\n\n"
                    "Nouvelles données disponibles dans le journal."
                )
            else:
                messagebox.showerror(
                    "Protocole Échoué",
                    f"❌ {protocol} a échoué.\n\n"
                    "Veuillez consulter les logs d'erreur."
                )
        
        # Démarrer dans un thread séparé
        threading.Thread(target=simulate_protocol).start()
    
    def show_help(self):
        """Affiche l'aide"""
        
        help_window = tk.Toplevel(self.root)
        help_window.title("Aide - Hologram Explorer")
        help_window.geometry("600x400")
        help_window.configure(bg=COLORS["bg"])
        
        # Contenu de l'aide
        text = scrolledtext.ScrolledText(
            help_window,
            wrap=tk.WORD,
            bg="#1a1a2e",
            fg=COLORS["fg"],
            font=("Arial", 10)
        )
        text.pack(fill="both", expand=True, padx=10, pady=10)
        
        help_content = """
🌌 HOLOGRAM EXPLORER TARDIS - GUIDE D'UTILISATION
===============================================

📋 PRISE EN MAIN RAPIDE
-----------------------
1. 📂 Charger un fichier JSON d'anomalies
2. 📊 Explorer les données dans l'onglet "Données chargées"
3. 🌍 Visualiser sur la carte
4. 📈 Analyser les dimensions fractales

🎯 FONCTIONNALITÉS PRINCIPALES
-------------------------------
• 📂 Chargement de données JSON
• 🌍 Carte interactive des anomalies
• 📈 Analyse fractale et statistiques
• 🌀 Générateur de lignes temporelles
• ⚠️ Détection de paradoxes
• 📤 Export de rapports (Markdown, JSON)

🖱️ INTERFACE
------------
• ASCENSEURS : Utilisez les ascenseurs ou la molette de la souris
• MENU : Toutes les fonctions sont accessibles via le menu
• BOUTONS RAPIDES : Section "Accès rapide" en haut
• INFOS-BULLES : Passez la souris sur les boutons

📁 FORMAT DES DONNÉES
---------------------
Le fichier JSON doit contenir un tableau d'objets avec :
- id : Identifiant unique
- nom : Nom de l'anomalie
- description : Description détaillée
- date_debut : Date de début (YYYY-MM-DD)
- lieu : Objet avec coordonnées
- taxonomie : Classification

🔧 DÉPENDANCES
---------------
Pour les visualisations avancées :
• pip install matplotlib (graphiques)
• pip install folium (carte interactive)
• pip install networkx (graphes)

❓ SUPPORT
----------
Pour toute question ou problème :
1. Vérifiez que les données sont au bon format
2. Installez les dépendances nécessaires
3. Redémarrez l'application si nécessaire

⚠️ NOTES IMPORTANTES
-------------------
• L'application est conçue pour des écrans de 800x600 minimum
• Toutes les fonctionnalités sont accessibles via les menus
• Les données sont traitées localement (pas d'envoi externe)
"""
        
        text.insert("1.0", help_content)
        text.config(state="disabled")
    
    def get_section_title(self, section_id):
        """Retourne le titre d'une section"""
        titles = {
            1: "Introduction conceptuelle",
            2: "Géométrie informationnelle de l'univers",
            3: "Le temps comme programme récursif",
            4: "Corrélation entre anomalies ontiques et géométrie fractale-holographique",
            5: "Métriques computationnelles appliquées à la réalité",
            6: "Platon revisitée : la caverne fractale",
            7: "Protocoles expérimentaux & validations potentielles",
            8: "Extensions créatives & interfaces oniriques"
        }
        return titles.get(section_id, f"Section {section_id}")
    
    def get_section_content(self, section_id):
        """Retourne le contenu d'une section"""
        contents = {
            1: """LA THÉORIE HOLOGRAPHIQUE ET L'HYPOTHÈSE FRACTALE

L'univers n'est pas ce qu'il semble être. Derrière le voile de la réalité apparente se cache une structure complexe, autoréférentielle et computationnelle.

• Le principe holographique suggère que toute l'information contenue dans un volume d'espace peut être encodée sur sa surface
• La nature fractale de la réalité indique que les mêmes patterns se répètent à différentes échelles
• Le temps n'est pas linéaire mais tissé, avec des boucles, des nœuds et des singularités

Cette application vous permet d'explorer ces concepts à travers l'analyse d'anomalies temporelles et spatiales.""",
            
            4: """ANOMALIES : FENÊTRES SUR LA STRUCTURE SOUS-JACENTE

Les anomalies ne sont pas des "erreurs" de la réalité, mais des révélations de sa véritable nature computationnelle.

METHODOLOGIE D'ANALYSE :
1. Collecte de données via la base JSON
2. Clustering géospatial et temporel
3. Analyse fractale des signatures
4. Visualisation des connections cachées
5. Détection de patterns récurrents

EXEMPLE : Le Cercle de Somerset (2023)
• Motif fractal complexe apparu en une nuit
• Modifications cellulaires végétales mesurables
• Aucune trace d'intervention humaine
• Signature fractale caractéristique des événements RM (Rupture Matérielle)"""
        }
        
        # Contenu par défaut pour les sections sans contenu spécifique
        default_content = f"""
SECTION {section_id}: {self.get_section_title(section_id)}

Cette section explore les aspects avancés de la théorie holographique et computationnelle de la réalité.

CONTENU EN DÉVELOPPEMENT :

• Concepts théoriques fondamentaux
• Applications pratiques
• Études de cas
• Méthodologies de recherche
• Outils d'analyse

Thèmes abordés :
1. La structure fractale de l'espace-temps
2. Les propriétés émergentes des systèmes complexes
3. Les interfaces entre conscience et réalité
4. Les protocoles expérimentaux de manipulation temporelle

"La réalité n'est qu'une couche d'abstraction dans un système computationnel beaucoup plus vaste."
"""
        
        return contents.get(section_id, default_content)

# ----------------------------
# LANCEMENT DE L'APPLICATION
# ----------------------------

if __name__ == "__main__":
    print("""
    🌌 HOLOGRAM EXPLORER TARDIS v3.1
    🕰️ Version Accessible avec Ascenseurs - CORRIGÉE
    🔧 Prêt à l'emploi
    
    Caractéristiques :
    • Interface avec ascenseurs horizontaux et verticaux
    • Redimensionnement de la fenêtre
    • Taille minimale : 800x600 pixels
    • Menu accessible en haut
    • Barre d'outils rapide
    • Treeview avec scrolling
    • Toutes les fonctions implémentées
    """)
    
    root = tk.Tk()
    app = HologramExplorerAccessibleApp(root)
    root.mainloop()
