"""Modulo 2: Excepciones personalizadas para la lectura de archivos .txt."""


class ErrorLecturaTexto(Exception):
    """Clase base para errores al leer el cuerpo de un informe."""


class CodigoInformeInvalidoError(ErrorLecturaTexto):
    """Se lanza cuando el codigo del informe tiene un formato no permitido."""


class ArchivoNoEncontradoError(ErrorLecturaTexto):
    """Se lanza cuando no existe el archivo <codigo>.txt en la carpeta de textos."""


class ArchivoVacioError(ErrorLecturaTexto):
    """Se lanza cuando el archivo .txt existe pero no contiene texto util."""


class CodificacionInvalidaError(ErrorLecturaTexto):
    """Se lanza cuando el archivo .txt no esta codificado en UTF-8 valido."""
