# ElMagistrado — Sistema de Generación Automática de Informes Jurídicos con IA-NLP

Sistema completo desarrollado en **Python + FastAPI + PostgreSQL + Qwen3-1.7B (local) + docxtpl/Jinja2** para la **generación automática de informes jurídicos y notariales en formato Word (`.docx`)**, diseñado para un entorno real de gestión legal en la región **Puno y San Román (Juliaca), Perú**.

---

## Información Académica

| Campo | Detalle |
|---|---|
| **Universidad** | Universidad Nacional del Altiplano (UNA PUNO) |
| **Facultad** | Facultad de Ingeniería Mecánica Eléctrica, Electrónica y Sistemas (FIMEES) |
| **Escuela Profesional** | Ingeniería de Sistemas |
| **Asignatura** | Aprendizaje Profundo (Semestre 2026–II) |
| **Docente** | Ing. Ticona Humpiri, Alfredo Pablo |
| **Alcance** | Sistema completo (Entregable 1 + Entregable 2 con Qwen3-1.7B, frontend y pruebas `pytest`) |

### Integrantes del Equipo

1. Ccapa Mamani, Franklyn Antony
2. Choquepata Puma, Renso Erik
3. Mamani Panca, Roger Golber
4. Mamani Zapana, Edward

---

## Arquitectura del Sistema

```text
[Interfaz Web / Swagger UI]
          |  POST /api/informes/{codigo}/generar-ia  o  GET /api/informes/{codigo}/generar
          v
+------------------------------------------------------------------------------+
|  Módulo 4: API REST (FastAPI)                                                |
+-----+--------------------+----------------------+--------------------+-------+
      |                    |                      |                    |
      v                    v                      v                    v
+-------------+   +-----------------+   +-------------------+   +------------------+
| Módulo 1    |   | Módulo 2        |   | Módulo 5 (IA)     |   | Módulo 3         |
| PostgreSQL  |-> | Lector .txt     |-> | Qwen3-1.7B local  |-> | docxtpl + Jinja2 |
| Encabezado  |   | UTF-8 + errores |   | 2 prompts + QA    |   | 5 plantillas     |
+-------------+   +-----------------+   +-------------------+   +------------------+
```

### Estructura del Repositorio

```text
ElMagistrado/
├── modulo_1_base_datos/              # Modelo relacional 3FN en PostgreSQL y consultas SQL
│   ├── 01_schema.sql
│   ├── 02_seed.sql
│   ├── connection.py
│   └── queries.py
│
├── modulo_2_lectura_txt/             # Lectura validada de archivos .txt y manejo de errores
│   ├── textos/
│   ├── exceptions.py
│   └── reader.py
│
├── modulo_3_plantilla_docx/          # 5 plantillas Word por especialidad y generador docxtpl
│   ├── templates/
│   │   ├── 01_notarial.docx
│   │   ├── 02_civil.docx
│   │   ├── 03_familia.docx
│   │   ├── 04_penal_fiscal.docx
│   │   └── 05_administrativo_laboral.docx
│   ├── salida/                       # 5 informes .docx completos generados con Qwen3-1.7B
│   └── generator.py
│
├── modulo_4_api/                     # Capa HTTP en FastAPI y esquemas Pydantic
│   ├── schemas.py
│   └── routes.py
│
├── modulo_5_ia/                      # Integración local de Qwen3-1.7B (Ollama)
│   ├── prompts.py                    # 2 prompts independientes (Conclusiones y Recomendaciones)
│   ├── quality.py                    # Limpieza (<think>, formato), idioma español y longitud máxima
│   └── llm_service.py                # Cliente local con reintento automático y control de errores
│
├── interfaz_web/                     # Frontend estilo despacho jurídico (HTML, CSS, JS)
│   ├── index.html                    # Estado de BD + IA, indicador de progreso, vista previa y descarga
│   ├── styles.css
│   └── app.js
│
├── tests/                            # Pruebas automatizadas con pytest
│   ├── test_modulo_2_txt.py
│   ├── test_modulo_5_ia.py
│   └── test_modulo_3_y_4.py
│
├── docs/                             # Informes técnicos en PDF
├── config.py
├── main.py
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Instalación y Ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/Renso-Choquepata/elmagistrado.git
cd elmagistrado
```

### 2. Configurar PostgreSQL local

1. Crear la base de datos `elmagistrado` en **pgAdmin 4** (o `psql`).
2. Ejecutar en orden:
   - `modulo_1_base_datos/01_schema.sql`
   - `modulo_1_base_datos/02_seed.sql`

### 3. Preparar el modelo local `Qwen/Qwen3-1.7B` con Ollama

Instalar Ollama y descargar el modelo local:

```powershell
ollama pull qwen3:1.7b
```

### 4. Configurar variables de entorno

Copiar `.env.example` a `.env` y ajustar la contraseña de PostgreSQL:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=elmagistrado
DB_USER=postgres
DB_PASSWORD=tu_contrasena
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen3:1.7b
OLLAMA_TIMEOUT=120
OLLAMA_MAX_REINTENTOS=2
```

### 5. Instalar dependencias y arrancar el servidor

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Accesos en el navegador:
- **Interfaz Web (Despacho Jurídico):** `http://127.0.0.1:8000/`
- **Documentación Interactiva (Swagger UI):** `http://127.0.0.1:8000/docs`

### Uso del despacho

- En **Expedientes**, pulsa `/` para buscar por nombre, código, número de expediente, especialidad, abogado o sede. Puedes combinar términos y filtrar por estado. El botón junto al buscador permite filtrar por sede, especialidad y ordenar los resultados.
- En la ficha, **Antecedentes** muestra el texto de origen. **Vista previa** permite leer el Word guardado o el borrador de la plantilla sin invocar la IA. El visor adapta el texto y las tablas a la pantalla. Para consultar la paginación y el formato de impresión, descarga el Word.
- En **Plantillas** puedes consultar las especialidades y abrir sus expedientes. Para probar otro formato en el expediente actual, usa el selector de plantilla en la ficha. El cambio solo se aplica a la generación actual. Cada plantilla incluye un marco normativo propio que debes verificar.
- **Generar con IA** guarda un Word por código. La interfaz pide confirmación para reemplazar el documento existente. **Documentos** reúne los informes guardados. Revisa las conclusiones y recomendaciones antes de usar el archivo.

### 6. Ejecutar pruebas automatizadas

```powershell
pytest -v
```

---

## Endpoints de la API

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/` | Interfaz web con estado en vivo, indicador de progreso, vista previa IA y descarga |
| `GET` | `/docs` | Documentación interactiva OpenAPI (Swagger UI) |
| `GET` | `/api/salud` | Verifica conectividad con PostgreSQL y disponibilidad de `qwen3:1.7b` en Ollama |
| `GET` | `/api/informes` | Lista los informes, su número de expediente y si existe un Word guardado |
| `GET` | `/api/plantillas` | Catálogo de especialidades y plantillas disponibles |
| `GET` | `/api/informes/{codigo}/antecedentes` | Párrafos del archivo de texto validado |
| `GET` | `/api/informes/{codigo}/vista` | Párrafos y tablas del Word guardado. Con `?plantilla=01_notarial.docx` prepara un borrador en memoria |
| `GET` | `/api/informes/{codigo}` | Devuelve el encabezado completo del informe en JSON |
| `POST` | `/api/informes/{codigo}/generar-ia` | Ejecuta el flujo completo con Qwen3-1.7B, guarda el `.docx` y devuelve vista previa JSON. Admite `?plantilla=` con un archivo del catálogo |
| `GET` | `/api/informes/{codigo}/descargar` | Descarga el `.docx` previamente generado |
| `GET` | `/api/informes/{codigo}/generar` | Ejecuta el flujo completo con Qwen3-1.7B y devuelve directamente el archivo `.docx` |

---

## Casos de Prueba

- **Exitosos (HTTP `200`, 5 especialidades):** `INF-2026-001` (Notarial), `INF-2026-002` (Civil), `INF-2026-003` (Familia), `INF-2026-004` (Penal y Fiscal), `INF-2026-005` (Administrativo y Laboral).
- **Errores controlados:** `INF-9999-999` (`404` BD), `INF-2026-006` (`404` archivo `.txt` faltante), `INF-2026-007` (`422` archivo vacío), `INF-2026-008` (`422` codificación inválida), `../secreto` (`400` formato inválido), Ollama inactivo (`502` error del modelo).
