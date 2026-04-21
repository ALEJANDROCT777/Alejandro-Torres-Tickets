"""
Sistema de Soporte Técnico v2 - TechNova Solutions
Aplicación Flask que permite gestionar tickets de soporte técnico.
Las credenciales de BD se obtienen de variables de entorno.
"""

import os
import time
import mysql.connector
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# ============================================================
# CONFIGURACIÓN DE BASE DE DATOS
# Las credenciales se obtienen de variables de entorno
# para no exponer información sensible en el código fuente
# ============================================================
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'admin'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'soportetecnico_db')
}


def get_db_connection():
    """Crea y retorna una conexión a la base de datos MySQL."""
    return mysql.connector.connect(**DB_CONFIG)


# ============================================================
# PLANTILLA HTML - Diseño claro con sidebar de navegación
# Interfaz funcional accesible desde el navegador
# ============================================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HelpDesk - TechNova Solutions</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&family=Fira+Code:wght@400;500&display=swap');

        * { margin: 0; padding: 0; box-sizing: border-box; }

        :root {
            --bg: #F4F1EE;
            --sidebar-bg: #2D3142;
            --sidebar-text: #BFC0C0;
            --sidebar-active: #EF8354;
            --card: #FFFFFF;
            --border: #E0DCD8;
            --text: #2D3142;
            --text-light: #7A7D8B;
            --primary: #4F5D75;
            --accent: #EF8354;
            --accent-hover: #D6703F;
            --success: #06D6A0;
            --warning: #FFD166;
            --danger: #EF476F;
            --radius: 8px;
        }

        body {
            font-family: 'Source Sans 3', sans-serif;
            background: var(--bg);
            color: var(--text);
            display: flex;
            min-height: 100vh;
        }

        /* Sidebar */
        .sidebar {
            width: 240px;
            background: var(--sidebar-bg);
            padding: 1.5rem 0;
            position: fixed;
            height: 100vh;
            overflow-y: auto;
        }

        .sidebar-brand {
            padding: 0 1.5rem 1.5rem;
            border-bottom: 1px solid rgba(255,255,255,0.08);
            margin-bottom: 1rem;
        }

        .sidebar-brand h1 {
            font-size: 1.3rem;
            color: #FFFFFF;
            font-weight: 700;
        }

        .sidebar-brand span {
            font-size: 0.75rem;
            color: var(--sidebar-text);
        }

        .nav-item {
            display: block;
            width: 100%;
            padding: 0.75rem 1.5rem;
            background: none;
            border: none;
            color: var(--sidebar-text);
            font-family: inherit;
            font-size: 0.95rem;
            text-align: left;
            cursor: pointer;
            transition: all 0.15s;
            border-left: 3px solid transparent;
        }

        .nav-item:hover {
            background: rgba(255,255,255,0.05);
            color: #FFFFFF;
        }

        .nav-item.active {
            color: var(--sidebar-active);
            border-left-color: var(--sidebar-active);
            background: rgba(239,131,84,0.08);
        }

        .nav-label {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 1.2px;
            color: rgba(255,255,255,0.3);
            padding: 1.2rem 1.5rem 0.5rem;
            font-weight: 600;
        }

        /* Main content */
        .main {
            margin-left: 240px;
            flex: 1;
            padding: 2rem;
            min-height: 100vh;
        }

        .page-header {
            margin-bottom: 1.5rem;
        }

        .page-header h2 {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--text);
        }

        .page-header p {
            font-size: 0.9rem;
            color: var(--text-light);
            margin-top: 0.3rem;
        }

        /* Sections */
        .section { display: none; }
        .section.active { display: block; }

        /* Cards */
        .card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }

        .card h3 {
            font-size: 1rem;
            font-weight: 600;
            color: var(--primary);
            margin-bottom: 1rem;
            padding-bottom: 0.75rem;
            border-bottom: 2px solid var(--bg);
        }

        /* Forms */
        .row { display: flex; gap: 1rem; margin-bottom: 0.8rem; }
        .row > .field { flex: 1; }

        .field { margin-bottom: 0.8rem; }

        .field label {
            display: block;
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--text-light);
            margin-bottom: 0.3rem;
        }

        .field input, .field select, .field textarea {
            width: 100%;
            padding: 0.55rem 0.75rem;
            border: 1px solid var(--border);
            border-radius: 6px;
            font-family: inherit;
            font-size: 0.9rem;
            color: var(--text);
            background: var(--bg);
            transition: border-color 0.2s;
        }

        .field input:focus, .field select:focus, .field textarea:focus {
            outline: none;
            border-color: var(--accent);
            background: #FFF;
        }

        .field textarea { resize: vertical; min-height: 75px; }

        .btn {
            padding: 0.55rem 1.3rem;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-family: inherit;
            font-size: 0.9rem;
            font-weight: 600;
            transition: all 0.15s;
        }

        .btn-primary {
            background: var(--accent);
            color: #FFF;
        }

        .btn-primary:hover { background: var(--accent-hover); }

        /* Table */
        .tbl-container {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            overflow: hidden;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }

        table { width: 100%; border-collapse: collapse; }

        th {
            background: var(--primary);
            color: #FFF;
            padding: 0.65rem 1rem;
            text-align: left;
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }

        td {
            padding: 0.65rem 1rem;
            font-size: 0.88rem;
            border-bottom: 1px solid var(--border);
            color: var(--text);
        }

        tr:last-child td { border-bottom: none; }
        tr:hover td { background: var(--bg); }

        /* Tags */
        .tag {
            display: inline-block;
            padding: 0.15rem 0.55rem;
            border-radius: 4px;
            font-size: 0.72rem;
            font-weight: 600;
            font-family: 'Fira Code', monospace;
            letter-spacing: 0.3px;
        }

        .tag-alta { background: #FDECEA; color: var(--danger); }
        .tag-media { background: #FFF8E1; color: #E6A500; }
        .tag-baja { background: #E8F8F0; color: #059669; }
        .tag-abierto { background: #EDE9FE; color: #7C3AED; }
        .tag-en_progreso { background: #FFF8E1; color: #E6A500; }
        .tag-resuelto { background: #E8F8F0; color: #059669; }

        /* Result messages */
        .result {
            padding: 0.8rem 1rem;
            border-radius: 6px;
            margin-top: 0.8rem;
            font-family: 'Fira Code', monospace;
            font-size: 0.82rem;
            white-space: pre-wrap;
            display: none;
        }

        .result.success {
            background: #E8F8F0;
            border-left: 3px solid var(--success);
            color: #065F46;
            display: block;
        }

        .result.error {
            background: #FDECEA;
            border-left: 3px solid var(--danger);
            color: #9B1C31;
            display: block;
        }

        /* Stats bar */
        .stats {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
        }

        .stat-card {
            flex: 1;
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 1rem 1.2rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }

        .stat-card .stat-num {
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--accent);
        }

        .stat-card .stat-label {
            font-size: 0.78rem;
            color: var(--text-light);
            margin-top: 0.2rem;
        }

        @media (max-width: 768px) {
            .sidebar { display: none; }
            .main { margin-left: 0; }
            .row { flex-direction: column; gap: 0; }
            .stats { flex-direction: column; }
        }
    </style>
</head>
<body>
    <nav class="sidebar">
        <div class="sidebar-brand">
            <h1>HelpDesk</h1>
            <span>TechNova Solutions</span>
        </div>
        <div class="nav-label">Principal</div>
        <button class="nav-item active" onclick="showSection('dashboard')">Dashboard</button>
        <button class="nav-item" onclick="showSection('nuevo')">Nuevo Ticket</button>
        <div class="nav-label">Gestión</div>
        <button class="nav-item" onclick="showSection('asignar')">Asignar Ticket</button>
        <button class="nav-item" onclick="showSection('estado')">Cambiar Estado</button>
        <div class="nav-label">Registros</div>
        <button class="nav-item" onclick="showSection('tecnicos')">Técnicos</button>
        <button class="nav-item" onclick="showSection('clientes')">Clientes</button>
    </nav>

    <div class="main">
        <!-- DASHBOARD -->
        <div id="sec-dashboard" class="section active">
            <div class="page-header">
                <h2>Dashboard</h2>
                <p>Vista general de tickets abiertos</p>
            </div>
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-num" id="stat-total">0</div>
                    <div class="stat-label">Tickets abiertos</div>
                </div>
                <div class="stat-card">
                    <div class="stat-num" id="stat-alta" style="color: var(--danger)">0</div>
                    <div class="stat-label">Prioridad alta</div>
                </div>
                <div class="stat-card">
                    <div class="stat-num" id="stat-sin" style="color: var(--primary)">0</div>
                    <div class="stat-label">Sin asignar</div>
                </div>
            </div>
            <div class="tbl-container">
                <table>
                    <thead>
                        <tr><th>ID</th><th>Título</th><th>Cliente</th><th>Técnico</th><th>Prioridad</th><th>Estado</th><th>Fecha</th></tr>
                    </thead>
                    <tbody id="tickets-body">
                        <tr><td colspan="7" style="text-align:center; color: var(--text-light); padding: 2rem">Cargando tickets...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <!-- NUEVO TICKET -->
        <div id="sec-nuevo" class="section">
            <div class="page-header">
                <h2>Nuevo Ticket</h2>
                <p>Abrir un reporte de soporte técnico</p>
            </div>
            <div class="card">
                <h3>Datos del ticket</h3>
                <form onsubmit="crearTicket(event)">
                    <div class="row">
                        <div class="field">
                            <label>ID del Cliente</label>
                            <input type="number" id="t-cliente" required min="1" placeholder="Ej: 1">
                        </div>
                        <div class="field">
                            <label>Prioridad</label>
                            <select id="t-prioridad">
                                <option value="1">Alta</option>
                                <option value="2">Media</option>
                                <option value="3" selected>Baja</option>
                            </select>
                        </div>
                    </div>
                    <div class="field">
                        <label>Título del problema</label>
                        <input type="text" id="t-titulo" required maxlength="200" placeholder="Descripción breve del problema">
                    </div>
                    <div class="field">
                        <label>Descripción detallada</label>
                        <textarea id="t-desc" required placeholder="Explique el problema con detalle..."></textarea>
                    </div>
                    <button type="submit" class="btn btn-primary">Crear Ticket</button>
                </form>
                <div id="msg-ticket" class="result"></div>
            </div>
        </div>

        <!-- ASIGNAR -->
        <div id="sec-asignar" class="section">
            <div class="page-header">
                <h2>Asignar Ticket</h2>
                <p>Vincular un ticket con un técnico</p>
            </div>
            <div class="card">
                <h3>Asignación</h3>
                <form onsubmit="asignarTicket(event)">
                    <div class="row">
                        <div class="field">
                            <label>ID del Ticket</label>
                            <input type="number" id="a-ticket" required min="1">
                        </div>
                        <div class="field">
                            <label>ID del Técnico</label>
                            <input type="number" id="a-tecnico" required min="1">
                        </div>
                    </div>
                    <button type="submit" class="btn btn-primary">Asignar</button>
                </form>
                <div id="msg-asignar" class="result"></div>
            </div>
        </div>

        <!-- ESTADO -->
        <div id="sec-estado" class="section">
            <div class="page-header">
                <h2>Cambiar Estado</h2>
                <p>Actualizar el progreso de un ticket</p>
            </div>
            <div class="card">
                <h3>Actualización de estado</h3>
                <form onsubmit="actualizarEstado(event)">
                    <div class="row">
                        <div class="field">
                            <label>ID del Ticket</label>
                            <input type="number" id="e-ticket" required min="1">
                        </div>
                        <div class="field">
                            <label>Nuevo Estado</label>
                            <select id="e-estado">
                                <option value="abierto">Abierto</option>
                                <option value="en_progreso">En Progreso</option>
                                <option value="resuelto">Resuelto</option>
                            </select>
                        </div>
                    </div>
                    <button type="submit" class="btn btn-primary">Actualizar</button>
                </form>
                <div id="msg-estado" class="result"></div>
            </div>
        </div>

        <!-- TÉCNICOS -->
        <div id="sec-tecnicos" class="section">
            <div class="page-header">
                <h2>Técnicos</h2>
                <p>Gestión del equipo de soporte</p>
            </div>
            <div class="card">
                <h3>Registrar técnico</h3>
                <form onsubmit="crearTecnico(event)">
                    <div class="row">
                        <div class="field">
                            <label>Nombre completo</label>
                            <input type="text" id="tc-nombre" required placeholder="Nombre del técnico">
                        </div>
                        <div class="field">
                            <label>Especialidad</label>
                            <input type="text" id="tc-especialidad" required placeholder="Ej: Redes, Hardware">
                        </div>
                    </div>
                    <button type="submit" class="btn btn-primary">Registrar</button>
                </form>
                <div id="msg-tecnico" class="result"></div>
            </div>
            <div class="tbl-container">
                <table>
                    <thead><tr><th>ID</th><th>Nombre</th><th>Especialidad</th></tr></thead>
                    <tbody id="tecnicos-body">
                        <tr><td colspan="3" style="text-align:center; color: var(--text-light); padding: 2rem">Cargando...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <!-- CLIENTES -->
        <div id="sec-clientes" class="section">
            <div class="page-header">
                <h2>Clientes</h2>
                <p>Gestión de usuarios del sistema</p>
            </div>
            <div class="card">
                <h3>Registrar cliente</h3>
                <form onsubmit="crearCliente(event)">
                    <div class="row">
                        <div class="field">
                            <label>Nombre completo</label>
                            <input type="text" id="cl-nombre" required placeholder="Nombre del cliente">
                        </div>
                        <div class="field">
                            <label>Correo electrónico</label>
                            <input type="email" id="cl-email" required placeholder="correo@ejemplo.com">
                        </div>
                    </div>
                    <button type="submit" class="btn btn-primary">Registrar</button>
                </form>
                <div id="msg-cliente" class="result"></div>
            </div>
            <div class="tbl-container">
                <table>
                    <thead><tr><th>ID</th><th>Nombre</th><th>Email</th></tr></thead>
                    <tbody id="clientes-body">
                        <tr><td colspan="3" style="text-align:center; color: var(--text-light); padding: 2rem">Cargando...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <script>
        // ============================================================
        // NAVEGACIÓN POR SIDEBAR
        // ============================================================
        function showSection(name) {
            document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
            document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
            document.getElementById('sec-' + name).classList.add('active');
            event.target.classList.add('active');
            if (name === 'dashboard') cargarTickets();
            if (name === 'tecnicos') cargarTecnicos();
            if (name === 'clientes') cargarClientes();
        }

        // ============================================================
        // FUNCIONES AUXILIARES
        // ============================================================
        function showResult(id, data, isError) {
            const el = document.getElementById(id);
            el.textContent = JSON.stringify(data, null, 2);
            el.className = 'result ' + (isError ? 'error' : 'success');
        }

        const prioMap = {1: 'alta', 2: 'media', 3: 'baja'};
        const prioLabel = {1: 'Alta', 2: 'Media', 3: 'Baja'};

        // Cargar tickets abiertos y actualizar stats
        async function cargarTickets() {
            try {
                const res = await fetch('/tickets');
                const data = await res.json();
                const tbody = document.getElementById('tickets-body');
                const tickets = data.tickets || [];

                // Actualizar estadísticas del dashboard
                document.getElementById('stat-total').textContent = tickets.length;
                document.getElementById('stat-alta').textContent = tickets.filter(t => t.prioridad === 1).length;
                document.getElementById('stat-sin').textContent = tickets.filter(t => !t.tecnico).length;

                if (tickets.length > 0) {
                    tbody.innerHTML = tickets.map(t => `
                        <tr>
                            <td>${t.id}</td>
                            <td>${t.titulo}</td>
                            <td>${t.cliente}</td>
                            <td>${t.tecnico || '<span style="color:var(--text-light)">Sin asignar</span>'}</td>
                            <td><span class="tag tag-${prioMap[t.prioridad]}">${prioLabel[t.prioridad]}</span></td>
                            <td><span class="tag tag-${t.estado}">${t.estado.replace('_', ' ')}</span></td>
                            <td style="color:var(--text-light)">${t.creado_en}</td>
                        </tr>
                    `).join('');
                } else {
                    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; color: var(--text-light); padding: 2rem">No hay tickets abiertos</td></tr>';
                }
            } catch (e) { console.error('Error:', e); }
        }

        // Crear ticket con tarea pesada
        async function crearTicket(e) {
            e.preventDefault();
            const btn = e.target.querySelector('button');
            btn.textContent = 'Procesando...';
            btn.disabled = true;
            try {
                const res = await fetch('/tickets', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        cliente_id: document.getElementById('t-cliente').value,
                        titulo: document.getElementById('t-titulo').value,
                        descripcion: document.getElementById('t-desc').value,
                        prioridad: document.getElementById('t-prioridad').value
                    })
                });
                const data = await res.json();
                showResult('msg-ticket', data, !res.ok);
                if (res.ok) e.target.reset();
            } catch (err) { showResult('msg-ticket', {error: err.message}, true); }
            finally { btn.textContent = 'Crear Ticket'; btn.disabled = false; }
        }

        async function asignarTicket(e) {
            e.preventDefault();
            try {
                const ticketId = document.getElementById('a-ticket').value;
                const res = await fetch(`/tickets/${ticketId}/asignar`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ tecnico_id: document.getElementById('a-tecnico').value })
                });
                const data = await res.json();
                showResult('msg-asignar', data, !res.ok);
                if (res.ok) e.target.reset();
            } catch (err) { showResult('msg-asignar', {error: err.message}, true); }
        }

        async function actualizarEstado(e) {
            e.preventDefault();
            try {
                const ticketId = document.getElementById('e-ticket').value;
                const res = await fetch(`/tickets/${ticketId}/estado`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ estado: document.getElementById('e-estado').value })
                });
                const data = await res.json();
                showResult('msg-estado', data, !res.ok);
                if (res.ok) e.target.reset();
            } catch (err) { showResult('msg-estado', {error: err.message}, true); }
        }

        async function crearTecnico(e) {
            e.preventDefault();
            try {
                const res = await fetch('/tecnicos', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        nombre: document.getElementById('tc-nombre').value,
                        especialidad: document.getElementById('tc-especialidad').value
                    })
                });
                const data = await res.json();
                showResult('msg-tecnico', data, !res.ok);
                if (res.ok) { e.target.reset(); cargarTecnicos(); }
            } catch (err) { showResult('msg-tecnico', {error: err.message}, true); }
        }

        async function cargarTecnicos() {
            try {
                const res = await fetch('/tecnicos');
                const data = await res.json();
                const tbody = document.getElementById('tecnicos-body');
                if (data.tecnicos && data.tecnicos.length > 0) {
                    tbody.innerHTML = data.tecnicos.map(t => `
                        <tr><td>${t.id}</td><td>${t.nombre}</td><td>${t.especialidad}</td></tr>
                    `).join('');
                } else {
                    tbody.innerHTML = '<tr><td colspan="3" style="text-align:center; color: var(--text-light); padding: 2rem">No hay técnicos registrados</td></tr>';
                }
            } catch (e) { console.error('Error:', e); }
        }

        async function crearCliente(e) {
            e.preventDefault();
            try {
                const res = await fetch('/clientes', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        nombre: document.getElementById('cl-nombre').value,
                        email: document.getElementById('cl-email').value
                    })
                });
                const data = await res.json();
                showResult('msg-cliente', data, !res.ok);
                if (res.ok) { e.target.reset(); cargarClientes(); }
            } catch (err) { showResult('msg-cliente', {error: err.message}, true); }
        }

        async function cargarClientes() {
            try {
                const res = await fetch('/clientes');
                const data = await res.json();
                const tbody = document.getElementById('clientes-body');
                if (data.clientes && data.clientes.length > 0) {
                    tbody.innerHTML = data.clientes.map(c => `
                        <tr><td>${c.id}</td><td>${c.nombre}</td><td>${c.email}</td></tr>
                    `).join('');
                } else {
                    tbody.innerHTML = '<tr><td colspan="3" style="text-align:center; color: var(--text-light); padding: 2rem">No hay clientes registrados</td></tr>';
                }
            } catch (e) { console.error('Error:', e); }
        }

        // Cargar dashboard al inicio
        cargarTickets();
    </script>
</body>
</html>
"""


# ============================================================
# RUTA 1 - GET / : Interfaz principal HTML
# ============================================================
@app.route('/')
def index():
    """Renderiza la interfaz principal del sistema."""
    return render_template_string(HTML_TEMPLATE)


# ============================================================
# RUTA 2 - POST /tickets : Crear un nuevo ticket de soporte
# Incluye la TAREA PESADA: simulación de notificación al área técnica
# ============================================================
@app.route('/tickets', methods=['POST'])
def crear_ticket():
    """
    Crea un nuevo ticket de soporte.
    Después de insertar el ticket, simula el envío de una notificación
    al área técnica con time.sleep(5), lo cual bloquea la respuesta.
    """
    conn = None
    try:
        # Obtener datos del request JSON
        data = request.get_json()
        cliente_id = data.get('cliente_id')
        titulo = data.get('titulo')
        descripcion = data.get('descripcion')
        prioridad = data.get('prioridad', 3)

        # Validar que todos los campos requeridos estén presentes
        if not all([cliente_id, titulo, descripcion]):
            return jsonify({'error': 'Faltan campos requeridos: cliente_id, titulo, descripcion'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # Insertar el ticket usando parámetros %s para prevenir SQL injection
        cursor.execute(
            "INSERT INTO tickets (cliente_id, titulo, descripcion, prioridad) VALUES (%s, %s, %s, %s)",
            (cliente_id, titulo, descripcion, prioridad)
        )
        conn.commit()
        ticket_id = cursor.lastrowid

        # ============================================================
        # TAREA PESADA: Simulación de notificación al área técnica
        # En producción esto sería un envío de email o mensaje a Slack.
        # El time.sleep(5) simula la latencia de este proceso externo.
        # Esto BLOQUEA el servidor durante 5 segundos por solicitud.
        # ============================================================
        print(f"[NOTIFICACION] Procesando alerta para ticket #{ticket_id}...")
        time.sleep(5)
        print(f"[NOTIFICACION] Alerta enviada correctamente - ticket #{ticket_id}")

        return jsonify({
            'mensaje': 'Ticket creado exitosamente',
            'ticket_id': ticket_id,
            'notificacion': 'Equipo técnico notificado'
        }), 201

    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        # Siempre cerrar la conexión para liberar recursos
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# RUTA 3 - GET /tickets : Consultar tickets abiertos por prioridad
# ============================================================
@app.route('/tickets', methods=['GET'])
def obtener_tickets():
    """
    Retorna todos los tickets abiertos (no resueltos),
    ordenados por prioridad de mayor a menor.
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Consulta con JOIN para obtener nombres de cliente y técnico
        cursor.execute("""
            SELECT t.id, t.titulo, t.descripcion, t.prioridad, t.estado,
                   t.creado_en, t.actualizado_en,
                   c.nombre AS cliente,
                   tc.nombre AS tecnico
            FROM tickets t
            JOIN clientes c ON t.cliente_id = c.id
            LEFT JOIN tecnicos tc ON t.tecnico_id = tc.id
            WHERE t.estado != 'resuelto'
            ORDER BY t.prioridad ASC, t.creado_en DESC
        """)

        tickets = cursor.fetchall()

        # Convertir fechas a string para serialización JSON
        for ticket in tickets:
            ticket['creado_en'] = str(ticket['creado_en'])
            ticket['actualizado_en'] = str(ticket['actualizado_en'])

        return jsonify({'tickets': tickets, 'total': len(tickets)})

    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# RUTA 4 - POST /tickets/<id>/asignar : Asignar ticket a técnico
# ============================================================
@app.route('/tickets/<int:ticket_id>/asignar', methods=['POST'])
def asignar_ticket(ticket_id):
    """Asigna un ticket existente a un técnico y cambia su estado a en_progreso."""
    conn = None
    try:
        data = request.get_json()
        tecnico_id = data.get('tecnico_id')

        if not tecnico_id:
            return jsonify({'error': 'Se requiere tecnico_id'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # Actualizar el ticket con el técnico asignado y cambiar estado
        cursor.execute(
            "UPDATE tickets SET tecnico_id = %s, estado = 'en_progreso' WHERE id = %s",
            (tecnico_id, ticket_id)
        )
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({'error': 'Ticket no encontrado'}), 404

        return jsonify({
            'mensaje': 'Ticket asignado exitosamente',
            'ticket_id': ticket_id,
            'tecnico_id': int(tecnico_id)
        })

    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# RUTA 5 - POST /tickets/<id>/estado : Actualizar estado del ticket
# ============================================================
@app.route('/tickets/<int:ticket_id>/estado', methods=['POST'])
def actualizar_estado(ticket_id):
    """Actualiza el estado de un ticket (abierto, en_progreso, resuelto)."""
    conn = None
    try:
        data = request.get_json()
        nuevo_estado = data.get('estado')

        # Validar que el estado sea uno de los permitidos
        estados_validos = ['abierto', 'en_progreso', 'resuelto']
        if nuevo_estado not in estados_validos:
            return jsonify({'error': f'Estado inválido. Usar: {estados_validos}'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE tickets SET estado = %s WHERE id = %s",
            (nuevo_estado, ticket_id)
        )
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({'error': 'Ticket no encontrado'}), 404

        return jsonify({
            'mensaje': 'Estado actualizado exitosamente',
            'ticket_id': ticket_id,
            'nuevo_estado': nuevo_estado
        })

    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# RUTA 6 - GET /tecnicos : Listar todos los técnicos
# ============================================================
@app.route('/tecnicos', methods=['GET'])
def obtener_tecnicos():
    """Retorna la lista de todos los técnicos registrados."""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, nombre, especialidad FROM tecnicos ORDER BY nombre")
        tecnicos = cursor.fetchall()
        return jsonify({'tecnicos': tecnicos, 'total': len(tecnicos)})
    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# RUTA 7 - POST /tecnicos : Registrar un nuevo técnico
# ============================================================
@app.route('/tecnicos', methods=['POST'])
def crear_tecnico():
    """Registra un nuevo técnico en el sistema."""
    conn = None
    try:
        data = request.get_json()
        nombre = data.get('nombre')
        especialidad = data.get('especialidad')

        if not all([nombre, especialidad]):
            return jsonify({'error': 'Faltan campos requeridos: nombre, especialidad'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tecnicos (nombre, especialidad) VALUES (%s, %s)",
            (nombre, especialidad)
        )
        conn.commit()
        return jsonify({'mensaje': 'Técnico registrado exitosamente', 'tecnico_id': cursor.lastrowid}), 201

    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# RUTA 8 - GET /clientes : Listar todos los clientes
# ============================================================
@app.route('/clientes', methods=['GET'])
def obtener_clientes():
    """Retorna la lista de todos los clientes registrados."""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, nombre, email FROM clientes ORDER BY nombre")
        clientes = cursor.fetchall()
        return jsonify({'clientes': clientes, 'total': len(clientes)})
    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# RUTA 9 - POST /clientes : Registrar un nuevo cliente
# ============================================================
@app.route('/clientes', methods=['POST'])
def crear_cliente():
    """Registra un nuevo cliente en el sistema."""
    conn = None
    try:
        data = request.get_json()
        nombre = data.get('nombre')
        email = data.get('email')

        if not all([nombre, email]):
            return jsonify({'error': 'Faltan campos requeridos: nombre, email'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO clientes (nombre, email) VALUES (%s, %s)",
            (nombre, email)
        )
        conn.commit()
        return jsonify({'mensaje': 'Cliente registrado exitosamente', 'cliente_id': cursor.lastrowid}), 201

    except mysql.connector.IntegrityError:
        return jsonify({'error': 'El email ya está registrado'}), 409
    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {str(err)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Error inesperado: {str(e)}'}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


# ============================================================
# PUNTO DE ENTRADA
# ============================================================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
