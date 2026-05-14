import tkinter as tk
from tkinter import messagebox
from data import configuracion
import database as db


def centrar_ventana(ventana, ancho, alto):
    x = int((ventana.winfo_screenwidth()  / 2) - (ancho / 2))
    y = int((ventana.winfo_screenheight() / 2) - (alto  / 2))
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def abrir_detalle(root, nombre_mesa):

    # ── Paleta ─────────────────────────────────────────────────────────────────
    def colores():
        esB = "Barra" in nombre_mesa
        if configuracion["tema"] == "oscuro":
            h = "#7a3319" if esB else "#1e3a6e"
            return {
                "bg": "#1a1f2e", "panel": "#242b3d", "panel2": "#1e2436",
                "header": "#c05c2f" if esB else "#2f4b7c", "header_dark": h,
                "border": "#323c56", "text": "#f1f4f9", "subtext": "#94a3b8",
                "muted": "#64748b", "blue": "#3b82f6", "blue_dark": "#2563eb",
                "red": "#ef4444", "red_dark": "#dc2626",
                "green": "#10b981", "green_dark": "#059669",
                "orange": "#f59e0b", "purple": "#8b5cf6",
                "total_bg": "#1e2d1e", "total_text": "#4ade80",
                "cat_colors": {"Cervezas":"#1e3a2e","Licores":"#2a1e3a","General":"#1e2a3a"},
                "cat_accent": {"Cervezas":"#10b981","Licores":"#8b5cf6","General":"#3b82f6"},
            }
        h = "#8a3d1e" if esB else "#1e3560"
        return {
            "bg": "#f0f4fa", "panel": "#ffffff", "panel2": "#f8fafd",
            "header": "#c05c2f" if esB else "#2f4b7c", "header_dark": h,
            "border": "#dde3ef", "text": "#1a2540", "subtext": "#5a6a85",
            "muted": "#94a3b8", "blue": "#2f69d9", "blue_dark": "#1a4fad",
            "red": "#e53e3e", "red_dark": "#c53030",
            "green": "#10b981", "green_dark": "#059669",
            "orange": "#f59e0b", "purple": "#7c3aed",
            "total_bg": "#f0fdf4", "total_text": "#065f46",
            "cat_colors": {"Cervezas":"#edfaf4","Licores":"#f5f0ff","General":"#eff6ff"},
            "cat_accent": {"Cervezas":"#10b981","Licores":"#7c3aed","General":"#2f69d9"},
        }

    C   = colores()
    esB = "Barra" in nombre_mesa

    # ── Ventana ────────────────────────────────────────────────────────────────
    ventana = tk.Toplevel(root)
    ventana.title(nombre_mesa)
    ventana.geometry("1100x660")
    ventana.configure(bg=C["bg"])
    ventana.resizable(False, False)
    centrar_ventana(ventana, 1100, 660)

    def get_pedido():
        return db.get_pedido(nombre_mesa)

    # ── Header ─────────────────────────────────────────────────────────────────
    header = tk.Frame(ventana, bg=C["header"], height=68)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(header, text="🍾" if esB else "🏠",
             font=("Segoe UI Emoji", 22), bg=C["header"], fg="white"
             ).pack(side="left", padx=(18, 8), pady=14)

    tbox = tk.Frame(header, bg=C["header"])
    tbox.pack(side="left", pady=10)
    tk.Label(tbox, text="Gestión de Mesas",
             font=("Segoe UI", 10), bg=C["header"], fg="#c8d8f4").pack(anchor="w")
    tk.Label(tbox, text=f"  ›  {nombre_mesa}",
             font=("Segoe UI", 16, "bold"), bg=C["header"], fg="white").pack(anchor="w")

    # Badge estado
    estado_actual = db.get_estado_mesa(nombre_mesa)
    col_badge = {"Libre":"#10b981","Ocupada":"#ef4444","En Cuenta":"#f59e0b"}.get(estado_actual,"#94a3b8")
    badge_frame = tk.Frame(header, bg=col_badge, padx=10, pady=4)
    badge_frame.pack(side="right", padx=18, pady=18)
    badge_lbl = tk.Label(badge_frame, text=f"● {estado_actual}",
                         font=("Segoe UI", 9, "bold"), bg=col_badge, fg="white")
    badge_lbl.pack()
    tk.Label(header, text=nombre_mesa, font=("Segoe UI", 11, "bold"),
             bg=C["header"], fg="white").pack(side="right", padx=(0, 8))

    # ── Body ───────────────────────────────────────────────────────────────────
    body = tk.Frame(ventana, bg=C["bg"])
    body.pack(fill="both", expand=True, padx=16, pady=12)

    # ── Panel izquierdo ────────────────────────────────────────────────────────
    panel_izq = tk.Frame(body, bg=C["panel"],
                          highlightbackground=C["border"], highlightthickness=1)
    panel_izq.pack(side="left", fill="both", expand=True, padx=(0, 8))

    cab_izq = tk.Frame(panel_izq, bg=C["header_dark"], height=46)
    cab_izq.pack(fill="x")
    cab_izq.pack_propagate(False)
    tk.Label(cab_izq, text="  Carta de productos",
             font=("Segoe UI", 12, "bold"), bg=C["header_dark"], fg="white"
             ).pack(side="left", pady=12)

    # Buscador
    sf = tk.Frame(panel_izq, bg=C["panel"],
                  highlightbackground=C["border"], highlightthickness=1)
    sf.pack(fill="x", padx=12, pady=(10, 6))
    tk.Label(sf, text="🔍", font=("Segoe UI Emoji", 11),
             bg=C["panel"], fg=C["muted"]).pack(side="left", padx=(8, 0))
    buscador = tk.Entry(sf, font=("Segoe UI", 10), relief="flat", bd=0,
                        bg=C["panel"], fg=C["muted"], insertbackground=C["text"])
    buscador.insert(0, "Buscar producto...")
    buscador.pack(side="left", fill="x", expand=True, ipady=7, padx=6)

    _cards_ref = []

    def on_buscar(*_):
        q = buscador.get().strip().lower()
        if q == "buscar producto...": q = ""
        for w, n in _cards_ref:
            if q in n.lower(): w.pack(fill="x", padx=8, pady=4)
            else: w.pack_forget()

    def on_fi(e):
        if buscador.get() == "Buscar producto...":
            buscador.delete(0, tk.END); buscador.config(fg=C["text"])
    def on_fo(e):
        if not buscador.get():
            buscador.insert(0,"Buscar producto..."); buscador.config(fg=C["muted"])

    buscador.bind("<FocusIn>",   on_fi)
    buscador.bind("<FocusOut>",  on_fo)
    buscador.bind("<KeyRelease>",on_buscar)

    # Scroll canvas para productos
    cf = tk.Frame(panel_izq, bg=C["panel"])
    cf.pack(fill="both", expand=True, padx=4, pady=(0, 6))
    canvas  = tk.Canvas(cf, bg=C["panel"], highlightthickness=0)
    vsb     = tk.Scrollbar(cf, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    productos_container = tk.Frame(canvas, bg=C["panel"])
    cw = canvas.create_window((0,0), window=productos_container, anchor="nw")

    def _on_conf(e): canvas.configure(scrollregion=canvas.bbox("all"))
    productos_container.bind("<Configure>", _on_conf)
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(cw, width=e.width))
    canvas.bind_all("<MouseWheel>",
                    lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

    # ── Panel derecho ──────────────────────────────────────────────────────────
    panel_der = tk.Frame(body, bg=C["panel"],
                          highlightbackground=C["border"], highlightthickness=1,
                          width=400)
    panel_der.pack(side="right", fill="y", padx=(8, 0))
    panel_der.pack_propagate(False)

    cab_der = tk.Frame(panel_der, bg=C["header_dark"], height=46)
    cab_der.pack(fill="x")
    cab_der.pack_propagate(False)
    tk.Label(cab_der, text=f"  🧾 Pedido — {nombre_mesa}",
             font=("Segoe UI", 12, "bold"), bg=C["header_dark"], fg="white"
             ).pack(side="left", pady=12)
    contador_lbl = tk.Label(cab_der, text="0 ítems",
                             font=("Segoe UI", 9), bg=C["header_dark"], fg="#c8d8f4")
    contador_lbl.pack(side="right", padx=12)

    # Lista pedido
    lf = tk.Frame(panel_der, bg=C["panel2"])
    lf.pack(fill="both", expand=True, padx=10, pady=(8, 4))
    lista = tk.Listbox(lf, font=("Segoe UI", 11), bd=0, highlightthickness=0,
                       activestyle="none", bg=C["panel2"], fg=C["text"],
                       selectbackground=C["blue"], selectforeground="white",
                       cursor="hand2")
    vsb2 = tk.Scrollbar(lf, orient="vertical", command=lista.yview)
    lista.configure(yscrollcommand=vsb2.set)
    vsb2.pack(side="right", fill="y")
    lista.pack(fill="both", expand=True)

    tk.Label(panel_der, text="← Clic en un ítem para quitarlo",
             font=("Segoe UI", 8), bg=C["panel"], fg=C["muted"]).pack(pady=(0,2))

    # Total
    total_box = tk.Frame(panel_der, bg=C["total_bg"],
                          highlightbackground=C["green"], highlightthickness=2)
    total_box.pack(fill="x", padx=10, pady=(2,8))
    tf = tk.Frame(total_box, bg=C["total_bg"])
    tf.pack(fill="x", padx=16, pady=10)
    tk.Label(tf, text="TOTAL A PAGAR", font=("Segoe UI", 9, "bold"),
             bg=C["total_bg"], fg=C["muted"]).pack(side="left")
    total_label = tk.Label(tf, text="$0", font=("Segoe UI", 20, "bold"),
                            fg=C["total_text"], bg=C["total_bg"])
    total_label.pack(side="right")

    # Botones acción
    acc = tk.Frame(panel_der, bg=C["panel"])
    acc.pack(fill="x", padx=10, pady=(0,10))

    def btn(parent, texto, bg, bg_h, cmd, side, px=10):
        b = tk.Button(parent, text=texto, font=("Segoe UI", 10, "bold"),
                      bg=bg, fg="white", relief="flat", cursor="hand2",
                      activebackground=bg_h, activeforeground="white", command=cmd)
        b.pack(side=side, ipadx=px, ipady=8, padx=(0,4) if side=="left" else (4,0))
        b.bind("<Enter>", lambda e: b.config(bg=bg_h))
        b.bind("<Leave>", lambda e: b.config(bg=bg))
        return b

    btn(acc, "← Volver",       C["blue"],  C["blue_dark"],  ventana.destroy,    "left")
    btn(acc, "🗑 Vaciar",       C["red"],   C["red_dark"],   lambda: eliminar_todo(), "left", 8)
    btn(acc, "✔ Cerrar cuenta", C["green"], C["green_dark"], lambda: cerrar_cuenta(), "right", 12)

    # ── Lógica ─────────────────────────────────────────────────────────────────
    def actualizar():
        lista.delete(0, tk.END)
        pedido  = get_pedido()
        precios = db.listar_productos()
        total   = 0
        n_items = sum(pedido.values())
        for prod, cant in pedido.items():
            sub = precios.get(prod, 0) * cant
            lista.insert(tk.END, f"  {prod}   ×{cant}   →   ${sub:,}")
            total += sub
        total_label.config(text=f"${total:,}")
        contador_lbl.config(text=f"{n_items} ítem{'s' if n_items!=1 else ''}")
        # Refrescar badge
        est = db.get_estado_mesa(nombre_mesa)
        col = {"Libre":"#10b981","Ocupada":"#ef4444","En Cuenta":"#f59e0b"}.get(est,"#94a3b8")
        badge_lbl.config(text=f"● {est}", bg=col)
        badge_frame.config(bg=col)

    def agregar(prod):
        db.agregar_item_pedido(nombre_mesa, prod)
        actualizar()

    lista.bind("<<ListboxSelect>>", lambda e: quitar())

    def quitar():
        sel = lista.curselection()
        if not sel: return
        item = lista.get(sel[0])
        prod = item.strip().split("   ×")[0].strip()
        db.quitar_item_pedido(nombre_mesa, prod)
        actualizar()

    def eliminar_todo():
        if not get_pedido():
            messagebox.showinfo("Aviso", "No hay pedidos para eliminar."); return
        if messagebox.askyesno("Confirmar", "¿Vaciar todos los pedidos de esta mesa?"):
            db.vaciar_pedido(nombre_mesa)
            actualizar()

    def cerrar_cuenta():
        if not get_pedido():
            messagebox.showinfo("Aviso", "No hay pedidos en esta mesa."); return

        wp = tk.Toplevel(ventana)
        wp.title("Método de pago")
        wp.geometry("440x400")
        wp.configure(bg=C["panel"])
        wp.resizable(False, False)
        wp.transient(ventana)
        wp.grab_set()
        centrar_ventana(wp, 440, 400)

        hp = tk.Frame(wp, bg=C["green"], height=56)
        hp.pack(fill="x")
        hp.pack_propagate(False)
        tk.Label(hp, text="  💳  Método de pago",
                 font=("Segoe UI", 13, "bold"), bg=C["green"], fg="white"
                 ).pack(side="left", pady=14)

        precios = db.listar_productos()
        pedido  = get_pedido()
        total_v = sum(precios.get(p,0)*c for p,c in pedido.items())

        rf = tk.Frame(wp, bg=C["total_bg"])
        rf.pack(fill="x", padx=20, pady=(14,8))
        tk.Label(rf, text="Total a cobrar", font=("Segoe UI",10),
                 bg=C["total_bg"], fg=C["muted"]).pack(side="left", padx=10, pady=10)
        tk.Label(rf, text=f"${total_v:,}", font=("Segoe UI",18,"bold"),
                 bg=C["total_bg"], fg=C["total_text"]).pack(side="right", padx=10)

        metodos = [
            ("💵  Efectivo",                 C["green"],  C["green_dark"], "Efectivo"),
            ("🏦  Transferencia Bancolombia",C["blue"],   C["blue_dark"],  "Bancolombia"),
            ("📱  Nequi",                    "#7c3aed",   "#5b21b6",       "Nequi"),
            ("🔑  Llave bancaria",           C["orange"], "#d97706",       "Llave bancaria"),
        ]
        for texto, bg, bg_h, metodo in metodos:
            b = tk.Button(wp, text=texto, font=("Segoe UI",11,"bold"),
                          bg=bg, fg="white", relief="flat", cursor="hand2",
                          activebackground=bg_h, activeforeground="white",
                          command=lambda m=metodo: pagar(m))
            b.pack(fill="x", padx=20, pady=4, ipady=10)
            b.bind("<Enter>", lambda e, bt=b, c=bg_h: bt.config(bg=c))
            b.bind("<Leave>", lambda e, bt=b, c=bg:   bt.config(bg=c))

        def pagar(metodo):
            from auth import sesion_actual
            db.cerrar_cuenta(nombre_mesa, metodo, sesion_actual.get("usuario","sistema"))
            wp.destroy()
            ventana.destroy()

    # ── Construir tarjetas de producto ─────────────────────────────────────────
    ICONOS = {
        "Cerveza":"🍺","Ron":"🥃","Whisky":"🥃","Tequila":"🍸",
        "Vodka":"🍾","Vino":"🍷","Aguardiente":"🥂","Gin":"🍸",
    }
    ICONOS_CAT = {"Cervezas":"🍺","Licores":"🥃","General":"🍶","Cocteles":"🍹"}

    prods_full = db.listar_productos_completo()
    categorias = {}
    for p in prods_full:
        categorias.setdefault(p.get("categoria","General"), []).append(p)

    for cat, items in categorias.items():
        accent = C["cat_accent"].get(cat, C["blue"])

        # Separador de categoría
        sep = tk.Frame(productos_container, bg=C["panel"])
        sep.pack(fill="x", padx=8, pady=(10, 2))
        tk.Frame(sep, bg=accent, width=4, height=20).pack(side="left")
        tk.Label(sep, text=f"  {ICONOS_CAT.get(cat,'📦')}  {cat.upper()}",
                 font=("Segoe UI", 9, "bold"), bg=C["panel"], fg=accent).pack(side="left")

        for prod in items:
            nombre = prod["nombre"]
            precio = prod["precio"]
            bg_cat = C["cat_colors"].get(cat, C["cat_colors"]["General"])

            card = tk.Frame(productos_container, bg=bg_cat,
                             highlightbackground=accent, highlightthickness=1)
            card.pack(fill="x", padx=8, pady=4)
            _cards_ref.append((card, nombre))

            # Franja lateral de color
            tk.Frame(card, bg=accent, width=4).pack(side="left", fill="y")
            # Ícono
            tk.Label(card, text=ICONOS.get(nombre, ICONOS_CAT.get(cat,"🍶")),
                     font=("Segoe UI Emoji", 20), bg=bg_cat
                     ).pack(side="left", padx=(10,8), pady=10)
            # Nombre + precio
            info = tk.Frame(card, bg=bg_cat)
            info.pack(side="left", expand=True, fill="x", pady=8)
            tk.Label(info, text=nombre, font=("Segoe UI",11,"bold"),
                     bg=bg_cat, fg=C["text"]).pack(anchor="w")
            tk.Label(info, text=f"${precio:,}", font=("Segoe UI",10),
                     bg=bg_cat, fg=C["subtext"]).pack(anchor="w")
            # Botón +
            b_add = tk.Button(card, text="+", font=("Segoe UI",14,"bold"),
                              bg=accent, fg="white", relief="flat",
                              width=3, cursor="hand2",
                              activebackground=C["blue_dark"],
                              command=lambda n=nombre: agregar(n))
            b_add.pack(side="right", padx=10, pady=8, ipady=4)
            b_add.bind("<Enter>", lambda e, b=b_add: b.config(bg=C["blue_dark"]))
            b_add.bind("<Leave>", lambda e, b=b_add, c=accent: b.config(bg=c))

    actualizar()
    return ventana
