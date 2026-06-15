import re

class Validadores:
    """
    Clase utilitaria estática para validación de datos de red.
    """
    @staticmethod
    def validar_ip(direccion_ip: str) -> bool:
        """
        Valida que una cadena cumpla estrictamente con el formato IPv4 estándar (0.0.0.0 a 255.255.255.255).
        """
        patron = r"^([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3})$"
        match = re.match(patron, direccion_ip)
        if not match:
            return False
            
        # Comprobar que cada octeto se encuentre en el rango correcto
        for octeto in match.groups():
            if int(octeto) > 255:
                return False
        return True