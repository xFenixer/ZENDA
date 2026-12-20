import pyodbc


class ConexionBD:

    SERVIDOR = "localhost"
    BASE_DATOS = "ControlFinanciero"

    @classmethod
    def _obtener_driver(cls) -> str:
        drivers_instalados = pyodbc.drivers()
        preferidos = [
            "ODBC Driver 18 for SQL Server",
            "ODBC Driver 17 for SQL Server",
            "SQL Server Native Client 11.0",
            "SQL Server",
        ]
        for driver in preferidos:
            if driver in drivers_instalados:
                return driver
        raise RuntimeError(
            "No se encontró un controlador ODBC para SQL Server instalado en el equipo."
        )

    @classmethod
    def conectar(cls):
        driver = cls._obtener_driver()
        cadena = (
            f"DRIVER={{{driver}}};"
            f"SERVER={cls.SERVIDOR};"
            f"DATABASE={cls.BASE_DATOS};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
        return pyodbc.connect(cadena, autocommit=False)

    @classmethod
    def probar_conexion(cls) -> tuple[bool, str]:
        try:
            conn = cls.conectar()
            conn.close()
            return True, f"Conexión exitosa a {cls.BASE_DATOS} ({cls.SERVIDOR})"
        except Exception as e:
            return False, f"Error de conexión SQL Server: {e}"

    @classmethod
    def ejecutar_consulta(cls, query: str, params: tuple = ()) -> list:
        conn = None
        try:
            conn = cls.conectar()
            cursor = conn.cursor()
            cursor.execute(query, params)
            filas = cursor.fetchall()
            return filas
        finally:
            if conn:
                conn.close()

    @classmethod
    def ejecutar_accion(cls, query: str, params: tuple = ()) -> int:
        conn = None
        try:
            conn = cls.conectar()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()

    @classmethod
    def ejecutar_transaccion(cls, operaciones: list[tuple[str, tuple]]) -> bool:
        """Ejecuta múltiples sentencias SQL de forma atómica (ACID)."""
        conn = None
        try:
            conn = cls.conectar()
            cursor = conn.cursor()
            for query, params in operaciones:
                cursor.execute(query, params)
            conn.commit()
            return True
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()