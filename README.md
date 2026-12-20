# Zenda — Gestión de Finanzas Personales

## ¿Qué es Zenda?

**Zenda** es un proyecto universitario de aplicación de escritorio para finanzas personales, desarrollado en **Python** con interfaz gráfica en **Tkinter** y persistencia en **SQL Server**. El sistema permite administrar usuarios, cuentas, movimientos, presupuestos, metas de ahorro, deudas, gastos recurrentes, diagnósticos financieros y consejos educativos con integridad transaccional (**ACID**).

---

## Características principales

* **Aislamiento multiusuario:** Cada usuario gestiona su información financiera de forma independiente a partir de su identificador.
* **Cuentas y movimientos:** Registro de ingresos y gastos vinculados a billeteras digitales, cuentas bancarias, efectivo o tarjetas, clasificados por categoría y método de pago.
* **Presupuestos y compromisos:** Control de límites mensuales por categoría, metas de ahorro con abonos transaccionales, deudas por cuotas/vencimientos y gastos recurrentes con reprogramación automática.
* **Diagnósticos y panel gráfico:** Resúmenes financieros, visualizaciones en el panel de gráficos y sección de educación financiera.

---

## Arquitectura y principios de diseño

* **Separación por capas:** División clara entre conexión a base de datos (`conexion`), modelos de dominio (`modelos`), scripts SQL (`sql`), vistas y estilos (`vistas`), recursos gráficos (`imagenes`) y punto de entrada (`main`).
* **Programación Orientada a Objetos (POO):** Clases de dominio para análisis, cuentas, gestión de compromisos, movimientos y usuarios, apoyadas en herencia, polimorfismo y encapsulamiento.
* **Integridad transaccional (ACID):** Operaciones que afectan varias tablas (como saldos de cuentas, compromisos y movimientos) se ejecutan de forma atómica para evitar estados inconsistentes.

---

## Estructura del proyecto

```text
Zenda/
├── conexion/
│   └── # Módulo de conexión y ejecución de consultas/transacciones en SQL Server
├── imagenes/
│   └── # Recursos gráficos de Zenda y el ícono (.ico) de la aplicación
├── modelos/
│   ├── analisis
│   ├── cuenta
│   ├── gestion
│   ├── movimiento
│   └── usuario
├── sql/
│   ├── Base de Datos - POO.sql
│   └── ControlFinancieroApp_sql_datos_iniciales.sql
├── vistas/
│   ├── Estilos
│   ├── PANEL_GRAFICOS
│   ├── Ventana_inicial
│   └── Ventana_Principal
├── main
└── README.md
```

---

## Instalación y ejecución

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/xFenixer/Zenda.git](https://github.com/xFenixer/Zenda.git)
   cd Zenda
   ```
2. **Preparar la base de datos en SQL Server:**
   * Ejecuta `sql/Base de Datos - POO.sql` para crear el esquema, tablas y restricciones.
   * Ejecuta `sql/ControlFinancieroApp_sql_datos_iniciales.sql` para cargar los datos iniciales.
3. **Configurar la conexión:**
   * Revisa los parámetros de conexión en la carpeta `conexion/` según tu instancia local de SQL Server.
4. **Iniciar la aplicación:**
   ```bash
   python main.py
   ```
   *(Ajusta el comando si tu archivo de entrada se invoca sin extensión o con el nombre exacto de tu entorno.)*

---

## Autor

* **Jhohan Jesus Huaranga Coronado** — [@xFenixer](https://github.com/xFenixer)