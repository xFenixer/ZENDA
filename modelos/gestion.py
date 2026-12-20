import calendar
from abc import ABC, abstractmethod
from datetime import date, timedelta
from conexion.conexion_bd import ConexionBD

def _metodo_pago_por_cuenta(tipo_cuenta: str) -> str:
    mapa = {
        "Billetera Digital": "Yape",
        "Banco": "Debito",
        "Efectivo": "Efectivo",
        "Tarjeta de Crédito": "Credito",
    }
    return mapa.get(tipo_cuenta, "Transferencia")

def _obtener_o_crear_categoria_gasto(nombre_categoria: str) -> int:
    fila = ConexionBD.ejecutar_consulta(
        "SELECT ID_Categoria FROM Categorias WHERE Nombre = ?",
        (nombre_categoria,),
    )
    if fila:
        return int(fila[0][0])

    ConexionBD.ejecutar_accion(
        "INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES (?, 'Gasto', 1)",
        (nombre_categoria,),
    )
    fila = ConexionBD.ejecutar_consulta(
        "SELECT ID_Categoria FROM Categorias WHERE Nombre = ?",
        (nombre_categoria,),
    )
    return int(fila[0][0])

def _avanzar_fecha_frecuencia(fecha_actual, frecuencia: str) -> str:
    if isinstance(fecha_actual, date):
        base = fecha_actual
    else:
        base = date.fromisoformat(str(fecha_actual)[:10])

    if frecuencia == "Semanal":
        nueva = base + timedelta(days=7)
    elif frecuencia == "Quincenal":
        nueva = base + timedelta(days=15)
    elif frecuencia == "Mensual":
        anio = base.year + (1 if base.month == 12 else 0)
        mes = 1 if base.month == 12 else base.month + 1
        dia = min(base.day, calendar.monthrange(anio, mes)[1])
        nueva = date(anio, mes, dia)
    elif frecuencia == "Anual":
        anio = base.year + 1
        dia = min(base.day, calendar.monthrange(anio, base.month)[1])
        nueva = date(anio, base.month, dia)
    else:
        nueva = base + timedelta(days=30)

    return nueva.isoformat()

class CompromisoFinanciero(ABC):
    def __init__(self, id_registro: int, id_usuario: int, nombre: str, monto_objetivo: float):
        self._id_registro = id_registro
        self._id_usuario = id_usuario
        self._nombre = nombre
        self._monto_objetivo = float(monto_objetivo)
    @property
    def id_registro(self) -> int:
        return self._id_registro
    @property
    def id_usuario(self) -> int:
        return self._id_usuario
    @property
    def nombre(self) -> str:
        return self._nombre
    @property
    def monto_objetivo(self) -> float:
        return self._monto_objetivo
    @abstractmethod
    def calcular_progreso(self) -> float:
        pass

    @abstractmethod
    def obtener_estado_texto(self) -> str:
        pass
    
class Presupuesto:
    @staticmethod
    def guardar_o_actualizar(id_usuario: int, id_categoria: int, anio: int, mes: int, monto_limite: float):
        if monto_limite < 0:
            raise ValueError("El monto límite no puede ser negativo.")
        existe = ConexionBD.ejecutar_consulta(
            """
            SELECT ID_Presupuesto FROM Presupuestos
            WHERE ID_Usuario = ? AND ID_Categoria = ? AND Anio = ? AND Mes = ?
            """,
            (id_usuario, id_categoria, anio, mes),
        )
        if existe:
            ConexionBD.ejecutar_accion(
                "UPDATE Presupuestos SET Monto_Limite = ? WHERE ID_Presupuesto = ?",
                (monto_limite, existe[0][0]),
            )
        else:
            ConexionBD.ejecutar_accion(
                """
                INSERT INTO Presupuestos (ID_Usuario, ID_Categoria, Anio, Mes, Monto_Limite)
                VALUES (?, ?, ?, ?, ?)
                """,
                (id_usuario, id_categoria, anio, mes, monto_limite),
            )
    @staticmethod
    def eliminar(id_presupuesto: int):
        ConexionBD.ejecutar_accion(
            "DELETE FROM Presupuestos WHERE ID_Presupuesto = ?",
            (id_presupuesto,),
        )
    @staticmethod
    def listar_con_consumo(id_usuario: int, anio: int, mes: int) -> list:
        return ConexionBD.ejecutar_consulta(
            """
            SELECT p.ID_Presupuesto, c.Nombre, p.Monto_Limite,
                    ISNULL((
                        SELECT SUM(m.Monto)
                        FROM Movimientos m
                        WHERE m.ID_Usuario = p.ID_Usuario
                        AND m.ID_Categoria = p.ID_Categoria
                        AND m.Tipo_Movimiento = 'Gasto'
                        AND YEAR(m.Fecha_Movimiento) = p.Anio
                        AND MONTH(m.Fecha_Movimiento) = p.Mes
                    ), 0) AS Gastado
            FROM Presupuestos p
            INNER JOIN Categorias c ON p.ID_Categoria = c.ID_Categoria
            WHERE p.ID_Usuario = ? AND p.Anio = ? AND p.Mes = ?
            ORDER BY c.Nombre
            """,
            (id_usuario, anio, mes),
        )


class MetaAhorro(CompromisoFinanciero):
    def __init__(self, id_meta, id_usuario, nombre_meta, monto_objetivo, monto_ahorrado, fecha_limite, estado):
        super().__init__(id_meta, id_usuario, nombre_meta, monto_objetivo)
        self._monto_ahorrado = float(monto_ahorrado)
        self._fecha_limite = fecha_limite
        self._estado = estado
    @property
    def monto_ahorrado(self) -> float:
        return self._monto_ahorrado
    @property
    def fecha_limite(self):
        return self._fecha_limite
    @property
    def estado(self) -> str:
        return self._estado
    def calcular_progreso(self) -> float:
        if self._monto_objetivo <= 0:
            return 0.0
        return min(100.0, (self._monto_ahorrado / self._monto_objetivo) * 100)
    def obtener_estado_texto(self) -> str:
        return f"{self._estado} ({self.calcular_progreso():.1f}%)"
    @staticmethod
    def crear(id_usuario: int, nombre_meta: str, monto_objetivo: float, fecha_limite: str = None):
        if not nombre_meta.strip() or monto_objetivo <= 0:
            raise ValueError("Ingrese un nombre y un monto objetivo mayor a S/ 0.00.")
        ConexionBD.ejecutar_accion(
            """
            INSERT INTO MetasAhorro (ID_Usuario, Nombre_Meta, Monto_Objetivo, Fecha_Limite)
            VALUES (?, ?, ?, ?)
            """,
            (id_usuario, nombre_meta.strip(), monto_objetivo, fecha_limite or None),
        )
    @staticmethod
    def abonar(id_meta: int, monto_abono: float, cuenta):
        """Descuenta el monto de la cuenta seleccionada, registra el movimiento y actualiza la meta (ACID)."""
        if monto_abono <= 0:
            raise ValueError("El abono debe ser mayor a S/ 0.00.")
        if cuenta is None:
            raise ValueError("Seleccione una cuenta o tarjeta para descontar el abono.")
        fila = ConexionBD.ejecutar_consulta(
            "SELECT ID_Usuario, Nombre_Meta, Monto_Objetivo, Monto_Ahorrado FROM MetasAhorro WHERE ID_Meta = ?",
            (id_meta,),
        )
        if not fila:
            raise ValueError("Meta de ahorro no encontrada.")
        id_usuario, nombre_meta = int(fila[0][0]), str(fila[0][1])
        objetivo, ahorrado = float(fila[0][2]), float(fila[0][3])
        # Polimorfismo: cada subclase de Cuenta valida si tiene saldo suficiente o permite crédito
        saldo_anterior = cuenta.saldo_actual
        nuevo_saldo = round(cuenta.aplicar_movimiento("Gasto", monto_abono), 2)
        nuevo_ahorro = round(ahorrado + monto_abono, 2)
        nuevo_estado = "Completada" if nuevo_ahorro >= objetivo else "En Progreso"
        id_categoria = _obtener_o_crear_categoria_gasto("Ahorro y Metas")
        metodo_pago = _metodo_pago_por_cuenta(cuenta.tipo_cuenta)
        descripcion = f"Abono a meta: {nombre_meta}"[:200]
        operaciones = [
            (
                "UPDATE MetasAhorro SET Monto_Ahorrado = ?, Estado = ? WHERE ID_Meta = ?",
                (nuevo_ahorro, nuevo_estado, id_meta),
            ),
            (
                "UPDATE Cuentas SET Saldo_Actual = ? WHERE ID_Cuenta = ?",
                (nuevo_saldo, cuenta.id_cuenta),
            ),
            (
                """
                INSERT INTO Movimientos
                    (ID_Usuario, ID_Cuenta, ID_Categoria, Tipo_Movimiento, Metodo_Pago, Monto, Descripcion, Fecha_Movimiento)
                VALUES (?, ?, ?, 'Gasto', ?, ?, ?, ?)
                """,
                (
                    id_usuario, cuenta.id_cuenta, id_categoria, metodo_pago,
                    monto_abono, descripcion, date.today().isoformat(),
                ),
            ),
        ]
        try:
            ConexionBD.ejecutar_transaccion(operaciones)
        except Exception:
            cuenta._saldo_actual = saldo_anterior
            raise
    @staticmethod
    def eliminar(id_meta: int):
        ConexionBD.ejecutar_accion(
            "DELETE FROM MetasAhorro WHERE ID_Meta = ?",
            (id_meta,),
        )
    @classmethod
    def listar_por_usuario(cls, id_usuario: int) -> list["MetaAhorro"]:
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT ID_Meta, ID_Usuario, Nombre_Meta, Monto_Objetivo, Monto_Ahorrado, Fecha_Limite, Estado
            FROM MetasAhorro
            WHERE ID_Usuario = ?
            ORDER BY ID_Meta DESC
            """,
            (id_usuario,),
        )
        return [cls(f[0], f[1], f[2], f[3], f[4], f[5], f[6]) for f in filas]


class Deuda(CompromisoFinanciero):
    def __init__(
        self, id_deuda, id_usuario, acreedor, descripcion, monto_total, monto_pagado,
        cuotas_totales, cuotas_pagadas, fecha_vencimiento, estado):
        super().__init__(id_deuda, id_usuario, acreedor, monto_total)
        self._descripcion = descripcion or ""
        self._monto_pagado = float(monto_pagado)
        self._cuotas_totales = int(cuotas_totales)
        self._cuotas_pagadas = int(cuotas_pagadas)
        self._fecha_vencimiento = fecha_vencimiento
        self._estado = estado
    @property
    def descripcion(self) -> str:
        return self._descripcion
    @property
    def monto_pagado(self) -> float:
        return self._monto_pagado
    @property
    def cuotas_totales(self) -> int:
        return self._cuotas_totales
    @property
    def cuotas_pagadas(self) -> int:
        return self._cuotas_pagadas
    @property
    def fecha_vencimiento(self):
        return self._fecha_vencimiento
    @property
    def estado(self) -> str:
        return self._estado
    @property
    def monto_por_cuota(self) -> float:
        return (self._monto_objetivo / self._cuotas_totales) if self._cuotas_totales > 0 else self._monto_objetivo
    def calcular_progreso(self) -> float:
        if self._monto_objetivo <= 0:
            return 0.0
        return min(100.0, (self._monto_pagado / self._monto_objetivo) * 100)
    def obtener_estado_texto(self) -> str:
        return f"{self._estado} ({self.calcular_progreso():.0f}% | Cuotas: {self._cuotas_pagadas}/{self._cuotas_totales})"
    @staticmethod
    def crear(id_usuario: int, acreedor: str, descripcion: str, monto_total: float,cuotas_totales: int, fecha_vencimiento: str):
        if not acreedor.strip() or monto_total <= 0 or cuotas_totales < 1:
            raise ValueError("Verifique el acreedor, monto total (> 0) y cuotas (>= 1).")
        ConexionBD.ejecutar_accion(
            """
            INSERT INTO Deudas (ID_Usuario, Acreedor, Descripcion, Monto_Total, Cuotas_Totales, Fecha_Vencimiento)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (id_usuario, acreedor.strip(), descripcion.strip(), monto_total, cuotas_totales, fecha_vencimiento),)
    @staticmethod
    def registrar_pago(id_deuda: int, monto_pago: float, cuenta):
        if monto_pago <= 0:
            raise ValueError("El monto a pagar debe ser mayor a S/ 0.00.")
        if cuenta is None:
            raise ValueError("Seleccione una cuenta o tarjeta para pagar la deuda.")
        fila = ConexionBD.ejecutar_consulta(
            """
            SELECT ID_Usuario, Acreedor, Monto_Total, Monto_Pagado,
            Cuotas_Totales, Cuotas_Pagadas, Fecha_Vencimiento
            FROM Deudas
            WHERE ID_Deuda = ?
            """,
            (id_deuda,),
        )
        if not fila:
            raise ValueError("Deuda no encontrada.")
        id_usuario, acreedor = int(fila[0][0]), str(fila[0][1])
        total, pagado = float(fila[0][2]), float(fila[0][3])
        c_tot, c_pag = int(fila[0][4]), int(fila[0][5])
        fecha_venc = fila[0][6]
        restante = round(total - pagado, 2)
        if restante <= 0:
            raise ValueError("Esta deuda ya se encuentra pagada por completo.")
        monto_real = round(min(monto_pago, restante), 2)
        saldo_anterior = cuenta.saldo_actual
        nuevo_saldo = round(cuenta.aplicar_movimiento("Gasto", monto_real), 2)
        nuevo_pagado = round(pagado + monto_real, 2)
        if nuevo_pagado >= total:
            nuevas_cuotas = c_tot
            estado = "Pagada"
        else:
            cuota_unit = total / c_tot if c_tot > 0 else total
            cuotas_por_monto = int(nuevo_pagado // cuota_unit) if cuota_unit > 0 else c_pag
            max_parcial = max(0, c_tot - 1)
            nuevas_cuotas = min(max_parcial, max(c_pag + 1 if c_tot > 1 else 0, cuotas_por_monto))
            venc_date = fecha_venc if isinstance(fecha_venc, date) else date.fromisoformat(str(fecha_venc)[:10])
            estado = "Vencida" if venc_date < date.today() else "Pendiente"
        id_categoria = _obtener_o_crear_categoria_gasto("Pago de Deudas")
        metodo_pago = _metodo_pago_por_cuenta(cuenta.tipo_cuenta)
        descripcion = f"Pago de deuda: {acreedor}"[:200]
        operaciones = [
            (
                """
                UPDATE Deudas
                SET Monto_Pagado = ?, Cuotas_Pagadas = ?, Estado = ?
                WHERE ID_Deuda = ?
                """,
                (nuevo_pagado, nuevas_cuotas, estado, id_deuda),
            ),
            (
                "UPDATE Cuentas SET Saldo_Actual = ? WHERE ID_Cuenta = ?",
                (nuevo_saldo, cuenta.id_cuenta),
            ),
            (
                """
                INSERT INTO Movimientos
                    (ID_Usuario, ID_Cuenta, ID_Categoria, Tipo_Movimiento, Metodo_Pago, Monto, Descripcion, Fecha_Movimiento)
                VALUES (?, ?, ?, 'Gasto', ?, ?, ?, ?)
                """,
                (
                    id_usuario, cuenta.id_cuenta, id_categoria, metodo_pago,
                    monto_real, descripcion, date.today().isoformat(),
                ),
            ),
        ]
        try:
            ConexionBD.ejecutar_transaccion(operaciones)
        except Exception:
            cuenta._saldo_actual = saldo_anterior
            raise
        return monto_real
    @staticmethod
    def eliminar(id_deuda: int):
        ConexionBD.ejecutar_accion(
            "DELETE FROM Deudas WHERE ID_Deuda = ?",
            (id_deuda,),)
    @classmethod
    def listar_por_usuario(cls, id_usuario: int) -> list["Deuda"]:
        ConexionBD.ejecutar_accion(
            """
            UPDATE Deudas
            SET Estado = 'Vencida'
            WHERE ID_Usuario = ?
            AND Estado = 'Pendiente'
            AND Fecha_Vencimiento < CAST(GETDATE() AS DATE)
            """,
            (id_usuario,),
        )
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT ID_Deuda, ID_Usuario, Acreedor, Descripcion, Monto_Total, Monto_Pagado,
                    Cuotas_Totales, Cuotas_Pagadas, Fecha_Vencimiento, Estado
            FROM Deudas
            WHERE ID_Usuario = ?
            ORDER BY Fecha_Vencimiento ASC
            """,
            (id_usuario,),
        )
        return [cls(*f) for f in filas]


class GastoRecurrente(CompromisoFinanciero):
    def __init__(self, id_recurrente, id_usuario, categoria_nombre, nombre_servicio, monto_estimado, frecuencia, proxima_fecha, activo):
        super().__init__(id_recurrente, id_usuario, nombre_servicio, monto_estimado)
        self._categoria_nombre = categoria_nombre
        self._frecuencia = frecuencia
        self._proxima_fecha = proxima_fecha
        self._activo = bool(activo)
    @property
    def categoria_nombre(self) -> str:
        return self._categoria_nombre
    @property
    def frecuencia(self) -> str:
        return self._frecuencia
    @property
    def proxima_fecha(self):
        return self._proxima_fecha
    @property
    def activo(self) -> bool:
        return self._activo
    def calcular_progreso(self) -> float:
        return 100.0 if self._activo else 0.0
    def obtener_estado_texto(self) -> str:
        return f"{'Activo' if self._activo else 'Inactivo'} ({self._frecuencia})"
    @staticmethod
    def crear(id_usuario: int, id_categoria: int, nombre_servicio: str, monto_estimado: float, frecuencia: str, proxima_fecha: str):
        if not nombre_servicio.strip() or monto_estimado <= 0:
            raise ValueError("Ingrese el nombre del servicio y un monto mayor a S/ 0.00.")
        ConexionBD.ejecutar_accion(
            """
            INSERT INTO GastosRecuerrentes (ID_Usuario, ID_Categoria, Nombre_Servicio, Monto_Estimado, Frecuencia, Proxima_Fecha_Pago)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (id_usuario, id_categoria, nombre_servicio.strip(), monto_estimado, frecuencia, proxima_fecha),)
    @staticmethod
    def registrar_pago(id_recurrente: int, cuenta):
        if cuenta is None:
            raise ValueError("Seleccione una cuenta o tarjeta para pagar el servicio.")
        fila = ConexionBD.ejecutar_consulta(
            """
            SELECT ID_Usuario, ID_Categoria, Nombre_Servicio, Monto_Estimado, Frecuencia, Proxima_Fecha_Pago, Activo
            FROM GastosRecuerrentes
            WHERE ID_Recurrente = ?
            """,
            (id_recurrente,),
        )
        if not fila:
            raise ValueError("Gasto recurrente no encontrado.")
        id_usuario, id_categoria = int(fila[0][0]), int(fila[0][1])
        servicio, monto = str(fila[0][2]), float(fila[0][3])
        frecuencia, prox_fecha, activo = str(fila[0][4]), fila[0][5], bool(fila[0][6])
        if not activo:
            raise ValueError("Este gasto recurrente está pausado. Reactívelo antes de registrar un pago.")
        saldo_anterior = cuenta.saldo_actual
        nuevo_saldo = round(cuenta.aplicar_movimiento("Gasto", monto), 2)
        siguiente_fecha = _avanzar_fecha_frecuencia(prox_fecha, frecuencia)
        metodo_pago = _metodo_pago_por_cuenta(cuenta.tipo_cuenta)
        descripcion = f"Pago recurrente: {servicio}"[:200]
        operaciones = [
            (
                "UPDATE GastosRecuerrentes SET Proxima_Fecha_Pago = ? WHERE ID_Recurrente = ?",
                (siguiente_fecha, id_recurrente),
            ),
            (
                "UPDATE Cuentas SET Saldo_Actual = ? WHERE ID_Cuenta = ?",
                (nuevo_saldo, cuenta.id_cuenta),
            ),
            (
                """
                INSERT INTO Movimientos
                    (ID_Usuario, ID_Cuenta, ID_Categoria, Tipo_Movimiento, Metodo_Pago, Monto, Descripcion, Fecha_Movimiento)
                VALUES (?, ?, ?, 'Gasto', ?, ?, ?, ?)
                """,
                (
                    id_usuario, cuenta.id_cuenta, id_categoria, metodo_pago,
                    monto, descripcion, date.today().isoformat(),
                ),
            ),
        ]
        try:
            ConexionBD.ejecutar_transaccion(operaciones)
        except Exception:
            cuenta._saldo_actual = saldo_anterior
            raise
        return monto, siguiente_fecha
    @staticmethod
    def cambiar_estado(id_recurrente: int, activo: bool):
        ConexionBD.ejecutar_accion(
            "UPDATE GastosRecuerrentes SET Activo = ? WHERE ID_Recurrente = ?",
            (1 if activo else 0, id_recurrente),)
    @staticmethod
    def eliminar(id_recurrente: int):
        ConexionBD.ejecutar_accion(
            "DELETE FROM GastosRecuerrentes WHERE ID_Recurrente = ?",
            (id_recurrente,),)
    @classmethod
    def listar_por_usuario(cls, id_usuario: int) -> list["GastoRecurrente"]:
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT g.ID_Recurrente, g.ID_Usuario, c.Nombre, g.Nombre_Servicio, g.Monto_Estimado, g.Frecuencia, g.Proxima_Fecha_Pago, g.Activo
            FROM GastosRecuerrentes g
            INNER JOIN Categorias c ON g.ID_Categoria = c.ID_Categoria
            WHERE g.ID_Usuario = ?
            ORDER BY g.Proxima_Fecha_Pago ASC
            """,
            (id_usuario,),)
        return [cls(*f) for f in filas]