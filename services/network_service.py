import subprocess
import re
import sys
import ctypes
from utils.validators import Validadores

class NetworkService:
    """
    Servicio encargado de la lógica de red del sistema.
    Permite detectar adaptadores físicos de manera agnóstica al idioma de Windows
    y configurar direccionamiento dinámico (DHCP) o estático.
    """

    @staticmethod
    def es_administrador() -> bool:
        """Verifica si el script se está ejecutando con privilegios de Administrador."""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            return False

    def obtener_adaptador_ethernet_activo(self) -> str:
        """
        Detecta dinámicamente el nombre del adaptador de red cableado (Ethernet) principal.
        Utiliza PowerShell para filtrar por propiedades físicas y evitar depender
        de traducciones de idioma ("Ethernet" vs "Conexión de área local").
        """
        try:
            # Primer intento: obtener adaptadores con tipo de medio físico Ethernet (valor 14)
            comando = (
                "powershell -NoProfile -ExecutionPolicy Bypass -Command "
                "\"Get-NetAdapter | Where-Object { $_.PhysicalMediaType -eq 14 } "
                "| Select-Object -ExpandProperty Name\""
            )

            resultado = subprocess.run(comando, capture_output=True, text=True, shell=True, check=True)
            lineas = [linea.strip() for linea in resultado.stdout.splitlines() if linea.strip()]

            if lineas:
                # Retorna el primer adaptador Ethernet físico encontrado
                return lineas[0]

            # Segundo intento: adaptadores activos que no sean virtuales, VPN, loopback, Bluetooth o WiFi
            comando_secundario = (
                "powershell -NoProfile -ExecutionPolicy Bypass -Command "
                "\"Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and "
                "$_.InterfaceDescription -notmatch 'Virtual|VPN|Loopback|Pseudo|Bluetooth|WiFi|Wireless' } "
                "| Select-Object -ExpandProperty Name\""
            )
            resultado_sec = subprocess.run(comando_secundario, capture_output=True, text=True, shell=True, check=True)
            lineas_sec = [linea.strip() for linea in resultado_sec.stdout.splitlines() if linea.strip()]

            if lineas_sec:
                return lineas_sec[0]

            # Tercer intento: obtener cualquier adaptador Ethernet por nombre común (no dependiente de idioma)
            # Buscamos nombres que contengan "Ethernet" o "eth" pero excluimos virtuales
            comando_terciario = (
                "powershell -NoProfile -ExecutionPolicy Bypass -Command "
                "\"Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and "
                "($_.Name -like '*Ethernet*' -or $_.Name -like '*eth*') -and "
                "$_.InterfaceDescription -notmatch 'Virtual|VPN|Loopback|Pseudo|Bluetooth|WiFi|Wireless' } "
                "| Select-Object -ExpandProperty Name\""
            )
            resultado_ter = subprocess.run(comando_terciario, capture_output=True, text=True, shell=True, check=True)
            lineas_ter = [linea.strip() for linea in resultado_ter.stdout.splitlines() if linea.strip()]

            if lineas_ter:
                return lineas_ter[0]

            raise Exception("No se detectó ningún adaptador de red físico activo.")

        except Exception as e:
            print(f"Error al detectar adaptador: {e}")
            return ""

    def cambiar_a_dhcp(self, interface_name: str) -> tuple[bool, str]:
        """
        Configura el adaptador especificado para obtener dirección IP y DNS automáticamente vía DHCP.
        """
        if not self.es_administrador():
            return False, "Se requieren permisos de administrador para cambiar la configuración de red."

        try:
            # 1. Configurar IP y Máscara de red por DHCP
            cmd_ip = f'netsh interface ip set address name="{interface_name}" source=dhcp'
            res_ip = subprocess.run(cmd_ip, capture_output=True, text=True, shell=True)

            # 2. Configurar DNS por DHCP
            cmd_dns = f'netsh interface ip set dns name="{interface_name}" source=dhcp'
            res_dns = subprocess.run(cmd_dns, capture_output=True, text=True, shell=True)

            if res_ip.returncode == 0 and res_dns.returncode == 0:
                return True, f"Se ha cambiado exitosamente '{interface_name}' a DHCP (IP y DNS Automáticos)."
            else:
                error_msg = res_ip.stderr or res_dns.stderr or "Error desconocido en netsh."
                return False, f"Error al configurar DHCP: {error_msg.strip()}"

        except Exception as e:
            return False, f"Excepción al cambiar a DHCP: {str(e)}"

    def cambiar_a_estatica(self, interface_name: str, ip: str, mascara: str, gateway: str) -> tuple[bool, str]:
        """
        Configura el adaptador especificado con una dirección IP estática, máscara y puerta de enlace.
        Si la puerta de enlace está vacía, se configura IP estática sin puerta de enlace.
        """
        if not self.es_administrador():
            return False, "Se requieren permisos de administrador."

        try:
            if gateway:
                # Se especifica gateway: incluir gateway y métrica por defecto (1)
                cmd = f'netsh interface ip set address name="{interface_name}" static {ip} {mascara} {gateway} 1'
            else:
                # No se especifica gateway: solo IP y máscara
                cmd = f'netsh interface ip set address name="{interface_name}" static {ip} {mascara}'
            resultado = subprocess.run(cmd, capture_output=True, text=True, shell=True)

            if resultado.returncode == 0:
                if gateway:
                    return True, f"IP Estática configurada correctamente en '{interface_name}' con gateway {gateway}."
                else:
                    return True, f"IP Estática configurada correctamente en '{interface_name}' sin gateway."
            else:
                return False, f"Error de configuración: {resultado.stderr.strip()}"
        except Exception as e:
            return False, f"Excepción al cambiar a IP Estática: {str(e)}"

    def esta_en_dhcp(self, interface_name: str) -> bool:
        """
        Verifica si el adaptador especificado tiene al menos una dirección IPv4 obtenida mediante DHCP.
        """
        if not interface_name:
            return False
        try:
            # Usamos un enfoque más robusto para obtener información de DHCP
            comando = (
                f'powershell -NoProfile -ExecutionPolicy Bypass -Command '
                f'"Get-NetIPConfiguration -InterfaceAlias \\"{interface_name}\\" | '
                f'Select-Object -ExpandProperty IPv4Address | Where-Object {{$_.PrefixOrigin -eq \\"Dhcp\\"}}'
            )
            resultado = subprocess.run(comando, capture_output=True, text=True, shell=True)
            # Si hay salida, significa que hay al menos una IP con origen DHCP
            return bool(resultado.stdout.strip())
        except Exception as e:
            print(f"Error al verificar DHCP para {interface_name}: {e}")
            return False

    def obtener_ips_estaticas(self, interface_name: str) -> list[str]:
        """
        Obtiene las direcciones IPv4 estáticas (no DHCP) configuradas en el adaptador especificado.
        """
        if not interface_name:
            return []
        try:
            comando = (
                f'powershell -NoProfile -ExecutionPolicy Bypass -Command '
                f'"Get-NetIPConfiguration -InterfaceAlias \\"{interface_name}\\" | '
                f'Select-Object -ExpandProperty IPv4Address | Where-Object {{$_.PrefixOrigin -ne \\"Dhcp\\"}} | '
                f'Select-Object -ExpandProperty IPAddress'
            )
            resultado = subprocess.run(comando, capture_output=True, text=True, shell=True)
            ips = [linea.strip() for linea in resultado.stdout.splitlines() if linea.strip()]
            return ips
        except Exception as e:
            print(f"Error al obtener IPs estáticas para {interface_name}: {e}")
            return []

    def agregar_ip_estatica(self, interface_name: str, ip: str, mascara: str, gateway: str) -> tuple[bool, str]:
        """
        Agrega una dirección IP estática adicional al adaptador especificado.
        Si la puerta de enlace está vacía, se agrega IP sin puerta de enlace.
        """
        if not self.es_administrador():
            return False, "Se requieren permisos de administrador."

        try:
            # Validaciones
            if not Validadores.validar_ip(ip):
                return False, "La dirección IP ingresada no es válida."
            if not mascara:
                mascara = "255.255.255.0"
            if not Validadores.validar_ip(mascara):
                return False, "La máscara de red ingresada no es válida."
            if gateway and not Validadores.validar_ip(gateway):
                return False, "La puerta de enlace ingresada no es válida."

            # Construir comando netsh para agregar dirección IP
            if gateway:
                cmd = f'netsh interface ip add address name="{interface_name}" address={ip} mask={mascara} gateway={gateway} gwmetric=1'
            else:
                cmd = f'netsh interface ip add address name="{interface_name}" address={ip} mask={mascara}'

            resultado = subprocess.run(cmd, capture_output=True, text=True, shell=True)

            if resultado.returncode == 0:
                if gateway:
                    return True, f"IP adicional {ip} configurada correctamente en '{interface_name}' con gateway {gateway}."
                else:
                    return True, f"IP adicional {ip} configurada correctamente en '{interface_name}' sin gateway."
            else:
                return False, f"Error de configuración: {resultado.stderr.strip()}"
        except Exception as e:
            return False, f"Excepción al agregar IP adicional: {str(e)}"