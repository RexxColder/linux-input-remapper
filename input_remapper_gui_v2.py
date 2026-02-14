import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import shutil
import sys

# --- Utilidades del Sistema ---
def run_command(command, check=True):
    try:
        subprocess.run(command, shell=True, check=check)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        return False

def get_distro():
    if not os.path.exists("/etc/os-release"):
        return "Desconocida", "Desconocida"
    with open("/etc/os-release") as f:
        data = {}
        for line in f:
            if "=" in line:
                key, value = line.strip().split("=", 1)
                data[key] = value.strip('"')
        return data.get("ID", "linux"), data.get("ID_LIKE", "")

def check_install_keyd():
    if shutil.which("keyd"):
        return True
    
    msg = "keyd no está instalado. ¿Deseas instalarlo automáticamente?\n(Se requerirá contraseña de sudo)"
    if not messagebox.askyesno("Instalar Dependencia", msg):
        return False

    distro_id, distro_like = get_distro()
    cmd = ""
    
    if "arch" in distro_like or distro_id in ["arch", "cachyos", "manjaro"]:
        cmd = "sudo pacman -S --noconfirm keyd || yay -S --noconfirm keyd"
    elif "debian" in distro_like or distro_id in ["debian", "ubuntu", "linuxmint", "pop"]:
        cmd = "sudo apt update && sudo apt install -y build-essential git && git clone https://github.com/rvaiya/keyd /tmp/keyd && cd /tmp/keyd && make && sudo make install"
    elif "fedora" in distro_like:
        cmd = "sudo dnf install -y keyd"
    elif "opensuse" in distro_like or "suse" in distro_like:
        cmd = "sudo zypper install -y keyd || (sudo zypper install -y make git gcc && git clone https://github.com/rvaiya/keyd /tmp/keyd && cd /tmp/keyd && make && sudo make install)"
    else:
        cmd = "git clone https://github.com/rvaiya/keyd /tmp/keyd && cd /tmp/keyd && make && sudo make install"
    
    if run_command(cmd):
        messagebox.showinfo("Éxito", "keyd instalado correctamente.")
        run_command("sudo systemctl enable --now keyd", check=False)
        return True
    else:
        messagebox.showerror("Error", "No se pudo instalar keyd. Intenta instalarlo manualmente.")
        return False

# --- Lógica de Configuración keyd ---
DEFAULT_CONFIG = """[ids]
*

[main]
{activator} = layer(nav_layer)

[nav_layer:A]
{mappings}
"""

def apply_config(activator, mappings):
    activator_map = {
        "Alt Izquierdo": "leftalt",
        "Bloq Mayús": "capslock", 
        "Control Derecho": "rightcontrol",
        "Alt Derecho": "rightalt"
    }
    real_activator = activator_map.get(activator, "leftalt")
    
    mapping_str = ""
    for k, v in mappings.items():
        if k and v:
            mapping_str += f"{k} = {v}\n"
            
    final_conf = DEFAULT_CONFIG.format(activator=real_activator, mappings=mapping_str)
    
    with open("/tmp/keyd_conf_gui", "w") as f:
        f.write(final_conf)
        
    cmd = "sudo mkdir -p /etc/keyd && sudo mv /tmp/keyd_conf_gui /etc/keyd/default.conf && sudo keyd reload"
    if run_command(cmd):
        messagebox.showinfo("Éxito", "Configuración actualizada.\n¡Tus nuevas teclas ya funcionan!")
    else:
        messagebox.showerror("Error", "Falló al aplicar la configuración.\nAsegúrate de tener permisos sudo.")

# --- Componente: Teclado Visual ---
class VirtualKeyboard(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.title("Selecciona la Acción (Tecla de destino)")
        self.geometry("900x350")
        self.callback = callback
        self.resizable(False, False)
        
        lbl = ttk.Label(self, text="Haz clic en la tecla que quieres simular:", font=("Arial", 12, "bold"))
        lbl.pack(pady=10)
        
        kb_frame = ttk.Frame(self)
        kb_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Definición del Layout (Simplificado ISO/ANSI mix para cubrir todo)
        # Formato: (Label, KeydCode, WidthRel)
        rows = [
            [("Esc", "esc", 1), ("F1", "f1", 1), ("F2", "f2", 1), ("F3", "f3", 1), ("F4", "f4", 1), ("F5", "f5", 1), ("F6", "f6", 1), ("F7", "f7", 1), ("F8", "f8", 1), ("F9", "f9", 1), ("F10", "f10", 1), ("F11", "f11", 1), ("F12", "f12", 1), ("PrtSc", "sysrq", 1), ("Del", "delete", 1)],
            [("`", "grave", 1), ("1", "1", 1), ("2", "2", 1), ("3", "3", 1), ("4", "4", 1), ("5", "5", 1), ("6", "6", 1), ("7", "7", 1), ("8", "8", 1), ("9", "9", 1), ("0", "0", 1), ("-", "minus", 1), ("=", "equal", 1), ("Back", "backspace", 2)],
            [("Tab", "tab", 1.5), ("Q", "q", 1), ("W", "w", 1), ("E", "e", 1), ("R", "r", 1), ("T", "t", 1), ("Y", "y", 1), ("U", "u", 1), ("I", "i", 1), ("O", "o", 1), ("P", "p", 1), ("[", "leftbrace", 1), ("]", "rightbrace", 1), ("\\", "backslash", 1.5)],
            [("Caps", "capslock", 1.8), ("A", "a", 1), ("S", "s", 1), ("D", "d", 1), ("F", "f", 1), ("G", "g", 1), ("H", "h", 1), ("J", "j", 1), ("K", "k", 1), ("L", "l", 1), (";/Ñ", "semicolon", 1), ("'", "apostrophe", 1), ("Enter", "enter", 2.2)],
            [("Shift", "leftshift", 2.3), ("Z", "z", 1), ("X", "x", 1), ("C", "c", 1), ("V", "v", 1), ("B", "b", 1), ("N", "n", 1), ("M", "m", 1), (",", "comma", 1), (".", "dot", 1), ("/", "slash", 1), ("Shift", "rightshift", 2.7)],
            [("Ctrl", "leftcontrol", 1.5), ("Win", "meta", 1.2), ("Alt", "leftalt", 1.2), ("Space", "space", 6), ("AltGr", "rightalt", 1.2), ("Win", "rightmeta", 1.2), ("Menu", "compose", 1.2), ("Ctrl", "rightcontrol", 1.5)],
            # Flechas y Multimedia
            [("Play/P", "playpause", 1), ("Vol+", "volumeup", 1), ("Vol-", "volumedown", 1), ("Mute", "mute", 1), ("Prev", "previoussong", 1), ("Next", "nextsong", 1), ("Up", "up", 1)],
            [("Left", "left", 1), ("Down", "down", 1), ("Right", "right", 1)]
        ]

        for r_idx, row in enumerate(rows):
            f_row = ttk.Frame(kb_frame)
            f_row.pack(fill="x", pady=2)
            for label, code, width in row:
                btn = tk.Button(f_row, text=label, width=int(width*5), height=2, 
                                command=lambda c=code: self.on_key_click(c),
                                bg="#333", fg="white", activebackground="#555", activeforeground="white")
                btn.pack(side="left", padx=2, fill="both", expand=True if width > 4 else False)

    def on_key_click(self, code):
        self.callback(code)
        self.destroy()

# --- App Principal ---
class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Linux Input Remapper - Visual Edition")
        self.geometry("600x650")
        
        style = ttk.Style()
        style.theme_use('clam')
        
        # --- Header ---
        lbl_title = ttk.Label(self, text="Remapeador Visual de Teclado", font=("Segoe UI", 16, "bold"))
        lbl_title.pack(pady=10)
        
        # --- Selector Activador ---
        f_act = ttk.LabelFrame(self, text="Modificador (Tecla Fn Virtual)")
        f_act.pack(fill="x", padx=10, pady=5)
        
        self.nav_activator = tk.StringVar(value="Alt Izquierdo")
        cb_act = ttk.Combobox(f_act, textvariable=self.nav_activator, values=["Alt Izquierdo", "Bloq Mayús", "Alt Derecho", "Control Derecho"], state="readonly", font=("Segoe UI", 10))
        cb_act.pack(fill="x", padx=10, pady=10)

        # --- Lista de Mapeos ---
        f_list = ttk.LabelFrame(self, text="Asignaciones Actuales")
        f_list.pack(fill="both", expand=True, padx=10, pady=5)
        
        cols = ("Física", "Acción")
        self.tree = ttk.Treeview(f_list, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("Física", text="Tecla Física (Lo que pulsas)")
        self.tree.heading("Acción", text="Acción (Lo que hace)")
        self.tree.column("Física", width=150, anchor="center")
        self.tree.column("Acción", width=150, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        
        scrol = ttk.Scrollbar(f_list, orient="vertical", command=self.tree.yview)
        scrol.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrol.set)
        
        # Defaults
        defaults = [("w", "up"), ("a", "left"), ("s", "down"), ("d", "right"), 
                    ("p", "playpause"), ("semicolon", "volumeup"), ("apostrophe", "volumedown")]
        for k, v in defaults:
            self.tree.insert("", "end", values=(k, v))
            
        # --- Botones de Edición ---
        f_btns = ttk.Frame(self)
        f_btns.pack(fill="x", padx=10, pady=10)
        
        btn_add = ttk.Button(f_btns, text="+ Nueva Asignación", command=self.add_mapping_ui)
        btn_add.pack(side="left", padx=5, fill="x", expand=True)
        
        btn_del = ttk.Button(f_btns, text="- Borrar Seleccionada", command=self.del_mapping)
        btn_del.pack(side="left", padx=5)
        
        # --- Botón Final ---
        btn_apply = tk.Button(self, text="APLICAR CAMBIOS", bg='#007acc', fg='white', font=("Segoe UI", 11, "bold"), relief="flat", command=self.apply_changes)
        btn_apply.pack(fill="x", padx=20, pady=15, ipady=5)

        # Inicialización
        self.after(500, check_install_keyd)

    def add_mapping_ui(self):
        # Paso 1: Capturar Tecla Física
        self.capture_win = tk.Toplevel(self)
        self.capture_win.title("Paso 1: Pulsa tecla física")
        self.capture_win.geometry("300x150")
        
        lbl = ttk.Label(self.capture_win, text="Pulsa la tecla física\nque quieres configurar...", font=("Arial", 11))
        lbl.pack(expand=True)
        
        self.capture_win.bind("<Key>", self.on_physical_keypress)
        self.capture_win.focus_set()

    def on_physical_keypress(self, event):
        # Mapeo básico de keysym a keyd (simplificado)
        # keyd usa nombres lower case estándar
        key = event.keysym.lower()
        if key == "semicolon": key = "semicolon" # Ñ en teclado US es ;
        
        self.temp_physical_key = key
        self.capture_win.destroy()
        
        # Paso 2: Abrir Teclado Visual para elegir Acción
        VirtualKeyboard(self, self.on_action_selected)

    def on_action_selected(self, action_code):
        # Agregar al treeview
        # Verificar duplicados
        exists = False
        for item in self.tree.get_children():
            if self.tree.item(item)['values'][0] == self.temp_physical_key:
                self.tree.item(item, values=(self.temp_physical_key, action_code))
                exists = True
                break
        
        if not exists:
            self.tree.insert("", "end", values=(self.temp_physical_key, action_code))

    def del_mapping(self):
        sel = self.tree.selection()
        for i in sel:
            self.tree.delete(i)

    def apply_changes(self):
        mapping = {}
        for item in self.tree.get_children():
            k, v = self.tree.item(item)['values']
            mapping[k] = v
        
        apply_config(self.nav_activator.get(), mapping)

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
