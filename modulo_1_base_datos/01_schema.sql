-- =============================================================================
-- Modulo 1: Esquema de Base de Datos - ElMagistrado (Entorno Juridico Puno)
-- Motor: PostgreSQL
-- =============================================================================

CREATE TABLE IF NOT EXISTS areas (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE,
    descripcion VARCHAR(200) NOT NULL,
    plantilla VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS sedes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE,
    provincia VARCHAR(80) NOT NULL,
    entidad VARCHAR(180) NOT NULL
);

CREATE TABLE IF NOT EXISTS solicitantes (
    id SERIAL PRIMARY KEY,
    nombres VARCHAR(150) NOT NULL,
    dni CHAR(8) NOT NULL UNIQUE,
    domicilio VARCHAR(200) NOT NULL,
    domicilio_procesal VARCHAR(200),
    casilla_sinoe VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS responsables (
    id SERIAL PRIMARY KEY,
    nombres VARCHAR(150) NOT NULL,
    cargo VARCHAR(120) NOT NULL,
    registro_icap VARCHAR(40) NOT NULL UNIQUE,
    correo VARCHAR(120)
);

CREATE TABLE IF NOT EXISTS informes (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    titulo VARCHAR(200) NOT NULL,
    fecha_emision DATE NOT NULL,
    expediente VARCHAR(80) NOT NULL DEFAULT 'Por asignar',
    objeto VARCHAR(250) NOT NULL,
    estado VARCHAR(30) NOT NULL DEFAULT 'REGISTRADO',
    area_id INTEGER NOT NULL REFERENCES areas(id),
    sede_id INTEGER NOT NULL REFERENCES sedes(id),
    solicitante_id INTEGER NOT NULL REFERENCES solicitantes(id),
    responsable_id INTEGER NOT NULL REFERENCES responsables(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_informes_codigo ON informes(codigo);
