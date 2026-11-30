# PARKVISION

## Sistema inteligente de detección y monitoreo de estacionamientos

![<img width="1024" height="1024" alt="PARKVISION_LOGO" src="https://github.com/user-attachments/assets/edc436a7-9012-4832-a5aa-690b2f5682e5" />
](static/logo.jpg)

### Descripción del proyecto

PARKVISION es un prototipo académico desarrollado en Python que utiliza técnicas de visión artificial para identificar espacios de estacionamiento libres y ocupados.

En este primer avance, el sistema analiza una imagen de prueba de seis espacios de estacionamiento y presenta los resultados mediante una interfaz web desarrollada con Flask.

El prototipo permite visualizar la disponibilidad de los espacios, la cantidad de estacionamientos ocupados y los porcentajes correspondientes.

### Integrantes del equipo

| Nombre completo | Carnet |
|---|---|
| Xiomara Elizabeth Alfaro Ortez | SMSS050625 |
| Oscar Alberto Benavides Zelaya | SMSS059925 |
| Alejandro Rafael Estrada Márquez | SMSS054625 |
| Erick Abel León Amaya | SMSS060325 |
| María Fernanda Orellana Argueta | SMSS061825 |
| Carlos David Quinteros Iraheta | SMSS078225 |

### Tecnologías utilizadas

- Python
- OpenCV
- Flask
- HTML y CSS
- Git y GitHub

### Funcionalidades del primer avance

- Procesamiento de imágenes mediante OpenCV.
- Clasificación de seis espacios de estacionamiento.
- Identificación de espacios libres y ocupados.
- Cálculo de estadísticas de disponibilidad.
- Visualización de resultados mediante una interfaz web.

La integración completa de la cámara para la detección automática a partir de nuevas imágenes continúa en desarrollo.

## Cómo ejecutar PARKVISION paso a paso

Para probar el prototipo, es necesario tener Python instalado en la computadora y contar con conexión a Internet para descargar las dependencias.

### Paso 1. Descargar el proyecto

1. Ingresar al repositorio de GitHub:
   https://github.com/elizabethortez02-bot/PARKVISION
2. Presionar el botón verde **Code**.
3. Seleccionar **Download ZIP**.
4. Extraer el archivo descargado.
5. Abrir la carpeta del proyecto en Visual Studio Code.

### Paso 2. Abrir la terminal

En Visual Studio Code, seleccionar **Terminal → New Terminal**.

Verificar que la terminal esté ubicada dentro de la carpeta PARKVISION, donde se encuentran los archivos `requirements.txt` y `README.md`.

### Paso 3. Instalar las dependencias

Ejecutar el siguiente comando:

```cmd
python -m pip install -r requirements.txt
