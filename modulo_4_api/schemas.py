"""Modulo 4: Esquemas Pydantic para las respuestas de la API."""

from pydantic import BaseModel


class EstadoSalud(BaseModel):
    estado: str
    postgresql: str
    ollama: str
    modelo_ia: str


class InformeResumen(BaseModel):
    expediente: str
    generado: bool
    codigo: str
    titulo: str
    fecha_emision: str
    estado: str
    area: str
    plantilla: str
    sede: str
    solicitante: str
    responsable: str


class InformeEncabezado(BaseModel):
    codigo: str
    titulo: str
    fecha_emision: str
    expediente: str
    objeto: str
    estado: str
    area: str
    plantilla: str
    sede: str
    provincia: str
    entidad: str
    solicitante: str
    solicitante_dni: str
    solicitante_domicilio: str
    domicilio_procesal: str
    casilla_sinoe: str
    responsable: str
    responsable_cargo: str
    registro_icap: str


class ResultadoGeneracionIA(BaseModel):
    codigo: str
    titulo: str
    area: str
    plantilla: str
    modelo_ia: str
    tiempo_segundos: float
    cuerpo_parrafos: list[str]
    conclusiones: list[str]
    recomendaciones: list[str]
    url_descarga: str


class Plantilla(BaseModel):
    area: str
    descripcion: str
    plantilla: str


class VistaDocumento(BaseModel):
    # Cada bloque es un párrafo o una tabla, en el orden del archivo Word.
    bloques: list[str | list[list[str]]]


class LoginRequest(BaseModel):
    usuario: str
    password: str


class LoginResponse(BaseModel):
    autenticado: bool
    usuario: str
    nombre: str
    cargo: str


class Sede(BaseModel):
    id: int
    nombre: str
    provincia: str
    entidad: str


class Responsable(BaseModel):
    id: int
    nombres: str
    cargo: str
    registro_icap: str
    correo: str


class CatalogosResponse(BaseModel):
    plantillas: list[Plantilla]
    sedes: list[Sede]
    responsables: list[Responsable]
    siguiente_codigo: str


class NuevoInformeRequest(BaseModel):
    codigo: str = ""
    area: str = ""
    plantilla: str = ""
    titulo: str
    fecha_emision: str = ""
    expediente: str = ""
    objeto: str
    sede: str = "Puno"
    solicitante: str
    solicitante_dni: str
    solicitante_domicilio: str
    domicilio_procesal: str = ""
    casilla_sinoe: str = ""
    responsable: str = ""
    antecedentes: str


class ImportarCSVRequest(BaseModel):
    contenido_csv: str
    nombre_archivo: str = "casos.csv"


class ErrorFilaCSV(BaseModel):
    fila: int
    codigo: str = ""
    motivo: str


class ResultadoImportacionCSV(BaseModel):
    total_filas: int
    creados: int
    codigos: list[str]
    errores: list[ErrorFilaCSV]
