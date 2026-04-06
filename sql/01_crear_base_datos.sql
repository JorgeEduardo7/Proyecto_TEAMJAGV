-- ============================================================
-- SCRIPT DE BASE DE DATOS - BI Educación Bolivia
-- Instituto Técnico Superior Bolivia
-- Ejecutar en SQL Server Management Studio o Azure Data Studio
-- ============================================================

USE master;
GO

-- Crear la base de datos si no existe
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'InstitucionEducativa')
BEGIN
    CREATE DATABASE InstitucionEducativa;
END
GO

USE InstitucionEducativa;
GO

-- ============================================================
-- TABLAS FUENTE (Sistema Operacional)
-- ============================================================

-- Tabla: Carreras
IF OBJECT_ID('dbo.Carreras', 'U') IS NOT NULL DROP TABLE dbo.Carreras;
CREATE TABLE dbo.Carreras (
    id_carrera      INT PRIMARY KEY IDENTITY(1,1),
    nombre_carrera  VARCHAR(100) NOT NULL,
    area_conocimiento VARCHAR(80) NOT NULL,
    duracion_semestres INT NOT NULL,
    activa          BIT DEFAULT 1,
    fecha_creacion  DATE
);
GO

INSERT INTO dbo.Carreras (nombre_carrera, area_conocimiento, duracion_semestres, activa, fecha_creacion) VALUES
('Ingeniería de Sistemas',       'Tecnología de la Información', 10, 1, '2010-01-01'),
('Análisis de Datos',            'Tecnología de la Información', 8,  1, '2018-03-01'),
('Redes y Telecomunicaciones',   'Tecnología de la Información', 8,  1, '2012-06-01'),
('Administración de Empresas',   'Administración',               8,  1, '2010-01-01'),
('Contaduría Pública',           'Finanzas',                     8,  1, '2010-01-01'),
('Diseño Gráfico Digital',       'Arte y Diseño',                6,  1, '2015-02-01'),
('Electrónica Industrial',       'Ingeniería',                   8,  0, '2010-01-01');
GO

-- Tabla: Estudiantes
IF OBJECT_ID('dbo.Estudiantes', 'U') IS NOT NULL DROP TABLE dbo.Estudiantes;
CREATE TABLE dbo.Estudiantes (
    id_estudiante   INT PRIMARY KEY IDENTITY(1,1),
    codigo_est      VARCHAR(20) UNIQUE NOT NULL,
    nombre          VARCHAR(80) NOT NULL,
    apellido        VARCHAR(80) NOT NULL,
    fecha_nacimiento DATE,
    ciudad_origen   VARCHAR(60),
    genero          CHAR(1) CHECK (genero IN ('M','F','O')),
    id_carrera      INT FOREIGN KEY REFERENCES dbo.Carreras(id_carrera),
    semestre_ingreso INT,
    año_ingreso     INT,
    estado          VARCHAR(20) CHECK (estado IN ('Activo','Egresado','Desertor','Suspendido')),
    promedio_gral   DECIMAL(4,2),
    asistencia_pct  DECIMAL(5,2)
);
GO

INSERT INTO dbo.Estudiantes (codigo_est,nombre,apellido,fecha_nacimiento,ciudad_origen,genero,id_carrera,semestre_ingreso,año_ingreso,estado,promedio_gral,asistencia_pct) VALUES
('2020-001','Carlos','Mamani','2001-03-15','Tarija','M',1,1,2020,'Egresado',72.50,88.00),
('2020-002','Lucía','Flores','2001-07-22','Tarija','F',1,1,2020,'Egresado',85.30,92.00),
('2020-003','Juan','Quispe','2000-11-05','Bermejo','M',1,1,2020,'Desertor',45.20,55.00),
('2020-004','María','Condori','2001-01-30','Tarija','F',2,1,2020,'Egresado',90.10,95.00),
('2020-005','Pedro','Vargas','2000-08-14','Yacuiba','M',2,1,2020,'Egresado',67.80,78.00),
('2020-006','Ana','Salinas','2001-04-20','Tarija','F',3,1,2020,'Desertor',38.50,42.00),
('2021-001','Roberto','Choque','2002-02-10','Tarija','M',1,1,2021,'Activo',75.60,85.00),
('2021-002','Sofía','Mamani','2002-06-18','Entre Ríos','F',2,1,2021,'Activo',82.40,91.00),
('2021-003','Diego','Torrez','2001-09-25','Tarija','M',4,1,2021,'Desertor',41.30,48.00),
('2021-004','Valentina','Aguilar','2002-03-07','Tarija','F',1,1,2021,'Activo',88.90,94.00),
('2021-005','Marcos','Rojas','2001-12-15','Yacuiba','M',3,1,2021,'Activo',69.20,80.00),
('2021-006','Camila','Zenteno','2002-07-30','Tarija','F',2,1,2021,'Activo',91.50,97.00),
('2022-001','Andrés','Paz','2003-01-12','Tarija','M',1,1,2022,'Activo',78.30,87.00),
('2022-002','Isabella','Cruz','2003-05-28','Bermejo','F',2,1,2022,'Activo',84.70,90.00),
('2022-003','Sebastián','Lima','2002-11-03','Tarija','M',5,1,2022,'Desertor',35.80,40.00),
('2022-004','Daniela','Morales','2003-08-19','Tarija','F',1,1,2022,'Activo',79.40,88.00),
('2022-005','Gabriel','Soto','2002-04-25','Tarija','M',6,1,2022,'Activo',86.20,93.00),
('2022-006','Natalia','Arce','2003-02-14','Entre Ríos','F',2,1,2022,'Activo',93.10,98.00),
('2023-001','Kevin','Gutierrez','2004-01-08','Tarija','M',1,1,2023,'Activo',71.50,83.00),
('2023-002','Fernanda','Vaca','2003-10-17','Yacuiba','F',4,1,2023,'Activo',65.80,76.00),
('2023-003','Luis','Cáceres','2004-03-22','Tarija','M',2,1,2023,'Desertor',29.40,35.00),
('2023-004','Alejandra','Ibáñez','2003-07-11','Tarija','F',1,1,2023,'Activo',80.60,89.00),
('2023-005','Mateo','Salces','2004-06-05','Tarija','M',3,1,2023,'Activo',74.30,84.00),
('2023-006','Valeria','Orellana','2003-09-29','Bermejo','F',2,1,2023,'Activo',88.50,95.00);
GO

-- Tabla: Calificaciones
IF OBJECT_ID('dbo.Calificaciones', 'U') IS NOT NULL DROP TABLE dbo.Calificaciones;
CREATE TABLE dbo.Calificaciones (
    id_calificacion INT PRIMARY KEY IDENTITY(1,1),
    id_estudiante   INT FOREIGN KEY REFERENCES dbo.Estudiantes(id_estudiante),
    materia         VARCHAR(100) NOT NULL,
    semestre        INT NOT NULL,
    año             INT NOT NULL,
    nota            DECIMAL(4,2),
    asistencia_pct  DECIMAL(5,2)
);
GO

INSERT INTO dbo.Calificaciones (id_estudiante, materia, semestre, año, nota, asistencia_pct) VALUES
(1, 'Programación I',        1, 2020, 75.0, 90.0),
(1, 'Base de Datos I',       2, 2020, 70.0, 88.0),
(1, 'Redes I',               3, 2021, 73.0, 86.0),
(2, 'Programación I',        1, 2020, 88.0, 95.0),
(2, 'Base de Datos I',       2, 2020, 84.0, 92.0),
(2, 'Programación Web',      3, 2021, 87.0, 93.0),
(3, 'Programación I',        1, 2020, 40.0, 52.0),
(3, 'Base de Datos I',       2, 2020, 48.0, 58.0),
(4, 'Análisis Estadístico',  1, 2020, 92.0, 96.0),
(4, 'Machine Learning I',    2, 2020, 89.0, 95.0),
(5, 'Análisis Estadístico',  1, 2020, 65.0, 77.0),
(5, 'Machine Learning I',    2, 2020, 70.0, 79.0),
(7, 'Programación I',        1, 2021, 78.0, 87.0),
(7, 'Base de Datos I',       2, 2021, 74.0, 84.0),
(8, 'Análisis Estadístico',  1, 2021, 85.0, 92.0),
(8, 'Python para Datos',     2, 2021, 80.0, 90.0),
(9, 'Gestión Empresarial',   1, 2021, 38.0, 45.0),
(10,'Programación I',        1, 2021, 91.0, 95.0),
(10,'Base de Datos I',       2, 2021, 87.0, 94.0),
(11,'Redes I',               1, 2021, 72.0, 82.0),
(12,'Análisis Estadístico',  1, 2021, 94.0, 98.0),
(12,'Python para Datos',     2, 2021, 90.0, 97.0);
GO

-- Tabla: Egresados (seguimiento laboral)
IF OBJECT_ID('dbo.Egresados', 'U') IS NOT NULL DROP TABLE dbo.Egresados;
CREATE TABLE dbo.Egresados (
    id_egresado         INT PRIMARY KEY IDENTITY(1,1),
    id_estudiante       INT FOREIGN KEY REFERENCES dbo.Estudiantes(id_estudiante),
    fecha_egreso        DATE NOT NULL,
    empresa_trabajo     VARCHAR(120),
    sector_empresa      VARCHAR(80),
    cargo               VARCHAR(100),
    salario_mensual_bs  DECIMAL(10,2),
    meses_para_empleo   INT,  -- meses que tardó en encontrar empleo
    empleado_area_tic   BIT,
    ciudad_trabajo      VARCHAR(60)
);
GO

INSERT INTO dbo.Egresados (id_estudiante, fecha_egreso, empresa_trabajo, sector_empresa, cargo, salario_mensual_bs, meses_para_empleo, empleado_area_tic, ciudad_trabajo) VALUES
(1, '2024-12-15', 'Entel Bolivia',        'Telecomunicaciones', 'Técnico de Sistemas',    5500.00,  3, 1, 'Tarija'),
(2, '2024-12-15', 'Banco FIE',            'Finanzas',            'Analista de Datos',      7200.00,  1, 1, 'Tarija'),
(4, '2024-06-30', 'Instituto Nacional de Estadística', 'Gobierno', 'Analista BI',          8000.00,  2, 1, 'La Paz'),
(5, '2024-06-30', NULL,                   NULL,                  NULL,                     NULL,     NULL, NULL, NULL);  -- No encontró empleo aún
GO

-- ============================================================
-- ESQUEMA ESTRELLA (Capa Gold) en esquema DW
-- ============================================================

IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'dw')
BEGIN
    EXEC('CREATE SCHEMA dw');
END
GO

-- Dimensión Tiempo
IF OBJECT_ID('dw.DimTiempo', 'U') IS NOT NULL DROP TABLE dw.DimTiempo;
CREATE TABLE dw.DimTiempo (
    id_tiempo   INT PRIMARY KEY,
    año         INT NOT NULL,
    semestre    INT NOT NULL,
    trimestre   INT,
    descripcion VARCHAR(30)
);
GO

INSERT INTO dw.DimTiempo VALUES
(20201, 2020, 1, 1, '1er Semestre 2020'),
(20202, 2020, 2, 2, '2do Semestre 2020'),
(20211, 2021, 1, 1, '1er Semestre 2021'),
(20212, 2021, 2, 2, '2do Semestre 2021'),
(20221, 2022, 1, 1, '1er Semestre 2022'),
(20222, 2022, 2, 2, '2do Semestre 2022'),
(20231, 2023, 1, 1, '1er Semestre 2023'),
(20232, 2023, 2, 2, '2do Semestre 2023'),
(20241, 2024, 1, 1, '1er Semestre 2024'),
(20242, 2024, 2, 2, '2do Semestre 2024');
GO

-- Dimensión Estudiante
IF OBJECT_ID('dw.DimEstudiante', 'U') IS NOT NULL DROP TABLE dw.DimEstudiante;
CREATE TABLE dw.DimEstudiante (
    id_dim_estudiante INT PRIMARY KEY IDENTITY(1,1),
    id_estudiante_src INT,
    codigo_est      VARCHAR(20),
    nombre_completo VARCHAR(160),
    genero          CHAR(1),
    ciudad_origen   VARCHAR(60),
    grupo_edad      VARCHAR(30)  -- '18-20', '21-23', '24+'
);
GO

-- Dimensión Carrera
IF OBJECT_ID('dw.DimCarrera', 'U') IS NOT NULL DROP TABLE dw.DimCarrera;
CREATE TABLE dw.DimCarrera (
    id_dim_carrera  INT PRIMARY KEY IDENTITY(1,1),
    id_carrera_src  INT,
    nombre_carrera  VARCHAR(100),
    area_conocimiento VARCHAR(80),
    es_tic          BIT
);
GO

-- Dimensión Empresa
IF OBJECT_ID('dw.DimEmpresa', 'U') IS NOT NULL DROP TABLE dw.DimEmpresa;
CREATE TABLE dw.DimEmpresa (
    id_dim_empresa  INT PRIMARY KEY IDENTITY(1,1),
    nombre_empresa  VARCHAR(120),
    sector          VARCHAR(80),
    ciudad          VARCHAR(60),
    es_sector_tic   BIT
);
GO

-- TABLA DE HECHOS: Hecho Empleabilidad
IF OBJECT_ID('dw.HechoEmpleabilidad', 'U') IS NOT NULL DROP TABLE dw.HechoEmpleabilidad;
CREATE TABLE dw.HechoEmpleabilidad (
    id_hecho            INT PRIMARY KEY IDENTITY(1,1),
    id_tiempo           INT FOREIGN KEY REFERENCES dw.DimTiempo(id_tiempo),
    id_dim_estudiante   INT FOREIGN KEY REFERENCES dw.DimEstudiante(id_dim_estudiante),
    id_dim_carrera      INT FOREIGN KEY REFERENCES dw.DimCarrera(id_dim_carrera),
    id_dim_empresa      INT,
    -- Métricas
    empleado            BIT,
    empleado_area_tic   BIT,
    meses_para_empleo   INT,
    salario_mensual_bs  DECIMAL(10,2),
    promedio_academico  DECIMAL(4,2),
    asistencia_pct      DECIMAL(5,2)
);
GO

-- TABLA DE HECHOS: Hecho Deserción
IF OBJECT_ID('dw.HechoDesercion', 'U') IS NOT NULL DROP TABLE dw.HechoDesercion;
CREATE TABLE dw.HechoDesercion (
    id_hecho            INT PRIMARY KEY IDENTITY(1,1),
    id_tiempo           INT FOREIGN KEY REFERENCES dw.DimTiempo(id_tiempo),
    id_dim_estudiante   INT FOREIGN KEY REFERENCES dw.DimEstudiante(id_dim_estudiante),
    id_dim_carrera      INT FOREIGN KEY REFERENCES dw.DimCarrera(id_dim_carrera),
    -- Métricas
    deserto             BIT,
    semestre_desercion  INT,
    promedio_al_desertar DECIMAL(4,2),
    asistencia_al_desertar DECIMAL(5,2)
);
GO

PRINT '✅ Base de datos InstitucionEducativa creada exitosamente.';
PRINT '✅ Tablas operacionales: Carreras, Estudiantes, Calificaciones, Egresados';
PRINT '✅ Esquema estrella DW: DimTiempo, DimEstudiante, DimCarrera, DimEmpresa';
PRINT '✅ Tablas de hechos: HechoEmpleabilidad, HechoDesercion';
GO
