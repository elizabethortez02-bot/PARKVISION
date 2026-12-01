# PARKVISION UNIVERSITY

<p align="center">
  <img src="static/icon.svg" width="130" alt="Logo de PARKVISION">
</p>

<p align="center">
  <strong>Sistema inteligente de detección y monitoreo de estacionamientos</strong>
</p>

## Descripción del proyecto

PARKVISION UNIVERSITY es un sistema web académico desarrollado en Python, Flask, OpenCV y SQLite, orientado a la gestión inteligente de estacionamientos universitarios.

El sistema permite identificar la disponibilidad de seis espacios de estacionamiento mediante procesamiento de imágenes, gestionar reservaciones, administrar una fila virtual y consultar información operativa en tiempo real.

Cuenta con tres interfaces principales: portal del conductor, panel administrativo y pantalla pública de disponibilidad.

## Integrantes del equipo

| Nombre completo | Carnet |
|---|---|
| Xiomara Elizabeth Alfaro Ortez | SMSS050625 |
| Oscar Alberto Benavides Zelaya | SMSS059925 |
| Alejandro Rafael Estrada Márquez | SMSS054625 |
| Erick Abel León Amaya | SMSS060325 |
| María Fernanda Orellana Argueta | SMSS061825 |
| Carlos David Quinteros Iraheta | SMSS078225 |

## Tecnologías y versiones

Entorno de desarrollo probado con Python 3.14.6.

| Tecnología | Versión |
|---|---|
| Python | 3.14.6 |
| Flask | 3.1.3 |
| OpenCV | 5.1.0.95 |
| NumPy | 2.5.5 |
| Pillow | 13.0.0 |
| QRCode | 8.2 |
| Werkzeug | 3.1.9 |
| Jinja2 | 3.1.6 |
| MarkupSafe | 3.0.4 |
| itsdangerous | 2.2.0 |
| Click | 8.5.1 |
| Blinker | 1.9.0 |
| Colorama | 0.4.6 |
| SQLite | Integrado en Python |
| HTML, CSS y JavaScript | Tecnologías web |

## Funcionalidades implementadas

### Detección inteligente

- Procesamiento de imágenes mediante OpenCV.
- Detección de seis espacios de estacionamiento.
- Identificación de espacios libres y ocupados.
- Modo de demostración mediante imágenes de la maqueta.
- Configuración para captura mediante cámara.

### Portal del conductor

- Autenticación institucional.
- Consulta de disponibilidad.
- Mapa interactivo del estacionamiento.
- Sugerencia de espacio.
- Reservaciones con temporizador.
- Confirmación de llegada.
- Cancelación de reservaciones.
- Fila virtual de espera.
- Aceptación de ofertas de cupo.
- Credenciales digitales mediante QR.

### Panel administrativo

- Centro de operaciones.
- Monitoreo del estacionamiento.
- Indicadores de ocupación.
- Administración de reservaciones.
- Bloqueo y habilitación de espacios.
- Gestión de incidencias.
- Configuración de reglas operativas.
- Historial de eventos.
- Exportación de eventos en formato CSV.
- Gráficas y análisis estadístico.
- Alertas mediante Smart Assistant.

### Pantalla pública

- Consulta de disponibilidad sin iniciar sesión.
- Visualización del mapa del estacionamiento.
- Indicadores de espacios disponibles y ocupados.

### Seguridad

- Contraseñas almacenadas mediante hash.
- Validación de usuarios institucionales.
- Control de acceso mediante roles.
- Protección de rutas administrativas.
- Tokens QR temporales.
- Configuración mediante variables de entorno.
- Exclusión de bases de datos y archivos locales mediante .gitignore.

## Instalación en Windows

### 1. Clonar el repositorio

Abrir una terminal CMD y ejecutar:

```cmd
git clone -b parkvision-university https://github.com/elizabethortez02-bot/PARKVISION.git
cd PARKVISION
```

### 2. Crear el entorno virtual

```cmd
python -m venv .venv
```

### 3. Activar el entorno virtual

```cmd
.venv\Scripts\activate
```

### 4. Instalar las dependencias

```cmd
python -m pip install -r requirements.txt
```

### 5. Verificar las dependencias

```cmd
python -m pip check
```

### 6. Preparar el modo de demostración

```cmd
set PARKVISION_FUENTE=maqueta
copy /Y calibracion_maqueta\maqueta_vacia.jpg calibracion_maqueta\actual.jpg
```

### 7. Ejecutar el sistema

```cmd
python src\main.py
```

Durante la primera ejecución, el sistema crea automáticamente las bases de datos, las tablas necesarias y las cuentas institucionales de demostración.

Las credenciales iniciales generadas se muestran en la terminal. Deben conservarse de forma privada.

## Interfaces del sistema

| Interfaz | Dirección |
|---|---|
| Portal del conductor | http://127.0.0.1:5000/ |
| Panel administrativo | http://127.0.0.1:5000/admin |
| Pantalla pública | http://127.0.0.1:5000/entrada |

## Acceso desde Internet

PARKVISION UNIVERSITY dispone de una dirección permanente de acceso mediante Netlify:

https://parkvision-university.netlify.app/

El acceso externo se realiza mediante Cloudflare Tunnel, que permite conectar los dispositivos de los usuarios con el servidor Flask.

### Activación del acceso externo

Con el servidor Flask ejecutándose, abrir una segunda terminal CMD y ejecutar:

```cmd
cloudflared tunnel --url http://127.0.0.1:5000
```

Cloudflare proporcionará una dirección temporal de acceso. Si esta dirección cambia, deberá actualizarse la redirección del sitio de Netlify y publicar nuevamente los archivos de acceso.

El servidor Flask y el túnel de Cloudflare deben permanecer activos durante la utilización del sistema.

### Código QR de acceso permanente

Escanear el siguiente código QR para ingresar a PARKVISION UNIVERSITY desde un dispositivo móvil.

<p align="center">
  <img src="QR_PARKVISION.png" width="220" alt="QR de acceso a PARKVISION">
</p>

El código QR dirige a la dirección permanente de Netlify, por lo que no necesita modificarse cuando cambia la dirección temporal de Cloudflare.

Este código QR es de acceso general a la plataforma y es independiente de las credenciales digitales temporales de los usuarios.

## Arquitectura de funcionamiento

El sistema utiliza una arquitectura cliente-servidor centralizada.

- Servidor Flask: ejecuta la lógica principal del sistema.
- OpenCV: procesa las imágenes del estacionamiento.
- SQLite: almacena la información operativa.
- Cloudflare Tunnel: permite el acceso externo al servidor.
- Netlify: proporciona una dirección permanente de acceso.
- Dispositivos cliente: permiten consultar y utilizar las interfaces mediante un navegador.

Para la demostración en la feria, se utilizará una computadora como servidor central y otros dispositivos para visualizar las interfaces del sistema.

En una implementación real, se recomienda utilizar un servidor dedicado, un dominio institucional y una conexión permanente con las cámaras del estacionamiento.



## Usuarios institucionales de demostración

| Identificador | Nombre | Estado |
|---|---|---|
| U00001 | Ana Martínez | Activo |
| U00002 | Carlos Hernández | Activo |
| U00003 | Luis García | Activo |
| U00004 | María López | Activo |
| U00005 | José Pérez | Deshabilitado |
| U00006 | Laura Flores | Activo |

Cuenta administrativa: admin@parkvision.local

Las contraseñas no se publican en el repositorio.

## Simulación de ocupación

Con el servidor ejecutándose, abrir una segunda terminal CMD dentro de la carpeta del proyecto.

### Estacionamiento vacío

```cmd
copy /Y calibracion_maqueta\maqueta_vacia.jpg calibracion_maqueta\actual.jpg
```

### Estacionamiento parcialmente ocupado

```cmd
copy /Y calibracion_maqueta\maqueta_parcial.jpg calibracion_maqueta\actual.jpg
```

### Estacionamiento completamente ocupado

```cmd
copy /Y calibracion_maqueta\maqueta_llena.jpg calibracion_maqueta\actual.jpg
```

### Imagen de validación

```cmd
copy /Y calibracion_maqueta\maqueta_validacion.jpg calibracion_maqueta\actual.jpg
```

## Configuración de cámara

Detener el servidor y ejecutar:

```cmd
set PARKVISION_FUENTE=camara
set PARKVISION_CAMARA_INDICE=1
python src\main.py
```

El índice debe ajustarse según la cámara disponible en la computadora.

Para regresar al modo maqueta:

```cmd
set PARKVISION_FUENTE=maqueta
python src\main.py
```

## Reglas operativas iniciales

- Capacidad: seis estacionamientos.
- Límite inicial: dos reservaciones simultáneas.
- Duración inicial de reservación: diez minutos.
- Duración de oferta de cupo: dos minutos.
- Vigencia del QR: noventa segundos.
- Tarifa inicial: gratuita.

## Estructura del proyecto

```text
PARKVISION/
├── calibracion_maqueta/
├── datos/
├── src/
│   ├── main.py
│   ├── gestion.py
│   ├── institucional.py
│   ├── credenciales.py
│   ├── analitica.py
│   ├── camara_continua.py
│   ├── vision.py
│   └── estadisticas.py
├── static/
├── templates/
├── padron_demo.csv
├── requirements.txt
├── README.md
├── Informe_PARKVISION.pdf
└── Segundo_Avance_Parkvision_Feria.pdf
```

## Base de datos

PARKVISION utiliza SQLite para almacenar información operativa.

- gestion.db: usuarios, vehículos, reservaciones, fila virtual, incidencias y eventos.
- parkvision.db: historial de ocupación y disponibilidad.

Ambas bases de datos se generan automáticamente durante la ejecución y se almacenan en la carpeta datos/.


## Documentación

- [Informe del proyecto](Informe_PARKVISION.pdf)
- [Segundo avance](Segundo_Avance_Parkvision_Feria.pdf)
- [Manual de usuario](Manual_Usuario_PARKVISION.pdf)
## Contexto académico

Proyecto desarrollado para la asignatura Programación Computacional III de la Universidad Gerardo Barrios.

PARKVISION UNIVERSITY es un prototipo académico diseñado para demostrar la integración de visión artificial, programación web, bases de datos, análisis estadístico y gestión inteligente de estacionamientos.

## Estado del proyecto

Prototipo académico con los módulos principales integrados, documentación de instalación, manual de usuario, acceso externo mediante Cloudflare Tunnel y dirección permanente mediante Netlify.

Pendiente de validación final conjunta con la cámara real de la maqueta antes de su presentación en la Feria de Desarrollo de Software.


PARKVISION UNIVERSITY © 2026 — EXOCAF.