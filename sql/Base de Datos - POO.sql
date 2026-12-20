CREATE DATABASE ControlFinanciero
GO

USE ControlFinanciero
GO

-- Tabla 1: Usuarios
-- Personas registradas en la aplicación y sus datos.
CREATE TABLE Usuarios (
	ID_Usuario INT IDENTITY(1, 1) PRIMARY KEY,
	Nombres VARCHAR(100) NOT NULL,
	Apellidos VARCHAR(100) NOT NULL,
	Correo VARCHAR(120) NOT NULL UNIQUE,
	Contraseña_hash VARCHAR(255) NOT NULL,
	Fecha_Registro DATETIME NOT NULL DEFAULT GETDATE(),
	Estado BIT NOT NULL DEFAULT 1
)
GO

-- Tabla 2: Cuentas
-- Medios donde el usuario tiene su dinero distribuido.
CREATE TABLE Cuentas (
	ID_Cuenta INT IDENTITY(1, 1) PRIMARY KEY,
	ID_Usuario INT NOT NULL,
	Nombre_Cuenta VARCHAR(60) NOT NULL,
	Tipo_Cuenta VARCHAR(30) NOT NULL CHECK(Tipo_Cuenta IN ('Billetera Digital', 'Banco', 'Efectivo', 'Tarjeta de Crédito')),
	Saldo_Actual DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
	Activa BIT NOT NULL DEFAULT 1,
	CONSTRAINT FK_Cuentas_Usuarios FOREIGN KEY (ID_Usuario) REFERENCES Usuarios(ID_Usuario)
)
GO

-- Tabla 3: Categorías de Ingresos y Gastos
-- Clasifica los movimientos en ingresos y gastos, también define si tal gasto es esencial o no.
CREATE TABLE Categorias(
	ID_Categoria INT IDENTITY(1, 1) PRIMARY KEY,
	Nombre VARCHAR(60) NOT NULL UNIQUE,
	Tipo VARCHAR(10) NOT NULL CHECK (Tipo IN ('Ingreso', 'Gasto')),
	Esencial BIT NOT NULL DEFAULT 1
)
GO

-- Tabla 4: Movimientos (entradas y gastos)
-- Registra entradas y salidas de dinero.
CREATE TABLE Movimientos (
	ID_Movimiento INT IDENTITY(1, 1) PRIMARY KEY,
	ID_Usuario INT NOT NULL,
	ID_Cuenta INT NOT NULL,
	ID_Categoria INT NOT NULL,
	Tipo_Movimiento VARCHAR(10) NOT NULL CHECK (Tipo_Movimiento IN ('Ingreso', 'Gasto')),
	Metodo_Pago VARCHAR(30) NOT NULL CHECK (Metodo_Pago IN ('Yape', 'Plin', 'Efectivo', 'Debito', 'Credito', 'Transferencia')),
	Monto DECIMAL(10, 2) NOT NULL CHECK (Monto > 0),
	Descripcion VARCHAR(200) NULL,
	Fecha_Movimiento DATE NOT NULL DEFAULT CAST (GETDATE() AS DATE),
	CONSTRAINT FK_Movimientos_Usuarios FOREIGN KEY (ID_Usuario) REFERENCES Usuarios(ID_Usuario),
	CONSTRAINT FK_Movimientos_Cuentas FOREIGN KEY (ID_Cuenta) REFERENCES Cuentas(ID_Cuenta),
	CONSTRAINT FK_Movimientos_Categorias FOREIGN KEY (ID_Categoria) REFERENCES Categorias(ID_Categoria)
)
GO

-- Tabla 5: Presupuestos Mensuales
-- Define cuánto planea gastar el usuario en categorías específicas durante un mes y año específicos también.
CREATE TABLE Presupuestos (
	ID_Presupuesto INT IDENTITY(1, 1) PRIMARY KEY,
	ID_Usuario INT NOT NULL,
	ID_Categoria INT NOT NULL,
	Anio INT NOT NULL CHECK (Anio >= 2000),
	Mes INT NOT NULL CHECK (Mes BETWEEN 1 AND 12),
	Monto_Limite DECIMAL(10, 2) NOT NULL CHECK (Monto_Limite >= 0),
	CONSTRAINT FK_Presupuestos_Usuarios FOREIGN KEY (ID_Usuario) REFERENCES Usuarios(ID_Usuario),
	CONSTRAINT FK_Presupuestos_Categorias FOREIGN KEY (ID_Categoria) REFERENCES Categorias(ID_Categoria),
	CONSTRAINT UQ_Presupuesto_Usuario_Cat_Periodo UNIQUE (ID_Usuario, ID_Categoria, Anio, Mes)
)
GO

-- Tabla 6: Metas de Ahorro
-- Registra objetivos de ahorro y un seguimiento para el cumplimiento de estos.
CREATE TABLE MetasAhorro (
	ID_Meta INT IDENTITY(1, 1) PRIMARY KEY,
	ID_Usuario INT NOT NULL,
	Nombre_Meta VARCHAR(100) NOT NULL,
	Monto_Objetivo DECIMAL(10, 2) NOT NULL CHECK (Monto_Objetivo > 0),
	Monto_Ahorrado DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (Monto_Ahorrado >= 0),
	Fecha_Limite DATE NULL,
	Estado VARCHAR(20) NOT NULL DEFAULT 'En Progreso' CHECK (Estado IN ('En Progreso', 'Completada', 'Cancelada')),
	CONSTRAINT FK_MetasAhorro_Usuarios FOREIGN KEY (ID_Usuario) REFERENCES Usuarios(ID_Usuario)
)
GO

-- Tabla 7: Deudas y Préstamos
-- Controla préstamos o deudas y sus fechas de vencimiento.
CREATE TABLE Deudas (
	ID_Deuda INT IDENTITY(1, 1) PRIMARY KEY,
	ID_Usuario INT NOT NULL,
	Acreedor VARCHAR(100) NOT NULL,
	Descripcion VARCHAR(150) NULL,
	Monto_Total DECIMAL(10, 2) NOT NULL CHECK (Monto_Total > 0),
	Monto_Pagado DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (Monto_Pagado >= 0),
	Cuotas_Totales INT NOT NULL DEFAULT 1 CHECK (Cuotas_Totales >= 1),
	Cuotas_Pagadas INT NOT NULL DEFAULT 0 CHECK (Cuotas_Pagadas >= 0),
	Fecha_Vencimiento DATE NOT NULL,
	Estado VARCHAR(20) NOT NULL DEFAULT 'Pendiente' CHECK (Estado IN ('Pendiente', 'Pagada', 'Vencida')),
	CONSTRAINT FK_Deudas_Usuarios FOREIGN KEY (ID_Usuario) REFERENCES Usuarios(ID_Usuario)
)
GO

-- Tabla 8: Gastos recurrentes
CREATE TABLE GastosRecuerrentes (
	ID_Recurrente INT IDENTITY(1, 1) PRIMARY KEY,
	ID_Usuario INT NOT NULL,
	ID_Categoria INT NOT NULL,
	Nombre_Servicio VARCHAR(100) NOT NULL,
	Monto_Estimado DECIMAL(10, 2) NOT NULL CHECK (Monto_Estimado > 0),
	Frecuencia VARCHAR(20) NOT NULL CHECK (Frecuencia IN ('Semanal', 'Quincenal', 'Mensual', 'Anual')),
	Proxima_Fecha_Pago DATE NOT NULL,
	Activo BIT NOT NULL DEFAULT 1,
	CONSTRAINT FK_Recurrentes_Usuarios FOREIGN KEY (ID_Usuario) REFERENCES Usuarios(ID_Usuario),
	CONSTRAINT FK_Recurrentes_Categoria FOREIGN KEY (ID_Categoria) REFERENCES Categorias(ID_Categoria)
)
GO

-- Tabla 9: Diagnósticos financieros personales
-- Es un resumen y evaluación generada para un usuario.
CREATE TABLE DiagnosticosFinancieros (
	ID_Diagnostico INT IDENTITY(1, 1) PRIMARY KEY,
	ID_Usuario INT NOT NULL,
	Anio INT NOT NULL CHECK (Anio >= 2000),
	Mes INT NOT NULL CHECK (Mes BETWEEN 1 AND 12),
	Total_Ingresos DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
	Total_Gastos DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
	Balance_Mes DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
	Estado_General VARCHAR(30) NOT NULL CHECK (Estado_General IN ('Bueno', 'En alerta', 'Deficit')),
	Recomendacion VARCHAR(500) NOT NULL,
	Fecha_Generacion DATETIME NOT NULL DEFAULT GETDATE(),
	CONSTRAINT FK_Diagnosticos_Usuarios FOREIGN KEY (ID_Usuario) REFERENCES Usuarios(ID_Usuario),
	CONSTRAINT UQ_Diagnostico_Usuario_Periodo UNIQUE (ID_Usuario, Anio, Mes)
)
GO

-- Tabla 10: Consejos de eduación financiera
CREATE TABLE ConsejosFinancieros (
	ID_Consejo INT IDENTITY(1, 1) PRIMARY KEY,
	Tema VARCHAR (50) NOT NULL CHECK (Tema IN ('Ahorro', 'Presupuesto', 'Deudas', 'Ocio', 'Inversion')),
	Titulo VARCHAR(100) NOT NULL,
	Contenido VARCHAR(500) NOT NULL
)
GO