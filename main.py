import tkinter as tk
from detalle_mesa import abrir_detalle
from historial import abrir_historial
from auth import iniciar_sesion, abrir_gestion_usuarios, sesion_actual
from data import configuracion, notificaciones, recargar_todo
import database as db


def centrar(ventana):
    ventana.update_idletasks()
    ancho = ventana.winfo_width()
    alto = ventana.winfo_height()
    x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
    y = (ventana.winfo_screenheight() // 2) - (alto // 2)
    ventana.geometry(f"+{x}+{y}")


mesas = ["Mesa 1", "Mesa 2", "Mesa 3", "Mesa 4", "Mesa 5", "Mesa 6"]
barra = ["Barra 1", "Barra 2", "Barra 3"]

# Estados: se cargan desde DB en cada refresco del dashboard
estados = {}

refrescar_dashboard = None

root = tk.Tk()
root.title("Gestión de Mesas")
root.geometry(configuracion["resolucion"])
root.configure(bg="#eef1f7")
root.resizable(False, False)
centrar(root)


textos = {
    "es": {
        "titulo": "Gestión de Mesas",
        "estado_mesas": "Estado de Mesas",
        "libre": "Libre",
        "ocupada": "Ocupada",
        "en_cuenta": "En Cuenta",
        "actualizar": "⟳ Actualizar Estado  ▾",
        "mesas": "Mesas",
        "barra": "Barra",
        "mostrar": "Mostrar Detalles   ❯",
        "disponible": "Disponible",
        "libres": "Mesas Libres",
        "ocupadas": "Mesas Ocupadas",
        "total": "Total Mesas",
        "configuracion": "Configuración",
        "tema": "Tema",
        "idioma": "Idioma",
        "pantalla_completa": "Pantalla completa",
        "resolucion": "Resolución",
        "guardar": "Guardar cambios",
        "notificaciones": "Notificaciones",
        "sin_notificaciones": "No hay notificaciones"
    },
    "en": {
        "titulo": "Table Management",
        "estado_mesas": "Table Status",
        "libre": "Free",
        "ocupada": "Occupied",
        "en_cuenta": "Checkout",
        "actualizar": "⟳ Refresh Status  ▾",
        "mesas": "Tables",
        "barra": "Bar Counter",
        "mostrar": "Show Details   ❯",
        "disponible": "Available",
        "libres": "Free Tables",
        "ocupadas": "Occupied Tables",
        "total": "Total Tables",
        "configuracion": "Settings",
        "tema": "Theme",
        "idioma": "Language",
        "pantalla_completa": "Fullscreen",
        "resolucion": "Resolution",
        "guardar": "Save changes",
        "notificaciones": "Notifications",
        "sin_notificaciones": "No notifications"
    }
}


def t(clave):
    return textos[configuracion["idioma"]][clave]


def colores():
    if configuracion["tema"] == "oscuro":
        return {
            "bg": "#1f2430",
            "header": "#243b6b",
            "panel": "#2b3245",
            "panel_soft": "#313a4f",
            "border": "#3c465f",
            "text": "#f3f4f6",
            "muted": "#cbd5e1",
            "blue_btn": "#3b82f6",
            "salir_bg": "#e5e7eb",
            "salir_fg": "#6b1e2d",
            "libre_bg": "#253c2b",
            "libre_text": "#6ee7a0",
            "ocupada_bg": "#4a2d33",
            "ocupada_text": "#fb7185",
            "cuenta_bg": "#4a4028",
            "cuenta_text": "#facc15",
            "card_center": "#374151",
            "bottom_bg": "#313a4f",
            "total_text": "#e5e7eb"
        }

    return {
        "bg": "#eef1f7",
        "header": "#2f4b7c",
        "panel": "#ffffff",
        "panel_soft": "#f3f5f9",
        "border": "#d7dce5",
        "text": "#1f2a44",
        "muted": "#5f6b80",
        "blue_btn": "#2f69d9",
        "salir_bg": "#f2f4f8",
        "salir_fg": "#6b1e2d",
        "libre_bg": "#eefaf3",
        "libre_text": "#2c9c5f",
        "ocupada_bg": "#fdeef0",
        "ocupada_text": "#d63b53",
        "cuenta_bg": "#fff8e8",
        "cuenta_text": "#d29a12",
        "card_center": "#f8fafc",
        "bottom_bg": "#f9fafc",
        "total_text": "#304269"
    }


def estado_visual(nombre):
    C = colores()
    estado = estados.get(nombre, "Libre")

    if estado == "Libre":
        return C["libre_bg"], C["libre_text"]
    if estado == "Ocupada":
        return C["ocupada_bg"], C["ocupada_text"]
    return C["cuenta_bg"], C["cuenta_text"]


def contar_pedidos(nombre):
    return db.contar_items_pedido(nombre)


def abrir_modulo(nombre):
    win = abrir_detalle(root, nombre)
    if win:
        root.wait_window(win)   # espera a que la ventana se cierre
        _refrescar_dashboard()  # luego refresca el dashboard


def cambiar_estado(nombre):
    actual = estados.get(nombre, "Libre")

    if actual == "Libre":
        estados[nombre] = "Ocupada"
    elif actual == "Ocupada":
        estados[nombre] = "En Cuenta"
    else:
        estados[nombre] = "Libre"

    db.set_estado_mesa(nombre, estados[nombre])
    if refrescar_dashboard is not None:
        refrescar_dashboard()


def contador_estados():
    libres = sum(1 for e in estados.values() if e == "Libre")
    ocupadas = sum(1 for e in estados.values() if e == "Ocupada")
    en_cuenta = sum(1 for e in estados.values() if e == "En Cuenta")
    total = len(estados)
    return libres, ocupadas, en_cuenta, total


def abrir_notificaciones():
    C = colores()

    win = tk.Toplevel(root)
    win.title(t("notificaciones"))
    win.geometry("460x320")
    win.configure(bg=C["panel"])
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()
    centrar(win)

    tk.Label(
        win,
        text=t("notificaciones"),
        font=("Segoe UI", 14, "bold"),
        bg=C["panel"],
        fg=C["text"]
    ).pack(pady=15)

    lista = tk.Listbox(
        win,
        font=("Segoe UI", 10),
        bg=C["panel_soft"],
        fg=C["text"],
        bd=0
    )
    lista.pack(fill="both", expand=True, padx=20, pady=10)

    notifs = db.get_notificaciones(limite=50)
    db.marcar_notificaciones_leidas()
    if not notifs:
        lista.insert(tk.END, t("sin_notificaciones"))
    else:
        for n in notifs:
            lista.insert(tk.END, f"[{n['fecha_hora'][11:19]}] {n['mensaje']}")


def abrir_configuracion():
    C = colores()

    win = tk.Toplevel(root)
    win.title(t("configuracion"))
    win.geometry("540x620")
    win.configure(bg=C["bg"])
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()
    centrar(win)

    panel = tk.Frame(win, bg=C["panel"], highlightbackground=C["border"], highlightthickness=1)
    panel.pack(fill="both", expand=True, padx=20, pady=20)

    header_config = tk.Frame(panel, bg=C["header"], height=90)
    header_config.pack(fill="x")
    header_config.pack_propagate(False)

    tk.Label(header_config, text="⚙️", font=("Segoe UI Emoji", 32), bg=C["header"], fg="white")\
        .pack(side="left", padx=(24, 14))

    title_box = tk.Frame(header_config, bg=C["header"])
    title_box.pack(side="left", pady=16)

    tk.Label(title_box, text=t("configuracion"), font=("Segoe UI", 19, "bold"),
             bg=C["header"], fg="white").pack(anchor="w")

    tk.Label(title_box, text="Personaliza la apariencia del sistema",
             font=("Segoe UI", 9), bg=C["header"], fg="#dbeafe").pack(anchor="w")

    tema_var = tk.StringVar(value=configuracion["tema"])
    idioma_var = tk.StringVar(value=configuracion["idioma"])
    full_var = tk.BooleanVar(value=configuracion["fullscreen"])
    resolucion_var = tk.StringVar(value=configuracion["resolucion"])

    contenido = tk.Frame(panel, bg=C["panel"])
    contenido.pack(fill="both", expand=True, padx=24, pady=22)

    def boton_menu(parent, variable, opciones):
        cont = tk.Frame(parent, bg=C["panel"], highlightbackground=C["border"], highlightthickness=1)
        cont.pack(side="right", padx=14)

        option = tk.OptionMenu(cont, variable, *opciones)
        option.config(
            font=("Segoe UI", 9, "bold"),
            bg=C["panel"],
            fg=C["text"],
            activebackground=C["blue_btn"],
            activeforeground="white",
            relief="flat",
            bd=0,
            width=12,
            cursor="hand2",
            indicatoron=False,
            padx=8,
            pady=5
        )
        option["menu"].config(
            font=("Segoe UI", 9),
            bg=C["panel"],
            fg=C["text"],
            activebackground=C["blue_btn"],
            activeforeground="white",
            bd=0
        )
        option.pack()

        tk.Label(cont, text="⌄", bg=C["panel"], fg=C["muted"], font=("Segoe UI", 10, "bold"))\
            .place(relx=0.90, rely=0.28)

    def crear_selector(parent, icono, titulo, descripcion, variable, opciones):
        sombra = tk.Frame(parent, bg="#cbd5e1")
        sombra.pack(fill="x", pady=(0, 12), padx=(2, 0))

        card = tk.Frame(sombra, bg=C["panel_soft"], highlightbackground=C["border"], highlightthickness=1)
        card.pack(fill="x", padx=(0, 2), pady=(0, 2))

        left = tk.Frame(card, bg=C["panel_soft"])
        left.pack(side="left", fill="both", expand=True, padx=16, pady=12)

        tk.Label(left, text=f"{icono}  {titulo}", font=("Segoe UI", 11, "bold"),
                 bg=C["panel_soft"], fg=C["text"]).pack(anchor="w")

        tk.Label(left, text=descripcion, font=("Segoe UI", 8),
                 bg=C["panel_soft"], fg=C["muted"]).pack(anchor="w", pady=(3, 0))

        boton_menu(card, variable, opciones)

    crear_selector(contenido, "🎨", t("tema"), "Modo claro u oscuro.", tema_var, ["claro", "oscuro"])
    crear_selector(contenido, "🌐", t("idioma"), "Idioma visual del sistema.", idioma_var, ["es", "en"])
    crear_selector(contenido, "🖥️", t("resolucion"), "Tamaño de la ventana principal.", resolucion_var,
                   ["1100x760", "1280x800", "1366x768", "1440x900"])

    # Pantalla completa personalizada
    sombra_full = tk.Frame(contenido, bg="#cbd5e1")
    sombra_full.pack(fill="x", pady=(0, 14), padx=(2, 0))

    full_card = tk.Frame(sombra_full, bg=C["panel_soft"], highlightbackground=C["border"], highlightthickness=1)
    full_card.pack(fill="x", padx=(0, 2), pady=(0, 2))

    check_box = tk.Frame(full_card, bg=C["panel_soft"])
    check_box.pack(side="left", padx=16, pady=14)

    def toggle_full():
        full_var.set(not full_var.get())
        actualizar_switch()

    switch = tk.Label(
        check_box,
        text="ON" if full_var.get() else "OFF",
        font=("Segoe UI", 9, "bold"),
        bg=C["blue_btn"] if full_var.get() else "#94a3b8",
        fg="white",
        width=6,
        padx=6,
        pady=4,
        cursor="hand2"
    )
    switch.pack(side="left", padx=(0, 12))
    switch.bind("<Button-1>", lambda e: toggle_full())

    full_text = tk.Frame(full_card, bg=C["panel_soft"])
    full_text.pack(side="left", fill="both", expand=True, pady=12)

    tk.Label(full_text, text="Pantalla completa", font=("Segoe UI", 11, "bold"),
             bg=C["panel_soft"], fg=C["text"]).pack(anchor="w")

    tk.Label(full_text, text="Activa o desactiva el modo fullscreen.",
             font=("Segoe UI", 8), bg=C["panel_soft"], fg=C["muted"]).pack(anchor="w", pady=(3, 0))

    def actualizar_switch():
        switch.config(
            text="ON" if full_var.get() else "OFF",
            bg=C["blue_btn"] if full_var.get() else "#94a3b8"
        )

    # Separador antes de los botones
    tk.Frame(panel, bg=C["border"], height=1).pack(fill="x", padx=24, pady=(4, 0))

    acciones = tk.Frame(panel, bg=C["panel"])
    acciones.pack(fill="x", padx=24, pady=(16, 22))

    def crear_boton(parent, texto, icono, bg_normal, bg_hover, bg_active, fg, comando, lado):
        """
        Botón mejorado con efecto hover, ícono, sombra suave y feedback visual.
        """
        contenedor = tk.Frame(parent, bg=C["panel"])
        contenedor.pack(side=lado, padx=4)

        # Sombra exterior
        sombra = tk.Frame(contenedor, bg="#9ca3af", padx=1, pady=1)
        sombra.pack()

        # Marco interior para efecto de borde izquierdo de acento
        marco = tk.Frame(sombra, bg=bg_normal)
        marco.pack()

        btn = tk.Button(
            marco,
            text=f"  {icono}  {texto}  ",
            font=("Segoe UI", 10, "bold"),
            bg=bg_normal,
            fg=fg,
            activebackground=bg_active,
            activeforeground=fg,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=comando,
            padx=14,
            pady=10,
            anchor="center"
        )
        btn.pack()

        # Efecto hover
        def on_enter(e):
            btn.config(bg=bg_hover)
            marco.config(bg=bg_hover)

        def on_leave(e):
            btn.config(bg=bg_normal)
            marco.config(bg=bg_normal)

        def on_press(e):
            btn.config(bg=bg_active)
            marco.config(bg=bg_active)

        def on_release(e):
            btn.config(bg=bg_hover)
            marco.config(bg=bg_hover)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        btn.bind("<ButtonPress-1>", on_press)
        btn.bind("<ButtonRelease-1>", on_release)

        return btn

    def guardar_config():
        configuracion["tema"] = tema_var.get()
        configuracion["idioma"] = idioma_var.get()
        configuracion["fullscreen"] = full_var.get()
        configuracion["resolucion"] = resolucion_var.get()

        db.set_configuracion(
            configuracion["tema"],
            configuracion["idioma"],
            configuracion["fullscreen"],
            configuracion["resolucion"]
        )

        root.attributes("-fullscreen", configuracion["fullscreen"])
        if not configuracion["fullscreen"]:
            root.geometry(configuracion["resolucion"])
            centrar(root)

        refrescar_dashboard()
        win.destroy()

    # Botón Cancelar — neutro con hover suave
    crear_boton(
        acciones,
        texto="Cancelar",
        icono="✕",
        bg_normal=C["panel_soft"],
        bg_hover="#e2e8f0" if configuracion["tema"] == "claro" else "#3a4459",
        bg_active="#cbd5e1" if configuracion["tema"] == "claro" else "#2e3649",
        fg=C["text"],
        comando=win.destroy,
        lado="left"
    )

    # Botón Guardar — primario azul con hover más brillante
    crear_boton(
        acciones,
        texto="Guardar cambios",
        icono="✔",
        bg_normal=C["blue_btn"],
        bg_hover="#1d58c4" if configuracion["tema"] == "claro" else "#5b9eff",
        bg_active="#1a4da8" if configuracion["tema"] == "claro" else "#3a7de0",
        fg="white",
        comando=guardar_config,
        lado="right"
    )


def crear_card(parent, nombre, C):
    bg_estado, fg_estado = estado_visual(nombre)
    estado = estados.get(nombre, "Libre")
    cant_pedidos = contar_pedidos(nombre)

    card = tk.Frame(parent, bg=C["panel"], highlightbackground=C["border"], highlightthickness=1)
    card.pack_propagate(False)

    top_card = tk.Frame(card, bg=C["panel"])
    top_card.pack(fill="both", expand=True, padx=8, pady=8)

    row_top = tk.Frame(top_card, bg=C["panel"])
    row_top.pack(fill="x")

    tk.Label(
        row_top,
        text=nombre,
        font=("Segoe UI", 11, "bold"),
        bg=C["panel"],
        fg=C["text"]
    ).pack(side="left")

    tk.Button(
        row_top,
        text=f"● {estado}",
        font=("Segoe UI", 9, "bold"),
        bg=bg_estado,
        fg=fg_estado,
        relief="flat",
        cursor="hand2",
        padx=8,
        pady=3,
        command=lambda: cambiar_estado(nombre)
    ).pack(side="right")

    center = tk.Frame(
        top_card,
        bg=C["card_center"],
        highlightbackground=C["border"],
        highlightthickness=1,
        height=70
    )
    center.pack(fill="x", pady=8)
    center.pack_propagate(False)

    # Ícono vectorial dibujado en Canvas
    if "Mesa" in nombre:
        icono_canvas = dibujar_icono_mesa(center, C["card_center"], size=54)
    else:
        icono_canvas = dibujar_icono_barra(center, C["card_center"], size=54)
    icono_canvas.pack(side="left", padx=(10, 4), pady=8)

    if estado == "Ocupada":
        info_text = f"📩 {cant_pedidos} pedido(s)"
    elif estado == "En Cuenta":
        info_text = "🧾 Cuenta activa"
    else:
        info_text = t("disponible")

    tk.Label(
        center,
        text=info_text,
        font=("Segoe UI", 10),
        bg=C["card_center"],
        fg=C["muted"]
    ).pack(side="left", pady=12)

    tk.Button(
        top_card,
        text=t("mostrar"),
        font=("Segoe UI", 10, "bold"),
        bg=C["blue_btn"],
        fg="white",
        relief="flat",
        cursor="hand2",
        command=lambda: abrir_modulo(nombre)
    ).pack(fill="x", pady=(2, 0), ipady=6)

    return card



def dibujar_icono_mesa(parent, bg_color, size=60):
    """Dibuja una mesa con 4 sillas usando Canvas — limpio y nítido."""
    c = tk.Canvas(parent, width=size, height=size, bg=bg_color,
                  highlightthickness=0, bd=0)

    s = size
    col = "#2f4b7c"  # azul oscuro para las líneas

    # ── Mesa (rectángulo central redondeado) ────────────────────────
    mx, my, mw, mh = s*0.25, s*0.35, s*0.50, s*0.28
    c.create_rectangle(mx, my, mx+mw, my+mh,
                       fill="#4a7cc7", outline=col, width=1.5)

    # Patas de la mesa
    c.create_line(mx+mw*0.2, my+mh, mx+mw*0.2, s*0.82,
                  fill=col, width=2, capstyle="round")
    c.create_line(mx+mw*0.8, my+mh, mx+mw*0.8, s*0.82,
                  fill=col, width=2, capstyle="round")

    # ── Sillas (4 posiciones) ────────────────────────────────────────
    sw, sh = s*0.14, s*0.12
    chair_col = col

    # Arriba izq
    cx, cy = mx+mw*0.15-sw/2, my-sh-s*0.06
    c.create_rectangle(cx, cy, cx+sw, cy+sh,
                       fill="#6d9eeb", outline=chair_col, width=1.2)
    c.create_line(cx+sw*0.2, cy+sh, cx+sw*0.2, cy+sh+s*0.08,
                  fill=chair_col, width=1.5)
    c.create_line(cx+sw*0.8, cy+sh, cx+sw*0.8, cy+sh+s*0.08,
                  fill=chair_col, width=1.5)

    # Arriba der
    cx2 = mx+mw*0.85-sw/2
    c.create_rectangle(cx2, cy, cx2+sw, cy+sh,
                       fill="#6d9eeb", outline=chair_col, width=1.2)
    c.create_line(cx2+sw*0.2, cy+sh, cx2+sw*0.2, cy+sh+s*0.08,
                  fill=chair_col, width=1.5)
    c.create_line(cx2+sw*0.8, cy+sh, cx2+sw*0.8, cy+sh+s*0.08,
                  fill=chair_col, width=1.5)

    # Abajo izq
    cy3 = my+mh+s*0.06
    c.create_rectangle(cx, cy3, cx+sw, cy3+sh,
                       fill="#6d9eeb", outline=chair_col, width=1.2)
    c.create_line(cx+sw*0.2, cy3, cx+sw*0.2, cy3-s*0.08,
                  fill=chair_col, width=1.5)
    c.create_line(cx+sw*0.8, cy3, cx+sw*0.8, cy3-s*0.08,
                  fill=chair_col, width=1.5)

    # Abajo der
    c.create_rectangle(cx2, cy3, cx2+sw, cy3+sh,
                       fill="#6d9eeb", outline=chair_col, width=1.2)
    c.create_line(cx2+sw*0.2, cy3, cx2+sw*0.2, cy3-s*0.08,
                  fill=chair_col, width=1.5)
    c.create_line(cx2+sw*0.8, cy3, cx2+sw*0.8, cy3-s*0.08,
                  fill=chair_col, width=1.5)

    return c


def dibujar_icono_barra(parent, bg_color, size=60):
    """Dibuja una barra con mostrador, taburetes y botellas en Canvas."""
    c = tk.Canvas(parent, width=size, height=size, bg=bg_color,
                  highlightthickness=0, bd=0)

    s   = size
    col = "#7c2f2f"   # rojo oscuro para las líneas de la barra

    # ── Mostrador (rectángulo largo) ─────────────────────────────────
    bx, by, bw, bh = s*0.10, s*0.30, s*0.80, s*0.22
    c.create_rectangle(bx, by, bx+bw, by+bh,
                       fill="#c05c2f", outline=col, width=1.5)
    # Borde superior resaltado (efecto encimera)
    c.create_rectangle(bx, by, bx+bw, by+bh*0.3,
                       fill="#d4743e", outline="")

    # Patas del mostrador
    for px in [bx+bw*0.15, bx+bw*0.85]:
        c.create_line(px, by+bh, px, s*0.82,
                      fill=col, width=2, capstyle="round")

    # ── Taburetes (3 debajo del mostrador) ───────────────────────────
    for i, tx in enumerate([bx+bw*0.2, bx+bw*0.5, bx+bw*0.8]):
        # Asiento circular
        r = s*0.07
        ty = by+bh+s*0.04
        c.create_oval(tx-r, ty, tx+r, ty+r*1.4,
                      fill="#e8954a", outline=col, width=1.2)
        # Pata del taburete
        c.create_line(tx, ty+r*1.4, tx, ty+r*2.6,
                      fill=col, width=1.5, capstyle="round")
        # Base
        c.create_line(tx-r*0.7, ty+r*2.6, tx+r*0.7, ty+r*2.6,
                      fill=col, width=1.5, capstyle="round")

    # ── Botella sobre la barra ────────────────────────────────────────
    bx2 = bx+bw*0.72
    # Cuerpo
    c.create_rectangle(bx2, by-s*0.18, bx2+s*0.06, by,
                       fill="#4a8a4a", outline="#2d5e2d", width=1)
    # Cuello
    c.create_rectangle(bx2+s*0.01, by-s*0.26, bx2+s*0.05, by-s*0.18,
                       fill="#4a8a4a", outline="#2d5e2d", width=1)
    # Tapa
    c.create_rectangle(bx2+s*0.005, by-s*0.30, bx2+s*0.055, by-s*0.26,
                       fill="#c0392b", outline="")

    return c

def crear_resumen(parent, icono, titulo, valor, color, C):
    bloque = tk.Frame(parent, bg=C["bottom_bg"])
    bloque.pack(side="left", fill="both", expand=True, padx=8, pady=12)

    fila = tk.Frame(bloque, bg=C["bottom_bg"])
    fila.pack()

    tk.Label(
        fila,
        text=icono,
        font=("Segoe UI Emoji", 20),
        bg=C["bottom_bg"]
    ).pack(side="left", padx=(0, 8))

    textos = tk.Frame(fila, bg=C["bottom_bg"])
    textos.pack(side="left")

    tk.Label(
        textos,
        text=titulo,
        font=("Segoe UI", 10, "bold"),
        fg=color,
        bg=C["bottom_bg"]
    ).pack(anchor="w")

    tk.Label(
        textos,
        text=str(valor),
        font=("Segoe UI", 20, "bold"),
        fg=color,
        bg=C["bottom_bg"]
    ).pack(anchor="w")


def _refrescar_dashboard():
    global estados
    estados = db.get_estados_todas()

    for w in root.winfo_children():
        w.destroy()

    C = colores()
    root.configure(bg=C["bg"])

    header = tk.Frame(root, bg=C["header"], height=70)
    header.pack(fill="x")

    header_left = tk.Frame(header, bg=C["header"])
    header_left.pack(side="left", padx=18, pady=14)

    tk.Label(header_left, text="🖥️", font=("Segoe UI Emoji", 18), bg=C["header"], fg="white").pack(side="left", padx=(0, 8))
    tk.Label(header_left, text=t("titulo"), font=("Segoe UI", 16, "bold"), bg=C["header"], fg="white").pack(side="left")

    header_right = tk.Frame(header, bg=C["header"])
    header_right.pack(side="right", padx=18)

    # Usuario en sesión
    tk.Label(
        header_right,
        text=f"👤 {sesion_actual['usuario']}  ({sesion_actual['rol']})",
        font=("Segoe UI", 9),
        bg=C["header"], fg="#dbeafe"
    ).pack(side="left", padx=(0, 14))

    tk.Button(header_right, text="🔔", font=("Segoe UI Emoji", 13), bg=C["header"], fg="white", relief="flat", cursor="hand2", command=abrir_notificaciones).pack(side="left", padx=4)
    tk.Button(header_right, text="📋", font=("Segoe UI Emoji", 13), bg=C["header"], fg="white", relief="flat", cursor="hand2", command=lambda: abrir_historial(root)).pack(side="left", padx=4)
    tk.Button(header_right, text="👥", font=("Segoe UI Emoji", 13), bg=C["header"], fg="white", relief="flat", cursor="hand2", command=lambda: abrir_gestion_usuarios(root)).pack(side="left", padx=4)
    tk.Button(header_right, text="⚙️", font=("Segoe UI Emoji", 13), bg=C["header"], fg="white", relief="flat", cursor="hand2", command=abrir_configuracion).pack(side="left", padx=4)

    tk.Button(
        header_right,
        text="🪪 Salir",
        font=("Segoe UI", 10, "bold"),
        bg=C["salir_bg"],
        fg=C["salir_fg"],
        relief="flat",
        cursor="hand2",
        command=root.destroy
    ).pack(side="left", padx=(12, 0), pady=14)

    main_container = tk.Frame(root, bg=C["bg"])
    main_container.pack(fill="both", expand=True, padx=18, pady=16)

    dashboard = tk.Frame(main_container, bg=C["panel"], highlightbackground=C["border"], highlightthickness=1)
    dashboard.pack(fill="both", expand=True)

    top_info = tk.Frame(dashboard, bg=C["panel"])
    top_info.pack(fill="x", padx=18, pady=(14, 8))

    estado_box = tk.Frame(top_info, bg=C["panel_soft"], highlightbackground=C["border"], highlightthickness=1)
    estado_box.pack(side="left")

    tk.Label(estado_box, text=t("estado_mesas"), font=("Segoe UI", 11, "bold"), bg=C["panel_soft"], fg=C["text"], padx=14, pady=8).pack(side="left")
    tk.Label(estado_box, text="●", fg=C["libre_text"], bg=C["panel_soft"], font=("Segoe UI", 12, "bold")).pack(side="left", padx=(10, 3))
    tk.Label(estado_box, text=t("libre"), bg=C["panel_soft"], fg=C["text"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 12))
    tk.Label(estado_box, text="●", fg=C["ocupada_text"], bg=C["panel_soft"], font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 3))
    tk.Label(estado_box, text=t("ocupada"), bg=C["panel_soft"], fg=C["text"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 12))
    tk.Label(estado_box, text="●", fg=C["cuenta_text"], bg=C["panel_soft"], font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 3))
    tk.Label(estado_box, text=t("en_cuenta"), bg=C["panel_soft"], fg=C["text"], font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 14))

    tk.Button(
        top_info,
        text=t("actualizar"),
        font=("Segoe UI", 10, "bold"),
        bg=C["blue_btn"],
        fg="white",
        relief="flat",
        cursor="hand2",
        command=_refrescar_dashboard
    ).pack(side="right")

    tk.Label(dashboard, text=t("mesas"), font=("Segoe UI", 12, "bold"), bg=C["panel"], fg=C["muted"]).pack(anchor="w", padx=22, pady=(4, 4))

    grid_mesas = tk.Frame(dashboard, bg=C["panel"])
    grid_mesas.pack(padx=14, pady=(0, 10))

    for i, nombre in enumerate(mesas):
        frame_slot = tk.Frame(grid_mesas, bg=C["panel"], width=245, height=155)
        frame_slot.grid(row=i // 4, column=i % 4, padx=8, pady=8)
        frame_slot.pack_propagate(False)

        card = crear_card(frame_slot, nombre, C)
        card.pack(fill="both", expand=True)

    tk.Frame(dashboard, bg=C["border"], height=2).pack(fill="x", padx=18, pady=(6, 10))

    tk.Label(dashboard, text=t("barra"), font=("Segoe UI", 12, "bold"), bg=C["panel"], fg=C["muted"]).pack(anchor="w", padx=22, pady=(0, 4))

    grid_barra = tk.Frame(dashboard, bg=C["panel"])
    grid_barra.pack(padx=14, pady=(0, 14))

    for i, nombre in enumerate(barra):
        frame_slot = tk.Frame(grid_barra, bg=C["panel"], width=245, height=155)
        frame_slot.grid(row=0, column=i, padx=8, pady=8)
        frame_slot.pack_propagate(False)

        card = crear_card(frame_slot, nombre, C)
        card.pack(fill="both", expand=True)

    bottom_panel = tk.Frame(dashboard, bg=C["bottom_bg"], highlightbackground=C["border"], highlightthickness=1)
    bottom_panel.pack(fill="x", padx=18, pady=(2, 16))

    libres, ocupadas, en_cuenta, total_mesas = contador_estados()
    crear_resumen(bottom_panel, "🟢", t("libres"), libres, C["libre_text"], C)
    crear_resumen(bottom_panel, "🔴", t("ocupadas"), ocupadas, C["ocupada_text"], C)
    crear_resumen(bottom_panel, "🟡", t("en_cuenta"), en_cuenta, C["cuenta_text"], C)
    crear_resumen(bottom_panel, "📊", t("total"), total_mesas, C["total_text"], C)


refrescar_dashboard = _refrescar_dashboard


def arrancar():
    root.deiconify()
    root.attributes("-fullscreen", configuracion["fullscreen"])
    if not configuracion["fullscreen"]:
        root.geometry(configuracion["resolucion"])
        centrar(root)
    refrescar_dashboard()


root.withdraw()
iniciar_sesion(arrancar)
root.mainloop()

# Trabajo integrador II PROYECTO SOFTWARE GGGGGGGG GFTRE HOLA HGOLA HOLA 