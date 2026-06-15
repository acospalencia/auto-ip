import customtkinter as ctk
import os
import threading
from tkinter import messagebox
from services.network_service import NetworkService
from utils.validators import Validadores

class VentanaIPEstatica(ctk.CTkToplevel):
    """
    Ventana secundaria para ingresar los parámetros de IP Estática de forma limpia y visible.
    """
    def __init__(self, parent, interfaz_red: str, servicio_red: NetworkService):
        super().__init__(parent)
        self.interfaz_red = interfaz_red
        self.servicio_red = servicio_red

        self.title("Configurar IP Estática")
        # Tamaño adecuado para visualizar todos los campos y botones sin cortes
        self.geometry("450x400")
        self.minsize(450, 400)
        self.resizable(True, True)

        # Hacer la ventana modal
        self.grab_set()
        self.focus_set()

        self.inicializar_componentes()

    def inicializar_componentes(self):
        # Contenedor principal con márgenes internos limpios
        contenedor = ctk.CTkFrame(self)
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        # Etiqueta informativa del adaptador
        lbl_info = ctk.CTkLabel(
            contenedor,
            text=f"Adaptador: {self.interfaz_red}",
            font=ctk.CTkFont(weight="bold", size=13)
        )
        lbl_info.grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky="w")

        # Campo de Dirección IP
        lbl_ip = ctk.CTkLabel(contenedor, text="Dirección IP:")
        lbl_ip.grid(row=1, column=0, padx=5, pady=10, sticky="e")
        self.txt_ip = ctk.CTkEntry(contenedor, width=220, placeholder_text="Ej: 192.168.1.50")
        self.txt_ip.grid(row=1, column=1, padx=5, pady=10, sticky="w")

        # Campo de Máscara de Red
        lbl_mask = ctk.CTkLabel(contenedor, text="Máscara de red:")
        lbl_mask.grid(row=2, column=0, padx=5, pady=10, sticky="e")
        self.txt_mask = ctk.CTkEntry(contenedor, width=220, placeholder_text="Ej: 255.255.255.0")
        self.txt_mask.grid(row=2, column=1, padx=5, pady=10, sticky="w")

        # Campo de Puerta de Enlace (Gateway) - Ahora completamente visible
        lbl_gw = ctk.CTkLabel(contenedor, text="Puerta de enlace:")
        lbl_gw.grid(row=3, column=0, padx=5, pady=10, sticky="e")
        self.txt_gw = ctk.CTkEntry(contenedor, width=220, placeholder_text="Ej: 192.168.1.1")
        self.txt_gw.grid(row=3, column=1, padx=5, pady=10, sticky="w")

        # Contenedor inferior para botones organizados horizontalmente
        btn_contenedor = ctk.CTkFrame(contenedor, fg_color="transparent")
        btn_contenedor.grid(row=4, column=0, columnspan=2, pady=(20, 0), sticky="ew")

        btn_cancelar = ctk.CTkButton(btn_contenedor, text="Cancelar", fg_color="#E74C3C", hover_color="#C0392B", width=120, command=self.destroy)
        btn_cancelar.pack(side="left", padx=15, expand=True)

        btn_confirmar = ctk.CTkButton(btn_contenedor, text="Confirmar", fg_color="#2ECC71", hover_color="#27AE60", width=120, command=self.procesar_configuracion)
        btn_confirmar.pack(side="right", padx=15, expand=True)

    def procesar_configuracion(self):
        ip = self.txt_ip.get().strip()
        mascara = self.txt_mask.get().strip()
        gateway = self.txt_gw.get().strip()

        # Si la máscara está vacía, asignar valor por defecto 255.255.255.0
        if not mascara:
            mascara = "255.255.255.0"
            self.txt_mask.delete(0, "end")
            self.txt_mask.insert(0, mascara)

        # Validaciones de formato IP robustas utilizando el módulo auxiliar
        if not Validadores.validar_ip(ip):
            messagebox.showerror("Error de validación", "La dirección IP ingresada no es válida.")
            return
        if not Validadores.validar_ip(mascara):
            messagebox.showerror("Error de validación", "La máscara de red ingresada no es válida.")
            return
        # Validar gateway solo si no está vacío
        if gateway and not Validadores.validar_ip(gateway):
            messagebox.showerror("Error de validación", "La puerta de enlace ingresada no es válida.")
            return

        # Si el gateway está vacío, pedir confirmación
        if not gateway:
            resultado = messagebox.askyesno(
                "Gateway vacío",
                "El gateway está vacío. ¿Desea continuar sin gateway?",
                icon='question'
            )
            if not resultado:  # Usuario dijo no
                return

        # Aplicar cambios a través del servicio de red
        exito, msg = self.servicio_red.cambiar_a_estatica(self.interfaz_red, ip, mascara, gateway)
        if exito:
            messagebox.showinfo("Éxito", msg)
            self.destroy()
        else:
            messagebox.showerror("Error de red", msg)


class VentanaAgregarIP(ctk.CTkToplevel):
    """
    Ventana secundaria para agregar una IP estática adicional al adaptador Ethernet.
    """
    def __init__(self, parent, interfaz_red: str, servicio_red: NetworkService):
        super().__init__(parent)
        self.interfaz_red = interfaz_red
        self.servicio_red = servicio_red

        self.title("Agregar IP Estática Adicional")
        # Tamaño adecuado para visualizar todos los campos y botones sin cortes
        self.geometry("450x400")
        self.minsize(450, 400)
        self.resizable(True, True)

        # Hacer la ventana modal
        self.grab_set()
        self.focus_set()

        self.inicializar_componentes()

    def inicializar_componentes(self):
        # Contenedor principal con márgenes internos limpios
        contenedor = ctk.CTkFrame(self)
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        # Etiqueta informativa del adaptador
        lbl_info = ctk.CTkLabel(
            contenedor,
            text=f"Adaptador: {self.interfaz_red}",
            font=ctk.CTkFont(weight="bold", size=13)
        )
        lbl_info.grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky="w")

        # Campo de Dirección IP
        lbl_ip = ctk.CTkLabel(contenedor, text="Dirección IP:")
        lbl_ip.grid(row=1, column=0, padx=5, pady=10, sticky="e")
        self.txt_ip = ctk.CTkEntry(contenedor, width=220, placeholder_text="Ej: 192.168.1.100")
        self.txt_ip.grid(row=1, column=1, padx=5, pady=10, sticky="w")

        # Campo de Máscara de Red
        lbl_mask = ctk.CTkLabel(contenedor, text="Máscara de red:")
        lbl_mask.grid(row=2, column=0, padx=5, pady=10, sticky="e")
        self.txt_mask = ctk.CTkEntry(contenedor, width=220, placeholder_text="Ej: 255.255.255.0")
        self.txt_mask.grid(row=2, column=1, padx=5, pady=10, sticky="w")

        # Campo de Puerta de Enlace (Gateway) - Ahora completamente visible
        lbl_gw = ctk.CTkLabel(contenedor, text="Puerta de enlace:")
        lbl_gw.grid(row=3, column=0, padx=5, pady=10, sticky="e")
        self.txt_gw = ctk.CTkEntry(contenedor, width=220, placeholder_text="Ej: 192.168.1.1")
        self.txt_gw.grid(row=3, column=1, padx=5, pady=10, sticky="w")

        # Contenedor inferior para botones organizados horizontalmente
        btn_contenedor = ctk.CTkFrame(contenedor, fg_color="transparent")
        btn_contenedor.grid(row=4, column=0, columnspan=2, pady=(20, 0), sticky="ew")

        btn_cancelar = ctk.CTkButton(btn_contenedor, text="Cancelar", fg_color="#E74C3C", hover_color="#C0392B", width=120, command=self.destroy)
        btn_cancelar.pack(side="left", padx=15, expand=True)

        btn_confirmar = ctk.CTkButton(btn_contenedor, text="Agregar IP", fg_color="#2ECC71", hover_color="#27AE60", width=120, command=self.procesar_configuracion)
        btn_confirmar.pack(side="right", padx=15, expand=True)

    def procesar_configuracion(self):
        ip = self.txt_ip.get().strip()
        mascara = self.txt_mask.get().strip()
        gateway = self.txt_gw.get().strip()

        # Si la máscara está vacía, asignar valor por defecto 255.255.255.0
        if not mascara:
            mascara = "255.255.255.0"
            self.txt_mask.delete(0, "end")
            self.txt_mask.insert(0, mascara)

        # Validaciones de formato IP robustas utilizando el módulo auxiliar
        if not Validadores.validar_ip(ip):
            messagebox.showerror("Error de validación", "La dirección IP ingresada no es válida.")
            return
        if not Validadores.validar_ip(mascara):
            messagebox.showerror("Error de validación", "La máscara de red ingresada no es válida.")
            return
        # Validar gateway solo si no está vacío
        if gateway and not Validadores.validar_ip(gateway):
            messagebox.showerror("Error de validación", "La puerta de enlace ingresada no es válida.")
            return

        # Si el gateway está vacío, pedir confirmación
        if not gateway:
            resultado = messagebox.askyesno(
                "Gateway vacío",
                "El gateway está vacío. ¿Desea continuar sin gateway?",
                icon='question'
            )
            if not resultado:  # Usuario dijo no
                return

        # Aplicar cambios a través del servicio de red
        exito, msg = self.servicio_red.agregar_ip_estatica(self.interfaz_red, ip, mascara, gateway)
        if exito:
            messagebox.showinfo("Éxito", msg)
            self.destroy()
        else:
            messagebox.showerror("Error de red", msg)


class MainWindow(ctk.CTk):
    """
    Ventana principal de la aplicación AutoIP.
    """
    def __init__(self):
        super().__init__()
        self.servicio_red = NetworkService()
        self.marco_botones = None   # Frame to hold the dynamic buttons

        self.title("AutoIP Professional - Administrador de Red")
        self.geometry("500x370")
        self.minsize(500, 370)

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.inicializar_interfaz()
        # Start asynchronous update of buttons to avoid blocking UI
        self.after(100, self.iniciar_actualizacion_async)

    def inicializar_interfaz(self):
        # Contenedor principal
        self.marco_principal = ctk.CTkFrame(self)
        self.marco_principal.pack(fill="both", expand=True, padx=20, pady=20)

        lbl_titulo = ctk.CTkLabel(self.marco_principal, text="Administración del Adaptador Ethernet", font=ctk.CTkFont(size=16, weight="bold"))
        lbl_titulo.pack(pady=(20, 30))

        # Marco exclusivo para los botones de acción (se actualizará dinámicamente)
        self.marco_botones = ctk.CTkFrame(self.marco_principal, fg_color="transparent")
        self.marco_botones.pack(fill="x", pady=10, padx=10)

        # Nota: Los botones se poblarán de forma asíncrona para evitar bloquear la UI

    def obtener_estado_adaptador(self):
        """Obtiene el estado actual del adaptador Ethernet (nombre, DHCP, IPs estáticas)."""
        try:
            adaptador = self.servicio_red.obtener_adaptador_ethernet_activo()
            if not adaptador:
                return None, False, []
            esta_en_dhcp = self.servicio_red.esta_en_dhcp(adaptador)
            ips_estaticas = self.servicio_red.obtener_ips_estaticas(adaptador)
            return adaptador, esta_en_dhcp, ips_estaticas
        except Exception as e:
            print(f"Error al obtener estado del adaptador: {e}")
            return None, False, []

    def actualizar_botones_por_estado(self, adaptador, esta_en_dhcp, ips_estaticas):
        """Reconstruye los botones de acción basado en el estado del adaptador."""
        # Limpiar el marco de botones
        for widget in self.marco_botones.winfo_children():
            widget.destroy()

        # Configuración común para todos los botones
        button_width = 250
        button_height = 40
        button_font = ctk.CTkFont(size=12)

        # Botón para cambiar a DHCP
        btn_dhcp = ctk.CTkButton(
            self.marco_botones,
            text="Cambiar a DHCP (Automático)",
            width=button_width,
            height=button_height,
            font=button_font,
            command=self.ejecutar_dhcp
        )
        btn_dhcp.pack(pady=8, padx=5, fill="x")

        # Botón para configurar IP estática
        btn_estatica = ctk.CTkButton(
            self.marco_botones,
            text="Configurar IP Estática",
            width=button_width,
            height=button_height,
            font=button_font,
            fg_color="#34495E",
            hover_color="#2C3E50",
            command=self.abrir_ventana_estatica
        )
        btn_estatica.pack(pady=8, padx=5, fill="x")

        # Botón para abrir adaptadores de red
        btn_adaptadores = ctk.CTkButton(
            self.marco_botones,
            text="Abrir Adaptadores de Red",
            width=button_width,
            height=button_height,
            font=button_font,
            fg_color="#2E86C1",
            hover_color="#1B4F72",
            command=self.abrir_adaptadores
        )
        btn_adaptadores.pack(pady=8, padx=5, fill="x")

        # Botón para agregar IP estática (condicional)
        if not esta_en_dhcp and ips_estaticas:
            btn_agregar_ip = ctk.CTkButton(
                self.marco_botones,
                text="Agregar otra IP Estática",
                width=button_width,
                height=button_height,
                font=button_font,
                fg_color="#8E44AD",
                hover_color="#6C3483",
                command=self.abrir_ventana_agregar_ip
            )
            btn_agregar_ip.pack(pady=8, padx=5, fill="x")

    def iniciar_actualizacion_async(self):
        """Inicia la actualización asíncrona del estado de los botones."""
        hilo = threading.Thread(target=self.actualizar_estado_botones_hilo, daemon=True)
        hilo.start()

    def actualizar_estado_botones_hilo(self):
        """Ejecuta la obtención del estado en un hilo y luego actualiza la UI en el hilo principal."""
        adaptador, esta_en_dhcp, ips_estaticas = self.obtener_estado_adaptador()
        # Programar la actualización de la UI en el hilo principal
        self.after(0, self.actualizar_botones_por_estado, adaptador, esta_en_dhcp, ips_estaticas)






    def abrir_ventana_agregar_ip(self):
        """Abre la ventana para agregar una IP estática adicional."""
        adaptador = self.servicio_red.obtener_adaptador_ethernet_activo()
        if not adaptador:
            messagebox.showerror("Error", "No se encontró ningún adaptador Ethernet físico activo en el sistema.")
            return

        # Lanzar la ventana para agregar IP adicional
        ventana_agregar_ip = VentanaAgregarIP(self, adaptador, self.servicio_red)
        # Esperar a que la ventana se cierre antes de actualizar el estado
        self.wait_window(ventana_agregar_ip)
        # Actualizar el estado de los botones después de cerrar la ventana (asíncrono)
        self.iniciar_actualizacion_async()

    def ejecutar_dhcp(self):
        # Detectar de manera dinámica el adaptador activo real del sistema operativo
        adaptador = self.servicio_red.obtener_adaptador_ethernet_activo()
        if not adaptador:
            messagebox.showerror("Error", "No se encontró ningún adaptador Ethernet físico activo en el sistema.")
            return

        exito, msg = self.servicio_red.cambiar_a_dhcp(adaptador)
        if exito:
            messagebox.showinfo("Operación Completada", msg)
        else:
            messagebox.showerror("Error", msg)
        # Actualizar el estado de los botones después de cambiar a DHCP (asíncrono)
        self.iniciar_actualizacion_async()

    def abrir_ventana_estatica(self):
        adaptador = self.servicio_red.obtener_adaptador_ethernet_activo()
        if not adaptador:
            messagebox.showerror("Error", "No se encontró ningún adaptador Ethernet físico activo en el sistema.")
            return

        # Lanzar la ventana secundaria corregida
        ventana_estatica = VentanaIPEstatica(self, adaptador, self.servicio_red)
        # Esperar a que la ventana se cierre antes de actualizar el estado
        self.wait_window(ventana_estatica)
        # Actualizar el estado de los botones después de cerrar la ventana (asíncrono)
        self.iniciar_actualizacion_async()

    def abrir_adaptadores(self):
        """Abre la ventana de conexiones de red de Windows (ncpa.cpl)."""
        try:
            os.startfile("ncpa.cpl")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la ventana de adaptadores de red: {str(e)}")