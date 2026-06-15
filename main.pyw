import sys
from ui.main_window import MainWindow
from services.network_service import NetworkService
from tkinter import messagebox

def iniciar_aplicacion():
    # Comprobación de seguridad inicial para requerir privilegios elevados
    if not NetworkService.es_administrador():
        messagebox.showwarning(
            "Permisos de Administrador Requeridos",
            "Esta aplicación necesita modificar configuraciones de red.\n\n"
            "Por favor, ejecútela haciendo clic derecho y seleccionando 'Ejecutar como Administrador'."
        )
        sys.exit(0)

    app = MainWindow()
    app.mainloop()

if __name__ == "__main__":
    iniciar_aplicacion()