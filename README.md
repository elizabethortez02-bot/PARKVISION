# PARKVISION

![Logo de PARKVISION](static/PARKVISION_LOGO.jpg)

> **PARKVISION UNIVERSITY** — *Sistema inteligente de detección y monitoreo de estacionamientos*

## Descripción del proyecto

**PARKVISION UNIVERSITY** es un sistema web académico desarrollado en Python con **Flask** y **SQLite** para el monitoreo de disponibilidad y la gestión operativa de estacionamientos de seis espacios (`P01` a `P06`)[cite: 10, 11].

En este segundo avance, el sistema integra captura y procesamiento de imágenes con **OpenCV**, modo de demostración con maqueta (`calibracion_maqueta/`), autenticación institucional, credenciales digitales con QR, portal del conductor (`/`) con mapa interactivo y sugerencia de destino, reservaciones con temporizador, fila virtual con oferta y aceptación de cupos, panel administrativo (`/admin`), pantalla pública (`/entrada`), analítica, historial, exportación a CSV y alertas mediante **Smart Assistant**[cite: 10, 11, 12].

## Integrantes del equipo

| Nombre completo | Carnet |
|---|---|
| Xiomara Elizabeth Alfaro Ortez | SMSS050625 |
| Oscar Alberto Benavides Zelaya | SMSS059925 |
| Alejandro Rafael Estrada Márquez | SMSS054625 |
| Erick Abel León Amaya | SMSS060325 |
| María Fernanda Orellana Argueta | SMSS061825 |
| Carlos David Quinteros Iraheta | SMSS078225 |

## Librerías y versiones

Entorno probado con **Python 3.14.6** y entorno virtual `.venv`:

| Componente / Librería | Versión | Uso en el proyecto |
| :--- | :--- | :--- |
| Python | 3.14.6 | Lenguaje base y entorno de ejecución (`.venv`) |
| Flask | 3.1.3 | Servidor web y rutas (`/`, `/admin`, `/entrada`, `/api/estado`) |
| Werkzeug | 3.1.9 | Utilidades WSGI y manejo de peticiones/sesiones de Flask |
| Jinja2 | 3.1.6 | Renderizado de plantillas HTML |
| MarkupSafe | 3.0.4 | Escape seguro de cadenas en plantillas |
| itsdangerous | 2.2.0 | Firma criptográfica de datos y sesiones |
| click | 8.5.1 | Interfaz de línea de comandos para Flask y scripts |
| blinker | 1.9.0 | Señales internas de aplicación |
| colorama | 0.4.6 | Colores en salida de consola |
| opencv-python | 5.1.0.95 | Procesamiento de imágenes y detección de vehículos |
| numpy | 2.5.5 | Operaciones matriciales y arreglos numéricos |
| pillow | 13.0.0 | Manipulación de imágenes |
| qrcode | 8.2 | Generación de códigos QR para credenciales digitales |
| SQLite | Integrado en Python (`sqlite3`) | Persistencia local de estados, reservas, fila y eventos |

## Funcionalidades implementadas (Segundo avance)

- **Detección y modo maqueta:** procesamiento visual de los espacios `P01` a `P06` y simulación de escenas con `calibracion_maqueta/`[cite: 11].
- **Portal del conductor (`/`):** consulta de espacios libres, ocupados y en mantenimiento (verde, rojo y gris), sugerencia de espacio, reservaciones con temporizador, confirmación de llegada o cancelación, fila virtual y aceptación de ofertas de cupo[cite: 11].
- **Panel administrativo (`/admin`):** centro de operaciones, monitoreo, gestión de reservaciones, bloqueo/habilitación de espacios por mantenimiento, analítica, gráficas, historial, exportación CSV y alertas de **Smart Assistant**[cite: 12].
- **Pantalla pública (`/entrada`):** consulta de disponibilidad y mapa del estacionamiento sin iniciar sesión[cite: 12].
- **Autenticación y credenciales:** inicio y cierre de sesión institucional, validación de roles y credenciales digitales con código QR[cite: 11].
- **Persistencia y reporte:** almacenamiento en SQLite (`datos/gestion.db`), padrón de demostración (`padron_demo.csv`) y evidencia documentada en `Segundo_Avance_Parkvision_Feria.pdf`[cite: 6, 12].

## Instalación y cómo usarlo

Abre una terminal **CMD** en Visual Studio Code dentro de la carpeta del proyecto (`PARKVISION`) y ejecuta los siguientes pasos:

1. **Obtener el proyecto:**
   ```cmd
   git clone [https://github.com/elizabethortez02-bot/PARKVISION.git](https://github.com/elizabethortez02-bot/PARKVISION.git)
   cd PARKVISION
