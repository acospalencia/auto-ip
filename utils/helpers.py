"""
Utilidades auxiliares para la aplicación AutoIP.
"""

import ctypes
import sys
import logging
import re
from typing import Optional


def is_admin() -> bool:
    """
    Verifica si el proceso actual se está ejecutando con privilegios de administrador.

    Returns:
        True si se está ejecutando como administrador, False en caso contrario
    """
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def run_as_admin() -> bool:
    """
    Intenta reiniciar el script actual con privilegios de administrador.

    Returns:
        True si se inició el reinicio, False en caso contrario
    """
    if is_admin():
        return True

    try:
        # Obtener la ruta del script actual
        script = sys.executable
        params = ' '.join([f'"{arg}"' for arg in sys.argv])

        # Ejecutar con el verbo "runas"
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            script,
            params,
            None,
            1
        )
        return True
    except Exception as e:
        logging.error(f"Error al intentar reiniciar como administrador: {str(e)}")
        return False


def get_ethernet_adapter_name() -> Optional[str]:
    """
    Obtiene el nombre del adaptador Ethernet activo.
    Busca el primer adaptador que tenga una dirección IPv4 válida (no loopback ni APIPA).

    Returns:
        Nombre del adaptador como cadena o None si no se encuentra
    """
    try:
        import subprocess
        # Obtener configuración de direcciones IPv4
        result = subprocess.run(
            ["netsh", "interface", "ipv4", "show", "addresses"],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            output = result.stdout
            # Dividir en bloques por "Configuration for interface"
            blocks = re.split(r'Configuration for interface "', output)
            # El primer elemento es el encabezado, lo ignoramos
            for block in blocks[1:]:
                # Extraer el nombre de la interfaz (entre comillas)
                match = re.search(r'^([^"]+)"', block)
                if not match:
                    continue
                iface_name = match.group(1).strip()

                # Buscar la dirección IP en el bloque
                ip_match = re.search(r"IP Address:\s*([\d\.]+)", block)
                if ip_match:
                    ip = ip_match.group(1)
                    # Ignorar loopback
                    if ip == "127.0.0.1":
                        continue
                    # Ignorar direcciones APIPA (169.254.x.x) si hay otras opciones
                    if ip.startswith("169.254."):
                        # Guardar como opción de último recurso
                        continue
                    # Si llegamos aquí, tenemos una IP válida
                    return iface_name
                # Si no hay IP pero el adaptador está conectado, podríamos considerarlo
                # Pero para configurar IP necesitamos una IP, así que lo saltamos

            # Si no encontramos una IP válida, intentamos con cualquier adaptador que tenga IP (incluso APIPA)
            for block in blocks[1:]:
                match = re.search(r'^([^"]+)"', block)
                if not match:
                    continue
                iface_name = match.group(1).strip()
                ip_match = re.search(r"IP Address:\s*([\d\.]+)", block)
                if ip_match:
                    ip = ip_match.group(1)
                    if ip == "127.0.0.1":
                        continue
                    # Aceptamos cualquier otra IP (incluyendo APIPA)
                    return iface_name
        return None
    except Exception:
        return None


def get_current_adapter_info() -> dict:
    """
    Obtiene la información actual del adaptador Ethernet.

    Returns:
        Diccionario con la información del adaptador
    """
    try:
        import subprocess
        import re

        adapter_name = get_ethernet_adapter_name()
        if not adapter_name:
            return {"error": "No se encontró un adaptador Ethernet"}

        info = {"nombre_adaptador": adapter_name}

        # Obtener configuración IP
        result = subprocess.run(
            ["netsh", "interfaz", "ip", "mostrar", "dirección", f"name=\"{adapter_name}\""],
            captura_salida=True,
            texto=True,
            tiempo_espera=10
        )

        if result.returncode == 0:
            salida = result.stdout
            # Dirección IP
            coincidencia_ip = re.search(r"Dirección IP:\s*([\d\.]+)", salida)
            if coincidencia_ip:
                info["dirección_ip"] = coincidencia_ip.group(1)
            else:
                info["dirección_ip"] = "Sin IP asignada"

            # Máscara de subred
            coincidencia_mascara = re.search(r"Máscara de subred:\s*([\d\.]+)", salida)
            if coincidencia_mascara:
                info["máscara_subred"] = coincidencia_mascara.group(1)
            else:
                info["máscara_subred"] = "N/A"

            # Puerta de enlace predeterminada
            coincidencia_puerta = re.search(r"Puerta de enlace predeterminada:\s*([\d\.]+)", salida)
            if coincidencia_puerta:
                info["puerta_enlace_predeterminada"] = coincidencia_puerta.group(1)
            else:
                info["puerta_enlace_predeterminada"] = "Ninguna"

            # Estado DHCP
            coincidencia_dhcp = re.search(r"DHCP habilitado:\s*(Sí|No)", salida)
            if coincidencia_dhcp:
                info["dhcp_habilitado"] = coincidencia_dhcp.group(1) == "Sí"
            else:
                info["dhcp_habilitado"] = False

        # Obtener configuración DNS
        resultado_dns = subprocess.run(
            ["netsh", "interfaz", "ip", "mostrar", "dns", f"name=\"{adapter_name}\""],
            captura_salida=True,
            texto=True,
            tiempo_espera=10
        )

        if resultado_dns.returncode == 0:
            salida_dns = resultado_dns.stdout
            # Servidores DNS configurados estáticamente
            coincidencias_dns = re.findall(r"Servidores DNS configurados estáticamente:\s*([\d\.]+)", salida_dns)
            if coincidencias_dns:
                info["servidores_dns"] = coincidencias_dns
            else:
                # Verificar si usa DHCP
                if "DHCP habilitado: Sí" in salida_dns:
                    info["servidores_dns"] = "DHCP"
                else:
                    info["servidores_dns"] = []

        return info
    except Exception as e:
        logging.error(f"Error al obtener información del adaptador: {str(e)}")
        return {"error": str(e)}


# Para pruebas
if __name__ == "__main__":
    print(f"¿Es administrador: {is_admin()}")
    print(f"Nombre del adaptador: {get_ethernet_adapter_name()}")
    print(f"Información del adaptador: {get_current_adapter_info()}")