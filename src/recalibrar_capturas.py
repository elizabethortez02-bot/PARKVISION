# PARKVISION UNIVERSITY - EXOFAC
# Responsable: Alejandro
# Captura de imagenes para recalibracion
 
from pathlib import Path
import cv2
 
BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "calibracion_maqueta"
CARPETA.mkdir(exist_ok=True)
 
INDICE = 1
 
camara = cv2.VideoCapture(INDICE, cv2.CAP_MSMF)
 
if not camara.isOpened():
    camara.release()
    raise SystemExit("No se pudo abrir DroidCam")
 
archivos = {
    ord("1"): "maqueta_vacia.jpg",
    ord("2"): "maqueta_llena.jpg",
    ord("3"): "calibracion_inferior.jpg",
    ord("4"): "calibracion_derecha.jpg",
    ord("5"): "calibracion_alterna_a.jpg",
    ord("6"): "calibracion_alterna_b.jpg",
    ord("7"): "validacion_a.jpg",
    ord("8"): "validacion_b.jpg"
}
 
print("\nPARKVISION - RECALIBRACION")
print("----------------------------")
print("1: Todos libres")
print("2: Todos ocupados")
print("3: P01, P02, P03 ocupados")
print("4: P04, P05, P06 ocupados")
print("5: P01, P03, P05 ocupados")
print("6: P02, P04, P06 ocupados")
print("7: P01, P04, P06 ocupados")
print("8: P02, P03, P05 ocupados")
print("Q: Salir")
 
try:
    while True:
 
        correcto, imagen = camara.read()
 
        if not correcto or imagen is None:
            print("Error al capturar imagen")
            break
 
        if imagen.shape != (480, 640, 3):
            print("Resolucion incompatible:", imagen.shape)
            break
 
        cv2.imshow("PARKVISION - Captura", imagen)
 
        tecla = cv2.waitKey(1) & 0xFF
 
        if tecla in (ord("q"), ord("Q")):
            break
 
        if tecla in archivos:
 
            ruta = CARPETA / archivos[tecla]
 
            if cv2.imwrite(str(ruta), imagen):
                print("Guardada:", ruta.name)
            else:
                print("Error al guardar:", ruta.name)
 
finally:
    camara.release()
    cv2.destroyAllWindows()