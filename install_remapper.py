#!/usr/bin/env python3
import os
import sys
import subprocess
import shutil

# --- Constantes de configuración ---
CONFIG_CONTENT = """[ids]
*

[main]
# La tecla "Fn2" será Alt Izquierdo.
leftalt = layer(nav_layer)

# Definimos la capa 'nav_layer' heredando de 'A' (Alt).
# Para cualquier tecla NO definida aquí, se comportará como Alt + Tecla.
[nav_layer:A]
# Flechas
w = up
a = left
s = down
d = right

# Multimedia
p = playpause
# En distribución US, la tecla física 'Ñ' es 'semicolon' (punto y coma)
semicolon = volumeup
# En distribución US, la tecla a la derecha de la Ñ es 'apostrophe' (comilla simple)
apostrophe = volumedown
"""

def run_command(command, check=True):
    """Ejecuta un comando en la terminal."""
    try:
        print(f"Ejecutando: {command}")
        subprocess.run(command, shell=True, check=check)
    except subprocess.CalledProcessError as e:
        print(f"Error al ejecutar: {e}")
        if check:
            sys.exit(1)

def get_distro():
    """Detecta la distribución de Linux."""
    try:
        with open("/etc/os-release") as f:
            data = {}
            for line in f:
                if "=" in line:
                    key, value = line.strip().split("=", 1)
                    data[key] = value.strip('"')
            return data.get("ID"), data.get("ID_LIKE", "")
    except FileNotFoundError:
        return "unknown", "unknown"

def install_keyd(distro_id, distro_like):
    """Instala keyd dependiendo de la distribución."""
    print(f"Detectada distribución: {distro_id} (Base: {distro_like})")
    
    if shutil.which("keyd"):
        print("keyd ya está instalado.")
        return

    print("Instalando keyd...")
    
    # Arch Linux / Manjaro / CachyOS
    if "arch" in distro_like or distro_id == "arch":
        run_command("sudo pacman -S --noconfirm keyd || yay -S --noconfirm keyd")
    
    # Debian / Ubuntu / Mint
    elif "debian" in distro_like or distro_id in ["debian", "ubuntu", "linuxmint"]:
        print("Instalando dependencias de compilación...")
        run_command("sudo apt update && sudo apt install -y build-essential git")
        
        # Compilar desde fuente (método universal para Debian/Ubuntu)
        if os.path.exists("keyd_repo"):
            shutil.rmtree("keyd_repo")
        run_command("git clone https://github.com/rvaiya/keyd keyd_repo")
        os.chdir("keyd_repo")
        run_command("make && sudo make install")
        os.chdir("..")
        shutil.rmtree("keyd_repo")

    # Fedora
    elif "fedora" in distro_like or distro_id == "fedora":
        run_command("sudo dnf install -y keyd || (sudo dnf install -y make git gcc && git clone https://github.com/rvaiya/keyd keyd_repo && cd keyd_repo && make && sudo make install && cd .. && rm -rf keyd_repo)")
    
    # OpenSUSE
    elif "suse" in distro_like or "opensuse" in distro_id:
        print("Intentando compilar desde fuente para OpenSUSE...")
        run_command("sudo zypper install -y make git gcc")
        if os.path.exists("keyd_repo"):
            shutil.rmtree("keyd_repo")
        run_command("git clone https://github.com/rvaiya/keyd keyd_repo")
        os.chdir("keyd_repo")
        run_command("make && sudo make install")
        os.chdir("..")
        shutil.rmtree("keyd_repo")
        
    else:
        print("Distribución no reconocida automáticamente. Intentando compilar desde fuente...")
        if not shutil.which("git"):
            print("Error: Necesitas instalar 'git' y 'make' manualmente.")
            sys.exit(1)
        
        if os.path.exists("keyd_repo"):
            shutil.rmtree("keyd_repo")
        run_command("git clone https://github.com/rvaiya/keyd keyd_repo")
        os.chdir("keyd_repo")
        run_command("make && sudo make install")
        os.chdir("..")
        shutil.rmtree("keyd_repo")

def configure_keyd():
    """Escribe la configuración de keyd y reinicia el servicio."""
    print("Configurando keyd...")
    config_path = "/etc/keyd/default.conf"
    
    # Crear directorio si no existe (aunque la instalación debería haberlo creado)
    run_command("sudo mkdir -p /etc/keyd", check=False)
    
    # Escribir archivo de configuración
    with open("temp_conf", "w") as f:
        f.write(CONFIG_CONTENT)
    
    run_command(f"sudo mv temp_conf {config_path}")
    print(f"Configuración guardada en {config_path}")
    
    # Habilitar y reiniciar servicio
    print("Habilitando y recargando el servicio keyd...")
    run_command("sudo systemctl enable --now keyd")
    run_command("sudo keyd reload")

def main():
    if os.geteuid() != 0:
        print("Este script necesita ejecutarse con permisos de administrador (sudo), pero intentaremos usar sudo internamente.")
    
    distro_id, distro_like = get_distro()
    install_keyd(distro_id, distro_like)
    configure_keyd()
    print("\n¡Instalación completada exitosamente!")
    print("Tus atajos ahora son:")
    print("  Alt Izq + W/A/S/D -> Flechas")
    print("  Alt Izq + P       -> Play/Pause")
    print("  Alt Izq + Ñ (;)   -> Subir Volumen")
    print("  Alt Izq + ' (')   -> Bajar Volumen")

if __name__ == "__main__":
    main()
