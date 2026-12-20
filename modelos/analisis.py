from conexion.conexion_bd import ConexionBD


class DiagnosticoFinanciero:
    """Calcula y almacena el diagnóstico mensual en la tabla DiagnosticosFinancieros."""

    @staticmethod
    def generar_mensual(id_usuario: int, anio: int, mes: int) -> dict:
        filas = ConexionBD.ejecutar_consulta(
            """
            SELECT
                ISNULL(SUM(CASE WHEN Tipo_Movimiento = 'Ingreso' THEN Monto ELSE 0 END), 0),
                ISNULL(SUM(CASE WHEN Tipo_Movimiento = 'Gasto' THEN Monto ELSE 0 END), 0)
            FROM Movimientos
            WHERE ID_Usuario = ? AND YEAR(Fecha_Movimiento) = ? AND MONTH(Fecha_Movimiento) = ?
            """,
            (id_usuario, anio, mes),
        )
        total_ingresos = float(filas[0][0])
        total_gastos = float(filas[0][1])
        balance = total_ingresos - total_gastos

        if total_gastos > total_ingresos:
            estado = "Deficit"
            recomendacion = (
                "Tus gastos superan tus ingresos del mes. Prioriza gastos esenciales "
                "y recorta gastos hormiga de inmediato."
            )
        elif total_ingresos > 0 and (total_gastos / total_ingresos) >= 0.80:
            estado = "En alerta"
            recomendacion = (
                "Has consumido más del 80% de tus ingresos mensuales. "
                "Controla tus salidas para no caer en déficit."
            )
        else:
            estado = "Bueno"
            recomendacion = (
                "Mantienes un balance saludable este mes. Destina parte de tu "
                "excedente a tus metas de ahorro."
            )

        existe = ConexionBD.ejecutar_consulta(
            "SELECT ID_Diagnostico FROM DiagnosticosFinancieros WHERE ID_Usuario = ? AND Anio = ? AND Mes = ?",
            (id_usuario, anio, mes),
        )
        if existe:
            ConexionBD.ejecutar_accion(
                """
                UPDATE DiagnosticosFinancieros
                SET Total_Ingresos = ?, Total_Gastos = ?, Balance_Mes = ?,
                    Estado_General = ?, Recomendacion = ?, Fecha_Generacion = GETDATE()
                WHERE ID_Diagnostico = ?
                """,
                (total_ingresos, total_gastos, balance, estado, recomendacion, existe[0][0]),
            )
        else:
            ConexionBD.ejecutar_accion(
                """
                INSERT INTO DiagnosticosFinancieros
                (ID_Usuario, Anio, Mes, Total_Ingresos, Total_Gastos, Balance_Mes, Estado_General, Recomendacion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (id_usuario, anio, mes, total_ingresos, total_gastos, balance, estado, recomendacion),
            )

        return {
            "ingresos": total_ingresos,
            "gastos": total_gastos,
            "balance": balance,
            "estado": estado,
            "recomendacion": recomendacion,
        }


class ConsejoFinanciero:
    @staticmethod
    def listar(tema: str = "Todos") -> list:
        if tema and tema != "Todos":
            return ConexionBD.ejecutar_consulta(
                "SELECT ID_Consejo, Tema, Titulo, Contenido FROM ConsejosFinancieros WHERE Tema = ?",
                (tema,),
            )
        return ConexionBD.ejecutar_consulta(
            "SELECT ID_Consejo, Tema, Titulo, Contenido FROM ConsejosFinancieros ORDER BY Tema"
        )
