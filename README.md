# AutoIP - Administrador de Adaptador de Red de Windows

Una aplicación de escritorio sencilla y profesional para administrar rápidamente la configuración IP del adaptador Ethernet de Windows.

## Características

- **Cambiar a DHCP**: Configura automáticamente el adaptador Ethernet para obtener IP y DNS automáticamente
- **Configurar IP Estática**: Formulario intuitivo para configurar IP estática, máscara de subred y puerta de enlace opcional (con confirmación si se deja vacío)
- **Agregar IP Estática Adicional**: Permite agregar direcciones IP estáticas secundarias al mismo adaptador Ethernet (aparece/disappeare dinámicamente cuando el adaptador tiene IP estática y no está en DHCP)
- **Abrir Adaptadores de Red**: Acceso directo a la ventana clásica de adaptadores de red de Windows
- **Interfaz Moderna y Dinámica**: Construida con CustomTkinter para una apariencia profesional y limpia, con diseño visual mejorado, botones de tamaño consistente y layout que se adapta dinámicamente al estado del adaptador
- **Carga Asíncrona**: La interfaz se muestra instantáneamente al iniciar, mientras la verificación del estado de red se ejecuta en segundo plano para evitar bloqueos
- **Validación de Entradas**: Verifica que las direcciones IP, máscaras y puertas de enlace sean válidas
- **Manejo de Errores**: Mensajes informativos para éxito y fallos
- **Requisitos de Administrador**: Verifica y solicita privilegios de administrador cuando sea necesario
- **Detección Inteligente de Adaptador**: Identifica automáticamente el adaptador Ethernet activo sin depender de nombres específicos de idioma

## Requisitos del Sistema

- Windows 10 o superior
- Python 3.7 o superior
- Privilegios de administrador (requerido para modificar configuraciones de red)

## Instalación

1. **Clonar o descargar este repositorio**
2. **Instalar las dependencias**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Ejecutar la aplicación**:
   - Para producción (sin consola): `pythonw main.pyw`
   - Para depuración (con consola): `python main.pyw`

## Uso

### Cambiar a DHCP

1. Haga clic en el botón "Cambiar a DHCP"
2. La aplicación configurará automáticamente su adaptador Ethernet para obtener IP y DNS automáticamente
3. Aparecerá un mensaje de confirmación si la operación fue exitosa

### Configurar IP Estática

1. Haga clic en el botón "Configurar IP Estática"
2. Complete los campos:
   - **Dirección IP**: Requerida (ej: 192.168.1.100)
   - **Máscara de Subred**: Opcional (por defecto: 255.255.255.0 si se deja vacío)
   - **Puerta de Enlace**: Opcional (ej: 192.168.1.1). Si se deja vacío, se mostrará un cuadro de confirmación antes de aplicar la configuración.
3. Haga clic en "Establecer IP Estática" para aplicar la configuración
4. Haga clic en "Cancelar" para cerrar sin realizar cambios

### Agregar IP Estática Adicional

1. El botón "Agregar IP Estática" aparece automáticamente cuando el adaptador Ethernet tiene una IP estática configurada y no está usando DHCP
2. Haga clic en el botón "Agregar IP Estática" cuando esté visible
3. Complete los campos:
   - **Dirección IP**: Requerida (ej: 192.168.1.100)
   - **Máscara de Subred**: Opcional (por defecto: 255.255.255.0 si se deja vacío)
   - **Puerta de Enlace**: Opcional (ej: 192.168.1.1). Si se deja vacío, se mostrará un cuadro de confirmación antes de aplicar la configuración.
4. Haga clic en "Agregar IP" para aplicar la configuración adicional
5. Haga clic en "Cancelar" para cerrar sin realizar cambios

### Abrir Adaptadores de Red

- Haga clic en el botón "Abrir Adaptadores de Red" para acceder directamente a la ventana de conexiones de red de Windows

## Estructura del Proyecto

```
autoip/
│
├── main.pyw                 # Punto de entrada de la aplicación (modo producción)
├── requirements.txt         # Dependencias del proyecto
├── README.md                # Este archivo
│
├── ui/                      # Componentes de la interfaz de usuario
│   └── main_window.py       # Ventana principal con las 3 opciones (incluye configuración IP estática)
│
├── services/                # Lógica de servicio
│   └── network_service.py   # Servicio para configuración de red (netsh)
│
├── utils/                   # Utilidades y helpers
│   ├── validators.py        # Validación de IP, máscara, gateway
│   └── helpers.py           # Funciones auxiliares (verificación de admin, etc.)
│
└── assets/                  # Recursos (iconos, imágenes) - actualmente vacío
```

## Tecnologías Utilizadas

- **Python 3.7+**: Lenguaje de programación principal
- **CustomTkinter**: Biblioteca para interfaces gráficas modernas
- **netsh**: Utilidad de línea de comandos de Windows para configuración de red
- **subprocess**: Módulo de Python para ejecutar comandos del sistema

## Notas Importantes

1. **Privilegios de Administrador**: Esta aplicación requiere privilegios de administrador para modificar la configuración de red. Si no se ejecuta como administrador, algunas funciones fallarán y se mostrará una advertencia.

2. **Adaptador Ethernet**: La aplicación detecta automáticamente el primer adaptador Ethernet conectado con una dirección IPv4 válida (no loopback). Si tiene múltiples adaptadores, asegúrese de que el correcto esté conectado antes de usar la aplicación.

3. **Configuración de DNS**: Al configurar IP estática, la aplicación automáticamente configura el DNS para obtener automáticamente (DHCP). Esto es una configuración común y segura para la mayoría de los entornos.

4. **Validación**: Todos los campos de entrada son validados para asegurar que sean direcciones IP válidas antes de aplicar cualquier configuración.

5. **Ejecución sin consola**: Para ejecutar la aplicación sin mostrar la consola de Windows, use `pythonw main.pyw`. Esto es especialmente útil al distribuir la aplicación como ejecutable.

## Solución de Problemas

- **"No se encontró un adaptador Ethernet"**: Asegúrese de que su adaptador Ethernet esté conectado y habilitado. La aplicación busca el primer adaptador con una dirección IPv4 válida (excluyendo loopback 127.0.0.1).

- **Errores de permiso**: Ejecute la aplicación como administrador haciendo clic derecho y seleccionando "Ejecutar como administrador".

- **Comandos netsh fallidos**: Verifique que no haya políticas de grupo o software de seguridad que impidan cambios en la configuración de red.

## Generar Ejecutable (Opcional)

Si desea crear un ejecutable independiente de Python, puede utilizar PyInstaller:

1. Instalar PyInstaller: `pip install pyinstaller`
2. Generar ejecutable sin consola: `pyinstaller --onefile --windowed main.pyw`
3. El ejecutable se encontrará en el directorio `dist`

## Licencia

Este proyecto está licenciado bajo la Licencia MIT - vea el archivo [LICENSE](LICENSE) para más detalles.

## Contribuir

Las contribuciones son bienvenidas. Por favor, siéntase libre de enviar un Pull Request.

---

Desarrollado con ❤️ usando Python y CustomTkinter