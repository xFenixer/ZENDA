from vistas.ventana_inicial import VentanaInicial
from vistas.ventana_principal import VentanaPrincipal


def iniciar_aplicacion():
    def abrir_principal(usuario):
        app_principal = VentanaPrincipal(usuario, on_logout=iniciar_aplicacion)
        app_principal.mainloop()

    app_login = VentanaInicial(on_login_exitoso=abrir_principal)
    app_login.mainloop()


if __name__ == "__main__":
    iniciar_aplicacion()

