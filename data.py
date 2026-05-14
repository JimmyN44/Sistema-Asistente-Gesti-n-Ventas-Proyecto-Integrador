"""
data.py — Fachada de datos.
Mantiene la interfaz que usan todos los módulos,
pero ahora todo persiste en SQLite a través de database.py.
"""
from database import (
    init_db,
    get_configuracion,
    listar_productos,
    get_historial,
    get_notificaciones as _get_notif_db,
)

# Inicializar la base de datos al importar este módulo
init_db()

# ── Configuración ─────────────────────────────────────────────────────────────
configuracion = get_configuracion()

# ── Productos ─────────────────────────────────────────────────────────────────
productos = listar_productos()

# ── Notificaciones (caché en memoria para compatibilidad) ─────────────────────
notificaciones = [n["mensaje"] for n in _get_notif_db(limite=100)]

# ── Historial de ventas (caché en memoria para compatibilidad) ────────────────
historial_ventas = get_historial()


def recargar_todo():
    """Sincroniza todas las estructuras en memoria con la DB."""
    global configuracion, productos, notificaciones, historial_ventas
    configuracion   = get_configuracion()
    productos       = listar_productos()
    notificaciones  = [n["mensaje"] for n in _get_notif_db(limite=100)]
    historial_ventas = get_historial()
