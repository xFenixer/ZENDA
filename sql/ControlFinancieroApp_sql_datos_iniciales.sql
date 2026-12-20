USE ControlFinanciero;
GO

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Sueldo / Prácticas')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Sueldo / Prácticas', 'Ingreso', 1);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Mesada / Apoyo Familiar')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Mesada / Apoyo Familiar', 'Ingreso', 1);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Trabajos Freelance')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Trabajos Freelance', 'Ingreso', 0);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Alimentación')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Alimentación', 'Gasto', 1);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Transporte')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Transporte', 'Gasto', 1);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Estudios / Universidad')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Estudios / Universidad', 'Gasto', 1);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Servicios (Luz/Agua/Internet)')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Servicios (Luz/Agua/Internet)', 'Gasto', 1);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Salud')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Salud', 'Gasto', 1);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Entretenimiento y Salidas')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Entretenimiento y Salidas', 'Gasto', 0);

IF NOT EXISTS (SELECT 1 FROM Categorias WHERE Nombre = 'Gastos Hormiga / Antojos')
    INSERT INTO Categorias (Nombre, Tipo, Esencial) VALUES ('Gastos Hormiga / Antojos', 'Gasto', 0);
GO

IF NOT EXISTS (SELECT 1 FROM ConsejosFinancieros WHERE Titulo = 'Aplica la regla 50/30/20')
    INSERT INTO ConsejosFinancieros (Tema, Titulo, Contenido)
    VALUES ('Presupuesto', 'Aplica la regla 50/30/20', 'Destina el 50% de tus ingresos a gastos esenciales (comida, pasajes, estudios), 30% a gustos personales y 20% directo a tus metas de ahorro.');

IF NOT EXISTS (SELECT 1 FROM ConsejosFinancieros WHERE Titulo = 'Cuidado con los gastos hormiga en Yape/Plin')
    INSERT INTO ConsejosFinancieros (Tema, Titulo, Contenido)
    VALUES ('Ocio', 'Cuidado con los gastos hormiga en Yape/Plin', 'Los pagos pequeños diarios (cafés, snacks, delivery) pueden sumar más del 15% de tu presupuesto mensual sin que lo notes. Regístralos apenas los realices.');

IF NOT EXISTS (SELECT 1 FROM ConsejosFinancieros WHERE Titulo = 'Págate a ti mismo primero')
    INSERT INTO ConsejosFinancieros (Tema, Titulo, Contenido)
    VALUES ('Ahorro', 'Págate a ti mismo primero', 'Apenas recibas tu sueldo o mesada, separa un monto fijo hacia tu cuenta de ahorro antes de empezar a gastar en actividades recreativas.');

IF NOT EXISTS (SELECT 1 FROM ConsejosFinancieros WHERE Titulo = 'Evita el pago mínimo en tarjetas')
    INSERT INTO ConsejosFinancieros (Tema, Titulo, Contenido)
    VALUES ('Deudas', 'Evita el pago mínimo en tarjetas', 'Si usas tarjeta de crédito, procura pagar el total consumido en el mes para evitar intereses altos y mantener un buen historial crediticio.');

IF NOT EXISTS (SELECT 1 FROM ConsejosFinancieros WHERE Titulo = 'Construye un fondo de emergencia')
    INSERT INTO ConsejosFinancieros (Tema, Titulo, Contenido)
    VALUES ('Inversion', 'Construye un fondo de emergencia', 'Antes de invertir en instrumentos de riesgo, acumula al menos el equivalente a 2 o 3 meses de tus gastos básicos en una cuenta segura.');
GO
