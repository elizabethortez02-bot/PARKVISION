
'use strict';

const $ = id => document.getElementById(id);

const esc = v => String(v ?? '').replace(
    /[&<>"']/g,
    c => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    }[c])
);

const p = n => 'P' + String(n).padStart(2, '0');

const adminPage = location.pathname === '/admin';
const publicPage = location.pathname === '/entrada';

const currentPortal = publicPage
    ? 'public'
    : adminPage
        ? 'admin'
        : 'driver';

document.querySelectorAll('[data-portal]').forEach(link => {
    if (link.dataset.portal === currentPortal) {
        link.setAttribute('aria-current', 'page');
    } else {
        link.removeAttribute('aria-current');
    }
});


let occupancyHistory = [];
let historyBusy = false;
let historyUpdated = 0;

let data = {};
let active = 'home';
let selected = null;
let busy = false;
let loading = false;
let navKey = '';
let settingsLoaded = false;


const driverNav = [
    ['home', 'Inicio'],
    ['reserve', 'Reservaciones'],
    ['profile', 'Mi cuenta']
];

const adminNav = [
    ['home', 'Dashboard'],
    ['monitor', 'Monitoreo'],
    ['reservations', 'Reservaciones'],
    ['reports', 'Analítica'],
    ['settings', 'Configuración'],
    ['profile', 'Mi cuenta']
];

const role = () => data.user?.role;

const isAdmin = () =>
    adminPage && role() === 'admin';

const isDriver = () =>
    !adminPage && !publicPage && role() === 'driver';

const fmt = t =>
    Number.isFinite(Number(t)) && Number(t) > 0
        ? new Date(Number(t) * 1000).toLocaleString()
        : '—';

const row = (label, value) => `
    <div class="summary-line">
        <span>${esc(label)}</span>
        <b>${esc(value)}</b>
    </div>
`;

const button = (label, action, id) => `
    <button
        data-action="${action}"
        ${id == null ? '' : `data-id="${Number(id)}"`}
    >
        ${esc(label)}
    </button>
`;

const list = (id, items, render) => {
    $(id).innerHTML =
        Array.isArray(items) && items.length
            ? items.map(render).join('')
            : '<p>Sin registros.</p>';
};

const item = (s, action = '') => `
    <div class="item">
        <span>${s}</span>
        ${action}
    </div>
`;


const availableSpaces = () => data.online
    ? (data.spaces || [])
        .filter(s =>
            !s.occupied &&
            !s.blocked &&
            !(s.assigned ?? (s.visit != null))
        )
        .sort((a, b) => a.id - b.id)
    : [];


function showView(key) {

    const nav = isAdmin()
        ? adminNav
        : adminPage
            ? [['profile', 'Iniciar sesión']]
            : driverNav;

    if (publicPage) {
        key = 'home';
    } else if (!nav.some(n => n[0] === key)) {
        key = nav[0][0];
    }

    active = key;

    document.querySelectorAll('[data-view]').forEach(el => {
        el.hidden = el.dataset.view !== key;
    });

    document.querySelectorAll('#modules button').forEach(b => {

        b.classList.toggle(
            'active',
            b.dataset.go === key
        );

        b.setAttribute(
            'aria-current',
            b.dataset.go === key ? 'page' : 'false'
        );

    });

    $('crumb').textContent =
        nav.find(n => n[0] === key)?.[1] || 'Inicio';

    document.body.classList.remove('menu-open');

}

function nav() {

    const n = publicPage
        ? []
        : isAdmin()
            ? adminNav
            : adminPage
                ? [['profile', 'Iniciar sesión']]
                : driverNav;

    const k = n.map(x => x[0]).join();

    if (k !== navKey) {

        navKey = k;

        $('modules').innerHTML = n.map(
            ([key, label]) => `
                <button data-go="${key}">
                    ${esc(label)}
                </button>
            `
        ).join('');

        showView(
            adminPage && !isAdmin()
                ? 'profile'
                : active
        );

    }

}

function metric(n, v) {

    return `
        <div class="metric">
            <small>${esc(n)}</small>
            <strong>${esc(v)}</strong>
        </div>
    `;

}


function render() {

    nav();

    $('demo').hidden = !data.demo;

    const spaces = data.spaces || [];
    const online = data.online === true;
    const total = spaces.length;

    const occupied = spaces.filter(
        s => s.occupied
    ).length;

    const free = availableSpaces();

    const pct = total
        ? Math.round(occupied / total * 100)
        : 0;

    const direct = Number.isInteger(data.available)
        ? Math.max(0, data.available)
        : null;

    // Encabezado según la interfaz.

    $('hero').innerHTML = `

        <h1>
            ${
                publicPage
                    ? 'Disponibilidad del estacionamiento'
                    : isAdmin()
                        ? 'Centro de operaciones'
                        : adminPage
                            ? 'Administración'
                            : 'Encuentra tu espacio'
            }
        </h1>

        <p class="${online ? 'good' : 'bad'}">
            ${
                online
                    ? (
                        data.source === 'camara'
                            ? 'Monitoreo activo'
                            : 'Fuente de demostración activa'
                    )
                    : 'Disponibilidad sin confirmar · Reservas suspendidas'
            }
        </p>

        <div class="metrics">

            ${metric(
                'Libres físicamente',
                online ? total - occupied : '—'
            )}

            ${metric(
                'Cupos directos',
                online ? (direct ?? '—') : '—'
            )}

            ${
                !publicPage
                    ? metric(
                        'Ocupados',
                        online ? occupied : '—'
                    ) + metric(
                        'Ocupación física',
                        online ? pct + '%' : '—'
                    )
                    : ''
            }

        </div>

    `;


    if (!free.some(s => s.id === selected)) {
        selected = free[0]?.id ?? null;
    }


    $('map').innerHTML = spaces.map(s => {

        const state = !online
            ? 'unknown'
            : s.occupied
                ? 'occupied'
                : s.blocked
                    ? 'blocked'
                    : (s.assigned ?? (s.visit != null))
                        ? 'assigned'
                        : 'free';

        const label = {
            unknown: 'Sin confirmar',
            occupied: 'Ocupado',
            blocked: 'Mantenimiento',
            assigned: 'Comprometido',
            free: 'Libre'
        }[state];

        const selectable =
            !adminPage &&
            !publicPage &&
            state === 'free';

        return `

            <button
                class="space ${state} ${
                    selectable && selected === s.id
                        ? 'selected'
                        : ''
                }"
                style="grid-area:p${Number(s.id)}"
                data-space="${Number(s.id)}"
                ${
                    selectable
                        ? `aria-pressed="${selected === s.id}"`
                        : 'disabled'
                }
            >

                <strong>${p(s.id)}</strong>

                ${label}

            </button>

        `;

    }).join('');

    
    $('mapHint').textContent = online
        ? 'Selecciona un espacio disponible. Puedes cambiar tu elección.'
        : 'La disponibilidad no puede confirmarse en este momento.';

    $('suggestion').textContent = '';

    if (!adminPage && !publicPage) {

        if (!online) {

            $('suggestion').innerHTML = `

                <div class="alert-line">

                    <b>Monitoreo no disponible</b>

                    <p>
                        Espera a que se restablezca la conexión.
                    </p>

                </div>

            `;

        } else if (free.length === 0) {

            $('suggestion').innerHTML = `

                <div class="assistant">

                    <b>No hay espacios disponibles</b>

                    <p>
                        Consulta las reservaciones y la fila virtual.
                    </p>

                    <button data-go="reserve">
                        Consultar disponibilidad
                    </button>

                </div>

            `;

        } else if (selected !== null) {

            $('suggestion').innerHTML = `

                <div class="assistant">

                    <b>
                        Espacio recomendado: ${p(free[0].id)}
                    </b>

                    <p>
                        Tu destino elegido: ${p(selected)}
                    </p>

                    <p>
                        Puedes estacionarte en cualquier otro
                        espacio habilitado y disponible.
                    </p>

                    <small>
                        Esta selección no reserva un espacio
                        exclusivo. La disponibilidad puede
                        cambiar antes de llegar.
                    </small>

                </div>

            `;

        }

    }

   
    $('overview').hidden = !isAdmin();

    $('donut').innerHTML = online
        ? `
            <div class="donut" style="--pct:${pct}%">
                <span>${pct}%</span>
            </div>
        `
        : '<p>Sin lectura confiable.</p>';

    $('overviewStats').innerHTML =

        row(
            'Ocupados',
            online ? occupied : '—'
        ) +

        row(
            'Bloqueados',
            spaces.filter(s => s.blocked).length
        ) +

        row(
            'Cupos directos',
            online ? direct ?? '—' : '—'
        );

    $('quick').hidden = !isAdmin();

    $('driverCTA').hidden =
        adminPage || publicPage;

    $('adminInsights').hidden = !isAdmin();

    
    const a = data.analytics || {};

    const alerts =
        a.alerts || (a.alert ? [a.alert] : []);

    $('quickAlerts').innerHTML = (

        !online
            ? ['Cámara sin lectura confiable.']
            : alerts.length
                ? alerts
                : ['Sin recomendaciones adicionales.']

    ).map(x => `

        <div class="alert-line">
            ${esc(x)}
        </div>

    `).join('');

    
    $('loginForm').hidden = !!data.user;
    $('logout').hidden = !data.user;
    $('support').hidden = !isDriver();

    if (!data.user) {

        $('account').innerHTML = adminPage

            ? `
                <p>
                    Inicia sesión con tu cuenta administrativa.
                </p>
            `

            : `
                <p>
                    Consulta la disponibilidad libremente.
                    Inicia sesión para reservar.
                </p>
            `;

    } else if (

        (adminPage && role() !== 'admin') ||

        (!adminPage &&
            !publicPage &&
            role() !== 'driver')

    ) {

        $('account').innerHTML = `

            <div class="alert-line">

                <b>
                    Estás utilizando otra clase de cuenta.
                </b>

                <p>
                    Cierra sesión e inicia con la cuenta
                    correspondiente a este portal.
                </p>

            </div>

        `;

    } else {

        $('account').innerHTML = `

            <p>
                <b>${esc(data.user.name)}</b>
            </p>

            <p>
                ${esc(data.user.carnet || 'Administrador')}
            </p>

        `;

    }


    if (isDriver()) {

        renderReserve();

    } else {

        $('reserveState').innerHTML = `

            <p>
                Inicia sesión con tu cuenta institucional.
            </p>

            <button data-go="profile">
                Iniciar sesión
            </button>

        `;

        $('queueState').textContent = '';
        $('reserveActions').textContent = '';

    }

    // Información administrativa.

    if (isAdmin()) {

        renderAdmin();
        renderInsights();
        loadHistory();

    } else {

        occupancyHistory = [];
        historyUpdated = 0;

        for (const id of [
            'adminKpis',
            'homeTrend',
            'homeRotation',
            'reportTrend'
        ]) {
            $(id).textContent = '';
        }

        for (const id of [
            'maintenance',
            'incidents',
            'allreservations',
            'allqueue',
            'reports',
            'rotation',
            'events'
        ]) {
            $(id).textContent = '';
        }

        $('camera').hidden = true;
        $('camera').removeAttribute('src');

        settingsLoaded = false;

    }

}


function renderReserve() {

    const r = (data.reservations || []).find(
        x => x.status === 'active'
    );

    const q = (data.queue || []).find(
        x => ['waiting', 'offered'].includes(x.status)
    );

    $('reserveState').innerHTML = r

        ? `

            <div class="metric">

                <small>Reserva activa</small>

                <div
                    class="countdown"
                    data-expiry="${Number(r.expires)}"
                >
                    —
                </div>

                <p>
                    Al llegar, confirma desde aquí.
                    Puedes cambiar tu destino en el mapa.
                </p>

            </div>

        `

        : '<p>No tienes una reserva activa.</p>';

    $('queueState').innerHTML = q

        ? `

            <p>
                ${
                    q.status === 'offered'
                        ? 'Cupo ofrecido'
                        : 'En espera · posición ' +
                            esc(q.position ?? '—')
                }
            </p>

            ${
                q.status === 'offered'

                    ? `
                        <div
                            class="countdown"
                            data-expiry="${Number(q.expires)}"
                        >
                            —
                        </div>
                    `

                    : ''
            }

        `

        : '';

    $('reserveActions').innerHTML =

        '<div class="actions">' +

        (

            r

                ? button(
                    'Cancelar reserva',
                    'cancel',
                    r.id
                ) +

                (
                    data.online
                        ? button(
                            'Ya llegué',
                            'arrive',
                            r.id
                        )
                        : ''
                )

                : q

                    ? (

                        q.status === 'offered' && data.online

                            ? button(
                                'Aceptar cupo',
                                'accept',
                                q.id
                            )

                            : ''

                    ) +

                    button(
                        'Salir de la fila',
                        'leavequeue'
                    )

                    : data.online

                        ? (

                            data.reservable

                                ? button(
                                    'Reservar cupo',
                                    'reserve'
                                )

                                : button(
                                    'Entrar a fila virtual',
                                    'queue'
                                )

                        )

                        : ''

        ) +

        '</div>';

    tick();

}


function renderAdmin() {

    const a = data.analytics || {};


    $('cameraStatus').textContent = data.online
        ? 'Última imagen procesada'
        : 'Fuente desconectada';

    if (active === 'monitor' && data.online) {

        $('camera').hidden = false;

        $('camera').src =
            '/api/imagen?t=' + Date.now();

    } else {

        $('camera').hidden = true;

    }


    list('maintenance', data.spaces, s => item(

        `${p(s.id)} · ${
            s.occupied
                ? 'Ocupado'
                : s.blocked
                    ? 'Mantenimiento'
                    : 'Libre'
        }`,

        data.online &&
        !s.occupied &&
        !(s.assigned ?? (s.visit != null))

            ? button(
                s.blocked ? 'Habilitar' : 'Bloquear',
                'block',
                s.id
            )

            : ''

    ));


    list('incidents', data.incidents, v => item(

        esc(v.description) + ' · ' +
        (v.resolved ? 'Resuelta' : 'Abierta'),

        v.resolved
            ? ''
            : button('Resolver', 'resolve', v.id)

    ));


    list(

        'allreservations',

        (data.allreservations || []).filter(
            v => v.status === 'active'
        ),

        v => item(
            'Reserva #' +
            esc(v.id) +
            ' · vence ' +
            fmt(v.expires)
        )

    );


    list(

        'allqueue',

        (data.allqueue || []).filter(
            v => ['waiting', 'offered'].includes(v.status)
        ),

        v => item(

            'Solicitud #' +
            esc(v.id) +
            ' · ' +

            (
                v.status === 'offered'
                    ? 'Oferta'
                    : 'En espera'
            )

        )

    );


    list(

        'events',

        a.history ?? data.events,

        v => item(

            esc(fmt(v.created)) +
            ' · ' +
            esc(v.kind) +
            ' · ' +
            esc(v.detail)

        )

    );


    if (!settingsLoaded) {

        for (const k of ['limit', 'minutes']) {

            $('settingsForm').elements[k].value =
                data[k] ?? '';

        }

        settingsLoaded = true;

    }

}


const validNum = v =>
    typeof v === 'number' &&
    Number.isFinite(v) &&
    v >= 0;

const displayNum = v =>
    validNum(v) ? v : '—';


function rotationChart(rows) {

    if (!Array.isArray(rows) || !rows.length) {

        return '<p>Sin registros de rotación.</p>';

    }

    const values = rows.filter(v =>

        validNum(v.total) &&
        Number.isInteger(v.space) &&
        v.space >= 1 &&
        v.space <= 6

    ).sort((a, b) => a.space - b.space);

    if (!values.length) {

        return '<p>Sin registros válidos.</p>';

    }

    const max = Math.max(
        1,
        ...values.map(v => v.total)
    );

    return values.map(v => `

        <div class="rotation-row">

            <b>${p(v.space)}</b>

            <progress

                max="${max}"

                value="${v.total}"

                aria-label="${p(v.space)}:
                ${v.total} visitas registradas"

            ></progress>

            <b>${v.total}</b>

        </div>

    `).join('') +

    `
        <p class="chart-note">
            Visitas con estacionamiento registradas
            por el servidor.
        </p>
    `;

}


function trendChart() {

    const records = occupancyHistory

        .filter(v =>

            validNum(v.ocupados) &&
            v.ocupados <= 6 &&
            Number.isFinite(Date.parse(v.fecha))

        )

        .sort(
            (a, b) =>
                Date.parse(a.fecha) -
                Date.parse(b.fecha)
        )

        .slice(-24);

    if (!records.length) {

        return `

            <p>
                Sin historial de ocupación disponible.
                No se generan datos artificiales.
            </p>

        `;

    }

    const first = Date.parse(records[0].fecha);

    const last = Date.parse(
        records.at(-1).fecha
    );

    const span = Math.max(1, last - first);

    const x = v =>

        32 + 264 *
        (Date.parse(v.fecha) - first) / span;

    const y = v =>

        118 - 96 * v.ocupados / 6;

    const points = records.map(

        v => `${x(v)},${y(v)}`

    ).join(' ');

    const dateLabel = v =>

        new Date(v).toLocaleString('es-SV', {

            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'

        });

    return `

        <svg
            class="trend-svg"
            viewBox="0 0 320 144"
            role="img"
            aria-label="Ocupación registrada de cero a seis espacios"
        >

            ${[0, 2, 4, 6].map(n => `

                <line

                    x1="32"
                    x2="296"

                    y1="${118 - 16 * n}"
                    y2="${118 - 16 * n}"

                    stroke="#e3e8f2"

                />

                <text

                    x="22"
                    y="${122 - 16 * n}"

                    text-anchor="end"
                    fill="#69768d"
                    font-size="10"

                >
                    ${n}
                </text>

            `).join('')}

            <polyline

                points="${points}"

                stroke="#6554dc"
                stroke-width="2.5"
                fill="none"

            />

            ${records.map(v => `

                <circle

                    cx="${x(v)}"
                    cy="${y(v)}"

                    r="3"
                    fill="#6554dc"

                >

                    <title>

                        ${esc(dateLabel(v.fecha))}:
                        ${v.ocupados} ocupados

                    </title>

                </circle>

            `).join('')}

        </svg>

        <div class="chart-range">

            <span>
                ${esc(dateLabel(first))}
            </span>

            <span>
                ${esc(dateLabel(last))}
            </span>

        </div>

        <p class="chart-note">

            Últimos ${records.length} registros de cambios;
            no es un promedio horario ni una predicción.

        </p>

        <details>

            <summary>
                Ver datos de la gráfica
            </summary>

            ${records.map(v =>

                row(
                    dateLabel(v.fecha),
                    v.ocupados + ' ocupados'
                )

            ).join('')}

        </details>

    `;

}

function renderInsights() {

    if (!isAdmin()) return;

    const a = data.analytics || {};

    const s = a.statistics || {};

    const kpis = [

        [
            'Visitas finalizadas',
            displayNum(a.completed)
        ],

        [
            'Duración promedio',

            validNum(a.average_minutes) &&
            a.completed > 0

                ? a.average_minutes + ' min'

                : '—'
        ],

        [
            'Reservas vencidas',
            displayNum(a.expired)
        ],

        [
            'Incidencias abiertas',
            displayNum(a.incidents)
        ],

        [
            'Usuarios en espera',
            displayNum(a.waiting)
        ],

        [
            'Bloqueados',
            displayNum(a.blocked)
        ],

        [
            'Asignados',
            displayNum(a.assigned)
        ],

        [
            'Reservas / ofertas',
            displayNum(a.holds ?? data.holds)
        ],

        [
            'Disponibilidad física',

            data.online &&
            validNum(s.porcentaje_disponibilidad)

                ? s.porcentaje_disponibilidad + '%'

                : '—'
        ],

        [
            'Capacidad',
            displayNum(s.total ?? data.spaces?.length)
        ]

    ];

    $('adminKpis').innerHTML =

        kpis.slice(0, 8)

            .map(v => metric(...v))

            .join('');

    $('reports').innerHTML =

        kpis.map(v => metric(...v)).join('');

    $('rotation').innerHTML =

        $('homeRotation').innerHTML =

            rotationChart(a.rotation);

    $('reportTrend').innerHTML =

        $('homeTrend').innerHTML =

            trendChart();

}


async function loadHistory() {

    if (

        historyBusy ||

        Date.now() - historyUpdated < 15000 ||

        !isAdmin()

    ) return;

    historyBusy = true;

    historyUpdated = Date.now();

    try {

        const r = await fetch('/api/historial', {

            cache: 'no-store'

        });

        if (!r.ok) throw Error();

        const j = await r.json();

        if (isAdmin()) {

            occupancyHistory =

                Array.isArray(j.historial)

                    ? j.historial.filter(

                        v =>
                            !v.fuente ||
                            v.fuente === data.source

                    )

                    : [];

            renderInsights();

        }

    } catch {

        occupancyHistory = [];

        if (isAdmin()) {

            renderInsights();

        }

    } finally {

        historyBusy = false;

    }

}


function tick() {

    document.querySelectorAll(
        '[data-expiry]'
    ).forEach(e => {

        let n = Math.max(

            0,

            Math.ceil(

                Number(e.dataset.expiry) -
                Date.now() / 1000

            )

        );

        e.textContent = Number.isFinite(n)

            ? `${Math.floor(n / 60)}:${
                String(n % 60).padStart(2, '0')
            }`

            : '—';

    });

}

function notice(s) {

    $('notice').textContent = s;

}

// ==========================================
// CONSULTA DEL ESTADO DEL SERVIDOR
// FUNCIÓN CORREGIDA
// ==========================================

async function refresh() {

    if (loading) return;

    loading = true;

    try {

        const response = await fetch('/api/estado', {

            cache: 'no-store'

        });

        if (!response.ok) {

            throw new Error(
                'No se pudo consultar el estacionamiento.'
            );

        }

        const next = await response.json();

        if (!Array.isArray(next.spaces)) {

            throw new Error(
                'El servidor todavía no proporciona los datos del portal.'
            );

        }

        data = next;

        render();

    } catch (error) {


        const previousSpaces = Array.isArray(data.spaces)

            ? data.spaces

            : [];

        data = {

            demo: data.demo === true,

            source: data.source,

            online: false,

            user: null,

            available: null,

            reservable: false,

            spaces: previousSpaces.map(space => ({

                id: space.id,

                occupied: false,

                blocked: false,

                assigned: false

            }))

        };

        occupancyHistory = [];

        historyUpdated = 0;

        render();

        notice(error.message);

    } finally {

        loading = false;

    }

}


async function act(action, params = {}) {

    if (busy) return;

    busy = true;

    try {

        const r = await fetch('/api/action', {

            method: 'POST',

            headers: {

                'Content-Type': 'application/json',

                ...(data.csrf

                    ? {
                        'X-CSRF-Token': data.csrf
                    }

                    : {})

            },

            body: JSON.stringify({

                action,

                ...params

            })

        });

        const j = await r.json();

        if (!r.ok || j.ok !== true) {

            throw Error(
                j.error || 'No se completó la operación'
            );

        }

        notice(
            j.message || 'Operación realizada'
        );

        if (

            action === 'logout' ||

            action === 'login'

        ) {

            settingsLoaded = false;

        }

        await refresh();

        if (action === 'login') {

            showView('home');

        }

        if (action === 'arrive') {

            showView('home');

        }

    } catch (e) {

        notice(e.message);

    } finally {

        busy = false;

    }

}


document.body.classList.toggle(

    'public',

    publicPage

);

document.body.classList.toggle(

    'driver-mode',

    !adminPage && !publicPage

);

$('menuToggle').onclick = () =>

    document.body.classList.toggle('menu-open');

$('camera').onerror = () => {

    $('camera').hidden = true;

    $('cameraStatus').textContent =
        'Imagen no disponible';

};


document.addEventListener('click', e => {

    const b = e.target.closest('button');

    if (!b) return;


    if (b.dataset.go) {

        showView(b.dataset.go);

        if (active === 'monitor') {

            refresh();

        }

    }


    if (

        b.dataset.space &&

        availableSpaces().some(

            s => s.id === Number(b.dataset.space)

        )

    ) {

        selected = Number(b.dataset.space);

        render();

    }


    if (b.dataset.action) {

        const a = b.dataset.action;

        if (

            ['cancel', 'block', 'resolve'].includes(a) &&

            !confirm('¿Confirmar esta operación?')

        ) return;

        act(a, {

            ...(b.dataset.id

                ? {
                    id: Number(b.dataset.id)
                }

                : {}),

            ...(a === 'arrive'

                ? {
                    preferred_space: selected
                }

                : {})

        });

    }


    if (b.dataset.legal) {

        openLegal(b.dataset.legal);

    }

});

for (const [id, action] of [

    ['loginForm', 'login'],

    ['reportForm', 'report'],

    ['settingsForm', 'settings']

]) {

    $(id).onsubmit = e => {

        e.preventDefault();

        act(

            action,

            Object.fromEntries(

                new FormData(e.target)

            )

        );

    };

}

const legal = {

    privacy: [

        'Privacidad',

        'Prototipo académico con cuentas ficticias. ' +

        'Se prevé tratar identificador, nombre, sesión, ' +

        'reservas, solicitudes de espera e incidencias ' +

        'para gestionar cupos. No ingreses datos reales. ' +

        'El equipo debe eliminar los registros de prueba ' +

        'al finalizar la evaluación, salvo evidencias ' +

        'anonimizadas. Para solicitudes, contacta al ' +

        'equipo durante la feria. No existe integración ' +

        'oficial con la universidad.'

    ],

    cookies: [

        'Cookies y permisos',

        'La sesión requiere una cookie del servidor; ' +

        'el aviso se recuerda en localStorage. ' +

        'No hay publicidad ni rastreo comercial en ' +

        'esta interfaz. No solicita cámara, micrófono, ' +

        'GPS ni contactos. La cámara de la maqueta ' +

        'funciona fuera del navegador.'

    ],

    terms: [

        'Términos de uso',

        'Consulta los datos antes de llegar. ' +

        'Usa una sola reserva y cancélala si no la necesitas. ' +

        'Respeta las reglas físicas del estacionamiento. ' +

        'La recomendación no concede exclusividad ni ' +

        'verifica identidad vehicular.'

    ],

    notice: [

        'Aviso legal y autores',

        'PARKVISION UNIVERSITY · Prototipo académico ' +

        'independiente, 2026. Equipo: ' +

        'Xiomara Elizabeth Alfaro Ortez (integración), ' +

        'Oscar Alberto Benavides Zelaya (identidad), ' +

        'Alejandro Rafael Estrada Márquez (cámara), ' +

        'Erick Abel León Amaya (analítica), ' +

        'María Fernanda Orellana Argueta (interfaz), ' +

        'Carlos David Quinteros Iraheta (visión artificial). ' +

        'Confirmar créditos con el equipo antes de publicar.'

    ],

    security: [

        'Seguridad',

        'La autorización y las validaciones deben ' +

        'realizarse en el servidor. No compartas contraseñas. ' +

        'Reporta problemas al equipo sin publicar datos ' +

        'personales. El prototipo requiere revisión técnica ' +

        'antes de un despliegue real.'

    ],

    camera: [

        'Procesamiento de imágenes',

        'La cámara se orienta a la maqueta para detectar ' +

        'espacios ocupados. No identifica rostros ni placas. ' +

        'Los datos pueden quedar desactualizados por ' +

        'desconexión o iluminación. No grabar asistentes ' +

        'innecesariamente.'

    ],

    reservations: [

        'Condiciones de reservación',

        'La reserva representa capacidad lógica durante ' +

        'un tiempo limitado, no exclusividad física. ' +

        'Puede vencer o cancelarse. El conductor elige ' +

        'cualquier espacio libre habilitado. No existe ' +

        'barrera física ni verificación automática de ' +

        'identidad vehicular.'

    ],

    licenses: [

        'Tecnologías y licencias',

        'Python, Flask, OpenCV, NumPy, Pillow, SQLite ' +

        'y DroidCam. Cada tecnología conserva sus ' +

        'condiciones de licencia. Consultar versiones ' +

        'y avisos en la documentación técnica. Los textos ' +

        'legales son borradores académicos, no certificación jurídica.'

    ]

};


$('legalNav').innerHTML =

    Object.entries(legal).map(([k, v]) => `

        <button data-legal="${k}">

            ${esc(v[0])}

        </button>

    `).join('');


function openLegal(k) {

    if (!legal[k]) return;

    $('pvLegalTitle').textContent = legal[k][0];

    $('pvLegalBody').textContent = legal[k][1];

    if (k === 'cookies') {

        const b = document.createElement('button');

        b.textContent = 'Restablecer aviso';

        b.onclick = () => {

            try {

                localStorage.removeItem('pv_privacy_v2');

            } catch {


            }

            $('pvCookieBanner').hidden = publicPage;

            $('pvLegalDialog').close();

        };

        $('pvLegalBody').append(

            document.createElement('p'),

            b

        );

    }

    $('pvLegalDialog').showModal();

}


$('pvLegalClose').onclick = () =>

    $('pvLegalDialog').close();


$('pvCookieDismiss').onclick = () => {

    try {

        localStorage.setItem(

            'pv_privacy_v2',

            '1'

        );

    } catch {


    }

    $('pvCookieBanner').hidden = true;

};

try {

    $('pvCookieBanner').hidden =

        publicPage ||

        localStorage.getItem('pv_privacy_v2') === '1';

} catch {

    $('pvCookieBanner').hidden = publicPage;

}

refresh();

// Actualización automática cada dos segundos.
setInterval(() => {

    if (!busy) {

        refresh();

    }

}, 2000);

// Actualización de contadores cada segundo.
setInterval(tick, 1000);

