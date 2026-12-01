# PARKVISION UNIVERSITY - EXOFAC
# Responsable: Alejandro
# Calibracion de umbrales
 
from pathlib import Path
import cv2
 
from deteccion_maqueta import obtener_puntajes_maqueta
 
BASE = Path(__file__).resolve().parent.parent
CARPETA = BASE / "calibracion_maqueta"
 
calibracion = {
    "maqueta_vacia.jpg": [],
    "maqueta_llena.jpg": [1, 2, 3, 4, 5, 6],
    "calibracion_inferior.jpg": [1, 2, 3],
    "calibracion_derecha.jpg": [4, 5, 6],
    "calibracion_alterna_a.jpg": [1, 3, 5],
    "calibracion_alterna_b.jpg": [2, 4, 6]
}
 
validacion = {
    "validacion_a.jpg": [1, 4, 6],
    "validacion_b.jpg": [2, 3, 5]
}
 
libres = [[] for _ in range(6)]
ocupados = [[] for _ in range(6)]
 
 
def obtener_puntajes(archivo):
 
    imagen = cv2.imread(str(CARPETA / archivo))
 
    if imagen is None:
        raise SystemExit(f"No se encontro: {archivo}")
 
    if imagen.shape != (480, 640, 3):
        raise SystemExit(
            f"Resolucion incorrecta: {archivo}"
        )
 
    puntajes = obtener_puntajes_maqueta(imagen)
 
    if len(puntajes) != 6:
        raise SystemExit(
            "Se esperaban seis puntajes"
        )
 
    return puntajes
 
 
print("\nCALIBRACION DE PARKVISION")
 
for archivo, posiciones in calibracion.items():
 
    puntajes = obtener_puntajes(archivo)
 
    print("\nImagen:", archivo)
 
    for i, puntaje in enumerate(puntajes):
 
        puntaje = float(puntaje)
 
        if i + 1 in posiciones:
            ocupados[i].append(puntaje)
            estado = "OCUPADO"
        else:
            libres[i].append(puntaje)
            estado = "LIBRE"
 
        print(
            f"P0{i+1}: {puntaje:.4f} | {estado}"
        )
 
 
print("\nCALCULO DE UMBRALES")
print("-" * 50)
 
umbrales = []
 
for i in range(6):
 
    max_libre = max(libres[i])
    min_ocupado = min(ocupados[i])
 
    if max_libre >= min_ocupado:
 
        print(f"P0{i+1}: NO CALIBRABLE")
        print(f"Libre maximo: {max_libre:.4f}")
        print(f"Ocupado minimo: {min_ocupado:.4f}")
 
        umbrales.append(None)
        continue
 
    umbral = (max_libre + min_ocupado) / 2
 
    umbrales.append(umbral)
 
    print(
        f"P0{i+1}: "
        f"Libre={max_libre:.4f} | "
        f"Ocupado={min_ocupado:.4f} | "
        f"Umbral={umbral:.6f}"
    )
 
if None in umbrales:
    raise SystemExit(
        "\nRevisar los espacios no calibrables."
    )
 
 
print("\nVALIDACION INDEPENDIENTE")
print("-" * 50)
 
aciertos = 0
total = 0
 
for archivo, posiciones in validacion.items():
 
    puntajes = obtener_puntajes(archivo)
 
    print("\nImagen:", archivo)
 
    for i, puntaje in enumerate(puntajes):
 
        esperado = i + 1 in posiciones
        detectado = float(puntaje) >= umbrales[i]
 
        correcto = esperado == detectado
 
        aciertos += int(correcto)
        total += 1
 
        resultado = (
            "CORRECTO" if correcto else "ERROR"
        )
 
        print(f"P0{i+1}: {resultado}")
 
precision = aciertos / total * 100
 
print(f"\nAciertos: {aciertos}/{total}")
print(f"Precision: {precision:.2f}%")
 
if aciertos == total:
 
    print("\nUMBRALES PROPUESTOS:\n")
    print("UMBRALES = [")
 
    for i, umbral in enumerate(umbrales, 1):
        print(f"    {umbral!r},  # P0{i}")
 
    print("]")
 
else:
 
    print("\nNo actualizar todavia los umbrales.")
    print("Revisar los espacios que fallaron.")