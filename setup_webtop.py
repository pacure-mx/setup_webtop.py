import os
import subprocess
import json

def run_command(cmd, sudo=False):
    """Ejecuta un comando en la terminal y muestra su salida."""
    if sudo and os.geteuid() != 0:
        cmd = f"sudo {cmd}"
    print(f"▶️ Ejecutando: {cmd}")
    result = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    if result.returncode != 0:
        print(f"❌ Error: {result.stderr.strip()}")
    else:
        if result.stdout.strip():
            print(result.stdout.strip())
        print("✅ OK")
    return result.returncode == 0

def main():
    print("=== 🔧 Paso 1: Verificar espacio disponible ===")
    run_command("df -h")

    print("\n=== 📁 Paso 2: Crear directorio para Docker ===")
    run_command("mkdir -p /tmp/docker-data", sudo=True)

    print("\n=== ⚙️ Paso 3: Configurar Docker ===")
    daemon_config = {
        "data-root": "/tmp/docker-data",
        "log-driver": "json-file",
        "log-opts": {
            "max-size": "10m",
            "max-file": "3"
        }
    }
    
    config_str = json.dumps(daemon_config, indent=2)
    write_cmd = f"echo '{config_str}' | sudo tee /etc/docker/daemon.json > /dev/null"
    run_command(write_cmd)

    print("\n=== 🔄 Paso 4: Reiniciar servicios de Docker ===")
    run_command("systemctl restart docker", sudo=True)
    run_command("systemctl status docker --no-pager", sudo=True)

    print("\n=== 🧱 Paso 5: Crear archivo linux-desktop.yml (Con permisos multimedia y de red) ===")
    yaml_content = """version: '3.8'
services:
  linux-desktop:
    image: linuxserver/webtop:ubuntu-kde
    container_name: linux-desktop
    environment:
      - PUID=1000
      - PGID=1000
      - TZ=America/Santo_Domingo
      - KEYBOARD=en-us-qwerty
      - WEBPAGE_TITLE=Ubuntu KDE
      - RESOLUTION=1920x1080
      - SUDO_PASSWORD=123456
      - NOVNC_ENABLE=true
      - VNC_PASSWORD=vnc123456
    ports:
      - "3000:3000"
      - "5900:5900"
    volumes:
      - linux-data:/config
      - /dev/shm:/dev/shm
    cap_add:
      - SYS_ADMIN
    devices:
      - /dev/fuse
      - /dev/snd:/dev/snd
      - /dev/dri:/dev/dri
    security_opt:
      - seccomp:unconfined
    deploy:
      resources:
        limits:
          cpus: '4.0'
          memory: 16G
    restart: unless-stopped
volumes:
  linux-data:
"""
    try:
        with open("linux-desktop.yml", "w") as f:
            f.write(yaml_content)
        print("✅ Archivo 'linux-desktop.yml' creado con soporte multimedia y de dispositivos.")
    except Exception as e:
        print(f"❌ Error al crear el archivo YAML: {e}")
        return

    print("\n=== 🚀 Paso 6: Ejecutar el sistema ===")
    res = subprocess.run("docker compose version", shell=True, capture_output=True)
    compose_cmd = "docker compose" if res.returncode == 0 else "docker-compose"
    
    run_command(f"{compose_cmd} -f linux-desktop.yml up -d")

    print("\n=== 📊 Verificación del estado del contenedor ===")
    run_command("docker ps")
    print("\n✨ ¡Configuración completa! Ya puedes acceder al entorno con soporte para apps, audio y vídeos.")

if __name__ == "__main__":
    main()
