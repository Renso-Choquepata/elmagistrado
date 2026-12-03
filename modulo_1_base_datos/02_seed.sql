-- =============================================================================
-- Modulo 1: Datos de Prueba - ElMagistrado (Entorno Juridico Puno / Juliaca)
-- 5 areas (cada una con su plantilla .docx) + 5 informes completos + 3 de error
-- =============================================================================

INSERT INTO areas (nombre, descripcion, plantilla) VALUES
    ('Notarial', 'Minutas, poderes, compraventas y asuntos no contenciosos notariales', '01_notarial.docx'),
    ('Civil', 'Procesos civiles patrimoniales, desalojos, obligaciones y sucesiones', '02_civil.docx'),
    ('Familia', 'Procesos de alimentos, divorcio, tenencia y union de hecho', '03_familia.docx'),
    ('Penal y Fiscal', 'Escritos ante el Ministerio Publico y juzgados penales', '04_penal_fiscal.docx'),
    ('Administrativo y Laboral', 'Procedimientos bajo Ley 27444 y demandas laborales', '05_administrativo_laboral.docx')
ON CONFLICT (nombre) DO UPDATE SET
    descripcion = EXCLUDED.descripcion,
    plantilla = EXCLUDED.plantilla;

INSERT INTO sedes (nombre, provincia, entidad) VALUES
    ('Puno', 'Puno', 'Corte Superior de Justicia de Puno / Notaria Publica de Puno'),
    ('Juliaca', 'San Roman', 'Sede Judicial de San Roman - Juliaca / SUNARP Zona XIII'),
    ('Ilave', 'El Collao', 'Juzgado Mixto de El Collao - Ilave'),
    ('Azangaro', 'Azangaro', 'Juzgado de Paz Letrado y Mixto de Azangaro'),
    ('Yunguyo', 'Yunguyo', 'Juzgado Mixto de Yunguyo')
ON CONFLICT (nombre) DO NOTHING;

INSERT INTO solicitantes (nombres, dni, domicilio, domicilio_procesal, casilla_sinoe) VALUES
    ('Carmen Rosa Ccopa Choque', '43814113', 'Jr. Cajamarca N.° 926, Puno', 'Jr. Puno N.° 410, Puno', '11420'),
    ('Ana Lucia Chambi Ticona', '41484329', 'Jr. Union N.° 195, Juliaca', 'Jr. 9 de Octubre N.° 670, Juliaca', '56242'),
    ('Juan Carlos Ccopa Flores', '42531658', 'Jr. Lima N.° 885, Azangaro', 'Jr. Vilcapaza N.° 258, Azangaro', '64112'),
    ('Erika Arias Huanca', '70490572', 'Jr. Lima N.° 745, Cercado, Puno', 'Jr. Puno N.° 685, Barrio Laykakota, Puno', '56445'),
    ('Luis Fernando Ticona Paredes', '72870469', 'Jr. Vilcapaza N.° 565, Azangaro', 'Jr. Lima N.° 412, Azangaro', '70811'),
    ('Carlos Alberto Pari Llanos', '46539739', 'Jr. Puno N.° 739, Barrio Laykakota, Puno', 'Jr. Lima N.° 320, Puno', '31045'),
    ('Veronica Coaquira Yucra', '43585354', 'Av. La Torre N.° 143, Barrio Miraflores, Puno', 'Av. El Sol N.° 353, Puno', '26230'),
    ('Edgar Suca Yucra', '02368908', 'Jr. Grau N.° 176, Yunguyo', 'Jr. Buenos Aires N.° 859, Yunguyo', '60534')
ON CONFLICT (dni) DO NOTHING;

INSERT INTO responsables (nombres, cargo, registro_icap, correo) VALUES
    ('Abog. Maribel Quispe Condori', 'Abogada Especialista en Derecho Notarial', 'Reg. ICAP N.° 0104', 'mquispe@elmagistrado.pe'),
    ('Abog. Roberto Mamani Apaza', 'Abogado Especialista en Derecho Civil', 'Reg. ICAP N.° 0218', 'rmamani@elmagistrado.pe'),
    ('Abog. Lucia Paredes Ticona', 'Abogada Especialista en Derecho de Familia', 'Reg. ICAP N.° 0312', 'lparedes@elmagistrado.pe'),
    ('Abog. Edwin Yucra Flores', 'Abogado Especialista en Derecho Penal y Procesal', 'Reg. ICAP N.° 0405', 'eyucra@elmagistrado.pe'),
    ('Abog. Sonia Vilca Mendoza', 'Abogada Especialista en Derecho Administrativo y Laboral', 'Reg. ICAP N.° 0519', 'svilca@elmagistrado.pe')
ON CONFLICT (registro_icap) DO NOTHING;

-- 5 informes completos (uno por cada area y plantilla .docx)
INSERT INTO informes (codigo, titulo, fecha_emision, expediente, objeto, estado, area_id, sede_id, solicitante_id, responsable_id) VALUES
(
    'INF-2026-001',
    'Informe Juridico sobre Otorgamiento de Poder Especial Notarial',
    '2026-04-10',
    'NOT-2026-00112',
    'Otorgamiento de poder judicial amplio con facultades especiales a favor de Beatriz Vilca Huanca',
    'LISTO',
    (SELECT id FROM areas WHERE nombre = 'Notarial'),
    (SELECT id FROM sedes WHERE nombre = 'Puno'),
    (SELECT id FROM solicitantes WHERE dni = '43814113'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0104')
),
(
    'INF-2026-002',
    'Informe Procesal de Demanda de Desalojo por Ocupacion Precaria',
    '2026-04-12',
    '00418-2026-0-2111-JR-CI-01',
    'Restitucion de inmueble ubicado en Jr. Moquegua N.° 375, Cercado, Juliaca',
    'LISTO',
    (SELECT id FROM areas WHERE nombre = 'Civil'),
    (SELECT id FROM sedes WHERE nombre = 'Juliaca'),
    (SELECT id FROM solicitantes WHERE dni = '41484329'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0218')
),
(
    'INF-2026-003',
    'Informe Juridico de Demanda de Pension de Alimentos',
    '2026-04-14',
    '00195-2026-0-2102-JP-FC-01',
    'Fijacion de pension alimenticia mensual de S/ 1,100.00 a favor de menor hijo de 13 anos',
    'LISTO',
    (SELECT id FROM areas WHERE nombre = 'Familia'),
    (SELECT id FROM sedes WHERE nombre = 'Azangaro'),
    (SELECT id FROM solicitantes WHERE dni = '42531658'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0312')
),
(
    'INF-2026-004',
    'Informe Fiscal de Denuncia Penal por Estafa y Apropiacion Ilicita',
    '2026-04-16',
    'CF-2706014501-2026-342-0',
    'Formulacion de denuncia penal ante la Fiscalia Provincial Penal Corporativa de Puno',
    'LISTO',
    (SELECT id FROM areas WHERE nombre = 'Penal y Fiscal'),
    (SELECT id FROM sedes WHERE nombre = 'Puno'),
    (SELECT id FROM solicitantes WHERE dni = '70490572'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0405')
),
(
    'INF-2026-005',
    'Informe Administrativo de Solicitud General bajo TUO Ley N.° 27444',
    '2026-04-18',
    'ADM-2026-00874',
    'Solicitud administrativa de regularizacion de constancia y reconocimiento de derechos laborales',
    'LISTO',
    (SELECT id FROM areas WHERE nombre = 'Administrativo y Laboral'),
    (SELECT id FROM sedes WHERE nombre = 'Azangaro'),
    (SELECT id FROM solicitantes WHERE dni = '72870469'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0519')
),
-- 3 informes registrados en BD para demostrar manejo de errores del Modulo 2
(
    'INF-2026-006',
    'Informe de Sucesion Intestada Notarial (Prueba: TXT inexistente)',
    '2026-04-19',
    'NOT-2026-00205',
    'Declaratoria de herederos abintestato en la ciudad de Puno',
    'PENDIENTE_TXT',
    (SELECT id FROM areas WHERE nombre = 'Notarial'),
    (SELECT id FROM sedes WHERE nombre = 'Puno'),
    (SELECT id FROM solicitantes WHERE dni = '46539739'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0104')
),
(
    'INF-2026-007',
    'Informe de Obligacion de Dar Suma de Dinero (Prueba: TXT vacio)',
    '2026-04-20',
    '00612-2026-0-2101-JR-CI-03',
    'Exigencia de pago de S/ 18,000.00 respaldado en contrato de mutuo',
    'OBSERVADO',
    (SELECT id FROM areas WHERE nombre = 'Civil'),
    (SELECT id FROM sedes WHERE nombre = 'Puno'),
    (SELECT id FROM solicitantes WHERE dni = '43585354'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0218')
),
(
    'INF-2026-008',
    'Informe de Reconocimiento de Union de Hecho (Prueba: TXT codificacion invalida)',
    '2026-04-21',
    '00088-2026-0-2113-JM-FC-01',
    'Reconocimiento judicial de convivencia publica y continua por 12 anos',
    'OBSERVADO',
    (SELECT id FROM areas WHERE nombre = 'Familia'),
    (SELECT id FROM sedes WHERE nombre = 'Yunguyo'),
    (SELECT id FROM solicitantes WHERE dni = '02368908'),
    (SELECT id FROM responsables WHERE registro_icap = 'Reg. ICAP N.° 0312')
)
ON CONFLICT (codigo) DO NOTHING;
