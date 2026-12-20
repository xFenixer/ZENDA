from datetime import date
from conexion.conexion_bd import ConexionBD
from modelos.cuenta import Cuenta


class Categoria:
    """Representa una categoría de Ingreso o Gasto (Esencial o No esencial)."""

    def __init__(self, id_categoria: int, nombre: str, tipo: str, esencial: bool = True):
        self._id_categoria = id_categoria
        self._nombre = nombre
        self._tipo = tipo
        self._esencial = bool(esencial)

    @property
    def id_categoria(self) -> int:
        return self._id_categoria

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tipo(self) -> str:
        return self._tipo

    @property
    def esencial(self) -> bool:
        return self._esencial

    @classmethod
    def listar_todas(cls) -> list["Categoria"]:
        filas = ConexionBD.ejecutar_consulta(
            "SELECT ID_Categoria, Nombre, Tipo, Esencial FROM Categorias ORDER BY Tipo, Nombre"
        )
        return [cls(f[0], f[1], f[2], bool(f[3])) for f in filas]

    @classmethod
    def listar_por_tipo(cls, tipo: str) -> list["Categoria"]:
        filas = ConexionBD.ejecutar_consulta(
            "SELECT ID_Categoria, Nombre, Tipo, Esencial FROM Categorias WHERE Tipo = ? ORDER BY Nombre",
            (tipo,),
        )
        return [cls(f[0], f[1], f[2], bool(f[3])) for f in filas]

    @classmethod
    def crear(cls, nombre: str, tipo: str, esencial: bool):
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("El nombre de la categoría es obligatorio.")
        if tipo not in ("Ingreso", "Gasto"):
            raise ValueError("El tipo debe ser 'Ingreso' o 'Gasto'.")

        existe = ConexionBD.ejecutar_consulta(
            "SELECT ID_Categoria FROM Categorias WHERE Nombre = ?", (nombre,)
        )
        if existe:
            raise ValueError("Ya existe una categoría con ese nombre.")

        ConexionBD.ejecutar_accion(
            "INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES (?, ?, ?)",
            (nombre, tipo, 1 if esencial else 0),
        )


class Movimiento:
    """Gestiona ingresos y gastos vinculados a una Cuenta y Categoría."""

    def __init__(
        self,
        id_usuario: int,
        id_cuenta: int,
        id_categoria: int,
        tipo_movimiento: str,
        metodo_pago: str,
        monto: float,
        descripcion: str = "",
        fecha_movimiento: str = None,
        id_movimiento: int = None,
    ):
        self._id_movimiento = id_movimiento
        self._id_usuario = id_usuario
        self._id_cuenta = id_cuenta
        self._id_categoria = id_categoria
        self._tipo_movimiento = tipo_movimiento
        self._metodo_pago = metodo_pago
        self._monto = self._validar_monto(monto)
        self._descripcion = descripcion.strip() if descripcion else ""
        self._fecha_movimiento = fecha_movimiento or date.today().isoformat()

    @staticmethod
    def _validar_monto(monto: float) -> float:
        try:
            valor = float(monto)
        except (ValueError, TypeError):
            raise ValueError("El monto debe ser un número válido.")
        if valor <= 0:
            raise ValueError("El monto debe ser mayor a S/ 0.00.")
        return round(valor, 2)

    def registrar(self, cuenta: Cuenta) -> str | None:
        nuevo_saldo = cuenta.aplicar_movimiento(self._tipo_movimiento, self._monto)

        operaciones = [
            (
                """
                INSERT INTO Movimientos
                (ID_Usuario, ID_Cuenta, ID_Categoria, Tipo_Movimiento, Metodo_Pago, Monto, Descripcion, Fecha_Movimiento)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._id_usuario,
                    self._id_cuenta,
                    self._id_categoria,
                    self._tipo_movimiento,
                    self._metodo_pago,
                    self._monto,
                    self._descripcion,
                    self._fecha_movimiento,
                ),
            ),
            (
                "UPDATE Cuentas SET Saldo_Actual = ? WHERE ID_Cuenta = ?",
                (nuevo_saldo, self._id_cuenta),
            ),
        ]
        ConexionBD.ejecutar_transaccion(operaciones)

        if self._tipo_movimiento == "Gasto":
            return self._verificar_alerta_presupuesto()
        return None

    def _verificar_alerta_presupuesto(self) -> str | None:
        partes_fecha = str(self._fecha_movimiento).split("-")
        anio = int(partes_fecha[0])
        mes = int(partes_fecha[1])

        presup = ConexionBD.ejecutar_consulta(
            """
            SELECT Monto_Limite FROM Presupuestos
            WHERE ID_Usuario = ? AND ID_Categoria = ? AND Anio = ? AND Mes = ?
            """,
            (self._id_usuario, self._id_categoria, anio, mes),
        )
        if not presup:
            return None

        limite = float(presup[0][0])
        if limite <= 0:
            return None

        gasto_total = ConexionBD.ejecutar_consulta(
            """
            SELECT ISNULL(SUM(Monto), 0)
            FROM Movimientos
            WHERE ID_Usuario = ? AND ID_Categoria = ? AND Tipo_Movimiento = 'Gasto'
            AND YEAR(Fecha_Movimiento) = ? AND MONTH(Fecha_Movimiento) = ?
            """,
            (self._id_usuario, self._id_categoria, anio, mes),
        )
        acumulado = float(gasto_total[0][0])
        porcentaje = (acumulado / limite) * 100

        if porcentaje >= 100:
            return (
                f"¡Límite excedido! Has gastado S/ {acumulado:.2f} de S/ {limite:.2f} "
                f"({porcentaje:.0f}%) en esta categoría."
            )
        elif porcentaje >= 80:
            return (
                f"Advertencia: Has consumido el {porcentaje:.0f}% de tu presupuesto "
                f"(S/ {acumulado:.2f} de S/ {limite:.2f})."
            )
        return None

    @staticmethod
    def listar_por_cuenta(id_usuario: int, id_cuenta: int, filtro_tipo: str = "Todos") -> list:
        query = """
            SELECT m.ID_Movimiento, m.Fecha_Movimiento, c.Nombre AS Categoria,
                m.Tipo_Movimiento, m.Metodo_Pago, m.Monto, ISNULL(m.Descripcion, '')
            FROM Movimientos m
            INNER JOIN Categorias c ON m.ID_Categoria = c.ID_Categoria
            WHERE m.ID_Usuario = ? AND m.ID_Cuenta = ?
        """
        params = [id_usuario, id_cuenta]
        if filtro_tipo in ("Ingreso", "Gasto"):
            query += " AND m.Tipo_Movimiento = ?"
            params.append(filtro_tipo)
        query += " ORDER BY m.Fecha_Movimiento DESC, m.ID_Movimiento DESC"
        return ConexionBD.ejecutar_consulta(query, tuple(params))

    @staticmethod
    def obtener_totales_cuenta(id_usuario: int, id_cuenta: int) -> tuple[float, float]:
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT
                ISNULL(SUM(CASE WHEN Tipo_Movimiento = 'Ingreso' THEN Monto ELSE 0 END), 0),
                ISNULL(SUM(CASE WHEN Tipo_Movimiento = 'Gasto' THEN Monto ELSE 0 END), 0)
            FROM Movimientos
            WHERE ID_Usuario = ? AND ID_Cuenta = ?
            """,
            (id_usuario, id_cuenta),
        )
        return float(filas[0][0]), float(filas[0][1])

    @staticmethod
    def obtener_gastos_por_categoria(id_usuario: int, anio: int, mes: int) -> list:
        return ConexionBD.ejecutar_consulta(
            """
            SELECT c.Nombre, SUM(m.Monto) AS Total
            FROM Movimientos m
            INNER JOIN Categorias c ON m.ID_Categoria = c.ID_Categoria
            WHERE m.ID_Usuario = ? AND m.Tipo_Movimiento = 'Gasto'
            AND YEAR(m.Fecha_Movimiento) = ? AND MONTH(m.Fecha_Movimiento) = ?
            GROUP BY c.Nombre
            ORDER BY Total DESC
            """,
            (id_usuario, anio, mes),
        )