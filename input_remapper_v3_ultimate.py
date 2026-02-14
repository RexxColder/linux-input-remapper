import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import shutil
import time

# --- Constantes y Mapeos de Teclas ---
# Mapeo de nombres de eventos Tkinter a nombres keyd
KEY_MAP = {
    # Modificadores
    "Alt_L": "leftalt", "Alt_R": "rightalt",
    "Control_L": "leftcontrol", "Control_R": "rightcontrol",
    "Shift_L": "leftshift", "Shift_R": "rightshift",
    "Caps_Lock": "capslock", "Super_L": "meta", "Super_R": "rightmeta",
    # Especiales
    "Return": "enter", "BackSpace": "backspace", "Tab": "tab", "space": "space",
    "Escape": "esc", "Delete": "delete", "Home": "home", "End": "end",
    "Prior": "pageup", "Next": "pagedown", "Insert": "insert",
    "Up": "up", "Down": "down", "Left": "left", "Right": "right",
    # F-keys
    "F1": "f1", "F2": "f2", "F3": "f3", "F4": "f4", "F5": "f5", "F6": "f6",
    "F7": "f7", "F8": "f8", "F9": "f9", "F10": "f10", "F11": "f11", "F12": "f12",
    # Puntuación
    "semicolon": "semicolon", "apostrophe": "apostrophe", "comma": "comma",
    "period": "dot", "slash": "slash", "backslash": "backslash",
    "bracketleft": "leftbrace", "bracketright": "rightbrace", "minus": "minus", "equal": "equal",
    "grave": "grave"
}

# --- Layout del Teclado Visual (Filas y Teclas) ---
# Formato: (Etiqueta, Código keyd, Ancho Relativo)
KEYBOARD_LAYOUT = [
    [("Esc", "esc", 1), ("F1", "f1", 1), ("F2", "f2", 1), ("F3", "f3", 1), ("F4", "f4", 1), ("F5", "f5", 1), ("F6", "f6", 1), ("F7", "f7", 1), ("F8", "f8", 1), ("F9", "f9", 1), ("F10", "f10", 1), ("F11", "f11", 1), ("F12", "f12", 1), ("PrtSc", "sysrq", 1), ("Del", "delete", 1)],
    [("`", "grave", 1), ("1", "1", 1), ("2", "2", 1), ("3", "3", 1), ("4", "4", 1), ("5", "5", 1), ("6", "6", 1), ("7", "7", 1), ("8", "8", 1), ("9", "9", 1), ("0", "0", 1), ("-", "minus", 1), ("=", "equal", 1), ("Bksp", "backspace", 2)],
    [("Tab", "tab", 1.5), ("Q", "q", 1), ("W", "w", 1), ("E", "e", 1), ("R", "r", 1), ("T", "t", 1), ("Y", "y", 1), ("U", "u", 1), ("I", "i", 1), ("O", "o", 1), ("P", "p", 1), ("[", "leftbrace", 1), ("]", "rightbrace", 1), ("\\", "backslash", 1.5)],
    [("Caps", "capslock", 1.8), ("A", "a", 1), ("S", "s", 1), ("D", "d", 1), ("F", "f", 1), ("G", "g", 1), ("H", "h", 1), ("J", "j", 1), ("K", "k", 1), ("L", "l", 1), ("Ñ/;", "semicolon", 1), ("'", "apostrophe", 1), ("Enter", "enter", 2.2)],
    [("Shift", "leftshift", 2.3), ("Z", "z", 1), ("X", "x", 1), ("C", "c", 1), ("V", "v", 1), ("B", "b", 1), ("N", "n", 1), ("M", "m", 1), (",", "comma", 1), (".", "dot", 1), ("/", "slash", 1), ("Shift", "rightshift", 2.7)],
    [("Ctrl", "leftcontrol", 1.5), ("Super", "meta", 1.2), ("Alt", "leftalt", 1.2), ("Space", "space", 6), ("AltGr", "rightalt", 1.2), ("Fn", "compose", 1.2), ("Menu", "menu", 1.2), ("Ctrl", "rightcontrol", 1.5)],
    # Bloque de Navegación y Multimedia separado visualmente
    [("Pausa", "playpause", 1), ("Vol+", "volumeup", 1), ("Vol-", "volumedown", 1), ("Mute", "mute", 1), ("PgUp", "pageup", 1), ("PgDn", "pagedown", 1), ("Home", "home", 1), ("End", "end", 1)],
    [("Insert", "insert", 1), ("Up", "up", 1), ("Left", "left", 1), ("Down", "down", 1), ("Right", "right", 1)]
]

def run_command(command, check=True):
    try:
        subprocess.run(command, shell=True, check=check)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        return False

class KeyboardMapperApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Linux Input Remapper - V3 Ultimate")
        self.geometry("1100x700")
        self.configure(bg="#2d2d2d")
        
        # Estado
        self.mappings = [] # Lista de tuplas: (modificador, tecla_input, accion_output)
        self.current_modifier = None
        self.current_input_key = None
        self.recording_mode = False
        self.key_widgets = {} # Map codename -> widget button
        
        # Estilos
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background="#2d2d2d")
        style.configure("TLabel", background="#2d2d2d", foreground="white", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"), foreground="#00aaff")
        style.configure("Instruction.TLabel", font=("Segoe UI", 12), foreground="#dddddd")
        
        # --- UI Header ---
        header_frame = ttk.Frame(self)
        header_frame.pack(fill="x", padx=20, pady=15)
        
        title = ttk.Label(header_frame, text="Configurador Visual de Teclado", style="Header.TLabel")
        title.pack(side="left")
        
        self.status_label = ttk.Label(header_frame, text="Estado: Visualizando pulsaciones...", style="Instruction.TLabel")
        self.status_label.pack(side="right")

        # --- Teclado Visual ---
        self.kb_frame = tk.Frame(self, bg="#202020", bd=5, relief="flat")
        self.kb_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.draw_keyboard()

        # --- Panel de Control Inferior ---
        control_frame = tk.Frame(self, bg="#333333", height=150)
        control_frame.pack(fill="x", side="bottom")
        
        # Lista de mapeos
        list_frame = tk.Frame(control_frame, bg="#333333")
        list_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        cols = ("Modificador", "Input", "Acción")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=5)
        self.tree.heading("Modificador", text="Modificador (Fn)")
        self.tree.heading("Input", text="Tecla Física")
        self.tree.heading("Acción", text="Acción Resultante")
        self.tree.column("Modificador", width=120, anchor="center")
        self.tree.column("Input", width=120, anchor="center")
        self.tree.column("Acción", width=120, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        
        # Scrollbar
        sb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        sb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=sb.set)

        # Botones de Acción
        btn_frame = tk.Frame(control_frame, bg="#333333")
        btn_frame.pack(side="right", padx=20, pady=20)
        
        self.btn_record = tk.Button(btn_frame, text="➕ NUEVA ASIGNACIÓN", bg="#007acc", fg="white", 
                                    font=("Segoe UI", 11, "bold"), padx=15, pady=10, relief="flat",
                                    command=self.start_recording_sequence)
        self.btn_record.pack(side="top", pady=5, fill="x")
        
        btn_del = tk.Button(btn_frame, text="Borrar Seleccionada", bg="#555", fg="white", 
                            relief="flat", command=self.delete_mapping)
        btn_del.pack(side="top", pady=5, fill="x")
        
        btn_apply = tk.Button(btn_frame, text="⚡ APLICAR TODO", bg="#28a745", fg="white", 
                              font=("Segoe UI", 11, "bold"), padx=15, pady=10, relief="flat",
                              command=self.apply_configuration)
        btn_apply.pack(side="top", pady=15, fill="x")

        # --- Bindings de Teclado Global (Foco en ventana) ---
        self.bind("<KeyPress>", self.on_key_press)
        self.bind("<KeyRelease>", self.on_key_release)
        
        # Cargar mapeos default si la lista está vacía
        self.add_mapping("leftalt", "w", "up")
        self.add_mapping("leftalt", "a", "left")
        self.add_mapping("leftalt", "s", "down")
        self.add_mapping("leftalt", "d", "right")

    def draw_keyboard(self):
        # Renderizar botones
        for r_idx, row in enumerate(KEYBOARD_LAYOUT):
            row_frame = tk.Frame(self.kb_frame, bg="#202020")
            row_frame.pack(fill="x", pady=2) # Espacio vertical entre filas
            
            for label, code, width_rel in row:
                # Ancho base en pixels
                w_px = int(width_rel * 5)
                
                btn = tk.Button(row_frame, text=label, width=w_px, height=2,
                                bg="#444", fg="white", relief="raised", borderwidth=1,
                                activebackground="#666", activeforeground="white",
                                command=lambda c=code: self.on_virtual_key_click(c))
                
                # Guardar referencia para manipular color después
                self.key_widgets[code] = btn
                btn.pack(side="left", padx=2, fill="y")

    # --- Lógica de Eventos ---

    def start_recording_sequence(self):
        self.recording_mode = True
        self.current_modifier = None
        self.current_input_key = None
        self.status_label.config(text="PASO 1: Mantén presionado el MODIFICADOR + la TECLA (ej. Alt+W)", foreground="#ffff00")
        self.btn_record.config(state="disabled", bg="#666")

    def on_key_press(self, event):
        # 1. Identificar tecla
        code = self.tk_event_to_keyd(event)
        
        # 2. Resaltar visualmente siempre (Feedback)
        if code in self.key_widgets:
            self.key_widgets[code].config(bg="#00aaff") # Azul brillante al pulsar
            
        # 3. Lógica de grabación
        if self.recording_mode and self.current_input_key is None:
            # Estamos buscando el combo Mod + Tecla
            # Necesitamos detectar si esta tecla es un modificador o una tecla normal
            is_modifier = code in ["leftalt", "rightalt", "leftcontrol", "rightcontrol", "capslock", "meta", "leftshift", "rightshift"]
            
            if is_modifier:
                self.current_modifier = code
            else:
                # Si tenemos un modificador presionado (o detectado antes) y ahora pulsamos una tecla normal
                # Asumimos que esta es la combinación
                self.current_input_key = code
                if self.current_modifier:
                    # ¡Combo detectado!
                    self.finish_step_1()
                else:
                    # El usuario pulsó una tecla sin modificador... 
                    # Podríamos permitir remapeo simple, pero asumamos que busca capas por ahora.
                    pass

    def on_key_release(self, event):
        code = self.tk_event_to_keyd(event)
        if code in self.key_widgets:
            # Restaurar color normal
            self.key_widgets[code].config(bg="#444")
            
        if self.recording_mode and code == self.current_modifier and self.current_input_key is None:
            # Si soltó el modificador antes de apretar la tecla, resetear
            self.current_modifier = None

    def finish_step_1(self):
        self.status_label.config(text=f"DETECTADO: {self.current_modifier} + {self.current_input_key}.  PASO 2: Haz CLIC en la acción en el teclado.", foreground="#00ff00")
        # Dejamos de escuchar pulsaciones físicas para validación, ahora esperamos clic en GUI

    def on_virtual_key_click(self, action_code):
        if self.recording_mode and self.current_modifier and self.current_input_key:
            # Paso 3: Asignar acción
            self.add_mapping(self.current_modifier, self.current_input_key, action_code)
            
            # Reset
            self.recording_mode = False
            self.current_modifier = None
            self.current_input_key = None
            self.status_label.config(text="Asignación guardada. Listo para aplicar o añadir otra.", foreground="#ffffff")
            self.btn_record.config(state="normal", bg="#007acc")
        else:
            # Si pulsamos teclas virtuales sin estar grabando, solo feedback visual o nada
            pass

    def tk_event_to_keyd(self, event):
        # Intentar mapear keysym a nuestros códigos
        ks = event.keysym
        if ks in KEY_MAP:
            return KEY_MAP[ks]
        
        # Fallback para letras simples
        if len(ks) == 1:
            return ks.lower()
        
        return ks.lower()

    def add_mapping(self, mod, inp, act):
        # Evitar duplicados visuales: Si ya existe mod+inp, borrarlo
        for item in self.tree.get_children():
            vals = self.tree.item(item)['values']
            if vals[0] == mod and vals[1] == inp:
                self.tree.delete(item)
                
        self.tree.insert("", "end", values=(mod, inp, act))
        self.mappings.append((mod, inp, act)) # Simplificación, lo real está en el treeview

    def delete_mapping(self):
        sel = self.tree.selection()
        for i in sel:
            self.tree.delete(i)

    def apply_configuration(self):
        # 1. Agrupar por modificador para crear capas
        # Estructura objetivo:
        # [ids]
        # *
        # [main]
        # leftalt = layer(leftalt_layer)
        # [leftalt_layer:A]
        # w = up
        
        layers = {} # mod -> {inp -> act}
        
        for item in self.tree.get_children():
            vals = self.tree.item(item)['values']
            mod, inp, act = vals
            if mod not in layers:
                layers[mod] = {}
            layers[mod][inp] = act
            
        # Generar contenido del archivo
        config_lines = ["[ids]", "*", "", "[main]"]
        
        # Definir capas en main
        for mod in layers.keys():
            layer_name = f"{mod}_nav"
            config_lines.append(f"{mod} = layer({layer_name})")
            
        config_lines.append("")
        
        # Definir contenido de las capas
        for mod, mappings in layers.items():
            # Heredar del modificador original para no romper funcionalidad normal (ej. Alt+Tab)
            # keyd permite [layer_name:base_layer]
            # Mapeo de modificador a su capa base para herencia
            base_map = {
                "leftalt": "A", "rightalt": "A",
                "leftcontrol": "C", "rightcontrol": "C",
                "leftshift": "S", "rightshift": "S",
                "meta": "M", "capslock": "" # Capslock no tiene 'base' standard que heredar usualmente
            }
            base = base_map.get(mod, "")
            header = f"[{mod}_nav:{base}]" if base else f"[{mod}_nav]"
            
            config_lines.append(header)
            for inp, act in mappings.items():
                config_lines.append(f"{inp} = {act}")
            config_lines.append("")
            
        full_config = "\n".join(config_lines)
        
        # Guardar y Recargar
        try:
            with open("/tmp/keyd_conf_v3", "w") as f:
                f.write(full_config)
            
            cmd = "sudo mkdir -p /etc/keyd && sudo mv /tmp/keyd_conf_v3 /etc/keyd/default.conf && sudo systemctl enable --now keyd && sudo keyd reload"
            subprocess.run(cmd, shell=True, check=True)
            messagebox.showinfo("Éxito", "¡Teclado reconfigurado exitosamente!")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo aplicar la configuración: {e}")

if __name__ == "__main__":
    # Comprobación simple de keyd
    if not shutil.which("keyd"):
        messagebox.showwarning("Falta Dependencia", "Advertencia: 'keyd' no parece estar instalado.\nEsta aplicación generará la configuración, pero necesitas instalar keyd para que funcione.")
        
    app = KeyboardMapperApp()
    app.mainloop()
