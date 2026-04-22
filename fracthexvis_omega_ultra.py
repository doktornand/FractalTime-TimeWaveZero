#!/usr/bin/env python3
# FractHexVis Ω ULTRA — Explorateur Quantique du Plan Complexe
# Architecture: Multi-threading + Cache + Navigation Interactive + Palettes Avancées

import sys
import math
import json
import re
import hashlib
from pathlib import Path
from tkinter import *
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
from typing import List, Tuple, Optional, Callable, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
import numpy as np
from dataclasses import dataclass
from enum import Enum

# ==============================
# CONFIGURATION & TYPES
# ==============================

class ColorScheme(Enum):
    CLASSIC_HSV = "HSV Classique"
    FIRE = "Feu"
    OCEAN = "Océan"
    COSMIC = "Cosmique"
    GRAYSCALE = "Niveaux de gris"
    RAINBOW = "Arc-en-ciel"
    ELECTRIC = "Électrique"
    MATRIX = "Matrix"

@dataclass
class RenderConfig:
    size: int
    max_iter: int
    zoom: float
    center_x: float
    center_y: float
    rotation: float
    power: float
    fractal_type: str
    color_mode: str
    color_scheme: ColorScheme
    smooth_coloring: bool
    antialiasing: int

@dataclass
class BlockData:
    index: int
    data: bytes
    params: List[float]
    entropy: float
    signature: float

# ==============================
# UTILITAIRES OPTIMISÉS
# ==============================

@lru_cache(maxsize=512)
def cached_entropy(data_hash: str, length: int) -> float:
    """Cache des calculs d'entropie"""
    data = bytes.fromhex(data_hash)
    if not data:
        return 0.0
    freq = {}
    for b in data:
        freq[b] = freq.get(b, 0) + 1
    e = 0.0
    for count in freq.values():
        p = count / length
        e -= p * math.log2(p)
    return e

def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    return cached_entropy(data.hex(), len(data))

def block_signature(block: bytes) -> float:
    return (int(hashlib.sha256(block).hexdigest()[:8], 16) % 1000000) / 1000000

def bytes_to_params(block: bytes, num_params: int = 6) -> List[float]:
    params = []
    for i in range(num_params):
        start = i * 4
        chunk = block[start:start+4]
        if len(chunk) < 4:
            chunk = chunk.ljust(4, b'\x00')
        val = int.from_bytes(chunk, 'big', signed=True) / (2**31)
        params.append(val)
    if params:
        params[-1] = entropy(block) / 8.0
    return params

# ==============================
# PALETTES AVANCÉES
# ==============================

class ColorPalette:
    @staticmethod
    def hsv(h: float, s: float, v: float) -> Tuple[int, int, int]:
        h = h % 1.0
        i = int(h * 6)
        f = h * 6 - i
        p = v * (1 - s)
        q = v * (1 - f * s)
        t = v * (1 - (1 - f) * s)
        i %= 6
        if i == 0: r, g, b = v, t, p
        elif i == 1: r, g, b = q, v, p
        elif i == 2: r, g, b = p, v, t
        elif i == 3: r, g, b = p, q, v
        elif i == 4: r, g, b = t, p, v
        else: r, g, b = v, p, q
        return int(r * 255), int(g * 255), int(b * 255)
    
    @staticmethod
    def fire(t: float) -> Tuple[int, int, int]:
        t = max(0, min(1, t))
        r = int(255 * min(1, t * 2))
        g = int(255 * max(0, min(1, (t - 0.3) * 2)))
        b = int(255 * max(0, min(1, (t - 0.7) * 3)))
        return (r, g, b)
    
    @staticmethod
    def ocean(t: float) -> Tuple[int, int, int]:
        t = max(0, min(1, t))
        r = int(20 + 100 * t)
        g = int(50 + 150 * t)
        b = int(150 + 105 * t)
        return (r, g, b)
    
    @staticmethod
    def cosmic(t: float) -> Tuple[int, int, int]:
        t = max(0, min(1, t))
        r = int(138 * (1 - t) + 255 * t)
        g = int(43 * (1 - t) + 20 * t)
        b = int(226 * (1 - t) + 147 * t)
        return (r, g, b)
    
    @staticmethod
    def grayscale(t: float) -> Tuple[int, int, int]:
        v = int(255 * max(0, min(1, t)))
        return (v, v, v)
    
    @staticmethod
    def rainbow(t: float) -> Tuple[int, int, int]:
        return ColorPalette.hsv(t, 1.0, 1.0)
    
    @staticmethod
    def electric(t: float) -> Tuple[int, int, int]:
        t = max(0, min(1, t))
        r = int(255 * abs(math.sin(t * math.pi * 3)))
        g = int(255 * abs(math.sin(t * math.pi * 3 + 2)))
        b = int(255 * abs(math.sin(t * math.pi * 3 + 4)))
        return (r, g, b)
    
    @staticmethod
    def matrix(t: float) -> Tuple[int, int, int]:
        g = int(255 * max(0, min(1, t)))
        return (0, g, int(g * 0.3))
    
    @staticmethod
    def get_color(scheme: ColorScheme, t: float, s: float = 1.0, v: float = 1.0) -> Tuple[int, int, int]:
        if scheme == ColorScheme.CLASSIC_HSV:
            return ColorPalette.hsv(t, s, v)
        elif scheme == ColorScheme.FIRE:
            return ColorPalette.fire(t)
        elif scheme == ColorScheme.OCEAN:
            return ColorPalette.ocean(t)
        elif scheme == ColorScheme.COSMIC:
            return ColorPalette.cosmic(t)
        elif scheme == ColorScheme.GRAYSCALE:
            return ColorPalette.grayscale(t)
        elif scheme == ColorScheme.RAINBOW:
            return ColorPalette.rainbow(t)
        elif scheme == ColorScheme.ELECTRIC:
            return ColorPalette.electric(t)
        elif scheme == ColorScheme.MATRIX:
            return ColorPalette.matrix(t)
        return (0, 0, 0)

# ==============================
# MOTEUR DE RENDU MULTI-THREAD
# ==============================

class FractalRenderer:
    def __init__(self, max_workers: int = 8):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.cache: Dict[str, Image.Image] = {}
    
    def render_chunk(self, config: RenderConfig, y_start: int, y_end: int,
                     c: complex, params_dict: Dict, t: float, frm_func: Optional[Callable]) -> List[List[Tuple[int, int, int]]]:
        """Rendu d'une bande horizontale de pixels"""
        size = config.size
        angle = math.radians(config.rotation)
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        scale = 3.0 / (size * config.zoom)
        escape_radius = 100.0
        
        result = []
        for y in range(y_start, y_end):
            row = []
            for x in range(size):
                # Anti-aliasing: échantillonnage multiple
                color_sum = [0, 0, 0]
                samples = config.antialiasing
                
                for sy in range(samples):
                    for sx in range(samples):
                        offset_x = (sx + 0.5) / samples - 0.5
                        offset_y = (sy + 0.5) / samples - 0.5
                        
                        dx = ((x + offset_x) - size / 2) * scale + config.center_x
                        dy = ((y + offset_y) - size / 2) * scale + config.center_y
                        rx = dx * cos_a - dy * sin_a
                        ry = dx * sin_a + dy * cos_a
                        z = complex(rx, ry)
                        
                        # Calcul fractal
                        if frm_func is not None:
                            zn = z
                            it = 0
                            while abs(zn) <= escape_radius and it < config.max_iter:
                                try:
                                    zn = frm_func(zn, complex(0, 0), params_dict, t)
                                except:
                                    break
                                it += 1
                        else:
                            zn = z
                            it = 0
                            smooth_val = 0.0
                            while abs(zn) <= escape_radius and it < config.max_iter:
                                if config.fractal_type == "julia":
                                    zn = zn ** config.power + c
                                elif config.fractal_type == "mandelbrot":
                                    zn = zn ** config.power + z
                                elif config.fractal_type == "burning_ship":
                                    zn = complex(abs(zn.real), abs(zn.imag)) ** config.power + c
                                elif config.fractal_type == "tricorn":
                                    zn = complex(zn.real, -zn.imag) ** config.power + c
                                else:
                                    zn = zn ** config.power + c
                                it += 1
                            
                            # Coloration lisse
                            if config.smooth_coloring and it < config.max_iter:
                                smooth_val = it - math.log2(max(1, math.log2(abs(zn))))
                            else:
                                smooth_val = it
                        
                        # Calcul de la couleur
                        if config.color_mode == "phase":
                            val = (math.atan2(zn.imag, zn.real) + math.pi) / (2 * math.pi)
                        elif config.color_mode == "entropy":
                            val = params_dict.get('p6', 0.0)
                        else:
                            val = (smooth_val if config.smooth_coloring else it) / config.max_iter
                        
                        r, g, b = ColorPalette.get_color(config.color_scheme, val)
                        color_sum[0] += r
                        color_sum[1] += g
                        color_sum[2] += b
                
                # Moyenne des échantillons
                total_samples = samples * samples
                final_color = tuple(int(c / total_samples) for c in color_sum)
                row.append(final_color)
            result.append(row)
        
        return result
    
    def render(self, config: RenderConfig, c: complex, params_dict: Dict,
               t: float, frm_func: Optional[Callable], progress_callback: Optional[Callable] = None) -> Image.Image:
        """Rendu parallèle avec barre de progression"""
        size = config.size
        img = Image.new('RGB', (size, size))
        pixels = img.load()
        
        # Découpage en chunks
        num_chunks = min(16, size)
        chunk_height = size // num_chunks
        futures = []
        
        for i in range(num_chunks):
            y_start = i * chunk_height
            y_end = size if i == num_chunks - 1 else (i + 1) * chunk_height
            future = self.executor.submit(self.render_chunk, config, y_start, y_end, c, params_dict, t, frm_func)
            futures.append((future, y_start))
        
        # Récupération des résultats
        completed = 0
        for future, y_start in futures:
            chunk_data = future.result()
            for i, row in enumerate(chunk_data):
                y = y_start + i
                for x, color in enumerate(row):
                    pixels[x, y] = color
            
            completed += 1
            if progress_callback:
                progress_callback(completed / num_chunks)
        
        return img

# ==============================
# SUPPORT .FRM (FractInt)
# ==============================

SAFE_FUNCS = {
    'abs': abs, 'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
    'exp': math.exp, 'log': lambda x: math.log(x) if x > 0 else 0,
    'sqrt': lambda x: math.sqrt(x) if x >= 0 else 0,
    'conj': lambda z: complex(z.real, -z.imag),
    'pow': pow, 'min': min, 'max': max, 'pi': math.pi, 'e': math.e
}

def load_frm_equation(path: Path) -> Tuple[List[str], str]:
    text = path.read_text(errors='ignore')
    body_lines = []
    params = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith((';', '"')):
            continue
        if '{' in line:
            line = line.split('{')[0].strip()
        body_lines.append(line)
        for i in range(1, 17):
            if f'p{i}' in line.lower():
                params.add(f'p{i}')
    return sorted(params), ' '.join(body_lines)

def compile_fractint(expr: str) -> Callable:
    def f(z, c, params_dict, t):
        local = {'z': z, 'c': c, 't': t}
        local.update(params_dict)
        try:
            return eval(expr, SAFE_FUNCS, local)
        except Exception:
            return z
    return f

# ==============================
# APPLICATION ULTRA-PUISSANTE
# ==============================

class FractHexExplorerUltra:
    def __init__(self, root: Tk):
        self.root = root
        self.root.title("🔮 FractHexVis Ω ULTRA — Explorateur Quantique")
        self.root.geometry("1400x900")
        
        # État
        self.filepath: Optional[Path] = None
        self.data = b""
        self.blocks: List[BlockData] = []
        self.current_block_idx: int = 0
        self.block_size: int = 24
        self.metrics_data: Optional[Dict[str, Any]] = None
        self.frm_path: Optional[Path] = None
        self.frm_params: List[str] = []
        self.frm_func: Optional[Callable] = None
        self.renderer = FractalRenderer(max_workers=8)
        self.last_rendered_img: Optional[Image.Image] = None
        self.photo: Optional[ImageTk.PhotoImage] = None
        self.is_rendering = False
        
        # Variables Tkinter
        self.block_var = StringVar(value="Aucun fichier")
        self.c_real_var = DoubleVar(value=-0.4)
        self.c_imag_var = DoubleVar(value=0.6)
        self.entropy_var = DoubleVar(value=0.0)
        self.overlay_val_var = DoubleVar(value=0.0)
        self.progress_var = DoubleVar(value=0.0)
        
        self.fractal_params = {
            "resolution": IntVar(value=512),
            "max_iter": IntVar(value=256),
            "zoom": DoubleVar(value=1.0),
            "center_x": DoubleVar(value=0.0),
            "center_y": DoubleVar(value=0.0),
            "rotation": DoubleVar(value=0.0),
            "power": DoubleVar(value=2.0),
            "type": StringVar(value="julia"),
            "color_mode": StringVar(value="iter"),
            "color_scheme": StringVar(value=ColorScheme.COSMIC.value),
            "smooth_coloring": BooleanVar(value=True),
            "antialiasing": IntVar(value=1)
        }
        
        # Navigation souris
        self.drag_start = None
        self.zoom_history = []
        
        self.setup_ui()
    
    def setup_ui(self):
        # Style moderne
        style = ttk.Style()
        style.theme_use('clam')
        
        main_frame = Frame(self.root, bg='#1e1e1e')
        main_frame.pack(fill=BOTH, expand=True)
        
        # Panneau de contrôle gauche
        control_frame = Frame(main_frame, width=350, bg='#2d2d2d')
        control_frame.pack(side=LEFT, fill=Y, padx=5, pady=5)
        control_frame.pack_propagate(False)
        
        # Scrollbar pour les contrôles
        canvas = Canvas(control_frame, bg='#2d2d2d', highlightthickness=0)
        scrollbar = ttk.Scrollbar(control_frame, orient=VERTICAL, command=canvas.yview)
        scrollable_frame = Frame(canvas, bg='#2d2d2d')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor=NW)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # === SECTION FICHIER ===
        self._add_section(scrollable_frame, "📁 FICHIER")
        Button(scrollable_frame, text="🔓 Ouvrir Binaire", command=self.load_file, bg='#4CAF50', fg='white').pack(fill=X, padx=5, pady=2)
        Button(scrollable_frame, text="📊 Charger Métriques JSON", command=self.load_metrics, bg='#2196F3', fg='white').pack(fill=X, padx=5, pady=2)
        Button(scrollable_frame, text="🧬 Charger Équation .frm", command=self.load_frm, bg='#9C27B0', fg='white').pack(fill=X, padx=5, pady=2)
        self.frm_label = Label(scrollable_frame, text="Aucune équation", fg="#888", bg='#2d2d2d')
        self.frm_label.pack(pady=5)
        
        # === SECTION BLOC ===
        self._add_section(scrollable_frame, "🧱 NAVIGATION BLOCS")
        self.block_label = Label(scrollable_frame, textvariable=self.block_var, fg='#00ff00', bg='#2d2d2d', font=('Consolas', 10))
        self.block_label.pack()
        
        nav_frame = Frame(scrollable_frame, bg='#2d2d2d')
        nav_frame.pack(fill=X, padx=5, pady=5)
        Button(nav_frame, text="◀◀", command=self.first_block, width=5).pack(side=LEFT, padx=2)
        Button(nav_frame, text="◀", command=self.prev_block, width=5).pack(side=LEFT, padx=2)
        Button(nav_frame, text="▶", command=self.next_block, width=5).pack(side=LEFT, padx=2)
        Button(nav_frame, text="▶▶", command=self.last_block, width=5).pack(side=LEFT, padx=2)
        
        Label(scrollable_frame, text="Taille bloc:", fg='white', bg='#2d2d2d').pack(anchor=W, padx=5)
        self.block_size_spin = Spinbox(scrollable_frame, from_=8, to=128, increment=8)
        self.block_size_spin.delete(0, END)
        self.block_size_spin.insert(0, "24")
        self.block_size_spin.pack(fill=X, padx=5, pady=2)
        Button(scrollable_frame, text="✓ Appliquer", command=self.apply_block_size, bg='#FF9800', fg='white').pack(fill=X, padx=5, pady=2)
        
        # === SECTION PARAMÈTRES JULIA ===
        self._add_section(scrollable_frame, "🌀 PARAMÈTRES JULIA")
        self._add_param(scrollable_frame, "Re(c):", self.c_real_var, -2.0, 2.0)
        self._add_param(scrollable_frame, "Im(c):", self.c_imag_var, -2.0, 2.0)
        Label(scrollable_frame, text="Entropie:", fg='#FFD700', bg='#2d2d2d').pack(anchor=W, padx=5)
        Label(scrollable_frame, textvariable=self.entropy_var, fg='#00ff00', bg='#2d2d2d').pack(anchor=W, padx=5)
        Label(scrollable_frame, text="Métrique overlay:", fg='#FFD700', bg='#2d2d2d').pack(anchor=W, padx=5)
        Label(scrollable_frame, textvariable=self.overlay_val_var, fg='#00ff00', bg='#2d2d2d').pack(anchor=W, padx=5)
        
        # === SECTION RENDU ===
        self._add_section(scrollable_frame, "⚙️ PARAMÈTRES RENDU")
        self._add_param(scrollable_frame, "Résolution:", self.fractal_params["resolution"], 128, 2048, resolution=64)
        self._add_param(scrollable_frame, "Itérations:", self.fractal_params["max_iter"], 64, 2048, resolution=64)
        self._add_param(scrollable_frame, "Zoom:", self.fractal_params["zoom"], 0.1, 100.0, resolution=0.1)
        self._add_param(scrollable_frame, "Centre X:", self.fractal_params["center_x"], -2.0, 2.0)
        self._add_param(scrollable_frame, "Centre Y:", self.fractal_params["center_y"], -2.0, 2.0)
        self._add_param(scrollable_frame, "Rotation:", self.fractal_params["rotation"], -180, 180)
        self._add_param(scrollable_frame, "Puissance:", self.fractal_params["power"], 1.0, 8.0, resolution=0.1)
        
        Label(scrollable_frame, text="Type fractal:", fg='white', bg='#2d2d2d').pack(anchor=W, padx=5, pady=(10,0))
        OptionMenu(scrollable_frame, self.fractal_params["type"], "julia", "mandelbrot", "burning_ship", "tricorn").pack(fill=X, padx=5)
        
        Label(scrollable_frame, text="Mode couleur:", fg='white', bg='#2d2d2d').pack(anchor=W, padx=5, pady=(10,0))
        OptionMenu(scrollable_frame, self.fractal_params["color_mode"], "iter", "phase", "entropy").pack(fill=X, padx=5)
        
        Label(scrollable_frame, text="Palette:", fg='white', bg='#2d2d2d').pack(anchor=W, padx=5, pady=(10,0))
        OptionMenu(scrollable_frame, self.fractal_params["color_scheme"], 
                   *[s.value for s in ColorScheme]).pack(fill=X, padx=5)
        
        Checkbutton(scrollable_frame, text="Coloration lisse", variable=self.fractal_params["smooth_coloring"], 
                    bg='#2d2d2d', fg='white', selectcolor='#4CAF50').pack(anchor=W, padx=5, pady=5)
        
        Label(scrollable_frame, text="Anti-aliasing:", fg='white', bg='#2d2d2d').pack(anchor=W, padx=5)
        OptionMenu(scrollable_frame, self.fractal_params["antialiasing"], 1, 2, 3).pack(fill=X, padx=5)
        
        # === ACTIONS ===
        self._add_section(scrollable_frame, "🎬 ACTIONS")
        Button(scrollable_frame, text="✨ RENDRE", command=self.render_current, 
               bg='#E91E63', fg='white', font=('TkDefaultFont', 12, 'bold')).pack(fill=X, padx=5, pady=5)
        Button(scrollable_frame, text="🔄 Réinitialiser vue", command=self.reset_view, bg='#607D8B', fg='white').pack(fill=X, padx=5, pady=2)
        Button(scrollable_frame, text="💾 Exporter PNG", command=self.export_png, bg='#3F51B5', fg='white').pack(fill=X, padx=5, pady=2)
        Button(scrollable_frame, text="🌐 Exporter HTML", command=self.export_html, bg='#009688', fg='white').pack(fill=X, padx=5, pady=2)
        
        # Barre de progression
        self._add_section(scrollable_frame, "📊 PROGRESSION")
        self.progress_bar = ttk.Progressbar(scrollable_frame, variable=self.progress_var, maximum=1.0)
        self.progress_bar.pack(fill=X, padx=5, pady=5)
        self.progress_label = Label(scrollable_frame, text="Prêt", fg='#00ff00', bg='#2d2d2d')
        self.progress_label.pack()
        
        # === PANNEAU VISUALISATION ===
        vis_frame = Frame(main_frame, bg='#000000')
        vis_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=5, pady=5)
        
        # Canvas avec scrollbars
        self.v_scroll = ttk.Scrollbar(vis_frame, orient=VERTICAL)
        self.h_scroll = ttk.Scrollbar(vis_frame, orient=HORIZONTAL)
        self.v_scroll.pack(side=RIGHT, fill=Y)
        self.h_scroll.pack(side=BOTTOM, fill=X)
        
        self.canvas = Canvas(vis_frame, bg='#000000', 
                           yscrollcommand=self.v_scroll.set,
                           xscrollcommand=self.h_scroll.set,
                           cursor='crosshair')
        self.canvas.pack(side=LEFT, fill=BOTH, expand=True)
        self.v_scroll.config(command=self.canvas.yview)
        self.h_scroll.config(command=self.canvas.xview)
        
        # Bindings souris
        self.canvas.bind('<ButtonPress-1>', self.on_mouse_down)
        self.canvas.bind('<B1-Motion>', self.on_mouse_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_mouse_up)
        self.canvas.bind('<Double-Button-1>', self.on_double_click)
        self.canvas.bind('<MouseWheel>', self.on_mouse_wheel)
        self.canvas.bind('<Button-4>', self.on_mouse_wheel)  # Linux scroll up
        self.canvas.bind('<Button-5>', self.on_mouse_wheel)  # Linux scroll down
        self.canvas.bind('<Motion>', self.on_mouse_move)
        
        # Info overlay
        self.info_label = Label(vis_frame, text="", bg='#000000', fg='#00ff00', 
                               font=('Consolas', 9), anchor=NW, justify=LEFT)
        self.info_label.place(x=10, y=10)
    
    def _add_section(self, parent, title):
        Label(parent, text=title, font=('TkDefaultFont', 11, 'bold'), 
              fg='#FFD700', bg='#2d2d2d').pack(anchor=W, padx=5, pady=(15, 5))
        ttk.Separator(parent, orient=HORIZONTAL).pack(fill=X, padx=5, pady=5)
    
    def _add_param(self, parent, label, var, from_, to, resolution=0.01):
        frame = Frame(parent, bg='#2d2d2d')
        frame.pack(fill=X, padx=5, pady=2)
        Label(frame, text=label, width=12, anchor=W, fg='white', bg='#2d2d2d').pack(side=LEFT)
        Scale(frame, from_=from_, to=to, orient=HORIZONTAL, variable=var, 
              resolution=resolution, bg='#3d3d3d', fg='white', 
              highlightthickness=0, troughcolor='#1e1e1e').pack(side=LEFT, fill=X, expand=True)
    
    # ========== GESTION FICHIERS ==========
    
    def load_file(self):
        path = filedialog.askopenfilename(title="Sélectionner un fichier binaire")
        if not path:
            return
        self.filepath = Path(path)
        with open(path, "rb") as f:
            self.data = f.read()
        self.apply_block_size()
        messagebox.showinfo("✅ Fichier chargé", f"{len(self.data)} octets chargés")
    
    def apply_block_size(self):
        try:
            self.block_size = int(self.block_size_spin.get())
        except ValueError:
            self.block_size = 24
        
        self.blocks = []
        for i in range(0, len(self.data), self.block_size):
            block_data = self.data[i:i+self.block_size]
            params = bytes_to_params(block_data)
            ent = entropy(block_data)
            sig = block_signature(block_data)
            self.blocks.append(BlockData(
                index=len(self.blocks),
                data=block_data,
                params=params,
                entropy=ent,
                signature=sig
            ))
        
        self.current_block_idx = 0
        self.update_block_display()
        self.render_current()
    
    def load_metrics(self):
        path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if not path:
            return
        try:
            with open(path, "r") as f:
                self.metrics_data = json.load(f)
            messagebox.showinfo("✅ Métriques", "Métriques chargées avec succès")
            self.update_block_display()
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Impossible de charger:\n{e}")
    
    def load_frm(self):
        path = filedialog.askopenfilename(filetypes=[("FractInt Equations", "*.frm")])
        if not path:
            return
        try:
            self.frm_path = Path(path)
            self.frm_params, body = load_frm_equation(self.frm_path)
            self.frm_func = compile_fractint(body)
            self.frm_label.config(text=f"✓ {self.frm_path.name}", fg="#00ff00")
            messagebox.showinfo("✅ Équation .frm", 
                              f"Chargée: {self.frm_path.name}\nParamètres: {', '.join(self.frm_params) or 'aucun'}")
            self.render_current()
        except Exception as e:
            messagebox.showerror("❌ Erreur .frm", f"Échec du chargement:\n{e}")
            self.frm_path = None
            self.frm_func = None
            self.frm_label.config(text="❌ Erreur .frm", fg="red")
    
    # ========== NAVIGATION BLOCS ==========
    
    def first_block(self):
        if self.blocks:
            self.current_block_idx = 0
            self.update_block_display()
            self.render_current()
    
    def prev_block(self):
        if self.blocks and self.current_block_idx > 0:
            self.current_block_idx -= 1
            self.update_block_display()
            self.render_current()
    
    def next_block(self):
        if self.blocks and self.current_block_idx < len(self.blocks) - 1:
            self.current_block_idx += 1
            self.update_block_display()
            self.render_current()
    
    def last_block(self):
        if self.blocks:
            self.current_block_idx = len(self.blocks) - 1
            self.update_block_display()
            self.render_current()
    
    def update_block_display(self):
        if not self.blocks:
            self.block_var.set("Aucun bloc disponible")
            return
        
        block = self.blocks[self.current_block_idx]
        self.block_var.set(f"Bloc {block.index}/{len(self.blocks)-1} ({len(block.data)}B)")
        
        if len(block.params) >= 2:
            self.c_real_var.set(round(block.params[0], 6))
            self.c_imag_var.set(round(block.params[1], 6))
        
        self.entropy_var.set(round(block.entropy, 3))
        
        overlay_val = 0.0
        if self.metrics_data:
            if "metadata" in self.metrics_data and "cyclomatic_complexity" in self.metrics_data["metadata"]:
                overlay_val = min(self.metrics_data["metadata"]["cyclomatic_complexity"] / 100.0, 1.0)
            elif "metrics" in self.metrics_data and "cyclomatic_approx" in self.metrics_data["metrics"]:
                overlay_val = min(self.metrics_data["metrics"]["cyclomatic_approx"] / 100.0, 1.0)
        self.overlay_val_var.set(round(overlay_val, 3))
    
    # ========== RENDU ==========
    
    def render_current(self):
        if self.is_rendering:
            messagebox.showwarning("⚠️", "Rendu en cours...")
            return
        
        if not self.blocks:
            messagebox.showwarning("⚠️", "Aucun fichier chargé")
            return
        
        self.is_rendering = True
        self.progress_label.config(text="Calcul en cours...")
        self.root.update()
        
        try:
            block = self.blocks[self.current_block_idx]
            
            # Configuration
            color_scheme_name = self.fractal_params["color_scheme"].get()
            color_scheme = next((s for s in ColorScheme if s.value == color_scheme_name), ColorScheme.COSMIC)
            
            config = RenderConfig(
                size=self.fractal_params["resolution"].get(),
                max_iter=self.fractal_params["max_iter"].get(),
                zoom=self.fractal_params["zoom"].get(),
                center_x=self.fractal_params["center_x"].get(),
                center_y=self.fractal_params["center_y"].get(),
                rotation=self.fractal_params["rotation"].get(),
                power=self.fractal_params["power"].get(),
                fractal_type=self.fractal_params["type"].get(),
                color_mode=self.fractal_params["color_mode"].get(),
                color_scheme=color_scheme,
                smooth_coloring=self.fractal_params["smooth_coloring"].get(),
                antialiasing=self.fractal_params["antialiasing"].get()
            )
            
            c = complex(self.c_real_var.get(), self.c_imag_var.get())
            params_dict = {f'p{i+1}': block.params[i] if i < len(block.params) else 0.0 
                          for i in range(16)}
            t = block.signature
            
            def progress_update(val):
                self.progress_var.set(val)
                self.progress_label.config(text=f"Rendu: {int(val*100)}%")
                self.root.update()
            
            img = self.renderer.render(config, c, params_dict, t, self.frm_func, progress_update)
            
            self.last_rendered_img = img
            self.photo = ImageTk.PhotoImage(img)
            
            self.canvas.config(scrollregion=(0, 0, config.size, config.size))
            self.canvas.delete("all")
            self.canvas.create_image(0, 0, anchor=NW, image=self.photo)
            
            self.progress_var.set(1.0)
            self.progress_label.config(text="✓ Rendu terminé")
            
        except Exception as e:
            messagebox.showerror("❌ Erreur de rendu", f"Erreur:\n{e}")
            import traceback
            traceback.print_exc()
        finally:
            self.is_rendering = False
    
    def reset_view(self):
        self.fractal_params["zoom"].set(1.0)
        self.fractal_params["center_x"].set(0.0)
        self.fractal_params["center_y"].set(0.0)
        self.fractal_params["rotation"].set(0.0)
        self.zoom_history.clear()
        self.render_current()
    
    # ========== INTERACTION SOURIS ==========
    
    def on_mouse_down(self, event):
        self.drag_start = (event.x, event.y)
        self.canvas.config(cursor='fleur')
    
    def on_mouse_drag(self, event):
        if self.drag_start and not self.is_rendering:
            dx = event.x - self.drag_start[0]
            dy = event.y - self.drag_start[1]
            
            size = self.fractal_params["resolution"].get()
            zoom = self.fractal_params["zoom"].get()
            scale = 3.0 / (size * zoom)
            
            self.fractal_params["center_x"].set(
                self.fractal_params["center_x"].get() - dx * scale
            )
            self.fractal_params["center_y"].set(
                self.fractal_params["center_y"].get() - dy * scale
            )
            
            self.drag_start = (event.x, event.y)
    
    def on_mouse_up(self, event):
        if self.drag_start:
            self.drag_start = None
            self.canvas.config(cursor='crosshair')
            self.render_current()
    
    def on_double_click(self, event):
        if self.is_rendering:
            return
        
        # Zoom sur le point cliqué
        size = self.fractal_params["resolution"].get()
        zoom = self.fractal_params["zoom"].get()
        scale = 3.0 / (size * zoom)
        
        cx = self.fractal_params["center_x"].get()
        cy = self.fractal_params["center_y"].get()
        
        dx = (event.x - size / 2) * scale
        dy = (event.y - size / 2) * scale
        
        self.zoom_history.append((cx, cy, zoom))
        
        self.fractal_params["center_x"].set(cx + dx)
        self.fractal_params["center_y"].set(cy + dy)
        self.fractal_params["zoom"].set(zoom * 2.0)
        
        self.render_current()
    
    def on_mouse_wheel(self, event):
        if self.is_rendering:
            return
        
        # Zoom molette
        if event.num == 5 or event.delta < 0:
            factor = 0.9
        else:
            factor = 1.1
        
        current_zoom = self.fractal_params["zoom"].get()
        new_zoom = max(0.1, min(100.0, current_zoom * factor))
        self.fractal_params["zoom"].set(new_zoom)
    
    def on_mouse_move(self, event):
        if not self.last_rendered_img or self.is_rendering:
            return
        
        size = self.fractal_params["resolution"].get()
        zoom = self.fractal_params["zoom"].get()
        scale = 3.0 / (size * zoom)
        
        cx = self.fractal_params["center_x"].get()
        cy = self.fractal_params["center_y"].get()
        
        dx = (event.x - size / 2) * scale + cx
        dy = (event.y - size / 2) * scale + cy
        
        info = f"Position: ({dx:.6f}, {dy:.6f})\n"
        info += f"Zoom: {zoom:.2f}x\n"
        info += f"Itérations: {self.fractal_params['max_iter'].get()}"
        
        self.info_label.config(text=info)
    
    # ========== EXPORT ==========
    
    def export_png(self):
        if not self.last_rendered_img:
            messagebox.showwarning("⚠️", "Aucune image à exporter")
            return
        
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("All files", "*.*")]
        )
        if path:
            # Ajouter métadonnées
            img = self.last_rendered_img.copy()
            draw = ImageDraw.Draw(img)
            
            metadata = f"FractHexVis Ω | Bloc {self.current_block_idx} | "
            metadata += f"c={self.c_real_var.get():.3f}+{self.c_imag_var.get():.3f}i | "
            metadata += f"zoom={self.fractal_params['zoom'].get():.2f}x"
            
            try:
                font = ImageFont.truetype("arial.ttf", 12)
            except:
                font = ImageFont.load_default()
            
            # Fond semi-transparent pour le texte
            text_bbox = draw.textbbox((10, 10), metadata, font=font)
            draw.rectangle(text_bbox, fill=(0, 0, 0, 180))
            draw.text((10, 10), metadata, fill=(0, 255, 0), font=font)
            
            img.save(path, quality=95)
            messagebox.showinfo("✅ Export", f"Image sauvegardée:\n{Path(path).name}")
    
    def export_html(self):
        if not self.last_rendered_img:
            messagebox.showwarning("⚠️", "Aucune image à exporter")
            return
        
        path = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[("HTML", "*.html")]
        )
        if not path:
            return
        
        png_path = Path(path).with_suffix('.png')
        self.last_rendered_img.save(png_path)
        
        block = self.blocks[self.current_block_idx]
        
        html = f'''<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FractHexVis Ω ULTRA — Export Bloc {block.index}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
            color: #00ff00;
            font-family: 'Courier New', monospace;
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(0, 0, 0, 0.7);
            border: 2px solid #00ff00;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 0 30px rgba(0, 255, 0, 0.3);
        }}
        h1 {{
            text-align: center;
            color: #00ff00;
            text-shadow: 0 0 10px #00ff00;
            margin-bottom: 30px;
            font-size: 2.5em;
        }}
        .info-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .info-card {{
            background: rgba(0, 255, 0, 0.1);
            border: 1px solid #00ff00;
            border-radius: 5px;
            padding: 15px;
        }}
        .info-card h3 {{
            color: #FFD700;
            margin-bottom: 10px;
            font-size: 1.2em;
        }}
        .info-card p {{
            margin: 5px 0;
            font-size: 0.95em;
        }}
        .fractal-container {{
            text-align: center;
            margin-top: 30px;
        }}
        .fractal-img {{
            max-width: 100%;
            border: 3px solid #00ff00;
            border-radius: 5px;
            box-shadow: 0 0 20px rgba(0, 255, 0, 0.5);
            image-rendering: crisp-edges;
        }}
        .signature {{
            margin-top: 30px;
            text-align: center;
            color: #888;
            font-size: 0.9em;
        }}
        .params-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        .params-table td {{
            padding: 5px 10px;
            border-bottom: 1px solid #00ff0033;
        }}
        .params-table td:first-child {{
            color: #FFD700;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔮 FractHexVis Ω ULTRA</h1>
        
        <div class="info-grid">
            <div class="info-card">
                <h3>📁 Fichier Source</h3>
                <p><strong>Nom:</strong> {self.filepath.name if self.filepath else 'Inconnu'}</p>
                <p><strong>Taille:</strong> {len(self.data)} octets</p>
                <p><strong>Blocs:</strong> {len(self.blocks)}</p>
            </div>
            
            <div class="info-card">
                <h3>🧱 Bloc Actuel</h3>
                <p><strong>Index:</strong> {block.index}</p>
                <p><strong>Taille:</strong> {len(block.data)} octets</p>
                <p><strong>Entropie:</strong> {block.entropy:.4f}</p>
                <p><strong>Signature:</strong> {block.signature:.6f}</p>
            </div>
            
            <div class="info-card">
                <h3>🌀 Paramètres Julia</h3>
                <p><strong>c:</strong> {self.c_real_var.get():.6f} + {self.c_imag_var.get():.6f}i</p>
                <p><strong>Type:</strong> {self.fractal_params["type"].get()}</p>
                <p><strong>Puissance:</strong> {self.fractal_params["power"].get():.2f}</p>
            </div>
            
            <div class="info-card">
                <h3>⚙️ Rendu</h3>
                <p><strong>Résolution:</strong> {self.fractal_params["resolution"].get()}×{self.fractal_params["resolution"].get()}</p>
                <p><strong>Itérations:</strong> {self.fractal_params["max_iter"].get()}</p>
                <p><strong>Zoom:</strong> {self.fractal_params["zoom"].get():.2f}x</p>
                <p><strong>Rotation:</strong> {self.fractal_params["rotation"].get():.1f}°</p>
            </div>
        </div>
        
        <div class="info-card">
            <h3>🎨 Configuration</h3>
            <table class="params-table">
                <tr><td>Mode couleur:</td><td>{self.fractal_params["color_mode"].get()}</td></tr>
                <tr><td>Palette:</td><td>{self.fractal_params["color_scheme"].get()}</td></tr>
                <tr><td>Coloration lisse:</td><td>{'Oui' if self.fractal_params["smooth_coloring"].get() else 'Non'}</td></tr>
                <tr><td>Anti-aliasing:</td><td>{self.fractal_params["antialiasing"].get()}x</td></tr>
                <tr><td>Centre:</td><td>({self.fractal_params["center_x"].get():.6f}, {self.fractal_params["center_y"].get():.6f})</td></tr>
            </table>
        </div>
        
        <div class="fractal-container">
            <h2 style="color: #FFD700; margin-bottom: 20px;">🎨 Visualisation Fractale</h2>
            <img src="{png_path.name}" alt="Fractale" class="fractal-img">
        </div>
        
        <div class="signature">
            <p>Généré par <strong>FractHexVis Ω ULTRA</strong> — Explorateur Quantique du Plan Complexe</p>
            <p>© 2025 | Analyse binaire • Visualisation fractale • Exploration mathématique</p>
        </div>
    </div>
    
    <script>
        // Animation du titre
        const title = document.querySelector('h1');
        setInterval(() => {{
            title.style.textShadow = `0 0 ${{10 + Math.random() * 10}}px #00ff00`;
        }}, 100);
    </script>
</body>
</html>'''
        
        Path(path).write_text(html, encoding='utf-8')
        messagebox.showinfo("✅ Export HTML", f"Export complet:\n• {Path(path).name}\n• {png_path.name}")

# ==============================
# POINT D'ENTRÉE
# ==============================

if __name__ == "__main__":
    root = Tk()
    try:
        app = FractHexExplorerUltra(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("❌ Erreur fatale", f"L'application a rencontré une erreur:\n{e}")
        import traceback
        traceback.print_exc()