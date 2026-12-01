# PARKVISION UNIVERSITY - EXOFAC
# Responsable: Alejandro
# Seleccion de coordenadas
 
from pathlib import Path
import cv2
 
BASE = Path(__file__).resolve().parent.parent
 
RUTA = BASE / "calibracion_maqueta" / "maqueta_vacia.jpg"
 
imagen = cv2.imread(str(RUTA))
 
if imagen is None:
    raise SystemExit("No se encontro la maqueta vacia")
 
if imagen.shape != (480, 640, 3):
    raise SystemExit("La imagen debe medir 640x480")
 
vista = imagen.copy()
 
espacios = []
 
ubicaciones = [
    "Inferior izquierda",
    "Inferior centro",
    "Inferior derecha",
    "Lateral derecho abajo",
    "Lateral derecho centro",
    "Lateral derecho arriba"
]
 
cv2.namedWindow(
    "Seleccion de espacios",
    cv2.WINDOW_NORMAL
)
 
cv2.resizeWindow(
    "Seleccion de espacios",
    960,
    720
)
 
for numero, ubicacion in enumerate(ubicaciones, 1):
 
    print(f"\nSeleccionar P0{numero}: {ubicacion}")
    print("Arrastra el rectangulo y presiona ENTER")
 
    x, y, w, h = cv2.selectROI(
        "Seleccion de espacios",
        vista,
        showCrosshair=True,
        fromCenter=False
    )
 
    if w == 0 or h == 0:
        cv2.destroyAllWindows()
        raise SystemExit("Seleccion cancelada")
 
    espacios.append(
        (int(x), int(y), int(w), int(h))
    )
 
    cv2.rectangle(
        vista,
        (x, y),
        (x+w, y+h),
        (0, 255, 0),
        2
    )
 
    cv2.putText(
        vista,
        f"P0{numero}",
        (x+4, y+16),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        1
    )
 
print("\nCOPIAR EN deteccion_maqueta.py\n")
 
print("ESPACIOS = [")
 
for i, espacio in enumerate(espacios, 1):
    print(f"    {espacio},  # P0{i}")
 
print("]")
 
salida = (
    BASE
    / "calibracion_maqueta"
    / "revision_espacios.jpg"
)
 
cv2.imwrite(str(salida), vista)
 
cv2.imshow("Seleccion de espacios", vista)
cv2.waitKey(0)
cv2.destroyAllWindows()