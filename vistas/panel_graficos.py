import math
import tkinter as tk
from tkinter import ttk
from datetime import date
from vistas.estilos import (
    BG_CARD, TEXTO_OSCURO, TEXTO_SUAVE, COLOR_INGRESO, COLOR_GASTO,
    COLOR_EXITO, COLOR_ALERTA, COLOR_BORDE, FUENTE_SUBTITULO, FUENTE_NORMAL, FUENTE_NEGRITA
)
from modelos.analisis import DiagnosticoFinanciero
from conexion.conexion_bd import ConexionBD


class PanelGraficos(tk.Frame):
    """
    Panel lateral derecho interactivo de Zenda:
    - Gráfico de pastel grande y predominante con colores alternados armónicos.
    - Selector: Ingresos vs Gastos, Ingresos o Gastos.
    - Checks dinámicos de categorías/fuentes utilizadas.
    - Diagnóstico financiero desplazado hacia la parte inferior.
    """

    PALETA_PORCIONES = [
        "#0F766E",  # Verde esmeralda oscuro / teal
        "#2563EB",  # Azul confiable
        "#D97706",  # Ámbar cálido
        "#E11D48",  # Coral / rojo suave
        "#16A34A",  # Verde éxito
        "#4F46E5",  # Índigo armónico
        "#0891B2",  # Cian sobrio
        "#65A30D",  # Oliva limpio
    ]

    def __init__(self, parent, usuario):
        super().__init__(parent, bg=BG_CARD, width=345, highlightbackground=COLOR_BORDE, highlightthickness=1)
        self.usuario = usuario
        self.pack_propagate(False)

        self._modo_actual = "Ingresos vs Gastos"
        self._items_filtro = []
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(
            self, text="Gráficos y Diagnóstico", font=FUENTE_SUBTITULO,
            fg=TEXTO_OSCURO, bg=BG_CARD
        ).pack(anchor="w", padx=14, pady=(10, 2))

        hoy = date.today()
        tk.Label(
            self, text=f"Vista global del mes ({hoy.month:02d}/{hoy.year})",
            font=("Segoe UI", 9), fg=TEXTO_SUAVE, bg=BG_CARD
        ).pack(anchor="w", padx=14, pady=(0, 5))

        fila_modo = tk.Frame(self, bg=BG_CARD)
        fila_modo.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(fila_modo, text="Ver:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg=BG_CARD).pack(side="left", padx=(0, 6))

        self.combo_modo = ttk.Combobox(
            fila_modo,
            values=["Ingresos vs Gastos", "Ingresos", "Gastos"],
            state="readonly",
            font=("Segoe UI", 9, "bold"),
            width=24
        )
        self.combo_modo.current(0)
        self.combo_modo.pack(side="left", fill="x", expand=True)
        self.combo_modo.bind("<<ComboboxSelected>>", self._al_cambiar_modo)

        self.canvas = tk.Canvas(
            self, bg="#F7F9F8", height=282,
            highlightthickness=1, highlightbackground=COLOR_BORDE
        )
        self.canvas.pack(fill="x", padx=14, pady=(0, 6))

        self.frame_checks_box = tk.Frame(
            self, bg="#F7F9F8", highlightbackground=COLOR_BORDE, highlightthickness=1
        )
        tk.Label(
            self.frame_checks_box, text="Categorías y fuentes utilizadas:",
            font=("Segoe UI", 9, "bold"), fg=TEXTO_OSCURO, bg="#F7F9F8"
        ).pack(anchor="w", padx=8, pady=(5, 2))

        self.inner_checks = tk.Frame(self.frame_checks_box, bg="#F7F9F8")
        self.inner_checks.pack(fill="x", padx=6, pady=(0, 5))

        self.card_diag = tk.Frame(self, bg="#F7F9F8", highlightbackground=COLOR_BORDE, highlightthickness=1)
        self.card_diag.pack(side="bottom", fill="x", padx=14, pady=(4, 10))

        tk.Label(
            self.card_diag, text="Diagnóstico Financiero", font=FUENTE_NEGRITA,
            fg=TEXTO_OSCURO, bg="#F7F9F8"
        ).pack(anchor="w", padx=10, pady=(6, 1))

        self.lbl_estado = tk.Label(
            self.card_diag, text="Estado: --", font=("Segoe UI", 10, "bold"),
            fg=COLOR_EXITO, bg="#F7F9F8"
        )
        self.lbl_estado.pack(anchor="w", padx=10, pady=1)

        self.lbl_balance = tk.Label(
            self.card_diag, text="Balance del mes: S/ 0.00", font=("Segoe UI", 9),
            fg=TEXTO_OSCURO, bg="#F7F9F8"
        )
        self.lbl_balance.pack(anchor="w", padx=10, pady=1)

        self.lbl_recomendacion = tk.Label(
            self.card_diag, text="", font=("Segoe UI", 8), fg=TEXTO_SUAVE,
            bg="#F7F9F8", wraplength=290, justify="left"
        )
        self.lbl_recomendacion.pack(anchor="w", padx=10, pady=(2, 7))

    def _al_cambiar_modo(self, _event=None):
        self._modo_actual = self.combo_modo.get()
        self._cargar_checks_del_modo()
        self._redibujar_grafico_actual()

    def _obtener_desglose_utilizado(self, tipo_movimiento: str, anio: int, mes: int) -> list[dict]:
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT
                c.Nombre AS Categoria,
                m.Metodo_Pago AS Metodo,
                cta.Nombre_Cuenta AS Cuenta,
                SUM(m.Monto) AS Total
            FROM Movimientos m
            INNER JOIN Categorias c ON m.ID_Categoria = c.ID_Categoria
            LEFT JOIN Cuentas cta ON m.ID_Cuenta = cta.ID_Cuenta
            WHERE m.ID_Usuario = ?
              AND m.Tipo_Movimiento = ?
              AND YEAR(m.Fecha_Movimiento) = ?
              AND MONTH(m.Fecha_Movimiento) = ?
            GROUP BY c.Nombre, m.Metodo_Pago, cta.Nombre_Cuenta
            HAVING SUM(m.Monto) > 0
            ORDER BY Total DESC
            """,
            (self.usuario.id_usuario, tipo_movimiento, anio, mes),
        )

        resultado = []
        for idx, (cat_nom, metodo, cuenta_nom, total) in enumerate(filas):
            fuente = f"{metodo}" if not cuenta_nom else f"{metodo} · {cuenta_nom}"
            etiqueta = f"{cat_nom} ({fuente})"
            resultado.append({
                "clave": f"{idx}_{cat_nom}_{metodo}_{cuenta_nom}",
                "etiqueta": etiqueta,
                "monto": float(total),
                "var": tk.BooleanVar(value=True),
            })
        return resultado

    def _cargar_checks_del_modo(self):
        for w in self.inner_checks.winfo_children():
            w.destroy()
        self._items_filtro = []

        if self._modo_actual == "Ingresos vs Gastos":
            self.frame_checks_box.pack_forget()
            self.canvas.config(height=282)
            return

        tipo = "Ingreso" if self._modo_actual == "Ingresos" else "Gasto"
        hoy = date.today()
        try:
            self._items_filtro = self._obtener_desglose_utilizado(tipo, hoy.year, hoy.month)
        except Exception:
            self._items_filtro = []

        self.canvas.config(height=278)
        self.frame_checks_box.pack(fill="x", padx=14, pady=(0, 4), before=self.card_diag)

        if not self._items_filtro:
            tk.Label(
                self.inner_checks,
                text=f"Sin {tipo.lower()}s registrados este mes.",
                font=("Segoe UI", 8), fg=TEXTO_SUAVE, bg="#F7F9F8"
            ).pack(anchor="w", padx=4, pady=2)
            return

        for item in self._items_filtro:
            texto_check = f"{item['etiqueta']} · S/ {item['monto']:,.2f}"
            if len(texto_check) > 54:
                texto_check = texto_check[:51].rstrip() + "..."
            chk = tk.Checkbutton(
                self.inner_checks,
                text=texto_check,
                variable=item["var"],
                command=self._redibujar_grafico_actual,
                font=("Segoe UI", 8),
                fg=TEXTO_OSCURO,
                bg="#F7F9F8",
                activebackground="#F7F9F8",
                selectcolor=BG_CARD,
                anchor="w",
                justify="left",
            )
            chk.pack(fill="x", padx=2, pady=1)

    def _dibujar_pastel_comparativo(self, ingresos: float, gastos: float):
        self.canvas.delete("all")
        total = ingresos + gastos

        if total <= 0:
            self.canvas.create_text(
                156, 140, text="Sin movimientos\nen este mes",
                font=FUENTE_NORMAL, fill=TEXTO_SUAVE, justify="center"
            )
            return

        cx, cy, radio = 156, 102, 82
        x0, y0, x1, y1 = cx - radio, cy - radio, cx + radio, cy + radio

        ang_ing = (ingresos / total) * 360.0
        pct_ing = (ingresos / total) * 100.0
        pct_gas = (gastos / total) * 100.0

        if ingresos > 0 and gastos <= 0:
            self.canvas.create_oval(x0, y0, x1, y1, fill=COLOR_EXITO, outline=BG_CARD, width=2)
        elif gastos > 0 and ingresos <= 0:
            self.canvas.create_oval(x0, y0, x1, y1, fill=COLOR_GASTO, outline=BG_CARD, width=2)
        else:
            self.canvas.create_arc(
                x0, y0, x1, y1, start=90, extent=-ang_ing,
                fill=COLOR_EXITO, outline=BG_CARD, width=2
            )
            self.canvas.create_arc(
                x0, y0, x1, y1, start=90 - ang_ing, extent=-(360.0 - ang_ing),
                fill=COLOR_GASTO, outline=BG_CARD, width=2
            )

            for inicio, extent, pct in [(90, -ang_ing, pct_ing), (90 - ang_ing, -(360.0 - ang_ing), pct_gas)]:
                if abs(extent) >= 26:
                    rad = math.radians(inicio + extent / 2)
                    lx = cx + (radio * 0.58) * math.cos(rad)
                    ly = cy - (radio * 0.58) * math.sin(rad)
                    self.canvas.create_text(
                        lx, ly, text=f"{pct:.0f}%", font=("Segoe UI", 9, "bold"), fill=BG_CARD
                    )

        self.canvas.create_rectangle(18, 206, 30, 218, fill=COLOR_EXITO, outline="")
        self.canvas.create_text(
            36, 212, text=f"Ingresos: S/ {ingresos:,.2f} ({pct_ing:.1f}%)",
            anchor="w", font=("Segoe UI", 8, "bold"), fill=TEXTO_OSCURO
        )

        self.canvas.create_rectangle(18, 232, 30, 244, fill=COLOR_GASTO, outline="")
        self.canvas.create_text(
            36, 238, text=f"Gastos: S/ {gastos:,.2f} ({pct_gas:.1f}%)",
            anchor="w", font=("Segoe UI", 8, "bold"), fill=TEXTO_OSCURO
        )

    def _dibujar_pastel_filtrado(self, seleccionados: list[dict], titulo_tipo: str):
        self.canvas.delete("all")
        total = sum(item["monto"] for item in seleccionados)

        if not seleccionados or total <= 0:
            self.canvas.create_text(
                156, 135, text=f"Sin {titulo_tipo.lower()} seleccionados",
                font=("Segoe UI", 9), fill=TEXTO_SUAVE, justify="center"
            )
            return

        cx, cy, radio = 156, 86, 72
        x0, y0, x1, y1 = cx - radio, cy - radio, cx + radio, cy + radio

        angulo_actual = 90.0
        for idx, item in enumerate(seleccionados):
            color = self.PALETA_PORCIONES[idx % len(self.PALETA_PORCIONES)]
            item["color"] = color
            extent = -(item["monto"] / total) * 360.0
            pct = (item["monto"] / total) * 100.0

            if len(seleccionados) == 1:
                self.canvas.create_oval(x0, y0, x1, y1, fill=color, outline=BG_CARD, width=2)
                self.canvas.create_text(cx, cy, text="100%", font=("Segoe UI", 9, "bold"), fill=BG_CARD)
            else:
                self.canvas.create_arc(
                    x0, y0, x1, y1, start=angulo_actual, extent=extent,
                    fill=color, outline=BG_CARD, width=2
                )
                if abs(extent) >= 22:
                    rad = math.radians(angulo_actual + extent / 2)
                    lx = cx + (radio * 0.60) * math.cos(rad)
                    ly = cy - (radio * 0.60) * math.sin(rad)
                    self.canvas.create_text(
                        lx, ly, text=f"{pct:.0f}%", font=("Segoe UI", 8, "bold"), fill=BG_CARD
                    )
            angulo_actual += extent

        self.canvas.create_text(
            156, 174, text=f"Total {titulo_tipo}: S/ {total:,.2f}",
            font=("Segoe UI", 9, "bold"), fill=TEXTO_OSCURO
        )

        y_ley = 195
        for idx, item in enumerate(seleccionados):
            color = item.get("color", self.PALETA_PORCIONES[idx % len(self.PALETA_PORCIONES)])
            pct = (item["monto"] / total) * 100.0
            cat_corta = item["etiqueta"].split(" (")[0]
            if len(cat_corta) > 22:
                cat_corta = cat_corta[:20].rstrip() + "…"
            self.canvas.create_rectangle(14, y_ley - 5, 24, y_ley + 5, fill=color, outline="")
            self.canvas.create_text(
                30, y_ley, text=f"{cat_corta} ({pct:.0f}%)", anchor="w",
                font=("Segoe UI", 8, "bold"), fill=TEXTO_OSCURO
            )
            self.canvas.create_text(
                298, y_ley, text=f"S/ {item['monto']:,.2f}", anchor="e",
                font=("Segoe UI", 8), fill=TEXTO_SUAVE
            )
            y_ley += 16

    def _resumen_corto_diagnostico(self, estado: str) -> str:
        if estado == "Deficit":
            return "Gastos mayores a ingresos. Recorta gastos no esenciales hoy."
        if estado == "En alerta":
            return "Consumo sobre el 80% del mes. Modera tus gastos restantes."
        return "Balance saludable este mes. Aprovecha y ahorra el excedente."

    def _redibujar_grafico_actual(self):
        hoy = date.today()
        try:
            diag = DiagnosticoFinanciero.generar_mensual(self.usuario.id_usuario, hoy.year, hoy.month)
        except Exception:
            return

        if self._modo_actual == "Ingresos vs Gastos":
            ingresos = float(diag.get("ingresos", 0.0))
            gastos = float(diag.get("gastos", 0.0))
            self._dibujar_pastel_comparativo(ingresos, gastos)
        elif self._modo_actual == "Ingresos":
            activos = [item for item in self._items_filtro if item["var"].get()]
            self._dibujar_pastel_filtrado(activos, "Ingresos")
        else:
            activos = [item for item in self._items_filtro if item["var"].get()]
            self._dibujar_pastel_filtrado(activos, "Gastos")

        estado = diag["estado"]
        icono_est = "OK" if estado == "Bueno" else ("Alerta" if estado == "En alerta" else "Déficit")
        color_est = COLOR_EXITO if estado == "Bueno" else (COLOR_ALERTA if estado == "En alerta" else COLOR_GASTO)
        self.lbl_estado.config(text=f"Estado: {estado} ({icono_est})", fg=color_est)
        self.lbl_balance.config(text=f"Balance del mes: S/ {diag['balance']:,.2f}")
        self.lbl_recomendacion.config(text=self._resumen_corto_diagnostico(estado))

    def actualizar(self):
        self._cargar_checks_del_modo()
        self._redibujar_grafico_actual()