import os
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from vistas.estilos import (
    RUTA_LOGO_ZENDA, RUTA_ICO_ZENDA, BG_PRINCIPAL, BG_CARD, TEXTO_OSCURO, TEXTO_SUAVE,
    TEXTO_BLANCO, COLOR_INGRESO, COLOR_EXITO, COLOR_BORDE, FUENTE_TITULO, FUENTE_NORMAL,
    FUENTE_NEGRITA
)
from modelos.usuario import Usuario
from conexion.conexion_bd import ConexionBD


class VentanaInicial(tk.Tk):
    """
    Ventana de acceso de Zenda:
    Permite alternar entre 'Iniciar sesión' y 'Crear cuenta'.
    """

    def __init__(self, on_login_exitoso):
        super().__init__()
        self.on_login_exitoso = on_login_exitoso
        self.title("Zenda")
        self.geometry("440x610")
        self.resizable(False, False)
        self.configure(bg=BG_PRINCIPAL)
        self._centrar_ventana(440, 610)
        self._aplicar_icono_ventana()

        self.mostrar_clave = False
        self._logo_img = None

        self.contenedor = tk.Frame(self, bg=BG_CARD, highlightbackground=COLOR_BORDE, highlightthickness=1)
        self.contenedor.place(relx=0.5, rely=0.5, anchor="center", width=375, height=555)

        self.mostrar_vista_login()

    def _aplicar_icono_ventana(self):
        ruta_ico = os.path.abspath(RUTA_ICO_ZENDA)
        if os.path.exists(ruta_ico):
            try:
                self.iconbitmap(ruta_ico)
            except Exception:
                pass

    def _centrar_ventana(self, ancho, alto):
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _limpiar_contenedor(self):
        for widget in self.contenedor.winfo_children():
            widget.destroy()

    def _crear_logo_superior(self):
        banner = tk.Frame(self.contenedor, bg="#F0FDF4", height=176)
        banner.pack(fill="x", padx=20, pady=(12, 8))
        banner.pack_propagate(False)

        ruta_real = os.path.abspath(RUTA_LOGO_ZENDA)
        logo_cargado = False

        if os.path.exists(ruta_real):
            try:
                with Image.open(ruta_real) as raw_img:
                    img = raw_img.convert("RGB").resize((108, 108), Image.Resampling.LANCZOS)
                self._logo_img = ImageTk.PhotoImage(img, master=self)
                tk.Label(banner, image=self._logo_img, bg="#F0FDF4").pack(pady=(5, 2))
                logo_cargado = True
            except Exception:
                logo_cargado = False

        if not logo_cargado:
            tk.Label(
                banner, text="Z", font=("Segoe UI", 34, "bold"),
                fg=COLOR_INGRESO, bg="#F0FDF4"
            ).pack(pady=(4, 0))

        tk.Label(
            banner, text="ZENDA", font=("Segoe UI", 14, "bold"),
            fg=TEXTO_OSCURO, bg="#F0FDF4"
        ).pack(pady=(0, 0))

        tk.Label(
            banner, text="Finanzas Personales", font=("Segoe UI", 9),
            fg=COLOR_INGRESO, bg="#F0FDF4"
        ).pack()

    def _toggle_clave(self, entry_widget, btn_widget):
        self.mostrar_clave = not self.mostrar_clave
        entry_widget.config(show="" if self.mostrar_clave else "*")
        btn_widget.config(text="Ocultar" if self.mostrar_clave else "Ver")

    def mostrar_vista_login(self):
        self._limpiar_contenedor()
        self.mostrar_clave = False
        self._crear_logo_superior()

        tk.Label(
            self.contenedor, text="Iniciar sesión", font=FUENTE_TITULO,
            fg=TEXTO_OSCURO, bg=BG_CARD
        ).pack(pady=(4, 14))

        frame_form = tk.Frame(self.contenedor, bg=BG_CARD)
        frame_form.pack(fill="x", padx=28)

        tk.Label(frame_form, text="Correo electrónico", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg=BG_CARD).pack(anchor="w")
        self.entry_correo = tk.Entry(frame_form, font=FUENTE_NORMAL, relief="solid", bd=1)
        self.entry_correo.pack(fill="x", ipady=5, pady=(3, 12))

        tk.Label(frame_form, text="Contraseña", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg=BG_CARD).pack(anchor="w")
        frame_pass = tk.Frame(frame_form, bg=BG_CARD)
        frame_pass.pack(fill="x", pady=(3, 18))

        self.entry_pass = tk.Entry(frame_pass, font=FUENTE_NORMAL, show="*", relief="solid", bd=1)
        self.entry_pass.pack(side="left", fill="x", expand=True, ipady=5)

        btn_ojo = tk.Button(
            frame_pass, text="Ver", font=("Segoe UI", 8, "bold"), fg=TEXTO_OSCURO,
            bg="#F1F5F9", relief="flat", width=6, cursor="hand2",
            command=lambda: self._toggle_clave(self.entry_pass, btn_ojo)
        )
        btn_ojo.pack(side="right", padx=(6, 0), ipady=5)

        tk.Button(
            frame_form, text="Ingresar", font=FUENTE_NEGRITA, bg=COLOR_INGRESO, fg=TEXTO_BLANCO,
            relief="flat", cursor="hand2", command=self._accion_ingresar
        ).pack(fill="x", ipady=7)

        frame_link = tk.Frame(self.contenedor, bg=BG_CARD)
        frame_link.pack(pady=(16, 5))
        tk.Label(frame_link, text="¿No tienes cuenta?", font=FUENTE_NORMAL, fg=TEXTO_SUAVE, bg=BG_CARD).pack(side="left")
        tk.Button(
            frame_link, text="Crear cuenta", font=FUENTE_NEGRITA, fg=COLOR_INGRESO,
            bg=BG_CARD, relief="flat", cursor="hand2", command=self.mostrar_vista_registro
        ).pack(side="left", padx=(4, 0))


    def mostrar_vista_registro(self):
        self._limpiar_contenedor()
        self.mostrar_clave = False

        tk.Label(
            self.contenedor, text="Crear cuenta", font=FUENTE_TITULO,
            fg=TEXTO_OSCURO, bg=BG_CARD
        ).pack(pady=(20, 10))

        frame_form = tk.Frame(self.contenedor, bg=BG_CARD)
        frame_form.pack(fill="x", padx=28)

        tk.Label(frame_form, text="Nombres:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg=BG_CARD).pack(anchor="w")
        self.reg_nombres = tk.Entry(frame_form, font=FUENTE_NORMAL, relief="solid", bd=1)
        self.reg_nombres.pack(fill="x", ipady=4, pady=(2, 8))

        tk.Label(frame_form, text="Apellidos:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg=BG_CARD).pack(anchor="w")
        self.reg_apellidos = tk.Entry(frame_form, font=FUENTE_NORMAL, relief="solid", bd=1)
        self.reg_apellidos.pack(fill="x", ipady=4, pady=(2, 8))

        tk.Label(frame_form, text="Correo:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg=BG_CARD).pack(anchor="w")
        self.reg_correo = tk.Entry(frame_form, font=FUENTE_NORMAL, relief="solid", bd=1)
        self.reg_correo.pack(fill="x", ipady=4, pady=(2, 8))

        tk.Label(frame_form, text="Contraseña:", font=FUENTE_NEGRITA, fg=TEXTO_OSCURO, bg=BG_CARD).pack(anchor="w")
        frame_pass = tk.Frame(frame_form, bg=BG_CARD)
        frame_pass.pack(fill="x", pady=(2, 14))

        self.reg_pass = tk.Entry(frame_pass, font=FUENTE_NORMAL, show="*", relief="solid", bd=1)
        self.reg_pass.pack(side="left", fill="x", expand=True, ipady=4)

        btn_ojo = tk.Button(
            frame_pass, text="Ver", font=("Segoe UI", 8, "bold"), fg=TEXTO_OSCURO,
            bg="#F1F5F9", relief="flat", width=6, cursor="hand2",
            command=lambda: self._toggle_clave(self.reg_pass, btn_ojo)
        )
        btn_ojo.pack(side="right", padx=(6, 0), ipady=4)

        tk.Button(
            frame_form, text="Crear cuenta", font=FUENTE_NEGRITA, bg=COLOR_EXITO, fg=TEXTO_BLANCO,
            relief="flat", cursor="hand2", command=self._accion_crear_cuenta
        ).pack(fill="x", ipady=7)

        frame_link = tk.Frame(self.contenedor, bg=BG_CARD)
        frame_link.pack(pady=(12, 5))
        tk.Label(frame_link, text="¿Ya tienes cuenta?", font=FUENTE_NORMAL, fg=TEXTO_SUAVE, bg=BG_CARD).pack(side="left")
        tk.Button(
            frame_link, text="Iniciar sesión", font=FUENTE_NEGRITA, fg=COLOR_INGRESO,
            bg=BG_CARD, relief="flat", cursor="hand2", command=self.mostrar_vista_login
        ).pack(side="left", padx=(4, 0))

    def _accion_ingresar(self):
        try:
            usuario = Usuario.iniciar_sesion(self.entry_correo.get(), self.entry_pass.get())
            self.destroy()
            self.on_login_exitoso(usuario)
        except Exception as e:
            messagebox.showerror("Error de acceso", str(e))

    def _accion_crear_cuenta(self):
        try:
            usuario = Usuario.registrar(
                self.reg_nombres.get(),
                self.reg_apellidos.get(),
                self.reg_correo.get(),
                self.reg_pass.get(),
            )
            messagebox.showinfo(
                "Cuenta creada",
                f"¡Bienvenido(a) a Zenda, {usuario.nombres}! Se creó tu cuenta y tu billetera inicial."
            )
            self.destroy()
            self.on_login_exitoso(usuario)
        except Exception as e:
            messagebox.showerror("Error al registrar", str(e))