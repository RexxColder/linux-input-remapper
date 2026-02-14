#!/bin/bash

# ==============================================================================
# SETUP: Linux Input Remapper Ultimate
# Autodetección de Distro e Instalación de Dependencias
# ==============================================================================

set -e

echo "--- Iniciando Instalación de Linux Input Remapper ---"

# 1. Detectar Distribución
if [ -f /etc/os-release ]; then
    . /etc/os-release
    DISTRO_ID=$ID
    DISTRO_LIKE=$ID_LIKE
else
    echo "Error: No se puede detectar la distribución."
    exit 1
fi

echo "Detectada: $DISTRO_ID (Base: $DISTRO_LIKE)"

# 2. Instalar keyd si no existe
if ! command -v keyd &> /dev/null; then
    echo "Instalando dependencia: keyd..."
    
    if [[ "$DISTRO_ID" == "arch" || "$DISTRO_ID" == "cachyos" || "$DISTRO_LIKE" == *"arch"* ]]; then
        sudo pacman -S --noconfirm keyd
    elif [[ "$DISTRO_ID" == "ubuntu" || "$DISTRO_ID" == "debian" || "$DISTRO_LIKE" == *"debian"* ]]; then
        sudo apt update && sudo apt install -y build-essential git
        git clone https://github.com/rvaiya/keyd /tmp/keyd
        cd /tmp/keyd && make && sudo make install && cd -
    elif [[ "$DISTRO_ID" == "fedora" || "$DISTRO_LIKE" == *"fedora"* ]]; then
        sudo dnf install -y keyd
    else
        echo "Distro desconocida. Intentando compilación manual..."
        sudo apt install -y make git gcc 2>/dev/null || sudo pacman -S --noconfirm make git gcc 2>/dev/null || sudo dnf install -y make git gcc 2>/dev/null
        git clone https://github.com/rvaiya/keyd /tmp/keyd
        cd /tmp/keyd && make && sudo make install && cd -
    fi
    
    # Habilitar servicio
    sudo systemctl enable --now keyd
else
    echo "OK: keyd ya está instalado."
fi

# 3. Instalar la aplicación
APP_NAME="LinuxRemapperUltimate"
INSTALL_DIR="/usr/local/bin"

if [ -f "./dist/$APP_NAME" ]; then
    echo "Instalando ejecutable en $INSTALL_DIR..."
    sudo cp "./dist/$APP_NAME" "$INSTALL_DIR/$APP_NAME"
    sudo chmod +x "$INSTALL_DIR/$APP_NAME"
    echo "--- Instalación completada ---"
    echo "Ahora puedes ejecutar la app escribiendo: sudo $APP_NAME"
else
    echo "Error: No se encuentra el archivo ./dist/$APP_NAME. Asegúrate de estar en la raíz del proyecto."
    exit 1
fi
