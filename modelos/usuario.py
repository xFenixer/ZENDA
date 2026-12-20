import hashlib
from conexion.conexion_bd import ConexionBD


class Usuario:
    """Modelo Usuario con encapsulamiento de credenciales y validación."""

    def __init__(
        self,
        id_usuario: int = None,
        nombres: str = "",
        apellidos: str = "",
        correo: str = "",
        contrasena_hash: str = "",
        estado: bool = True,
    ):
        self._id_usuario = id_usuario
        self._nombres = nombres.strip()
        self._apellidos = apellidos.strip()
        self._correo = correo.strip().lower()
        self._contrasena_hash = contrasena_hash
        self._estado = estado

    @property
    def id_usuario(self) -> int:
        return self._id_usuario

    @property
    def nombres(self) -> str:
        return self._nombres

    @nombres.setter
    def nombres(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("El nombre no puede estar vacío.")
        self._nombres = valor.strip()

    @property
    def apellidos(self) -> str:
        return self._apellidos

    @apellidos.setter
    def apellidos(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("Los apellidos no pueden estar vacíos.")
        self._apellidos = valor.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @property
    def nombre_completo(self) -> str:
        return f"{self._nombres} {self._apellidos}".strip()

    @staticmethod
    def encriptar_contrasena(contrasena_plana: str) -> str:
        return hashlib.sha256(contrasena_plana.encode("utf-8")).hexdigest()

    @classmethod
    def registrar(cls, nombres: str, apellidos: str, correo: str, contrasena: str) -> "Usuario":
        nombres = nombres.strip()
        apellidos = apellidos.strip()
        correo = correo.strip().lower()

        if not nombres or not apellidos or not correo or not contrasena:
            raise ValueError("Todos los campos son obligatorios.")
        if "@" not in correo or "." not in correo:
            raise ValueError("Ingrese un correo electrónico válido.")
        if len(contrasena) < 4:
            raise ValueError("La contraseña debe tener al menos 4 caracteres.")

        existe = ConexionBD.ejecutar_consulta(
            "SELECT ID_Usuario FROM Usuarios WHERE Correo = ?", (correo,)
        )
        if existe:
            raise ValueError("El correo ya se encuentra registrado.")

        clave_hash = cls.encriptar_contrasena(contrasena)
        ConexionBD.ejecutar_accion(
            """
            INSERT INTO Usuarios (Nombres, Apellidos, Correo, Contraseña_hash)
            VALUES (?, ?, ?, ?)
            """,
            (nombres, apellidos, correo, clave_hash),
        )

        usuario = cls.iniciar_sesion(correo, contrasena)
        if usuario:
            ConexionBD.ejecutar_accion(
                """
                INSERT INTO Cuentas (ID_Usuario, Nombre_Cuenta, Tipo_Cuenta, Saldo_Actual)
                VALUES (?, 'Mi Billetera Principal', 'Efectivo', 0.00)
                """,
                (usuario.id_usuario,),
            )
        return usuario

    @classmethod
    def iniciar_sesion(cls, correo: str, contrasena: str) -> "Usuario":
        correo = correo.strip().lower()
        if not correo or not contrasena:
            raise ValueError("Ingrese su correo y contraseña.")

        clave_hash = cls.encriptar_contrasena(contrasena)
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT ID_Usuario, Nombres, Apellidos, Correo, Contraseña_hash, Estado
            FROM Usuarios
            WHERE Correo = ? AND Contraseña_hash = ? AND Estado = 1
            """,
            (correo, clave_hash),
        )
        if not filas:
            raise ValueError("Correo o contraseña incorrectos.")

        fila = filas[0]
        return cls(
            id_usuario=fila[0],
            nombres=fila[1],
            apellidos=fila[2],
            correo=fila[3],
            contrasena_hash=fila[4],
            estado=bool(fila[5]),
        )

    def actualizar_perfil(self, nuevos_nombres: str, nuevos_apellidos: str):
        self.nombres = nuevos_nombres
        self.apellidos = nuevos_apellidos
        ConexionBD.ejecutar_accion(
            "UPDATE Usuarios SET Nombres = ?, Apellidos = ? WHERE ID_Usuario = ?",
            (self._nombres, self._apellidos, self._id_usuario),
        )

    def cambiar_contrasena(self, contrasena_actual: str, contrasena_nueva: str):
        if self.encriptar_contrasena(contrasena_actual) != self._contrasena_hash:
            raise ValueError("La contraseña actual es incorrecta.")
        if len(contrasena_nueva) < 4:
            raise ValueError("La nueva contraseña debe tener al menos 4 caracteres.")

        nuevo_hash = self.encriptar_contrasena(contrasena_nueva)
        ConexionBD.ejecutar_accion(
            "UPDATE Usuarios SET Contraseña_hash = ? WHERE ID_Usuario = ?",
            (nuevo_hash, self._id_usuario),
        )
        self._contrasena_hash = nuevo_hash