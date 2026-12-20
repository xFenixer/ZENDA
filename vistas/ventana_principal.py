import calendar
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from PIL import Image, ImageTk
from vistas.estilos import (
    RUTA_LOGO_ZENDA, RUTA_ICO_ZENDA, BG_PRINCIPAL, BG_CARD, BG_SIDEBAR, BG_SIDEBAR_HOVER,
    TEXTO_OSCURO, TEXTO_SUAVE, TEXTO_BLANCO, COLOR_INGRESO, COLOR_GASTO,
    COLOR_EXITO, COLOR_ALERTA, COLOR_BORDE, FUENTE_TITULO, FUENTE_SUBTITULO,
    FUENTE_NORMAL, FUENTE_NEGRITA, FUENTE_MONTO_GRANDE
)
from vistas.panel_graficos import PanelGraficos
from modelos.cuenta import Cuenta
from modelos.movimiento import Categoria, Movimiento
from modelos.gestion import Presupuesto, MetaAhorro, Deuda, GastoRecurrente
from modelos.analisis import ConsejoFinanciero
from conexion.conexion_bd import ConexionBD


class VentanaPrincipal(tk.Tk):
    """
    Ventana Principal de Zenda:
    - Menú lateral izquierdo colapsable ('<<' junto a Cuenta) con logo de Zenda.
    - Área central dinámica según módulo seleccionado.
    - Panel lateral derecho desplegable ('<<') para Gráficos y Diagnóstico.
    """

    def __init__(self, usuario, on_logout):
        super().__init__()
        self.usuario = usuario
        self.on_logout = on_logout
        self.title(f"Zenda - {self.usuario.nombre_completo}")
        ruta_ico = os.path.abspath(RUTA_ICO_ZENDA)
        if os.path.exists(ruta_ico):
            try:
                self.iconbitmap(ruta_ico)
            except Exception:
                pass
        self.geometry("1140x680")
        self.minsize(980, 620)
        self.configure(bg=BG_PRINCIPAL)

        self.sidebar_expandido = True
        self.graficos_visibles = True
        self.cuentas = []
        self.cuenta_activa = None
        self._logo_sidebar = None

        self._construir_layout()
        self._cargar_cuentas()
        self.mostrar_movimientos()

    def _es_admin(self) -> bool:
        correo = (self.usuario.correo or "").strip().lower()
        return correo in ("admin@zenda.app", "admin@admin.com") or correo.startswith("admin@")

    def _construir_layout(self):
        self.sidebar = tk.Frame(self, bg=BG_SIDEBAR, width=215)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand_box = tk.Frame(self.sidebar, bg=BG_SIDEBAR)
        brand_box.pack(fill="x", padx=12, pady=(12, 4))
        if os.path.exists(RUTA_LOGO_ZENDA):
            try:
                img = Image.open(RUTA_LOGO_ZENDA)
                img.thumbnail((34, 34))
                self._logo_sidebar = ImageTk.PhotoImage(img)
                tk.Label(brand_box, image=self._logo_sidebar, bg=BG_SIDEBAR).pack(side="left", padx=(0, 8))
            except Exception:
                pass
        self.lbl_marca_side = tk.Label(
            brand_box, text="ZENDA", font=("Segoe UI", 13, "bold"), fg="#2ED087", bg=BG_SIDEBAR
        )
        self.lbl_marca_side.pack(side="left")

        top_side = tk.Frame(self.sidebar, bg=BG_SIDEBAR)
        top_side.pack(fill="x", pady=(6, 5), padx=6)

        self.btn_cuenta = tk.Button(
            top_side, text="👤  Cuenta", font=FUENTE_NEGRITA, fg=TEXTO_BLANCO,
            bg=BG_SIDEBAR, activebackground=BG_SIDEBAR_HOVER, activeforeground=TEXTO_BLANCO,
            relief="flat", anchor="w", padx=10, cursor="hand2", command=self.mostrar_cuenta
        )
        self.btn_cuenta.pack(side="left", fill="x", expand=True, ipady=8)

        self.btn_colapsar_menu = tk.Button(
            top_side, text="<<", font=FUENTE_NEGRITA, fg=TEXTO_BLANCO,
            bg="#1F2937", relief="flat", width=3, cursor="hand2", command=self._toggle_sidebar
        )
        self.btn_colapsar_menu.pack(side="right", ipady=6)

        self.botones_nav = []
        items_superiores = [
            ("💸  Movimientos", "💸", self.mostrar_movimientos),
            ("📊  Gráficos", "📊", self._toggle_graficos),
            ("🏷️  Categorías", "🏷️", self.mostrar_categorias),
            ("🎯  Gestión", "🎯", self.mostrar_gestion),
        ]
        for texto_largo, icono, cmd in items_superiores:
            btn = tk.Button(
                self.sidebar, text=texto_largo, font=FUENTE_NEGRITA, fg=TEXTO_BLANCO,
                bg=BG_SIDEBAR, activebackground=BG_SIDEBAR_HOVER, activeforeground=TEXTO_BLANCO,
                relief="flat", anchor="w", padx=16, cursor="hand2", command=cmd
            )
            btn.pack(fill="x", pady=3, ipady=8)
            self.botones_nav.append((btn, texto_largo, icono))

        items_inferiores = [
            ("⚙️  Configuración", "⚙️", self.mostrar_configuracion),
            ("❓  Ayuda", "❓", self.mostrar_ayuda),
        ]
        for texto_largo, icono, cmd in items_inferiores:
            btn = tk.Button(
                self.sidebar, text=texto_largo, font=FUENTE_NEGRITA, fg=TEXTO_BLANCO,
                bg=BG_SIDEBAR, activebackground=BG_SIDEBAR_HOVER, activeforeground=TEXTO_BLANCO,
                relief="flat", anchor="w", padx=16, cursor="hand2", command=cmd
            )
            btn.pack(side="bottom", fill="x", pady=3, ipady=8)
            self.botones_nav.append((btn, texto_largo, icono))

        self.panel_graficos = PanelGraficos(self, self.usuario)
        self.panel_graficos.pack(side="right", fill="y")

        self.area_central = tk.Frame(self, bg=BG_PRINCIPAL)
        self.area_central.pack(side="left", fill="both", expand=True)

    def _toggle_sidebar(self):
        self.sidebar_expandido = not self.sidebar_expandido
        if self.sidebar_expandido:
            self.sidebar.config(width=215)
            self.lbl_marca_side.pack(side="left")
            self.btn_cuenta.config(text="👤  Cuenta")
            self.btn_colapsar_menu.config(text="<<")
            for btn, texto_largo, _ in self.botones_nav:
                btn.config(text=texto_largo, anchor="w", padx=16)
        else:
            self.sidebar.config(width=68)
            self.lbl_marca_side.pack_forget()
            self.btn_cuenta.config(text="👤")
            self.btn_colapsar_menu.config(text=">>")
            for btn, _, icono in self.botones_nav:
                btn.config(text=icono, anchor="center", padx=0)

    def _toggle_graficos(self):
        self.graficos_visibles = not self.graficos_visibles
        if self.graficos_visibles:
            self.panel_graficos.pack(side="right", fill="y")
            self.panel_graficos.actualizar()
        else:
            self.panel_graficos.pack_forget()

    def _limpiar_area_central(self):
        for w in self.area_central.winfo_children():
            w.destroy()

    def _cargar_cuentas(self):
        try:
            self.cuentas = Cuenta.obtener_por_usuario(self.usuario.id_usuario)
            if self.cuentas:
                if not self.cuenta_activa:
                    self.cuenta_activa = self.cuentas[0]
                else:
                    for c in self.cuentas:
                        if c.id_cuenta == self.cuenta_activa.id_cuenta:
                            self.cuenta_activa = c
                            break
        except Exception as e:
            messagebox.showerror("Error BD", f"No se pudieron cargar las cuentas: {e}")

    def _total_todas_cuentas(self) -> float:
        return sum(float(c.saldo_actual) for c in self.cuentas)

    def _abrir_selector_calendario(self, parent, entry_destino: tk.Entry):
        try:
            actual = date.fromisoformat(entry_destino.get().strip())
        except ValueError:
            actual = date.today()

        estado_cal = {"anio": actual.year, "mes": actual.month}

        win = tk.Toplevel(parent)
        win.title("📅 Seleccionar fecha")
        win.geometry("270x250")
        win.resizable(False, False)
        win.configure(bg=BG_CARD)
        win.grab_set()

        cab = tk.Frame(win, bg=COLOR_INGRESO)
        cab.pack(fill="x", pady=(0, 6))

        lbl_mes = tk.Label(cab, text="", font=FUENTE_NEGRITA, fg=TEXTO_BLANCO, bg=COLOR_INGRESO)
        lbl_mes.pack(side="left", expand=True, pady=6)

        grilla = tk.Frame(win, bg=BG_CARD)
        grilla.pack(fill="both", expand=True, padx=8, pady=4)

        def render_mes():
            for w in grilla.winfo_children():
                w.destroy()
            anio, mes = estado_cal["anio"], estado_cal["mes"]
            lbl_mes.config(text=f"{calendar.month_name[mes].capitalize()} {anio}")

            dias = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do"]
            for col_i, d_nom in enumerate(dias):
                tk.Label(grilla, text=d_nom, font=("Segoe UI", 8, "bold"), fg=TEXTO_SUAVE, bg=BG_CARD).grid(row=0, column=col_i, padx=2, pady=2)

            for sem_i, semana in enumerate(calendar.monthcalendar(anio, mes), start=1):
                for dia_i, dia_num in enumerate(semana):
                    if dia_num == 0:
                        tk.Label(grilla, text="", bg=BG_CARD, width=3).grid(row=sem_i, column=dia_i, padx=1, pady=1)
                    else:
                        fecha_str = f"{anio:04d}-{mes:02d}-{dia_num:02d}"
                        es_hoy = (fecha_str == entry_destino.get().strip())
                        tk.Button(
                            grilla, text=str(dia_num), width=3,
                            font=("Segoe UI", 8, "bold" if es_hoy else "normal"),
                            bg=COLOR_INGRESO if es_hoy else "#F7F9F8",
                            fg=TEXTO_BLANCO if es_hoy else TEXTO_OSCURO,
                            relief="flat", cursor="hand2",
                            command=lambda f=fecha_str: (entry_destino.delete(0, tk.END), entry_destino.insert(0, f), win.destroy())
                        ).grid(row=sem_i, column=dia_i, padx=1, pady=1)

        def mover_mes(delta):
            m = estado_cal["mes"] + delta
            a = estado_cal["anio"]
            if m < 1:
                m = 12
                a -= 1
            elif m > 12:
                m = 1
                a += 1
            estado_cal["mes"], estado_cal["anio"] = m, a
            render_mes()

        tk.Button(cab, text="◀", bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", command=lambda: mover_mes(-1)).pack(side="left", padx=4)
        tk.Button(cab, text="▶", bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", command=lambda: mover_mes(1)).pack(side="right", padx=4)
        render_mes()

    def mostrar_movimientos(self):
        self._limpiar_area_central()
        self._cargar_cuentas()

        header = tk.Frame(self.area_central, bg=BG_PRINCIPAL)
        header.pack(fill="x", padx=20, pady=(15, 8))

        opciones = [f"💳 {c.nombre_cuenta} : {c.tipo_cuenta}" for c in self.cuentas]
        self.combo_cuentas = ttk.Combobox(header, values=opciones, state="readonly", font=FUENTE_SUBTITULO, width=34)
        if opciones:
            idx_actual = 0
            for i, c in enumerate(self.cuentas):
                if self.cuenta_activa and c.id_cuenta == self.cuenta_activa.id_cuenta:
                    idx_actual = i
                    break
            self.combo_cuentas.current(idx_actual)
        self.combo_cuentas.pack(side="left")
        self.combo_cuentas.bind("<<ComboboxSelected>>", self._al_cambiar_cuenta)

        tk.Button(
            header, text="📊 Gráficos", font=FUENTE_NEGRITA, bg=BG_CARD, fg=TEXTO_OSCURO,
            relief="solid", bd=1, padx=10, cursor="hand2", command=self._toggle_graficos
        ).pack(side="right")

        tk.Label(
            self.area_central,
            text=f"👋 {self.usuario.nombre_completo}  |  Control diario de ingresos y egresos",
            font=FUENTE_NORMAL, fg=TEXTO_SUAVE, bg=BG_PRINCIPAL
        ).pack(anchor="w", padx=20, pady=(0, 10))

        card_saldo = tk.Frame(self.area_central, bg=BG_CARD, highlightbackground=COLOR_BORDE, highlightthickness=1)
        card_saldo.pack(fill="x", padx=20, pady=5)

        fila_saldo = tk.Frame(card_saldo, bg=BG_CARD)
        fila_saldo.pack(fill="x", padx=20, pady=(14, 4))
        tk.Label(fila_saldo, text="💰 Saldo de cuenta activa:", font=FUENTE_SUBTITULO, fg=TEXTO_SUAVE, bg=BG_CARD).pack(side="left")
        tk.Label(
            fila_saldo,
            text=f"🏦 Total todas las cuentas: S/ {self._total_todas_cuentas():,.2f}",
            font=FUENTE_NEGRITA, fg=COLOR_INGRESO, bg=BG_CARD
        ).pack(side="right")

        fila_monto = tk.Frame(card_saldo, bg=BG_CARD)
        fila_monto.pack(fill="x", padx=20, pady=(0, 10))

        saldo_val = self.cuenta_activa.saldo_actual if self.cuenta_activa else 0.0
        self.lbl_saldo = tk.Label(
            fila_monto, text=f"S/ {saldo_val:,.2f}", font=FUENTE_MONTO_GRANDE,
            fg=TEXTO_OSCURO, bg=BG_CARD
        )
        self.lbl_saldo.pack(side="left")

        tk.Button(
            fila_monto, text="➕ Añadir", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO,
            relief="flat", padx=16, pady=6, cursor="hand2", command=self._abrir_modal_movimiento
        ).pack(side="left", padx=20)

        fila_totales = tk.Frame(card_saldo, bg=BG_CARD)
        fila_totales.pack(fill="x", padx=20, pady=(4, 14))

        col_ing = tk.Frame(fila_totales, bg=BG_CARD)
        col_ing.pack(side="left", padx=(0, 40))
        tk.Label(col_ing, text="📈 Ingresos", font=FUENTE_NEGRITA, fg=TEXTO_SUAVE, bg=BG_CARD).pack(anchor="w")
        self.lbl_ingresos = tk.Label(col_ing, text="S/ 0.00", font=FUENTE_SUBTITULO, fg=COLOR_EXITO, bg=BG_CARD)
        self.lbl_ingresos.pack(anchor="w")

        col_gas = tk.Frame(fila_totales, bg=BG_CARD)
        col_gas.pack(side="left")
        tk.Label(col_gas, text="📉 Gastos", font=FUENTE_NEGRITA, fg=TEXTO_SUAVE, bg=BG_CARD).pack(anchor="w")
        self.lbl_gastos = tk.Label(col_gas, text="S/ 0.00", font=FUENTE_SUBTITULO, fg=COLOR_GASTO, bg=BG_CARD)
        self.lbl_gastos.pack(anchor="w")

        barra_filtros = tk.Frame(self.area_central, bg=BG_PRINCIPAL)
        barra_filtros.pack(fill="x", padx=20, pady=(12, 6))
        tk.Label(barra_filtros, text="🧾 Historial de movimientos:", font=FUENTE_SUBTITULO, fg=TEXTO_OSCURO, bg=BG_PRINCIPAL).pack(side="left")

        for filtro in ("Todos", "Ingreso", "Gasto"):
            tk.Button(
                barra_filtros, text=filtro, font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXTO_OSCURO,
                relief="solid", bd=1, padx=10, cursor="hand2",
                command=lambda f=filtro: self._refrescar_tabla_movimientos(f)
            ).pack(side="right", padx=3)

        frame_tabla = tk.Frame(self.area_central, bg=BG_CARD)
        frame_tabla.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        columnas = ("fecha", "clasificacion", "tipo", "metodo", "monto", "descripcion")
        self.tabla_movs = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=10)
        self.tabla_movs.heading("fecha", text="📅 Fecha")
        self.tabla_movs.heading("clasificacion", text="🏷️ Categoría")
        self.tabla_movs.heading("tipo", text="🔄 Tipo")
        self.tabla_movs.heading("metodo", text="💳 Método")
        self.tabla_movs.heading("monto", text="💵 Monto (S/)")
        self.tabla_movs.heading("descripcion", text="📝 Nota / Descripción")

        self.tabla_movs.column("fecha", width=95, anchor="center")
        self.tabla_movs.column("clasificacion", width=140)
        self.tabla_movs.column("tipo", width=80, anchor="center")
        self.tabla_movs.column("metodo", width=105, anchor="center")
        self.tabla_movs.column("monto", width=105, anchor="e")
        self.tabla_movs.column("descripcion", width=190)

        self.tabla_movs.pack(fill="both", expand=True)
        self._refrescar_tabla_movimientos("Todos")
        if self.graficos_visibles:
            self.panel_graficos.actualizar()

    def _al_cambiar_cuenta(self, _event=None):
        idx = self.combo_cuentas.current()
        if 0 <= idx < len(self.cuentas):
            self.cuenta_activa = self.cuentas[idx]
            self.lbl_saldo.config(text=f"S/ {self.cuenta_activa.saldo_actual:,.2f}")
            self._refrescar_tabla_movimientos("Todos")

    def _refrescar_tabla_movimientos(self, filtro="Todos"):
        for item in self.tabla_movs.get_children():
            self.tabla_movs.delete(item)

        if not self.cuenta_activa:
            return

        try:
            tot_ing, tot_gas = Movimiento.obtener_totales_cuenta(
                self.usuario.id_usuario, self.cuenta_activa.id_cuenta
            )
            self.lbl_ingresos.config(text=f"S/ {tot_ing:,.2f}")
            self.lbl_gastos.config(text=f"S/ {tot_gas:,.2f}")

            filas = Movimiento.listar_por_cuenta(
                self.usuario.id_usuario, self.cuenta_activa.id_cuenta, filtro
            )
            for f in filas:
                tipo_txt = f[3]
                signo = "+" if tipo_txt == "Ingreso" else "-"
                tipo_emoji = f"📈 {tipo_txt}" if tipo_txt == "Ingreso" else f"📉 {tipo_txt}"
                self.tabla_movs.insert(
                    "", "end",
                    values=(str(f[1]), f[2], tipo_emoji, f[4], f"{signo} S/ {float(f[5]):,.2f}", f[6])
                )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el historial: {e}")

    def _abrir_modal_movimiento(self):
        if not self.cuenta_activa:
            messagebox.showwarning("Sin cuenta", "Crea primero una cuenta en el módulo 'Cuenta'.")
            return

        modal = tk.Toplevel(self)
        modal.title("➕ Añadir Movimiento")
        modal.geometry("410x540")
        modal.resizable(False, False)
        modal.configure(bg=BG_CARD)
        modal.grab_set()

        tk.Label(modal, text="📝 Registrar Movimiento", font=FUENTE_SUBTITULO, bg=BG_CARD, fg=TEXTO_OSCURO).pack(pady=(12, 8))

        form = tk.Frame(modal, bg=BG_CARD)
        form.pack(fill="x", padx=24)

        tk.Label(form, text="Tipo de movimiento:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(anchor="w")
        cb_tipo = ttk.Combobox(form, values=["Gasto", "Ingreso"], state="readonly")
        cb_tipo.current(0)
        cb_tipo.pack(fill="x", pady=(2, 6))

        tk.Label(form, text="Categoría:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(anchor="w")
        cb_cat = ttk.Combobox(form, state="readonly")
        cb_cat.pack(fill="x", pady=(2, 6))

        categorias_actuales = []

        def cargar_cats(_e=None):
            nonlocal categorias_actuales
            categorias_actuales = Categoria.listar_por_tipo(cb_tipo.get())
            cb_cat["values"] = [c.nombre for c in categorias_actuales]
            if categorias_actuales:
                cb_cat.current(0)

        cb_tipo.bind("<<ComboboxSelected>>", cargar_cats)
        cargar_cats()

        tk.Label(form, text="📅 Fecha (AAAA-MM-DD):", font=FUENTE_NEGRITA, bg=BG_CARD).pack(anchor="w")
        fila_fecha = tk.Frame(form, bg=BG_CARD)
        fila_fecha.pack(fill="x", pady=(2, 6))
        ent_fecha = tk.Entry(fila_fecha, relief="solid", bd=1)
        ent_fecha.insert(0, date.today().isoformat())
        ent_fecha.pack(side="left", fill="x", expand=True, ipady=3)
        tk.Button(
            fila_fecha, text="📅", bg="#F7F9F8", relief="solid", bd=1, width=3, cursor="hand2",
            command=lambda: self._abrir_selector_calendario(modal, ent_fecha)
        ).pack(side="right", padx=(4, 0), ipady=1)

        tk.Label(form, text="💳 Método de pago:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(anchor="w")
        cb_metodo = ttk.Combobox(
            form,
            values=["Yape", "Plin", "Efectivo", "Debito", "Credito", "Transferencia"],
            state="readonly"
        )
        cb_metodo.current(0)
        cb_metodo.pack(fill="x", pady=(2, 6))

        tk.Label(form, text="💵 Monto (S/):", font=FUENTE_NEGRITA, bg=BG_CARD).pack(anchor="w")
        ent_monto = tk.Entry(form, relief="solid", bd=1)
        ent_monto.pack(fill="x", ipady=3, pady=(2, 6))

        box_cuotas = tk.Frame(form, bg="#F0FDF4", highlightbackground=COLOR_INGRESO, highlightthickness=1)
        box_cuotas.pack(fill="x", pady=(2, 6))

        fila_cuo_top = tk.Frame(box_cuotas, bg="#F0FDF4")
        fila_cuo_top.pack(fill="x", padx=8, pady=(6, 4))
        tk.Label(fila_cuo_top, text="💳 Cuotas (Tarjeta):", font=("Segoe UI", 9, "bold"), bg="#F0FDF4", fg=TEXTO_OSCURO).pack(side="left")
        spn_cuotas = tk.Spinbox(fila_cuo_top, from_=1, to=36, width=5, relief="solid", bd=1)
        spn_cuotas.pack(side="right")

        lbl_detalle_cuota = tk.Label(
            box_cuotas, text="Monto por cuota: S/ 0.00 (1 cuota)",
            font=("Segoe UI", 9, "bold"), fg=COLOR_INGRESO, bg="#F0FDF4"
        )
        lbl_detalle_cuota.pack(anchor="w", padx=8, pady=(0, 6))

        def actualizar_cuotas(_e=None):
            es_credito = (cb_metodo.get() == "Credito") or (self.cuenta_activa.tipo_cuenta == "Tarjeta de Crédito")
            if not es_credito:
                box_cuotas.pack_forget()
                return
            if not box_cuotas.winfo_ismapped():
                box_cuotas.pack(fill="x", pady=(2, 6), before=lbl_desc)
            try:
                cuotas_n = max(1, int(spn_cuotas.get()))
                monto_val = float(ent_monto.get())
                if monto_val > 0:
                    por_cuota = monto_val / cuotas_n
                    lbl_detalle_cuota.config(
                        text=f"Total S/ {monto_val:,.2f} en {cuotas_n} cuota(s) → S/ {por_cuota:,.2f} c/u"
                    )
                else:
                    lbl_detalle_cuota.config(text=f"Monto por cuota: S/ 0.00 ({cuotas_n} cuota(s))")
            except ValueError:
                lbl_detalle_cuota.config(text="Ingrese un monto válido para calcular cuotas")

        cb_metodo.bind("<<ComboboxSelected>>", actualizar_cuotas)
        spn_cuotas.config(command=actualizar_cuotas)
        spn_cuotas.bind("<KeyRelease>", actualizar_cuotas)
        ent_monto.bind("<KeyRelease>", actualizar_cuotas)

        lbl_desc = tk.Label(form, text="📝 Descripción / Nota:", font=FUENTE_NEGRITA, bg=BG_CARD)
        lbl_desc.pack(anchor="w")
        ent_desc = tk.Entry(form, relief="solid", bd=1)
        ent_desc.pack(fill="x", ipady=3, pady=(2, 10))

        actualizar_cuotas()

        def guardar():
            if not categorias_actuales:
                messagebox.showerror("Error", "No hay categorías registradas para este tipo.")
                return
            try:
                cat_sel = categorias_actuales[cb_cat.current()]
                desc_final = ent_desc.get().strip()
                if cb_metodo.get() == "Credito":
                    cuotas_n = max(1, int(spn_cuotas.get()))
                    monto_f = float(ent_monto.get())
                    extra_cuota = f"[{cuotas_n} cuotas de S/ {monto_f / cuotas_n:,.2f}]"
                    desc_final = f"{desc_final} {extra_cuota}".strip()

                mov = Movimiento(
                    id_usuario=self.usuario.id_usuario,
                    id_cuenta=self.cuenta_activa.id_cuenta,
                    id_categoria=cat_sel.id_categoria,
                    tipo_movimiento=cb_tipo.get(),
                    metodo_pago=cb_metodo.get(),
                    monto=ent_monto.get(),
                    descripcion=desc_final,
                    fecha_movimiento=ent_fecha.get().strip(),
                )
                alerta = mov.registrar(self.cuenta_activa)
                modal.destroy()
                self.mostrar_movimientos()
                if alerta:
                    messagebox.showwarning("⚠️ Alerta de Presupuesto", alerta)
                else:
                    messagebox.showinfo("✅ Éxito", "Movimiento registrado correctamente.")
            except Exception as e:
                messagebox.showerror("Validación", str(e))

        tk.Button(
            form, text="💾 Guardar Movimiento", font=FUENTE_NEGRITA, bg=COLOR_EXITO, fg=TEXTO_BLANCO,
            relief="flat", cursor="hand2", command=guardar
        ).pack(fill="x", ipady=7)

    def mostrar_cuenta(self):
        self._limpiar_area_central()
        self._cargar_cuentas()

        tk.Label(self.area_central, text="🏦 Mis Cuentas y Billeteras", font=FUENTE_TITULO, bg=BG_PRINCIPAL, fg=TEXTO_OSCURO).pack(anchor="w", padx=20, pady=(15, 6))

        tk.Label(
            self.area_central,
            text=f"💰 Saldo consolidado en todas tus cuentas: S/ {self._total_todas_cuentas():,.2f}",
            font=FUENTE_SUBTITULO, bg=BG_PRINCIPAL, fg=COLOR_INGRESO
        ).pack(anchor="w", padx=20, pady=(0, 8))

        card_new = tk.Frame(self.area_central, bg=BG_CARD, highlightbackground=COLOR_BORDE, highlightthickness=1)
        card_new.pack(fill="x", padx=20, pady=5)

        fila = tk.Frame(card_new, bg=BG_CARD)
        fila.pack(fill="x", padx=15, pady=12)

        tk.Label(fila, text="Nombre:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_nombre = tk.Entry(fila, width=18, relief="solid", bd=1)
        ent_nombre.pack(side="left", padx=(5, 12), ipady=3)

        tk.Label(fila, text="Tipo:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        cb_tipo = ttk.Combobox(fila, values=["Billetera Digital", "Banco", "Efectivo", "Tarjeta de Crédito"], state="readonly", width=16)
        cb_tipo.current(0)
        cb_tipo.pack(side="left", padx=(5, 12))

        tk.Label(fila, text="Saldo inicial (S/):", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_saldo = tk.Entry(fila, width=10, relief="solid", bd=1)
        ent_saldo.insert(0, "0.00")
        ent_saldo.pack(side="left", padx=(5, 12), ipady=3)

        def crear_cta():
            try:
                Cuenta.registrar_nueva(
                    self.usuario.id_usuario, ent_nombre.get(), cb_tipo.get(), float(ent_saldo.get())
                )
                messagebox.showinfo("✅ Éxito", "Cuenta creada correctamente.")
                self.mostrar_cuenta()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(fila, text="➕ Crear Cuenta", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", padx=12, command=crear_cta).pack(side="left")

        tabla = ttk.Treeview(self.area_central, columns=("nombre", "tipo", "saldo"), show="headings")
        tabla.heading("nombre", text="💳 Nombre de Cuenta")
        tabla.heading("tipo", text="📂 Tipo de Cuenta")
        tabla.heading("saldo", text="💰 Saldo Actual (S/)")
        tabla.pack(fill="both", expand=True, padx=20, pady=15)

        for c in self.cuentas:
            tabla.insert("", "end", values=(c.nombre_cuenta, c.tipo_cuenta, f"S/ {c.saldo_actual:,.2f}"))

    def mostrar_categorias(self):
        self._limpiar_area_central()
        tk.Label(self.area_central, text="🏷️ Categorías de Ingresos y Gastos", font=FUENTE_TITULO, bg=BG_PRINCIPAL, fg=TEXTO_OSCURO).pack(anchor="w", padx=20, pady=(15, 10))

        card = tk.Frame(self.area_central, bg=BG_CARD, highlightbackground=COLOR_BORDE, highlightthickness=1)
        card.pack(fill="x", padx=20, pady=5)

        fila = tk.Frame(card, bg=BG_CARD)
        fila.pack(fill="x", padx=15, pady=12)

        tk.Label(fila, text="Nombre:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_nom = tk.Entry(fila, width=20, relief="solid", bd=1)
        ent_nom.pack(side="left", padx=(5, 12), ipady=3)

        tk.Label(fila, text="Tipo:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        cb_tipo = ttk.Combobox(fila, values=["Gasto", "Ingreso"], state="readonly", width=10)
        cb_tipo.current(0)
        cb_tipo.pack(side="left", padx=(5, 12))

        var_esencial = tk.BooleanVar(value=True)
        tk.Checkbutton(fila, text="Es gasto esencial", variable=var_esencial, bg=BG_CARD, font=FUENTE_NORMAL).pack(side="left", padx=8)

        def agregar_cat():
            try:
                Categoria.crear(ent_nom.get(), cb_tipo.get(), var_esencial.get())
                messagebox.showinfo("✅ Éxito", "Categoría registrada.")
                self.mostrar_categorias()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(fila, text="➕ Agregar", font=FUENTE_NEGRITA, bg=COLOR_EXITO, fg=TEXTO_BLANCO, relief="flat", padx=12, command=agregar_cat).pack(side="left", padx=8)

        tabla = ttk.Treeview(self.area_central, columns=("nombre", "tipo", "esencial"), show="headings")
        tabla.heading("nombre", text="🏷️ Categoría")
        tabla.heading("tipo", text="🔄 Tipo")
        tabla.heading("esencial", text="📌 Clasificación")
        tabla.pack(fill="both", expand=True, padx=20, pady=15)

        for cat in Categoria.listar_todas():
            etiq = "🛡️ Esencial" if cat.esencial else "✨ No esencial"
            tabla.insert("", "end", values=(cat.nombre, cat.tipo, etiq))

    def _parsear_float(self, texto: str, nombre_campo: str) -> float:
        valor_txt = texto.strip().replace(",", ".")
        if not valor_txt:
            raise ValueError(f"Ingrese un valor numérico en '{nombre_campo}'.")
        try:
            return float(valor_txt)
        except ValueError:
            raise ValueError(f"El campo '{nombre_campo}' debe ser un número válido.")

    def _parsear_int(self, texto: str, nombre_campo: str) -> int:
        valor_txt = texto.strip()
        if not valor_txt:
            raise ValueError(f"Ingrese un número entero en '{nombre_campo}'.")
        try:
            return int(valor_txt)
        except ValueError:
            raise ValueError(f"El campo '{nombre_campo}' debe ser un número entero válido.")

    def _sincronizar_cuentas_y_graficos(self):
        """Recarga saldos de cuentas desde BD y refresca el panel de gráficos."""
        self._cargar_cuentas()
        if self.graficos_visibles and hasattr(self, "panel_graficos") and self.panel_graficos is not None:
            try:
                self.panel_graficos.actualizar()
            except Exception:
                pass

    def _etiquetas_cuentas(self) -> list[str]:
        return [f"{c.nombre_cuenta} ({c.tipo_cuenta} · S/ {c.saldo_actual:,.2f})" for c in self.cuentas]

    def mostrar_gestion(self):
        self._limpiar_area_central()
        self._sincronizar_cuentas_y_graficos()
        self._callbacks_refresco_gestion = []

        tk.Label(
            self.area_central, text="🎯 Gestión y Planificación Financiera",
            font=FUENTE_TITULO, bg=BG_PRINCIPAL, fg=TEXTO_OSCURO
        ).pack(anchor="w", padx=20, pady=(15, 8))

        notebook = ttk.Notebook(self.area_central)
        notebook.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        tab_presup = tk.Frame(notebook, bg=BG_CARD)
        tab_metas = tk.Frame(notebook, bg=BG_CARD)
        tab_deudas = tk.Frame(notebook, bg=BG_CARD)
        tab_rec = tk.Frame(notebook, bg=BG_CARD)

        notebook.add(tab_presup, text="  📊 Presupuestos Mensuales  ")
        notebook.add(tab_metas, text="  🎯 Metas de Ahorro  ")
        notebook.add(tab_deudas, text="  💳 Deudas y Cuotas  ")
        notebook.add(tab_rec, text="  🔁 Gastos Recurrentes  ")

        self._construir_tab_presupuestos(tab_presup)
        self._construir_tab_metas(tab_metas)
        self._construir_tab_deudas(tab_deudas)
        self._construir_tab_recurrentes(tab_rec)

        def al_cambiar_tab(_event=None):
            self._sincronizar_cuentas_y_graficos()
            for fn in self._callbacks_refresco_gestion:
                fn()

        notebook.bind("<<NotebookTabChanged>>", al_cambiar_tab)

    def _construir_tab_presupuestos(self, parent):
        hoy = date.today()
        top = tk.Frame(parent, bg=BG_CARD)
        top.pack(fill="x", padx=15, pady=12)

        cats_gasto = Categoria.listar_por_tipo("Gasto")
        tk.Label(top, text="Categoría Gasto:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        cb_cat = ttk.Combobox(top, values=[c.nombre for c in cats_gasto], state="readonly", width=22)
        if cats_gasto:
            cb_cat.current(0)
        cb_cat.pack(side="left", padx=(5, 12))

        tk.Label(top, text="Límite Mensual (S/):", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_lim = tk.Entry(top, width=12, relief="solid", bd=1)
        ent_lim.pack(side="left", padx=(5, 12), ipady=3)

        tabla = ttk.Treeview(parent, columns=("cat", "limite", "gastado", "estado"), show="headings")
        tabla.heading("cat", text="Categoría")
        tabla.heading("limite", text="Límite Mes (S/)")
        tabla.heading("gastado", text="Gastado Actual (S/)")
        tabla.heading("estado", text="Consumo (%)")
        tabla.pack(fill="both", expand=True, padx=15, pady=6)

        barra_inf = tk.Frame(parent, bg="#F7F9F8", highlightbackground=COLOR_BORDE, highlightthickness=1)
        barra_inf.pack(fill="x", padx=15, pady=(4, 12))
        tk.Label(
            barra_inf, text="Selecciona un presupuesto de la tabla si deseas eliminarlo:",
            font=FUENTE_NORMAL, fg=TEXTO_SUAVE, bg="#F7F9F8"
        ).pack(side="left", padx=(10, 8), pady=7)

        def refrescar():
            for i in tabla.get_children():
                tabla.delete(i)
            for row in Presupuesto.listar_con_consumo(self.usuario.id_usuario, hoy.year, hoy.month):
                lim, gas = float(row[2]), float(row[3])
                pct = (gas / lim * 100) if lim > 0 else 0
                tabla.insert("", "end", iid=str(row[0]), values=(row[1], f"S/ {lim:,.2f}", f"S/ {gas:,.2f}", f"{pct:.1f}%"))

        def guardar():
            if not cats_gasto:
                messagebox.showwarning("Sin categorías", "Registre primero una categoría de gasto.")
                return
            try:
                limite = self._parsear_float(ent_lim.get(), "Límite Mensual")
                cat = cats_gasto[cb_cat.current()]
                Presupuesto.guardar_o_actualizar(
                    self.usuario.id_usuario, cat.id_categoria, hoy.year, hoy.month, limite
                )
                ent_lim.delete(0, tk.END)
                refrescar()
                messagebox.showinfo("✅ Éxito", "Límite mensual guardado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def eliminar_presupuesto():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione un presupuesto de la tabla para eliminar.")
                return
            if not messagebox.askyesno("Confirmar eliminación", "¿Desea eliminar el presupuesto seleccionado?"):
                return
            try:
                Presupuesto.eliminar(int(seleccion[0]))
                refrescar()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(top, text="💾 Guardar Límite", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=guardar).pack(side="left")
        tk.Button(barra_inf, text="🗑️ Eliminar Presupuesto", font=FUENTE_NEGRITA, bg=COLOR_GASTO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=eliminar_presupuesto).pack(side="right", padx=10, pady=5)
        self._callbacks_refresco_gestion.append(refrescar)
        refrescar()

    def _construir_tab_metas(self, parent):
        top = tk.Frame(parent, bg=BG_CARD)
        top.pack(fill="x", padx=15, pady=12)

        tk.Label(top, text="Meta:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_nom = tk.Entry(top, width=16, relief="solid", bd=1)
        ent_nom.pack(side="left", padx=(4, 8), ipady=3)

        tk.Label(top, text="Objetivo (S/):", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_obj = tk.Entry(top, width=9, relief="solid", bd=1)
        ent_obj.pack(side="left", padx=(4, 8), ipady=3)

        tk.Label(top, text="Fecha límite:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_fec = tk.Entry(top, width=11, relief="solid", bd=1)
        ent_fec.pack(side="left", padx=(4, 4), ipady=3)
        tk.Button(
            top, text="📅", bg="#F7F9F8", relief="solid", bd=1, cursor="hand2",
            command=lambda: self._abrir_selector_calendario(parent, ent_fec)
        ).pack(side="left", padx=(0, 8))

        tabla = ttk.Treeview(parent, columns=("meta", "objetivo", "ahorrado", "fecha", "progreso"), show="headings")
        tabla.heading("meta", text="🎯 Meta de Ahorro")
        tabla.heading("objetivo", text="Objetivo (S/)")
        tabla.heading("ahorrado", text="Ahorrado (S/)")
        tabla.heading("fecha", text="Fecha Límite")
        tabla.heading("progreso", text="Avance")
        tabla.column("meta", width=165)
        tabla.column("objetivo", width=105, anchor="e")
        tabla.column("ahorrado", width=105, anchor="e")
        tabla.column("fecha", width=95, anchor="center")
        tabla.column("progreso", width=145, anchor="center")
        tabla.pack(fill="both", expand=True, padx=15, pady=6)

        barra_abono = tk.Frame(parent, bg="#F0FDF4", highlightbackground=COLOR_INGRESO, highlightthickness=1)
        barra_abono.pack(fill="x", padx=15, pady=(4, 12))

        tk.Label(barra_abono, text="Cuenta:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg="#F0FDF4").pack(side="left", padx=(8, 4), pady=8)
        cb_cuenta = ttk.Combobox(barra_abono, state="readonly", width=26)
        cb_cuenta.pack(side="left", padx=(0, 8))

        tk.Label(barra_abono, text="Abono (S/):", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg="#F0FDF4").pack(side="left", padx=(0, 4))
        ent_abono = tk.Entry(barra_abono, width=9, relief="solid", bd=1)
        ent_abono.pack(side="left", padx=(0, 8), ipady=3)

        def actualizar_combo_cuentas():
            idx_prev = cb_cuenta.current()
            etiquetas = self._etiquetas_cuentas()
            cb_cuenta["values"] = etiquetas
            if etiquetas:
                cb_cuenta.current(idx_prev if 0 <= idx_prev < len(etiquetas) else 0)
            else:
                cb_cuenta.set("")

        def refrescar():
            actualizar_combo_cuentas()
            for i in tabla.get_children():
                tabla.delete(i)
            for m in MetaAhorro.listar_por_usuario(self.usuario.id_usuario):
                fec_txt = str(m.fecha_limite) if m.fecha_limite else "Sin fecha"
                tabla.insert(
                    "", "end",
                    iid=str(m.id_registro),
                    values=(
                        m.nombre,
                        f"S/ {m.monto_objetivo:,.2f}",
                        f"S/ {m.monto_ahorrado:,.2f}",
                        fec_txt,
                        m.obtener_estado_texto(),
                    ),
                )

        def crear():
            try:
                objetivo = self._parsear_float(ent_obj.get(), "Objetivo")
                MetaAhorro.crear(self.usuario.id_usuario, ent_nom.get(), objetivo, ent_fec.get().strip())
                ent_nom.delete(0, tk.END)
                ent_obj.delete(0, tk.END)
                ent_fec.delete(0, tk.END)
                refrescar()
                messagebox.showinfo("✅ Éxito", "Meta de ahorro creada correctamente.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def abonar_meta():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione una meta de la tabla para abonar.")
                return
            if not self.cuentas or cb_cuenta.current() < 0:
                messagebox.showwarning("Sin cuenta", "Debe tener al menos una cuenta o tarjeta registrada.")
                return
            try:
                id_meta = int(seleccion[0])
                monto = self._parsear_float(ent_abono.get(), "Monto de abono")
                cuenta_sel = self.cuentas[cb_cuenta.current()]
                MetaAhorro.abonar(id_meta, monto, cuenta_sel)
                ent_abono.delete(0, tk.END)
                self._sincronizar_cuentas_y_graficos()
                for fn in self._callbacks_refresco_gestion:
                    fn()
                messagebox.showinfo(
                    "✅ Abono registrado",
                    f"Se descontaron S/ {monto:,.2f} de '{cuenta_sel.nombre_cuenta}' y se abonaron a tu meta.",
                )
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def eliminar_meta():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione una meta de la tabla para eliminar.")
                return
            if not messagebox.askyesno(
                "Confirmar eliminación",
                "¿Desea eliminar esta meta de ahorro? (Los movimientos ya registrados en tus cuentas se conservarán en el historial).",
            ):
                return
            try:
                MetaAhorro.eliminar(int(seleccion[0]))
                refrescar()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(top, text="➕ Crear Meta", font=FUENTE_NEGRITA, bg=COLOR_EXITO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=crear).pack(side="left")
        tk.Button(barra_abono, text="➕ Abonar", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=abonar_meta).pack(side="left", pady=6)
        tk.Button(barra_abono, text="🗑️ Eliminar", font=FUENTE_NEGRITA, bg=COLOR_GASTO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=eliminar_meta).pack(side="right", padx=8, pady=6)
        self._callbacks_refresco_gestion.append(refrescar)
        refrescar()

    def _construir_tab_deudas(self, parent):
        top = tk.Frame(parent, bg=BG_CARD)
        top.pack(fill="x", padx=15, pady=12)

        tk.Label(top, text="Acreedor:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_acr = tk.Entry(top, width=14, relief="solid", bd=1)
        ent_acr.pack(side="left", padx=(4, 6), ipady=3)

        tk.Label(top, text="Monto (S/):", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_mon = tk.Entry(top, width=9, relief="solid", bd=1)
        ent_mon.pack(side="left", padx=(4, 6), ipady=3)

        tk.Label(top, text="Cuotas:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_cuo = tk.Entry(top, width=5, relief="solid", bd=1)
        ent_cuo.insert(0, "1")
        ent_cuo.pack(side="left", padx=(4, 6), ipady=3)

        tk.Label(top, text="Vence:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_ven = tk.Entry(top, width=11, relief="solid", bd=1)
        ent_ven.insert(0, date.today().isoformat())
        ent_ven.pack(side="left", padx=(4, 4), ipady=3)
        tk.Button(
            top, text="📅", bg="#F7F9F8", relief="solid", bd=1, cursor="hand2",
            command=lambda: self._abrir_selector_calendario(parent, ent_ven)
        ).pack(side="left", padx=(0, 6))

        tabla = ttk.Treeview(parent, columns=("acreedor", "total", "cuota_est", "pagado", "vence", "estado"), show="headings")
        tabla.heading("acreedor", text="Acreedor")
        tabla.heading("total", text="Monto Total")
        tabla.heading("cuota_est", text="Por Cuota")
        tabla.heading("pagado", text="Pagado")
        tabla.heading("vence", text="Vencimiento")
        tabla.heading("estado", text="Estado y Avance")
        tabla.column("acreedor", width=115)
        tabla.column("total", width=90, anchor="e")
        tabla.column("cuota_est", width=85, anchor="e")
        tabla.column("pagado", width=90, anchor="e")
        tabla.column("vence", width=90, anchor="center")
        tabla.column("estado", width=175, anchor="center")
        tabla.pack(fill="both", expand=True, padx=15, pady=6)

        barra_pago = tk.Frame(parent, bg="#FEF2F2", highlightbackground=COLOR_GASTO, highlightthickness=1)
        barra_pago.pack(fill="x", padx=15, pady=(4, 12))

        tk.Label(barra_pago, text="Cuenta:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg="#FEF2F2").pack(side="left", padx=(8, 4), pady=8)
        cb_cuenta = ttk.Combobox(barra_pago, state="readonly", width=26)
        cb_cuenta.pack(side="left", padx=(0, 8))

        tk.Label(barra_pago, text="Pago (S/):", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg="#FEF2F2").pack(side="left", padx=(0, 4))
        ent_pago = tk.Entry(barra_pago, width=9, relief="solid", bd=1)
        ent_pago.pack(side="left", padx=(0, 8), ipady=3)

        deudas_mapa = {}

        def actualizar_combo_cuentas():
            idx_prev = cb_cuenta.current()
            etiquetas = self._etiquetas_cuentas()
            cb_cuenta["values"] = etiquetas
            if etiquetas:
                cb_cuenta.current(idx_prev if 0 <= idx_prev < len(etiquetas) else 0)
            else:
                cb_cuenta.set("")

        def al_seleccionar_deuda(_event=None):
            sel = tabla.selection()
            if not sel:
                return
            deuda = deudas_mapa.get(int(sel[0]))
            if deuda:
                restante = max(0.0, deuda.monto_objetivo - deuda.monto_pagado)
                sugerido = min(deuda.monto_por_cuota, restante)
                ent_pago.delete(0, tk.END)
                if sugerido > 0:
                    ent_pago.insert(0, f"{sugerido:.2f}")

        tabla.bind("<<TreeviewSelect>>", al_seleccionar_deuda)

        def refrescar():
            actualizar_combo_cuentas()
            deudas_mapa.clear()
            for i in tabla.get_children():
                tabla.delete(i)
            for d in Deuda.listar_por_usuario(self.usuario.id_usuario):
                deudas_mapa[d.id_registro] = d
                tabla.insert(
                    "", "end",
                    iid=str(d.id_registro),
                    values=(
                        d.nombre,
                        f"S/ {d.monto_objetivo:,.2f}",
                        f"S/ {d.monto_por_cuota:,.2f}",
                        f"S/ {d.monto_pagado:,.2f}",
                        str(d.fecha_vencimiento),
                        d.obtener_estado_texto(),
                    ),
                )

        def crear():
            try:
                monto = self._parsear_float(ent_mon.get(), "Monto")
                cuotas = self._parsear_int(ent_cuo.get(), "Cuotas")
                Deuda.crear(
                    self.usuario.id_usuario, ent_acr.get(), "", monto, cuotas, ent_ven.get().strip()
                )
                ent_acr.delete(0, tk.END)
                ent_mon.delete(0, tk.END)
                ent_cuo.delete(0, tk.END)
                ent_cuo.insert(0, "1")
                refrescar()
                messagebox.showinfo("✅ Éxito", "Deuda registrada correctamente.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def pagar_deuda():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione una deuda de la tabla para registrar un pago.")
                return
            if not self.cuentas or cb_cuenta.current() < 0:
                messagebox.showwarning("Sin cuenta", "Debe tener al menos una cuenta o tarjeta registrada.")
                return
            try:
                id_deuda = int(seleccion[0])
                monto = self._parsear_float(ent_pago.get(), "Monto de pago")
                cuenta_sel = self.cuentas[cb_cuenta.current()]
                monto_real = Deuda.registrar_pago(id_deuda, monto, cuenta_sel)
                ent_pago.delete(0, tk.END)
                self._sincronizar_cuentas_y_graficos()
                for fn in self._callbacks_refresco_gestion:
                    fn()
                messagebox.showinfo(
                    "✅ Pago registrado",
                    f"Se descontaron S/ {monto_real:,.2f} de '{cuenta_sel.nombre_cuenta}'.",
                )
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def eliminar_deuda():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione una deuda de la tabla para eliminar.")
                return
            if not messagebox.askyesno(
                "Confirmar eliminación",
                "¿Desea eliminar esta deuda? (Los pagos ya realizados permanecerán en el historial de movimientos).",
            ):
                return
            try:
                Deuda.eliminar(int(seleccion[0]))
                ent_pago.delete(0, tk.END)
                refrescar()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(top, text="➕ Registrar", font=FUENTE_NEGRITA, bg=COLOR_GASTO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=crear).pack(side="left")
        tk.Button(barra_pago, text="💳 Pagar", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=pagar_deuda).pack(side="left", pady=6)
        tk.Button(barra_pago, text="🗑️ Eliminar", font=FUENTE_NEGRITA, bg=COLOR_GASTO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=eliminar_deuda).pack(side="right", padx=8, pady=6)
        self._callbacks_refresco_gestion.append(refrescar)
        refrescar()

    def _construir_tab_recurrentes(self, parent):
        top = tk.Frame(parent, bg=BG_CARD)
        top.pack(fill="x", padx=15, pady=(12, 6))

        cats_gasto = Categoria.listar_por_tipo("Gasto")
        tk.Label(top, text="Servicio:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_ser = tk.Entry(top, width=13, relief="solid", bd=1)
        ent_ser.pack(side="left", padx=(4, 6), ipady=3)

        tk.Label(top, text="Categoría:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        cb_cat = ttk.Combobox(top, values=[c.nombre for c in cats_gasto], state="readonly", width=15)
        if cats_gasto:
            cb_cat.current(0)
        cb_cat.pack(side="left", padx=(4, 6))

        tk.Label(top, text="Monto:", font=FUENTE_NEGRITA, bg=BG_CARD).pack(side="left")
        ent_mon = tk.Entry(top, width=7, relief="solid", bd=1)
        ent_mon.pack(side="left", padx=(4, 6), ipady=3)

        cb_frec = ttk.Combobox(top, values=["Mensual", "Quincenal", "Semanal", "Anual"], state="readonly", width=9)
        cb_frec.current(0)
        cb_frec.pack(side="left", padx=(4, 6))

        ent_fec = tk.Entry(top, width=10, relief="solid", bd=1)
        ent_fec.insert(0, date.today().isoformat())
        ent_fec.pack(side="left", padx=(4, 3), ipady=3)
        tk.Button(
            top, text="📅", bg="#F7F9F8", relief="solid", bd=1, cursor="hand2",
            command=lambda: self._abrir_selector_calendario(parent, ent_fec)
        ).pack(side="left", padx=(0, 6))

        tabla = ttk.Treeview(parent, columns=("servicio", "cat", "monto", "estado", "fecha"), show="headings")
        tabla.heading("servicio", text="Servicio / Suscripción")
        tabla.heading("cat", text="Categoría")
        tabla.heading("monto", text="Monto Estimado")
        tabla.heading("estado", text="Estado y Frecuencia")
        tabla.heading("fecha", text="Próximo Pago")
        tabla.column("servicio", width=145)
        tabla.column("cat", width=135)
        tabla.column("monto", width=100, anchor="e")
        tabla.column("estado", width=135, anchor="center")
        tabla.column("fecha", width=95, anchor="center")
        tabla.pack(fill="both", expand=True, padx=15, pady=6)

        barra_rec = tk.Frame(parent, bg="#F7F9F8", highlightbackground=COLOR_BORDE, highlightthickness=1)
        barra_rec.pack(fill="x", padx=15, pady=(4, 12))

        tk.Label(barra_rec, text="Cuenta:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg="#F7F9F8").pack(side="left", padx=(8, 4), pady=7)
        cb_cuenta = ttk.Combobox(barra_rec, state="readonly", width=25)
        cb_cuenta.pack(side="left", padx=(0, 8))

        rec_mapa = {}

        def actualizar_combo_cuentas():
            idx_prev = cb_cuenta.current()
            etiquetas = self._etiquetas_cuentas()
            cb_cuenta["values"] = etiquetas
            if etiquetas:
                cb_cuenta.current(idx_prev if 0 <= idx_prev < len(etiquetas) else 0)
            else:
                cb_cuenta.set("")

        def refrescar():
            actualizar_combo_cuentas()
            rec_mapa.clear()
            for i in tabla.get_children():
                tabla.delete(i)
            for g in GastoRecurrente.listar_por_usuario(self.usuario.id_usuario):
                rec_mapa[g.id_registro] = g
                tabla.insert(
                    "", "end",
                    iid=str(g.id_registro),
                    values=(
                        g.nombre,
                        g.categoria_nombre,
                        f"S/ {g.monto_objetivo:,.2f}",
                        g.obtener_estado_texto(),
                        str(g.proxima_fecha),
                    ),
                )

        def crear():
            if not cats_gasto:
                messagebox.showwarning("Sin categorías", "Registre primero una categoría de gasto.")
                return
            try:
                monto = self._parsear_float(ent_mon.get(), "Monto")
                cat_sel = cats_gasto[cb_cat.current()]
                GastoRecurrente.crear(
                    self.usuario.id_usuario, cat_sel.id_categoria, ent_ser.get(),
                    monto, cb_frec.get(), ent_fec.get().strip()
                )
                ent_ser.delete(0, tk.END)
                ent_mon.delete(0, tk.END)
                refrescar()
                messagebox.showinfo("✅ Éxito", "Gasto recurrente registrado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def pagar_recurrente():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione un servicio de la tabla para registrar el pago.")
                return
            if not self.cuentas or cb_cuenta.current() < 0:
                messagebox.showwarning("Sin cuenta", "Debe tener al menos una cuenta o tarjeta registrada.")
                return
            try:
                id_rec = int(seleccion[0])
                cuenta_sel = self.cuentas[cb_cuenta.current()]
                monto, sig_fecha = GastoRecurrente.registrar_pago(id_rec, cuenta_sel)
                self._sincronizar_cuentas_y_graficos()
                for fn in self._callbacks_refresco_gestion:
                    fn()
                messagebox.showinfo(
                    "✅ Pago registrado",
                    f"Se descontaron S/ {monto:,.2f} de '{cuenta_sel.nombre_cuenta}'. Próximo pago: {sig_fecha}.",
                )
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def alternar_estado():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione un servicio de la tabla.")
                return
            try:
                id_rec = int(seleccion[0])
                rec = rec_mapa[id_rec]
                GastoRecurrente.cambiar_estado(id_rec, not rec.activo)
                refrescar()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def eliminar_recurrente():
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("Sin selección", "Seleccione un servicio de la tabla para eliminar.")
                return
            if not messagebox.askyesno("Confirmar eliminación", "¿Desea eliminar este gasto recurrente?"):
                return
            try:
                GastoRecurrente.eliminar(int(seleccion[0]))
                refrescar()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(top, text="➕ Añadir", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", padx=10, cursor="hand2", command=crear).pack(side="left")
        tk.Button(barra_rec, text="💸 Pagar ahora", font=FUENTE_NEGRITA, bg=COLOR_EXITO, fg=TEXTO_BLANCO, relief="flat", padx=9, cursor="hand2", command=pagar_recurrente).pack(side="left", padx=(0, 6), pady=5)
        tk.Button(barra_rec, text="⏯️ Activar / Pausar", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", padx=9, cursor="hand2", command=alternar_estado).pack(side="left", pady=5)
        tk.Button(barra_rec, text="🗑️ Eliminar", font=FUENTE_NEGRITA, bg=COLOR_GASTO, fg=TEXTO_BLANCO, relief="flat", padx=9, cursor="hand2", command=eliminar_recurrente).pack(side="right", padx=8, pady=5)
        self._callbacks_refresco_gestion.append(refrescar)
        refrescar()

    def mostrar_ayuda(self):
        self._limpiar_area_central()
        tk.Label(self.area_central, text="💡 Educación Financiera y Ayuda", font=FUENTE_TITULO, bg=BG_PRINCIPAL, fg=TEXTO_OSCURO).pack(anchor="w", padx=20, pady=(15, 8))

        filtro_bar = tk.Frame(self.area_central, bg=BG_PRINCIPAL)
        filtro_bar.pack(fill="x", padx=20, pady=5)
        tk.Label(filtro_bar, text="Filtrar consejos por tema:", font=FUENTE_NEGRITA, bg=BG_PRINCIPAL).pack(side="left")

        contenedor_cards = tk.Frame(self.area_central, bg=BG_PRINCIPAL)
        contenedor_cards.pack(fill="both", expand=True, padx=20, pady=10)

        def cargar_consejos(tema="Todos"):
            for w in contenedor_cards.winfo_children():
                w.destroy()
            for _, t, titulo, contenido in ConsejoFinanciero.listar(tema):
                c = tk.Frame(contenedor_cards, bg=BG_CARD, highlightbackground=COLOR_BORDE, highlightthickness=1)
                c.pack(fill="x", pady=5)
                tk.Label(c, text=f"📌 [{t}]  {titulo}", font=FUENTE_NEGRITA, fg=COLOR_INGRESO, bg=BG_CARD).pack(anchor="w", padx=12, pady=(8, 2))
                tk.Label(c, text=contenido, font=FUENTE_NORMAL, fg=TEXTO_OSCURO, bg=BG_CARD, wraplength=620, justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        for tema in ("Todos", "Ahorro", "Presupuesto", "Deudas", "Ocio", "Inversion"):
            tk.Button(
                filtro_bar, text=tema, font=("Segoe UI", 9, "bold"), bg=BG_CARD, relief="solid", bd=1, padx=8,
                command=lambda t=tema: cargar_consejos(t)
            ).pack(side="left", padx=4)

        cargar_consejos("Todos")

    def mostrar_configuracion(self):
        self._limpiar_area_central()
        tk.Label(self.area_central, text="⚙️ Configuración de Usuario", font=FUENTE_TITULO, bg=BG_PRINCIPAL, fg=TEXTO_OSCURO).pack(anchor="w", padx=20, pady=(15, 10))

        card = tk.Frame(self.area_central, bg=BG_CARD, highlightbackground=COLOR_BORDE, highlightthickness=1)
        card.pack(fill="x", padx=20, pady=5)

        form = tk.Frame(card, bg=BG_CARD)
        form.pack(fill="x", padx=20, pady=14)

        tk.Label(form, text="Nombres:", font=FUENTE_NEGRITA, bg=BG_CARD).grid(row=0, column=0, sticky="w", pady=5)
        ent_nom = tk.Entry(form, width=30, relief="solid", bd=1)
        ent_nom.insert(0, self.usuario.nombres)
        ent_nom.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form, text="Apellidos:", font=FUENTE_NEGRITA, bg=BG_CARD).grid(row=1, column=0, sticky="w", pady=5)
        ent_ape = tk.Entry(form, width=30, relief="solid", bd=1)
        ent_ape.insert(0, self.usuario.apellidos)
        ent_ape.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(form, text="Correo:", font=FUENTE_NEGRITA, bg=BG_CARD).grid(row=2, column=0, sticky="w", pady=5)
        tk.Label(form, text=self.usuario.correo, font=FUENTE_NORMAL, fg=TEXTO_SUAVE, bg=BG_CARD).grid(row=2, column=1, sticky="w", padx=10)

        tk.Label(form, text="🔒 Hash SHA-256:", font=FUENTE_NEGRITA, bg=BG_CARD).grid(row=3, column=0, sticky="w", pady=5)
        hash_actual = getattr(self.usuario, "_contrasena_hash", "") or self.usuario.encriptar_contrasena(self.usuario.correo)
        tk.Label(
            form, text=hash_actual, font=("Consolas", 8), fg=COLOR_INGRESO, bg=BG_CARD, wraplength=420, justify="left"
        ).grid(row=3, column=1, sticky="w", padx=10)

        def guardar_perfil():
            try:
                self.usuario.actualizar_perfil(ent_nom.get(), ent_ape.get())
                self.title(f"Zenda - {self.usuario.nombre_completo}")
                messagebox.showinfo("✅ Éxito", "Datos de perfil actualizados.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(form, text="💾 Guardar Cambios", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO, relief="flat", padx=14, command=guardar_perfil).grid(row=4, column=1, sticky="w", padx=10, pady=10)

        card_admin = tk.Frame(self.area_central, bg=BG_CARD, highlightbackground=COLOR_BORDE, highlightthickness=1)
        card_admin.pack(fill="both", expand=True, padx=20, pady=8)

        rol_txt = "🛡️ Administrador" if self._es_admin() else "👤 Usuario estándar"
        tk.Label(
            card_admin, text=f"🔐 Seguridad y Encriptación ({rol_txt})",
            font=FUENTE_SUBTITULO, fg=TEXTO_OSCURO, bg=BG_CARD
        ).pack(anchor="w", padx=15, pady=(10, 4))

        if self._es_admin():
            try:
                usuarios_bd = ConexionBD.ejecutar_consulta(
                    "SELECT Nombres, Apellidos, Correo, Contraseña_hash, Estado FROM Usuarios ORDER BY ID_Usuario ASC"
                )
            except Exception:
                usuarios_bd = []

            cols_adm = ("usuario", "correo", "hash_sha256", "estado")
            tabla_adm = ttk.Treeview(card_admin, columns=cols_adm, show="headings", height=5)
            tabla_adm.heading("usuario", text="Usuario")
            tabla_adm.heading("correo", text="Correo")
            tabla_adm.heading("hash_sha256", text="Contraseña Encriptada (SHA-256)")
            tabla_adm.heading("estado", text="Estado")
            tabla_adm.column("usuario", width=150)
            tabla_adm.column("correo", width=160)
            tabla_adm.column("hash_sha256", width=330)
            tabla_adm.column("estado", width=80, anchor="center")
            tabla_adm.pack(fill="both", expand=True, padx=15, pady=(4, 10))

            for u in usuarios_bd:
                est = "🟢 Activo" if u[4] else "🔴 Inactivo"
                tabla_adm.insert("", "end", values=(f"{u[0]} {u[1]}", u[2], u[3], est))
        else:
            tk.Label(
                card_admin,
                text="Las contraseñas se almacenan encriptadas con SHA-256 en SQL Server. Inicia sesión con una cuenta administrador (ej. admin@zenda.app) para ver la tabla general de usuarios y sus hashes.",
                font=("Segoe UI", 9), fg=TEXTO_SUAVE, bg=BG_CARD, wraplength=650, justify="left"
            ).pack(anchor="w", padx=15, pady=(2, 10))

        tk.Button(
            self.area_central, text="🚪 Cerrar Sesión", font=FUENTE_NEGRITA, bg=COLOR_GASTO, fg=TEXTO_BLANCO,
            relief="flat", padx=18, pady=7, cursor="hand2", command=self._cerrar_sesion
        ).pack(anchor="w", padx=20, pady=(4, 14))

    def _cerrar_sesion(self):
        self.destroy()
        self.on_logout()