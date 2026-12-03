# ElMagistrado — Sistema de Generación Automática de Informes Jurídicos

Sistema backend y panel web desarrollados para la **generación automática de informes jurídicos y notariales en formato Word (`.docx`)**, diseñado para un entorno real de gestión legal en la región **Puno y San Román (Juliaca), Perú**.

---

## Información Académica

| Campo | Detalle |
|---|---|
| **Universidad** | Universidad Nacional del Altiplano (UNA PUNO) |
| **Facultad** | Facultad de Ingeniería Mecánica Eléctrica, Electrónica y Sistemas (FIMEES) |
| **Escuela Profesional** | Ingeniería de Sistemas |
| **Asignatura** | Aprendizaje Profundo (Semestre 2026–II) |
| **Docente** | Ing. Ticona Humpiri, Alfredo Pablo |
| **Alcance** | Entregable 1 — Flujo completo hasta la generación y descarga de documentos `.docx` |

### Integrantes del Equipo

1. Ccapa Mamani, Franklyn Antony
2. Choquepata Puma, Renso Erik
3. Mamani Panca, Roger Golber
4. Mamani Zapana, Edward

---

## Arquitectura del Sistema

El sistema sigue una **arquitectura modular** alineada con las etapas del flujo documental:

```text
[Cliente Web / Swagger]
          |  GET /api/informes/{codigo}/generar
          v
+-------------------------------------------------------------+
|  Módulo 4: API REST (FastAPI)                               |
+------+----------------------+-----------------------+-------+
       |                      |                       |
       v                      v                       v
+---------------+    +-------------------+    +-----------------------+
| Módulo 1      |    | Módulo 2          |    | Módulo 3              |
| PostgreSQL    | -> | Lector .txt       | -> | docxtpl + Jinja2      |
| Encabezado +  |    | UTF-8 estricto +  |    | 5 plantillas por área |
| plantilla     |    | control errores   |    | salida .docx          |
+---------------+    +-------------------+    +-----------------------+
```

### Estructura del Repositorio

```text
ElMagistrado/
├── modulo_1_base_datos/              # Modelo relacional 3FN en PostgreSQL y consultas SQL
│   ├── 01_schema.sql                 # Creación de tablas (areas, sedes, solicitantes, responsables, informes)
│   ├── 02_seed.sql                   # Datos de prueba: 5 casos completos + 3 casos de control de errores
│   ├── connection.py                 # Gestión de conexión local mediante psycopg 3
│   └── queries.py                    # Consultas SQL parametrizadas con INNER JOIN
│
├── modulo_2_lectura_txt/             # Lectura validada de archivos .txt y manejo de errores
│   ├── textos/                       # Archivos de cuerpo por código (INF-2026-001.txt, ...)
│   ├── exceptions.py                 # Excepciones personalizadas (inexistente, vacío, encoding, formato)
│   └── reader.py                     # Validación de código, lectura UTF-8 y limpieza de párrafos
│
├── modulo_3_plantilla_docx/          # Motor documental docxtpl/Jinja2 y plantillas Word
│   ├── templates/                    # 5 plantillas diferenciadas por especialidad jurídica
│   │   ├── 01_notarial.docx
│   │   ├── 02_civil.docx
│   │   ├── 03_familia.docx
│   │   ├── 04_penal_fiscal.docx
│   │   └── 05_administrativo_laboral.docx
│   ├── salida/                       # 5 informes .docx generados como evidencia
│   └── generator.py                  # Selección dinámica de plantilla y renderizado Jinja2
│
├── modulo_4_api/                     # Capa HTTP en FastAPI
│   ├── schemas.py                    # Modelos de respuesta validados con Pydantic
│   └── routes.py                     # Endpoints REST y mapeo de excepciones a códigos HTTP
│
├── interfaz_web/                     # Interfaz web estilo despacho jurídico (HTML, CSS, JS)
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── docs/                             # Documentación técnica entregable
│   └── Informe_Tecnico_Entregable1_ElMagistrado.pdf
│
├── config.py                         # Configuración central y lectura de .env
├── main.py                           # Punto de entrada de FastAPI (interfaz en / y Swagger en /docs)
├── requirements.txt                  # Dependencias Python
├── .env.example                      # Plantilla de variables de entorno
└── .gitignore                        # Exclusión de credenciales, entornos virtuales y temporales
```

---

## Stack Tecnológico

| Capa | Tecnología | Uso principal |
|---|---|---|
| Base de datos | PostgreSQL (local) + `psycopg[binary]` | Persistencia relacional normalizada del encabezado de expedientes |
| Backend API | Python 3.10+ · FastAPI · Uvicorn | Orquestación de módulos, validación Pydantic y descarga binaria |
| Documentos Word | `docxtpl` · Jinja2 · `python-docx` | Renderizado dinámico sobre plantillas `.docx` con formato judicial peruano |
| Interfaz de prueba | HTML5 · CSS3 · JavaScript · Swagger UI | Panel web de despacho jurídico en `/` y consola OpenAPI en `/docs` |

---

## Instalación y Ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/Renso-Choquepata/elmagistrado.git
cd elmagistrado
```

### 2. Configurar la base de datos en PostgreSQL local

1. Abrir **pgAdmin 4** (o `psql`) y crear una base de datos llamada `elmagistrado`.
2. Ejecutar los scripts SQL en orden dentro de `elmagistrado`:
   - `modulo_1_base_datos/01_schema.sql`
   - `modulo_1_base_datos/02_seed.sql`

### 3. Configurar variables de entorno

Copiar `.env.example` a `.env` y completar la contraseña local de PostgreSQL:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=elmagistrado
DB_USER=postgres
DB_PASSWORD=tu_contrasena
```

### 4. Crear entorno virtual e instalar dependencias

En Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 5. Iniciar el servidor

```powershell
uvicorn main:app --reload
```

Accesos disponibles en el navegador:
- **Interfaz Web (Despacho Jurídico):** `http://127.0.0.1:8000/`
- **Documentación Interactiva (Swagger UI):** `http://127.0.0.1:8000/docs`

---

## Endpoints de la API

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/` | Interfaz web principal para consultar expedientes y descargar informes `.docx` |
| `GET` | `/docs` | Documentación interactiva OpenAPI (Swagger UI) |
| `GET` | `/api/salud` | Verifica el estado del servidor FastAPI y la conexión a PostgreSQL |
| `GET` | `/api/informes` | Lista todos los informes registrados junto con su especialidad y plantilla |
| `GET` | `/api/informes/{codigo}` | Devuelve el encabezado completo del informe en formato JSON |
| `GET` | `/api/informes/{codigo}/generar` | Genera y descarga el documento `.docx` aplicando la plantilla del área |

---

## Plantillas por Especialidad y Casos de Prueba

### Casos exitosos (generación de `.docx` — HTTP `200`)

| Código | Especialidad | Sede | Plantilla aplicada |
|---|---|---|---|
| `INF-2026-001` | Notarial | Puno | `01_notarial.docx` |
| `INF-2026-002` | Civil | Juliaca | `02_civil.docx` |
| `INF-2026-003` | Familia | Azángaro | `03_familia.docx` |
| `INF-2026-004` | Penal y Fiscal | Puno | `04_penal_fiscal.docx` |
| `INF-2026-005` | Administrativo y Laboral | Azángaro | `05_administrativo_laboral.docx` |

### Casos de control de errores

| Código de prueba | Código HTTP | Validación demostrada |
|---|---|---|
| `INF-9999-999` | `404` | Código de informe inexistente en PostgreSQL |
| `INF-2026-006` | `404` | Registro existente en BD pero archivo `INF-2026-006.txt` inexistente |
| `INF-2026-007` | `422` | Archivo `INF-2026-007.txt` vacío |
| `INF-2026-008` | `422` | Archivo `INF-2026-008.txt` con codificación inválida (no UTF-8) |
| `../secreto` | `400` | Código con formato no permitido (protección contra *path traversal*) |

---

## Evidencias Incluidas

- **Scripts SQL:** `modulo_1_base_datos/01_schema.sql` y `modulo_1_base_datos/02_seed.sql`.
- **Cinco plantillas Word con marcadores Jinja2:** `modulo_3_plantilla_docx/templates/`.
- **Cinco informes `.docx` de muestra generados:** `modulo_3_plantilla_docx/salida/`.
- **Informe técnico en PDF (5 páginas):** `docs/Informe_Tecnico_Entregable1_ElMagistrado.pdf`.
