
# PARKVISION UNIVERSITY
# Servidor principal e integracion de modulos

import os
import json
import csv
import io
import time
import secrets
import sqlite3
import threading
from pathlib import Path
from datetime import datetime

import cv2

from flask import (
    Flask, render_template, jsonify,
    request, session, Response,
    send_from_directory
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

import gestion as g
import institucional
import analitica

from camara_continua import Camara
from vision import Vision
from estadisticas import calcular_estadisticas


# CONFIGURACION GENERAL

BASE = Path(__file__).resolve().parent.parent
CARPETA_MAQUETA = BASE / "calibracion_maqueta"
CARPETA_DATOS = BASE / "datos"
BASE_DATOS = CARPETA_DATOS / "parkvision.db"

FUENTE = os.getenv(
    "PARKVISION_FUENTE", "maqueta"
).strip().lower()

INDICE_CAMARA = int(
    os.getenv("PARKVISION_CAMARA_INDICE", "1")
)

if FUENTE not in ("maqueta", "camara"):
    raise ValueError("Fuente no compatible")

app = Flask(
    __name__,
    template_folder=str(BASE / "templates"),
    static_folder=str(BASE / "static")
)

app.config.update(
    SECRET_KEY=os.getenv(
        "PARKVISION_SECRET"
    ) or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(
        os.getenv("PARKVISION_HTTPS") == "1"
    ),
    MAX_CONTENT_LENGTH=16384
)

# SERVICE WORKER - PWA

@app.route("/sw.js")
def service_worker():
    respuesta = send_from_directory(
        app.static_folder,
        "sw.js",
        mimetype="application/javascript"
    )
    respuesta.headers["Cache-Control"] = "no-cache"
    return respuesta
# MODULOS DE ALEJANDRO Y DAVID

camara = Camara(INDICE_CAMARA)
vision = Vision()

lock = threading.RLock()

estado_global = {
    "online": False,
    "imagen": None,
    "movimiento": 0,
    "actualizado": 0
}


def fuente_disponible():

    return (
        estado_global["online"]
        and time.monotonic()
        - estado_global["actualizado"] < 8
    )


# BASE DE DATOS E HISTORIAL

def conectar_bd():

    CARPETA_DATOS.mkdir(
        parents=True, exist_ok=True
    )

    return sqlite3.connect(
        BASE_DATOS, timeout=10
    )


def crear_tabla():

    with conectar_bd() as c:

        c.execute("""
            CREATE TABLE IF NOT EXISTS historial (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                ocupados INTEGER NOT NULL,
                disponibles INTEGER NOT NULL,
                estados TEXT NOT NULL,
                fuente TEXT NOT NULL
            )
        """)


def guardar_historial(estados):

    estadisticas = calcular_estadisticas(estados)
    estados_json = json.dumps(estados)

    with conectar_bd() as c:

        ultimo = c.execute("""
            SELECT estados, fuente
            FROM historial
            ORDER BY id DESC
            LIMIT 1
        """).fetchone()

        if ultimo == (estados_json, FUENTE):
            return

        c.execute("""
            INSERT INTO historial
            (fecha, ocupados, disponibles,
             estados, fuente)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            estadisticas["ocupados"],
            estadisticas["disponibles"],
            estados_json,
            FUENTE
        ))


# IDENTIDAD INSTITUCIONAL

def preparar_usuarios():

    g.init()

    with g.tx() as c:

        institucional.init(c)

        admin = c.execute("""
            SELECT id FROM users
            WHERE role='admin'
            LIMIT 1
        """).fetchone()

        if not admin:

            password = (
                os.getenv("PARKVISION_ADMIN_PASSWORD")
                or secrets.token_urlsafe(12)
            )

            c.execute("""
                INSERT INTO users
                (name, email, password, role)
                VALUES (?, ?, ?, 'admin')
            """, (
                "Administrador",
                "admin@parkvision.local",
                generate_password_hash(password)
            ))

            print("\nCUENTA ADMINISTRATIVA DE PRUEBA")
            print("Usuario: admin@parkvision.local")
            print("Password:", password)

        padron = g.rows(c, """
            SELECT codigo
            FROM padron
            WHERE activo=1
        """)

        for registro in padron:

            codigo = registro["codigo"]

            anterior = c.execute("""
                SELECT uid FROM padron
                WHERE codigo=?
            """, (codigo,)).fetchone()

            usuario = institucional.identify(
                c, codigo
            )

            uid = usuario["id"]

            password = os.getenv(
                "PARKVISION_PASSWORD_" + codigo
            )

            if anterior["uid"] is None or password:

                password = (
                    password
                    or secrets.token_urlsafe(10)
                )

                c.execute("""
                    UPDATE users SET password=?
                    WHERE id=?
                """, (
                    generate_password_hash(password),
                    uid
                ))

                print("\nCUENTA INSTITUCIONAL DE PRUEBA")
                print("Usuario:", codigo)
                print("Password:", password)

            # Identificador interno para compatibilidad
            # con el modulo de reservas existente.
            # No representa una placa real.

            c.execute("""
                INSERT OR IGNORE INTO vehicles
                (uid, plate, model)
                VALUES (?, ?, ?)
            """, (
                uid,
                "DEMO-" + codigo,
                "Vehiculo de prueba"
            ))


def usuario_actual(c):

    uid = session.get("uid")

    if not uid:
        return None

    usuario = c.execute("""
        SELECT u.id, u.name, u.role,
               p.codigo AS carnet,
               p.activo
        FROM users u
        LEFT JOIN padron p ON p.uid=u.id
        WHERE u.id=?
    """, (uid,)).fetchone()

    if not usuario:
        return None

    usuario = dict(usuario)

    if (
        usuario["role"] == "driver"
        and usuario["activo"] != 1
    ):
        return None

    return usuario


def exigir_usuario(c, role=None):

    usuario = usuario_actual(c)

    g.require(
        usuario is not None,
        "Debes iniciar sesion"
    )

    if role:

        g.require(
            usuario["role"] == role,
            "Operacion no autorizada"
        )

    return usuario


def iniciar_sesion(c, identifier, password):

    identifier = str(identifier).strip()

    usuario = c.execute("""
        SELECT u.*
        FROM users u
        LEFT JOIN padron p ON p.uid=u.id
        WHERE
            (
                u.role='admin'
                AND LOWER(u.email)=LOWER(?)
            )
            OR
            (
                u.role='driver'
                AND p.codigo=?
                AND p.activo=1
            )
    """, (
        identifier,
        identifier.upper()
    )).fetchone()

    g.require(
        usuario is not None
        and check_password_hash(
            usuario["password"], password
        ),
        "Credenciales incorrectas"
    )

    session.clear()

    session["uid"] = usuario["id"]
    session["csrf"] = secrets.token_hex(32)


# MONITOREO AUTOMATICO

def obtener_imagen():

    if FUENTE == "camara":

        return camara.read()

    ruta = CARPETA_MAQUETA / "actual.jpg"

    if not ruta.exists():

        ruta = (
            CARPETA_MAQUETA
            / "maqueta_validacion.jpg"
        )

    imagen = cv2.imread(str(ruta))

    if imagen is None:

        raise RuntimeError(
            "No se pudo obtener la fotografia"
        )

    return imagen


def registrar_ocupacion(c, estados):

    # Las estancias fisicas son anonimas.
    # La camara no identifica al conductor.

    anteriores = g.rows(
        c, "SELECT * FROM spaces ORDER BY id"
    )

    ahora = time.time()

    for anterior, ocupado in zip(
        anteriores, estados
    ):

        espacio = anterior["id"]

        if bool(anterior["occupied"]) == ocupado:
            continue

        if ocupado:

            visita = c.execute("""
                SELECT id FROM visits
                WHERE space=?
                AND status!='closed'
            """, (espacio,)).fetchone()

            if not visita:

                c.execute("""
                    INSERT INTO visits
                    (uid, plate, space, entered,
                     parked, status, rate)
                    VALUES (
                        NULL, ?, ?, ?, ?,
                        'parked', 0
                    )
                """, (
                    "ANON-" + secrets.token_hex(8),
                    espacio,
                    ahora,
                    ahora
                ))

    # Reutilizar la deteccion del modulo de gestion.

    g.detect(c, estados)

    # Cerrar estancias fisicas cuando se libera
    # un espacio previamente ocupado.

    for anterior, ocupado in zip(
        anteriores, estados
    ):

        if anterior["occupied"] and not ocupado:

            c.execute("""
                UPDATE visits
                SET status='closed',
                    exited=?
                WHERE space=?
                AND uid IS NULL
                AND status IN ('parked','leaving')
            """, (
                ahora,
                anterior["id"]
            ))


def monitor_continuo():

    while True:

        try:

            imagen = obtener_imagen()

            estados, estable, movimiento = (
                vision.process(imagen.copy())
            )

            estados = [
                bool(valor) for valor in estados
            ]

            if len(estados) != 6:

                raise RuntimeError(
                    "Se esperaban seis espacios"
                )

            if estable:

                with lock:

                    with g.tx() as c:

                        registrar_ocupacion(
                            c, estados
                        )

                        g.tick(c, True)

                        spaces, _, _, _ = (
                            g.capacity(c)
                        )

                        marcada = vision.annotate(
                            imagen.copy(), spaces
                        )

                        correcto, buffer = (
                            cv2.imencode(
                                ".jpg", marcada
                            )
                        )

                        if not correcto:

                            raise RuntimeError(
                                "Error codificando imagen"
                            )

                    guardar_historial(estados)

                    estado_global.update({
                        "online": True,
                        "imagen": buffer.tobytes(),
                        "movimiento": movimiento,
                        "actualizado": time.monotonic()
                    })

            time.sleep(0.6)

        except Exception as error:

            with lock:

                estado_global["online"] = False
                estado_global["imagen"] = None

                vision.reset()

                try:

                    with g.tx() as c:
                        g.tick(c, False)

                except sqlite3.Error:

                    app.logger.exception(
                        "Error actualizando reservas"
                    )

            camara.close()

            app.logger.warning(
                "Monitoreo: %s", error
            )

            time.sleep(2)


# RUTAS DE LAS TRES INTERFACES

@app.route("/")
@app.route("/admin")
@app.route("/entrada")
def portal():

    return render_template("portal.html")


# API DE ESTADO

@app.route("/api/estado")
def api_estado():

    portal_solicitado = request.args.get(
        "portal", "public"
    )

    with lock:

        online = fuente_disponible()

        with g.tx() as c:

            g.tick(c, online)

            spaces, free, holds, available = (
                g.capacity(c)
            )

            usuario = usuario_actual(c)

            if portal_solicitado == "public":
                usuario = None

            if "csrf" not in session:

                session["csrf"] = (
                    secrets.token_hex(32)
                )

            reservable = (
                online
                and available > 0
                and holds < g.setting(c, "limit")
                and not g.val(c, """
                    SELECT COUNT(*) FROM queue
                    WHERE status='waiting'
                """)
            )

            resultado = {

                "demo": False,
                "source": FUENTE,
                "online": online,

                "spaces": [
                    {
                        "id": s["id"],
                        "occupied": bool(s["occupied"]),
                        "blocked": bool(s["blocked"]),
                        "assigned": (
                            s["visit"] is not None
                            and not s["occupied"]
                        )
                    }
                    for s in spaces
                ],

                "available": (
                    available if online else None
                ),

                "reservable": bool(reservable),

                "user": (
                    {
                        "name": usuario["name"],
                        "role": usuario["role"],
                        "carnet": usuario["carnet"]
                    }
                    if usuario else None
                )
            }

            if portal_solicitado != "public":

                resultado["csrf"] = session["csrf"]

            if (
                usuario
                and usuario["role"] == "driver"
                and portal_solicitado == "driver"
            ):

                uid = usuario["id"]

                resultado["reservations"] = g.rows(
                    c, """
                    SELECT id, expires, status
                    FROM reservations
                    WHERE uid=?
                    ORDER BY id DESC
                    """, (uid,)
                )

                cola = g.rows(c, """
                    SELECT id, status, expires
                    FROM queue
                    WHERE uid=?
                    AND status IN ('waiting','offered')
                """, (uid,))

                for q in cola:

                    q["position"] = g.val(
                        c, """
                        SELECT COUNT(*) FROM queue
                        WHERE status='waiting'
                        AND id<=?
                        """, (q["id"],)
                    )

                resultado["queue"] = cola

            if (
                usuario
                and usuario["role"] == "admin"
                and portal_solicitado == "admin"
            ):

                resultado.update({

                    "analytics": analitica.resumen(
                        c, online
                    ),

                    "incidents": g.rows(
                        c, """
                        SELECT * FROM incidents
                        ORDER BY id DESC LIMIT 100
                        """
                    ),

                    "allreservations": g.rows(
                        c, """
                        SELECT id, expires, status
                        FROM reservations
                        WHERE status='active'
                        """
                    ),

                    "allqueue": g.rows(
                        c, """
                        SELECT id, status, expires
                        FROM queue
                        WHERE status IN (
                            'waiting','offered'
                        )
                        """
                    ),

                    "holds": holds,

                    "limit": g.setting(c, "limit"),

                    "minutes": g.setting(c, "minutes"),

                    "motion": (
                        estado_global["movimiento"]
                    )
                })

    return jsonify(resultado)


# HISTORIAL PARA LAS GRAFICAS DE ERICK

@app.route("/api/historial")
def api_historial():

    with g.tx() as c:

        usuario = usuario_actual(c)

        if (
            not usuario
            or usuario["role"] != "admin"
        ):

            return jsonify(
                error="No autorizado"
            ), 403

    with conectar_bd() as c:

        c.row_factory = sqlite3.Row

        filas = c.execute("""
            SELECT id, fecha, ocupados,
                   disponibles, fuente
            FROM historial
            ORDER BY id DESC
            LIMIT 100
        """).fetchall()

        registros = [
            dict(fila)
            for fila in reversed(filas)
        ]

    return jsonify(
        total_registros=len(registros),
        historial=registros
    )

# EXPORTACION CSV DEL HISTORIAL DE EVENTOS

@app.route("/api/report.csv")
def api_report_csv():

    with g.tx() as c:

        usuario = usuario_actual(c)

        if (
            not usuario
            or usuario["role"] != "admin"
        ):
            return jsonify(
                error="No autorizado"
            ), 403

        eventos = g.rows(
            c,
            """
            SELECT created, kind, detail
            FROM events
            ORDER BY id DESC
            LIMIT 100
            """
        )

    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=";")

    escritor.writerow([
        "Fecha",
        "Tipo de evento",
        "Detalle"
    ])

    for evento in eventos:

        detalle = str(evento["detail"] or "")

        if detalle.lstrip().startswith(
            ("=", "+", "-", "@")
        ):
            detalle = "'" + detalle

        escritor.writerow([
            datetime.fromtimestamp(
                evento["created"]
            ).strftime("%d/%m/%Y %H:%M:%S"),
            evento["kind"],
            detalle
        ])

    return Response(
        salida.getvalue().encode("utf-8-sig"),
        content_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition":
                "attachment; filename=parkvision_eventos.csv"
        }
    )

# IMAGEN PROCESADA DE LA MAQUETA

@app.route("/api/imagen")
def api_imagen():

    with g.tx() as c:

        usuario = usuario_actual(c)

        if (
            not usuario
            or usuario["role"] != "admin"
        ):

            return jsonify(
                error="No autorizado"
            ), 403

    with lock:

        imagen = estado_global["imagen"]

        if not fuente_disponible() or not imagen:

            return jsonify(
                error="Imagen no disponible"
            ), 503

    return Response(
        imagen,
        mimetype="image/jpeg"
    )


# OPERACIONES DEL PORTAL

@app.route("/api/action", methods=["POST"])
def api_action():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):

        return jsonify(
            ok=False,
            error="Solicitud invalida"
        ), 400

    token = request.headers.get(
        "X-CSRF-Token", ""
    )

    esperado = session.get("csrf", "")

    if (
        not esperado
        or not secrets.compare_digest(
            token, esperado
        )
    ):

        return jsonify(
            ok=False,
            error="Solicitud no autorizada"
        ), 403

    accion = datos.get("action")

    try:

        with lock:

            online = fuente_disponible()

            with g.tx() as c:

                g.tick(c, online)

                mensaje = "Operacion realizada"

                if accion == "login":

                    iniciar_sesion(
                        c,
                        datos.get("identifier", ""),
                        str(datos.get("password", ""))
                    )

                    mensaje = "Sesion iniciada"

                elif accion == "logout":

                    session.clear()

                    mensaje = "Sesion cerrada"

                elif accion in (
                    "reserve", "cancel", "queue",
                    "accept", "leavequeue",
                    "arrive", "report"
                ):

                    usuario = exigir_usuario(
                        c, "driver"
                    )

                    uid = usuario["id"]

                    vehiculo = c.execute("""
                        SELECT * FROM vehicles
                        WHERE uid=?
                        ORDER BY id LIMIT 1
                    """, (uid,)).fetchone()

                    g.require(
                        vehiculo,
                        "Identificador no disponible"
                    )

                    vid = vehiculo["id"]

                    if accion == "reserve":

                        g.reserve(
                            c, uid, vid, online
                        )

                        mensaje = "Reserva creada"

                    elif accion == "cancel":

                        cambio = c.execute("""
                            UPDATE reservations
                            SET status='cancelled'
                            WHERE id=? AND uid=?
                            AND status='active'
                        """, (
                            datos.get("id"), uid
                        ))

                        g.require(
                            cambio.rowcount == 1,
                            "Reserva no disponible"
                        )

                        mensaje = "Reserva cancelada"

                    elif accion == "queue":

                        g.require(
                            online,
                            "Monitoreo no disponible"
                        )

                        g.require(
                            not g.busy(
                                c, uid,
                                vehiculo["plate"]
                            ),
                            "Ya tienes una operacion activa"
                        )

                        c.execute("""
                            INSERT INTO queue
                            (uid, vid, status)
                            VALUES (?, ?, 'waiting')
                        """, (uid, vid))

                        mensaje = "Solicitud en fila"

                    elif accion == "leavequeue":

                        c.execute("""
                            UPDATE queue
                            SET status='cancelled'
                            WHERE uid=?
                            AND status IN (
                                'waiting','offered'
                            )
                        """, (uid,))

                        mensaje = "Saliste de la fila"

                    elif accion == "accept":

                        g.require(
                            online,
                            "Monitoreo no disponible"
                        )

                        oferta = c.execute("""
                            SELECT * FROM queue
                            WHERE id=? AND uid=?
                            AND status='offered'
                            AND expires>?
                        """, (
                            datos.get("id"),
                            uid,
                            time.time()
                        )).fetchone()

                        g.require(
                            oferta,
                            "Oferta no disponible"
                        )

                        _, free, holds, _ = (
                            g.capacity(c)
                        )

                        g.require(
                            len(free) >= holds,
                            "Capacidad insuficiente"
                        )

                        c.execute("""
                            UPDATE queue
                            SET status='accepted'
                            WHERE id=?
                        """, (oferta["id"],))

                        g.reserve(
                            c, uid, oferta["vid"],
                            online, offer=True
                        )

                        mensaje = "Cupo aceptado"

                    elif accion == "arrive":

                        g.require(
                            online,
                            "Monitoreo no disponible"
                        )

                        reserva = c.execute("""
                            SELECT * FROM reservations
                            WHERE id=? AND uid=?
                            AND status='active'
                            AND expires>?
                        """, (
                            datos.get("id"),
                            uid,
                            time.time()
                        )).fetchone()

                        g.require(
                            reserva,
                            "Reserva no disponible"
                        )

                        _, free, holds, _ = (
                            g.capacity(c)
                        )

                        g.require(
                            free and len(free) >= holds,
                            "No hay capacidad confirmada"
                        )

                        elegido = datos.get(
                            "preferred_space"
                        )

                        espacio = (
                            elegido if elegido in free
                            else free[0]
                        )

                        # La llegada consume la reserva.
                        # No identifica el vehiculo ni
                        # garantiza exclusividad fisica.

                        c.execute("""
                            UPDATE reservations
                            SET status='used'
                            WHERE id=?
                        """, (reserva["id"],))

                        g.event(
                            c,
                            "llegada",
                            f"Destino sugerido P{espacio:02}"
                        )

                        mensaje = (
                            f"Llegada registrada. "
                            f"Destino P{espacio:02}. "
                            "Puedes elegir otro espacio libre."
                        )

                    elif accion == "report":

                        descripcion = str(
                            datos.get("description", "")
                        ).strip()

                        g.require(
                            0 < len(descripcion) <= 500,
                            "Descripcion invalida"
                        )

                        c.execute("""
                            INSERT INTO incidents
                            (space, description, created)
                            VALUES (NULL, ?, ?)
                        """, (
                            descripcion,
                            time.time()
                        ))

                        mensaje = "Incidencia registrada"

                elif accion in (
                    "block", "resolve", "settings"
                ):

                    exigir_usuario(c, "admin")

                    if accion == "block":

                        g.require(
                            online,
                            "Monitoreo no disponible"
                        )

                        espacio = int(datos["id"])

                        fila = c.execute("""
                            SELECT * FROM spaces
                            WHERE id=?
                        """, (espacio,)).fetchone()

                        g.require(
                            fila and not fila["occupied"],
                            "Espacio no disponible"
                        )

                        visita = g.val(c, """
                            SELECT COUNT(*) FROM visits
                            WHERE space=?
                            AND status!='closed'
                        """, (espacio,))

                        g.require(
                            not visita,
                            "Espacio comprometido"
                        )

                        _, _, holds, available = (
                            g.capacity(c)
                        )

                        g.require(
                            fila["blocked"]
                            or available > 0
                            or holds == 0,
                            "Hay capacidad comprometida"
                        )

                        c.execute("""
                            UPDATE spaces
                            SET blocked=1-blocked
                            WHERE id=?
                        """, (espacio,))

                        mensaje = "Espacio actualizado"

                    elif accion == "resolve":

                        c.execute("""
                            UPDATE incidents
                            SET resolved=1
                            WHERE id=?
                        """, (datos.get("id"),))

                        mensaje = "Incidencia resuelta"

                    elif accion == "settings":

                        limite = int(datos["limit"])
                        minutos = int(datos["minutes"])

                        g.require(
                            0 <= limite <= 6
                            and 1 <= minutos <= 60,
                            "Configuracion invalida"
                        )

                        for clave, valor in (
                            ("limit", limite),
                            ("minutes", minutos)
                        ):

                            c.execute("""
                                UPDATE settings
                                SET value=?
                                WHERE key=?
                            """, (valor, clave))

                        mensaje = "Reglas actualizadas"

                else:

                    raise ValueError(
                        "Operacion no reconocida"
                    )

                g.tick(c, online)

        return jsonify(
            ok=True,
            message=mensaje
        )

    except (
        ValueError, KeyError,
        TypeError
    ) as error:

        return jsonify(
            ok=False,
            error=str(error)
        ), 400

    except sqlite3.Error:

        app.logger.exception(
            "Error de base de datos"
        )

        return jsonify(
            ok=False,
            error="Error procesando la operacion"
        ), 503


@app.after_request
def proteger_respuesta(response):

    if request.path.startswith("/api/"):

        response.headers["Cache-Control"] = (
            "no-store"
        )

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    response.headers["X-Frame-Options"] = "DENY"

    return response


# INICIO DEL SISTEMA

if __name__ == "__main__":

    crear_tabla()

    preparar_usuarios()

    hilo = threading.Thread(
        target=monitor_continuo,
        daemon=True
    )

    hilo.start()

    print("\n================================")
    print("PARKVISION UNIVERSITY")
    print("Fuente:", FUENTE)
    print("Conductor: http://127.0.0.1:5000/")
    print("Admin: http://127.0.0.1:5000/admin")
    print("Publico: http://127.0.0.1:5000/entrada")
    print("================================\n")

    try:

        app.run(
            host=os.getenv("PARKVISION_HOST", "127.0.0.1"),            port=5000,
            debug=False,
            use_reloader=False,
            threaded=True
        )

    finally:

        camara.close()
// Registro del Service Worker de PARKVISION
if ("serviceWorker" in navigator && window.isSecureContext) {
    window.addEventListener("load", () => {
        navigator.serviceWorker.register("/sw.js")
            .then(() => {
                console.log("PARKVISION PWA registrada correctamente");
            })
            .catch((error) => {
                console.warn("Error al registrar Service Worker:", error);
            });
    });
}
