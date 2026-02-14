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
    
    if "arch" in distro_like or distro_id == "arch" or distro_id == "cachyos":
        cmd = "sudo pacman -S --noconfirm keyd || yay -S --noconfirm keyd"
    elif "debian" in distro_like or distro_id in ["debian", "ubuntu", "linuxmint", "pop"]:
        cmd = "sudo apt update && sudo apt install -y build-essential git && git clone https://github.com/rvaiya/keyd /tmp/keyd && cd /tmp/keyd && make && sudo make install"
    elif "fedora" in distro_like:
        cmd = "sudo dnf install -y keyd"
    else:
        cmd = "git clone https://github.com/rvaiya/keyd /tmp/keyd && cd /tmp/keyd && make && sudo make install"
    
    # Ejecutar en terminal para ver output o silent?
    # Mejor silent para la GUI, pero con logs si falla.
    if run_command(cmd):
        messagebox.showinfo("Éxito", "keyd instalado correctamente.")
        run_command("sudo systemctl enable --now keyd", check=False)
        return True
    else:
        messagebox.showerror("Error", "No se pudo instalar keyd. Intenta instalarlo manualmente.")
        return False

# --- Lógica de Configuración ---
DEFAULT_CONFIG = """[ids]
*

[main]
{activator} = layer(nav_layer)

[nav_layer:A]
{mappings}
"""

def apply_config(activator, mappings):
    # Validar activator
    activator_map = {
        "Alt Izquierdo": "leftalt",
        "Bloq Mayús": "capslock", 
        "Control Derecho": "rightcontrol",
        "Alt Derecho": "rightalt"
    }
    real_activator = activator_map.get(activator, "leftalt")
    
    # Construir mapeos
    mapping_str = ""
    for k, v in mappings.items():
        if k and v:
            mapping_str += f"{k} = {v}\n"
            
    final_conf = DEFAULT_CONFIG.format(activator=real_activator, mappings=mapping_str)
    
    # Escribir temporal
    with open("/tmp/keyd_conf_gui", "w") as f:
        f.write(final_conf)
        
    # Mover y recargar
    cmd = "sudo mkdir -p /etc/keyd && sudo mv /tmp/keyd_conf_gui /etc/keyd/default.conf && sudo keyd reload"
    if run_command(cmd):
        messagebox.showinfo("Éxito", "Configuración aplicada correctamente.\n¡Prueba tus atajos ahora!")
    else:
        messagebox.showerror("Error", "Falló al aplicar la configuración.\nAsegúrate de ejecutar esta app con permisos suficientes o tener sudo configurado.")

# --- Interfaz Gráfica ---
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Linux Input Remapper - T-Dagger Edition")
        self.geometry("500x550")
        self.resizable(False, False)
        
        # Estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Header
        lbl_title = ttk.Label(self, text="Configurador de Flechas Virtuales", font=("Arial", 16, "bold"))
        lbl_title.pack(pady=10)
        
        # 1. Selector de Activador
        frame_act = ttk.LabelFrame(self, text="1. Tecla Activadora (Fn2)")
        frame_act.pack(fill="x", padx=10, pady=5)
        
        self.combo_activator = ttk.Combobox(frame_act, values=["Alt Izquierdo", "Bloq Mayús", "Alt Derecho", "Control Derecho"], state="readonly")
        self.combo_activator.set("Alt Izquierdo")
        self.combo_activator.pack(pady=10, padx=10, fill="x")
        
        # 2. Mapeos (Nav Layer)
        frame_map = ttk.LabelFrame(self, text="2. Mapeos de Capa (Fn2 + Tecla)")
        frame_map.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Lista de mapeos default
        self.mappings_default = [
            ("w", "up"),
            ("a", "left"),
            ("s", "down"),
            ("d", "right"),
            ("p", "playpause"),
            ("semicolon", "volumeup"),
            ("apostrophe", "volumedown")
        ]
        
        # Treeview para editar
        columns = ("tecla", "accion")
        self.tree = ttk.Treeview(frame_map, columns=columns, show="headings", height=8)
        self.tree.heading("tecla", text="Tecla Física")
        self.tree.heading("accion", text="Acción Resultante")
        self.tree.column("tecla", width=100)
        self.tree.column("accion", width=200)
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Cargar defaults
        for k, v in self.mappings_default:
            self.tree.insert("", "end", values=(k, v))
            
        # Controles de edición (Simplificado: botones Add/Remove/Edit)
        frame_btns = ttk.Frame(frame_map)
        frame_btns.pack(fill="x", padx=5, pady=5)
        
        self.entry_key = ttk.Entry(frame_btns, width=10)
        self.entry_key.pack(side="left", padx=5)
        self.entry_key.insert(0, "tecla")
        
        self.entry_action = ttk.Entry(frame_btns, width=15)
        self.entry_action.pack(side="left", padx=5)
        self.entry_action.insert(0, "acción")
        
        btn_add = ttk.Button(frame_btns, text="Añadir/Editar", command=self.add_mapping)
        btn_add.pack(side="left", padx=5)
        
        btn_del = ttk.Button(frame_btns, text="Borrar", command=self.del_mapping)
        btn_del.pack(side="left", padx=5)

        # Notas
        lbl_note = ttk.Label(frame_map, text="Nota: 'semicolon' es Ñ, 'apostrophe' es la tecla a su derecha.", font=("Arial", 8), foreground="gray")
        lbl_note.pack(anchor="w", padx=10)

        # 3. Acciones
        frame_action = ttk.Frame(self)
        frame_action.pack(fill="x", padx=10, pady=20)
        
        btn_apply = ttk.Button(frame_action, text="⚡ APLICAR CONFIGURACIÓN", command=self.on_apply)
        btn_apply.pack(fill="x", ipady=10)
        
        # Check inicial
        self.after(500, check_install_keyd)

    def add_mapping(self):
        k = self.entry_key.get().strip()
        v = self.entry_action.get().strip()
        if k and v:
            # Check si ya existe y actualizar
            for item in self.tree.get_children():
                vals = self.tree.item(item)['values']
                if str(vals[0]) == k:
                    self.tree.delete(item)
            self.tree.insert("", "end", values=(k, v))
            
    def del_mapping(self):
        selected = self.tree.selection()
        for item in selected:
            self.tree.delete(item)
            
    def on_apply(self):
        activator = self.combo_activator.get()
        mappings = {}
        for item in self.tree.get_children():
            vals = self.tree.item(item)['values']
            mappings[str(vals[0])] = str(vals[1])
            
        apply_config(activator, mappings)

if __name__ == "__main__":
    if os.geteuid() != 0:
        # Relanzar como root si no lo es (necesario para keyd)
        # Esto es un truco simple. Si hay GUI sudo (pkexec), mejor.
        # Pero para simplicidad del usuario final:
        # subprocess.call(['sudo', sys.executable] + sys.argv)
        # sys.exit()
        messagebox.showwarning("Permisos", "Se recomienda ejecutar esta aplicación con 'sudo' para poder aplicar los cambios.\nSi no, fallará al guardar.")
        
    app = App()
    app.mainloop()
