from abc import ABC, abstractmethod
from conexion.conexion_bd import ConexionBD


class Cuenta(ABC):
    """
    Clase abstracta base para los medios financieros del usuario.
    Aplica Abstracción, Encapsulamiento y define el contrato polimórfico aplicar_movimiento().
    """

    def __init__(
        self,
        id_cuenta: int,
        id_usuario: int,
        nombre_cuenta: str,
        tipo_cuenta: str,
        saldo_actual: float = 0.0,
        activa: bool = True,
    ):
        self._id_cuenta = id_cuenta
        self._id_usuario = id_usuario
        self._nombre_cuenta = nombre_cuenta
        self._tipo_cuenta = tipo_cuenta
        self._saldo_actual = float(saldo_actual)
        self._activa = bool(activa)

    @property
    def id_cuenta(self) -> int:
        return self._id_cuenta

    @property
    def id_usuario(self) -> int:
        return self._id_usuario

    @property
    def nombre_cuenta(self) -> str:
        return self._nombre_cuenta

    @property
    def tipo_cuenta(self) -> str:
        return self._tipo_cuenta

    @property
    def saldo_actual(self) -> float:
        return self._saldo_actual

    @abstractmethod
    def aplicar_movimiento(self, tipo_movimiento: str, monto: float) -> float:
        """Calcula y valida el nuevo saldo tras un Ingreso o Gasto (Polimorfismo)."""
        pass

    @staticmethod
    def crear_instancia(
        id_cuenta: int,
        id_usuario: int,
        nombre_cuenta: str,
        tipo_cuenta: str,
        saldo_actual: float,
        activa: bool = True,
    ) -> "Cuenta":
        mapa = {
            "Billetera Digital": BilleteraDigital,
            "Banco": CuentaBancaria,
            "Efectivo": Efectivo,
            "Tarjeta de Crédito": TarjetaCredito,
        }
        clase_cuenta = mapa.get(tipo_cuenta, Efectivo)
        return clase_cuenta(id_cuenta, id_usuario, nombre_cuenta, saldo_actual, activa)

    @classmethod
    def obtener_por_usuario(cls, id_usuario: int) -> list["Cuenta"]:
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT ID_Cuenta, ID_Usuario, Nombre_Cuenta, Tipo_Cuenta, Saldo_Actual, Activa
            FROM Cuentas
            WHERE ID_Usuario = ? AND Activa = 1
            ORDER BY ID_Cuenta ASC
            """,
            (id_usuario,),
        )
        return [
            cls.crear_instancia(f[0], f[1], f[2], f[3], float(f[4]), bool(f[5]))
            for f in filas
        ]

    @classmethod
    def registrar_nueva(
        cls, id_usuario: int, nombre_cuenta: str, tipo_cuenta: str, saldo_inicial: float
    ):
        nombre_cuenta = nombre_cuenta.strip()
        if not nombre_cuenta:
            raise ValueError("El nombre de la cuenta es obligatorio.")
        if tipo_cuenta not in ("Billetera Digital", "Banco", "Efectivo", "Tarjeta de Crédito"):
            raise ValueError("Tipo de cuenta no válido.")
        if saldo_inicial < 0 and tipo_cuenta != "Tarjeta de Crédito":
            raise ValueError("El saldo inicial no puede ser negativo para este tipo de cuenta.")

        ConexionBD.ejecutar_accion(
            """
            INSERT INTO Cuentas (ID_Usuario, Nombre_Cuenta, Tipo_Cuenta, Saldo_Actual)
            VALUES (?, ?, ?, ?)
            """,
            (id_usuario, nombre_cuenta, tipo_cuenta, saldo_inicial),
        )


class BilleteraDigital(Cuenta):
    def __init__(self, id_cuenta, id_usuario, nombre_cuenta, saldo_actual=0.0, activa=True):
        super().__init__(id_cuenta, id_usuario, nombre_cuenta, "Billetera Digital", saldo_actual, activa)

    def aplicar_movimiento(self, tipo_movimiento: str, monto: float) -> float:
        if tipo_movimiento == "Ingreso":
            self._saldo_actual += monto
        else:
            if monto > self._saldo_actual:
                raise ValueError(f"Saldo insuficiente en {self._nombre_cuenta} (Disponible: S/ {self._saldo_actual:.2f}).")
            self._saldo_actual -= monto
        return self._saldo_actual


class CuentaBancaria(Cuenta):
    def __init__(self, id_cuenta, id_usuario, nombre_cuenta, saldo_actual=0.0, activa=True):
        super().__init__(id_cuenta, id_usuario, nombre_cuenta, "Banco", saldo_actual, activa)

    def aplicar_movimiento(self, tipo_movimiento: str, monto: float) -> float:
        if tipo_movimiento == "Ingreso":
            self._saldo_actual += monto
        else:
            if monto > self._saldo_actual:
                raise ValueError(f"Fondos insuficientes en {self._nombre_cuenta} (Disponible: S/ {self._saldo_actual:.2f}).")
            self._saldo_actual -= monto
        return self._saldo_actual


class Efectivo(Cuenta):
    def __init__(self, id_cuenta, id_usuario, nombre_cuenta, saldo_actual=0.0, activa=True):
        super().__init__(id_cuenta, id_usuario, nombre_cuenta, "Efectivo", saldo_actual, activa)

    def aplicar_movimiento(self, tipo_movimiento: str, monto: float) -> float:
        if tipo_movimiento == "Ingreso":
            self._saldo_actual += monto
        else:
            if monto > self._saldo_actual:
                raise ValueError(f"Efectivo insuficiente (Disponible: S/ {self._saldo_actual:.2f}).")
            self._saldo_actual -= monto
        return self._saldo_actual


class TarjetaCredito(Cuenta):
    """Permite registrar gastos a crédito incluso si el saldo llega a negativo (deuda de tarjeta)."""

    def __init__(self, id_cuenta, id_usuario, nombre_cuenta, saldo_actual=0.0, activa=True):
        super().__init__(id_cuenta, id_usuario, nombre_cuenta, "Tarjeta de Crédito", saldo_actual, activa)

    def aplicar_movimiento(self, tipo_movimiento: str, monto: float) -> float:
        if tipo_movimiento == "Ingreso":
            self._saldo_actual += monto
        else:
            self._saldo_actual -= monto
        return self._saldo_actual