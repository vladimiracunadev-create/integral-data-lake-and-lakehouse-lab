"""Fuente de verdad del material didáctico de los 23 casos.

De este módulo se generan, sin editar nada a mano:
  - advanced_docs/cases/NN/ficha-tecnica.md   (build_fichas.py)
  - materiales/ppt/NN-<slug>.pptx             (build_ppt.py)
  - materiales/pdf/NN-<slug>.pdf              (build_pdf.py)
  - materiales/simulaciones/NN-<slug>.html    (build_simulacion.py)

Reglas (ver AGENTS.md): no se declara real un servicio simulado, no se
inventan garantías y toda cifra proviene de una ejecución verificada.
"""
from dataclasses import dataclass, field


# Paleta común a los esquemas SVG del repositorio.
PALETA = {
    "fondo": "F8FAFC", "tinta": "152B40", "suave": "52687F", "linea": "D7E0EA",
    "origen": "375C99", "raw": "7A8CA0", "bronze": "9C552A", "silver": "52687F",
    "gold": "916810", "consumo": "176B63", "alerta": "9C3434",
    "origen_f": "EAF0FC", "raw_f": "EDF1F5", "bronze_f": "FAEEE2",
    "silver_f": "E9EDF2", "gold_f": "FFF3CE", "consumo_f": "E4F4F0",
    "alerta_f": "FDECEC", "banda_f": "E4EAF0",
}


@dataclass
class Caso:
    num: str
    slug: str
    titulo: str
    familia: str
    resumen: str
    contenido: list            # qué se aprende
    implementacion: list       # (paso, detalle)
    software: list             # (tecnología, para qué sirve aquí)
    hardware: str
    produccion: list           # (tecnología real, cuándo se elige)
    puesta_en_marcha: list     # (titular, comando o acción, comentario)
    problemas: list            # (problema, por qué ocurre, cómo se mitiga)
    nuevas: list               # (tecnología emergente, qué aporta, madurez)
    nube: dict                 # servicios por proveedor, pasos y cuidados
    demo: dict                 # comando y resultado esperado
    sim: dict                  # datos de la simulación interactiva
    simulado: str = ""         # qué queda simulado en este caso
    codigo: str = "advanced_lab/lab.py"

    @property
    def ident(self):
        return f"{self.num}-{self.slug}"

    @property
    def nombre(self):
        return f"Caso {self.num} — {self.titulo}"


CASOS: list = []


def caso(**kw):
    CASOS.append(Caso(**kw))


caso(
    num="01", slug="csv", titulo="Archivo CSV", familia="Adquisición",
    codigo="lake_lab/pipeline.py",
    resumen="Recaudación exporta un archivo delimitado con los pagos del día. Es el caso "
            "más común y el que enseña el recorrido completo con menos ruido: un archivo "
            "entra, se conserva íntegro, se interpreta, se valida y se agrega.",
    contenido=[
        "Por qué la extensión de un archivo orienta pero no garantiza su contenido.",
        "Qué es un contrato de datos y en qué se diferencia de un esquema.",
        "Cómo se demuestra que lo almacenado es exactamente lo recibido (SHA-256).",
        "Qué hacer con un duplicado y con un monto inválido: apartar, no descartar.",
        "Por qué Bronze guarda el número de fila y la ruta del archivo de origen.",
    ],
    implementacion=[
        ("Captura", "Se leen los bytes del archivo tal cual, sin decodificar, y se calcula su SHA-256."),
        ("Aterrizaje Raw", "Se copia a `raw/csv/sha256=<hash>/fare_payments.csv`: el hash en la ruta hace la captura autodescriptiva e idempotente."),
        ("Bronze", "El parser `csv.DictReader` produce un registro por fila; cada uno se escribe en JSONL con origen, ruta y número de fila."),
        ("Silver", "Se valida `payment_id` no vacío, `paid_at` como timestamp UTC y `amount_clp` entero positivo; lo válido va a Parquet con el contrato PyArrow."),
        ("Cuarentena", "Las filas que fallan se escriben con su motivo en `quarantine/csv/records.jsonl`; el duplicado se detecta por clave lógica `payment_id`."),
        ("Gold", "SQL agrega por día y ruta; se reconcilia el monto total contra la suma de las filas aceptadas."),
    ],
    software=[
        ("Módulo `csv` de Python", "Interpretar el delimitado respetando comillas y separadores."),
        ("`hashlib` (SHA-256)", "Huella de contenido para probar integridad y evitar recapturas."),
        ("PyArrow", "Declarar el contrato de tipos y escribir Parquet columnar."),
        ("SQLite", "Consultar el resultado agregado sin instalar un motor aparte."),
    ],
    hardware="Cualquier equipo con Python 3.10+. El caso cabe en memoria: un archivo de "
             "pocos MB y menos de 100 MB de RAM. En producción el límite deja de ser la CPU "
             "y pasa a ser la E/S de disco y de red.",
    produccion=[
        ("SFTP / FTPS / rsync", "Cuando el proveedor deja archivos en una carpeta acordada."),
        ("AWS Transfer Family, Azure Data Factory, Cloud Storage Transfer", "Recepción gestionada con reintentos y auditoría."),
        ("Fivetran, Airbyte", "Cuando hay decenas de proveedores y no se quiere mantener un parser por cada uno."),
        ("Apache Spark, Polars, DuckDB", "Cuando el archivo deja de caber en memoria."),
    ],
    puesta_en_marcha=[
        ("Instalar", "uv sync", "Descarga PyArrow, openpyxl y pypdf en un entorno aislado."),
        ("Ejecutar el caso", "uv run python -m lake_lab csv", "Escribe el recorrido completo bajo `lake/`."),
        ("Ver lo rechazado", "cat lake/quarantine/csv/records.jsonl", "Dos filas con su motivo."),
        ("Leer el Silver", "uv run python -c \"import pyarrow.parquet as p; print(p.read_table('lake/silver/fare_payments/data.parquet').to_pylist())\"", "Tres filas válidas con sus tipos."),
    ],
    problemas=[
        ("El archivo llega con la codificación equivocada", "El proveedor exporta en Latin-1 y el consumidor asume UTF-8; los acentos se corrompen en silencio.", "Declarar la codificación en el contrato, validarla al leer y rechazar el lote entero antes que contaminar Bronze."),
        ("Un campo contiene el propio delimitador", "Una dirección con coma parte la fila y desplaza todas las columnas siguientes.", "Usar un parser que respete comillas —nunca `split(',')`— y validar el número de columnas por fila."),
        ("El mismo archivo se procesa dos veces", "Un reintento del proveedor o del orquestador reenvía el lote.", "Clave lógica (`payment_id`) y hash de contenido: si el SHA-256 ya existe en Raw, la captura no se repite."),
        ("Los importes vienen como texto con separador de miles", "Exportaciones de planilla escriben `1.600` o `1,600` según la configuración regional.", "Normalizar en Bronze→Silver con una regla explícita y rechazar lo que no encaje, en lugar de adivinar."),
        ("El esquema cambia sin aviso", "El proveedor añade o renombra una columna en su siguiente exportación.", "Validar contra el contrato y fallar ruidosamente; el caso 05 desarrolla la evolución de esquema."),
    ],
    nuevas=[
        ("Apache Arrow como formato en memoria", "Evita serializar entre pasos y permite pasar datos entre Python, R y motores SQL sin copiarlos.", "Maduro y en producción."),
        ("DuckDB sobre archivos", "Consulta CSV y Parquet con SQL sin cargar un servidor ni ingestar previamente.", "Maduro para analítica de un nodo."),
        ("Data contracts declarativos", "El contrato deja de vivir en el código y pasa a un artefacto versionado que CI valida.", "En adopción; la práctica se consolida, las herramientas aún compiten."),
    ],
    nube={
        "aws": "S3 para Raw, Glue o Lambda para el parseo, Athena para consultar.",
        "azure": "ADLS Gen2 para Raw, Data Factory o Functions para el parseo, Synapse Serverless para consultar.",
        "gcp": "Cloud Storage para Raw, Dataflow o Cloud Functions para el parseo, BigQuery para consultar.",
        "pasos": [
            "Sustituir la escritura local de Raw por un cliente de object storage, conservando `sha256=` como prefijo de la clave.",
            "Mover el parseo a una función sin servidor disparada por el evento de creación del objeto.",
            "Escribir Silver como Parquet particionado por fecha en el mismo bucket.",
            "Registrar la tabla en el catálogo (Glue, Purview, Dataplex) para consultarla con SQL.",
        ],
        "cuidados": [
            "El coste deja de ser el cómputo y pasa a ser el número de peticiones: muchos archivos pequeños salen caros.",
            "La consistencia de listado no es inmediata en todos los proveedores: no asumir que lo escrito aparece al instante.",
            "El cifrado en reposo y el control de acceso dejan de ser opcionales cuando el dato sale del portátil.",
        ],
    },
    simulado="Nada relevante: el recorrido es auténtico de principio a fin, con archivo real, "
             "hash real, Parquet real y SQL real. Lo único sintético son los datos.",
    demo={
        "comando": "uv run python -m lake_lab csv",
        "esperado": ["5 registros en Bronze", "3 registros válidos en Silver",
                     "2 rechazados: 1 duplicado y 1 monto inválido"],
    },
    sim=dict(
        pregunta="¿Qué le pasa a cada fila del archivo?",
        campos=["payment_id", "route_id", "amount_clp", "paid_at"],
        mecanismo=("Checksum SHA-256", "Raw guarda el archivo bajo su propio hash: si el mismo lote vuelve a llegar, la captura no se repite."),
        registros=[
            {"d": ["P-001", "R01", "850", "2026-12-30T08:12:00Z"], "e": "ok"},
            {"d": ["P-002", "R01", "750", "2026-12-30T08:40:00Z"], "e": "ok"},
            {"d": ["P-002", "R01", "750", "2026-12-30T08:40:00Z"], "e": "rechazado", "m": "payment_id duplicado"},
            {"d": ["P-003", "R02", "750", "2026-12-30T09:05:00Z"], "e": "ok"},
            {"d": ["P-004", "R02", "-200", "2026-12-30T09:20:00Z"], "e": "rechazado", "m": "monto no positivo"},
        ],
        gold=("Ingresos por ruta y día", ["Ruta", "Pagos", "Ingresos"],
              [["R01", "2", "$1.600"], ["R02", "1", "$750"]]),
    ),
)


caso(
    num="02", slug="api", titulo="API REST paginada", familia="Adquisición",
    codigo="lake_lab/pipeline.py",
    resumen="Un servicio expone la ocupación de los buses en páginas JSON. Aquí el dato no "
            "llega: hay que ir a buscarlo, página a página, sin perder ninguna, sin repetir "
            "y sin quedarse colgado si el servidor deja de responder.",
    contenido=[
        "Diferencia entre paginación por cursor y por desplazamiento, y por qué la segunda se desincroniza.",
        "Cómo se acota un bucle de paginación para que un cursor defectuoso no lo deje infinito.",
        "Qué significa que una lectura sea idempotente cuando hay reintentos.",
        "Por qué Raw guarda la respuesta de cada página por separado.",
        "Límites de tasa, tiempos de espera y reintentos con espera creciente.",
    ],
    implementacion=[
        ("Captura", "GET sobre la primera página; la respuesta se conserva íntegra antes de interpretarla."),
        ("Paginación", "Se sigue el campo `next` hasta que viene vacío, con un tope de iteraciones que corta un cursor cíclico."),
        ("Raw", "Una captura por página bajo su propio hash: se puede reconstruir la sesión completa de descarga."),
        ("Bronze", "Se recorre `items` de cada página; cada observación anota de qué página y posición salió."),
        ("Silver", "Se valida `observation_id` y que la ocupación sea un entero; el contrato PyArrow fija los tipos."),
        ("Gold", "Media de ocupación por ruta y día."),
    ],
    software=[
        ("`urllib` de la biblioteca estándar", "Hacer las peticiones HTTP sin dependencias externas."),
        ("`http.server`", "Levantar un servidor local real contra el que practicar."),
        ("`json`", "Interpretar la respuesta y preservar la estructura anidada."),
        ("PyArrow", "Contrato de tipos y Parquet."),
    ],
    hardware="Irrelevante en local. En producción la restricción es la red y el límite de "
             "tasa del proveedor: una API que admite 10 peticiones por segundo marca el techo "
             "de ingesta, por mucha CPU que sobre.",
    produccion=[
        ("Airbyte, Fivetran, Meltano", "Cuando hay muchas APIs y el coste está en mantener conectores."),
        ("Apache NiFi", "Flujos de adquisición con control visual de contrapresión."),
        ("AWS Step Functions, Azure Logic Apps", "Orquestar paginación larga con estado persistido."),
        ("OpenAPI + generadores de cliente", "Cuando el proveedor publica especificación y conviene no escribir el cliente a mano."),
    ],
    puesta_en_marcha=[
        ("Ejecutar offline", "uv run python -m lake_lab api", "Usa fixtures locales; no necesita red."),
        ("Levantar un servidor real", "uv run python -m http.server 8765 --bind 127.0.0.1 --directory data/api", "En una terminal aparte."),
        ("Apuntar el caso al servidor", "uv run python -m lake_lab api --api-base http://127.0.0.1:8765/", "Mismo recorrido, HTTP auténtico."),
        ("Comprobar las páginas", "ls lake/raw/api/", "Una captura por página descargada."),
    ],
    problemas=[
        ("La paginación por desplazamiento se desincroniza", "Si se insertan filas mientras se pagina, `offset=100` ya no apunta al mismo sitio: se saltan o se repiten registros.", "Paginar por cursor estable sobre una clave ordenada, o fijar una instantánea de lectura."),
        ("El bucle no termina", "Un `next` que apunta a sí mismo deja el proceso girando y consumiendo cuota.", "Tope duro de iteraciones y detección de cursor repetido, como hace este caso."),
        ("El proveedor aplica límite de tasa", "Las peticiones empiezan a devolver 429 y el lote queda a medias.", "Respetar `Retry-After`, espera creciente con aleatoriedad y reanudar desde el último cursor confirmado."),
        ("Un reintento duplica registros", "La petición llegó pero la respuesta se perdió; el cliente reintenta.", "Deduplicar por clave lógica en Silver: la idempotencia se resuelve en el destino, no en la red."),
        ("El JSON cambia de forma", "Un campo pasa de escalar a lista, o se anida un nivel más.", "Validar contra el contrato y mandar a cuarentena; nunca aplanar a ciegas."),
    ],
    nuevas=[
        ("GraphQL", "El cliente pide exactamente los campos que necesita y evita descargar de más.", "Maduro, pero complica el control de coste y la caché."),
        ("Webhooks y suscripciones en lugar de sondeo", "El proveedor empuja el cambio y desaparece la paginación periódica.", "Maduro; el caso 09 lo implementa."),
        ("AsyncAPI", "Especificación análoga a OpenAPI para interfaces dirigidas por eventos.", "En adopción."),
    ],
    nube={
        "aws": "Lambda o Glue para la descarga, S3 para Raw, Step Functions para la paginación con estado, Secrets Manager para las credenciales.",
        "azure": "Functions o Data Factory, ADLS Gen2 para Raw, Key Vault para las credenciales.",
        "gcp": "Cloud Functions o Dataflow, Cloud Storage para Raw, Secret Manager para las credenciales.",
        "pasos": [
            "Sacar la credencial del código y llevarla a un gestor de secretos con rotación.",
            "Persistir el cursor fuera del proceso para poder reanudar tras un fallo.",
            "Guardar cada respuesta en object storage antes de interpretarla.",
            "Encapsular el límite de tasa en una cola para que la concurrencia no lo desborde.",
        ],
        "cuidados": [
            "Una función sin servidor tiene tiempo máximo de ejecución: una paginación larga debe poder reanudarse.",
            "El tráfico de salida se factura; descargar lo mismo cada noche es coste puro.",
            "Las credenciales en variables de entorno quedan en registros y plantillas: usar gestor de secretos.",
        ],
    },
    simulado="Nada: el HTTP es real cuando se apunta al servidor local, y los fixtures "
             "reproducen respuestas con la misma estructura que la API simulada.",
    demo={
        "comando": "uv run python -m lake_lab api",
        "esperado": ["2 páginas descargadas", "4 registros en Bronze",
                     "3 válidos en Silver", "1 rechazado"],
    },
    sim=dict(
        pregunta="¿Cómo se recorren las páginas sin perder ni repetir?",
        campos=["observation_id", "route_id", "occupancy", "page"],
        mecanismo=("Cursor de página", "Cada respuesta trae el puntero a la siguiente; el bucle para cuando viene vacío o se alcanza el tope."),
        registros=[
            {"d": ["O-001", "R01", "25", "1"], "e": "ok"},
            {"d": ["O-002", "R01", "25", "1"], "e": "ok"},
            {"d": ["O-003", "R02", "12", "2"], "e": "ok"},
            {"d": ["O-004", "R02", "n/d", "2"], "e": "rechazado", "m": "ocupación no numérica"},
        ],
        gold=("Ocupación media por ruta", ["Ruta", "Observaciones", "Media"],
              [["R01", "2", "25"], ["R02", "1", "12"]]),
    ),
)


caso(
    num="03", slug="cdc", titulo="SQL y captura de cambios (CDC)", familia="Incremental",
    codigo="lake_lab/pipeline.py",
    resumen="Las tarjetas viven en una base relacional que cambia a cada rato. Copiar la "
            "tabla entera cada noche no escala y pierde el historial. CDC lee solo lo que "
            "cambió —altas, modificaciones y bajas— y avanza un punto de control.",
    contenido=[
        "Por qué una carga completa periódica pierde información y no escala.",
        "Qué es un punto de control y por qué se avanza después de publicar, nunca antes.",
        "Cómo se reconstruye el estado actual a partir de una secuencia de cambios.",
        "Por qué un DELETE debe viajar como evento y no como ausencia de fila.",
        "Diferencia entre CDC por registro de transacciones y CDC por disparadores.",
    ],
    implementacion=[
        ("Origen simulado", "Se crea una base SQLite con una tabla `cards` y disparadores que escriben cada I/U/D en una tabla-diario con número de secuencia."),
        ("Extracción", "Se leen los cambios con secuencia mayor que el punto de control guardado."),
        ("Raw", "La extracción se conserva como JSON: es el historial durable, aunque la tabla de origen se compacte."),
        ("Bronze", "Un registro por cambio, con su operación y su secuencia."),
        ("Silver", "Se reconstruye la instantánea aplicando los cambios en orden y quedándose con el último por clave; los DELETE eliminan la fila."),
        ("Control", "Sólo cuando Silver está publicado se avanza el punto de control a la secuencia máxima."),
    ],
    software=[
        ("SQLite con disparadores", "Simular la captura de cambios sin instalar un motor mayor."),
        ("`sqlite3` de la biblioteca estándar", "Transacciones y consultas reales."),
        ("JSON", "Formato durable del diario extraído."),
        ("PyArrow", "Instantánea reconstruida en Parquet."),
    ],
    hardware="Despreciable en local. En producción el CDC por registro de transacciones "
             "apenas carga la base de origen; el CDC por disparadores sí: cada escritura "
             "paga una escritura extra, y eso hay que medirlo antes de activarlo.",
    produccion=[
        ("Debezium", "Estándar de facto para CDC por log sobre PostgreSQL, MySQL, SQL Server y Oracle."),
        ("CDC nativo de SQL Server, replicación lógica de PostgreSQL, binlog de MySQL", "Cuando basta el mecanismo del propio motor."),
        ("AWS DMS, Azure Data Factory, Datastream", "CDC gestionado si no se quiere operar Kafka Connect."),
        ("Kafka + Kafka Connect", "Transporte de los cambios con retención y varios consumidores."),
    ],
    puesta_en_marcha=[
        ("Primera ejecución", "uv run python -m lake_lab cdc --output lake_incremental", "Extrae los 5 cambios y deja el punto de control en 5."),
        ("Segunda ejecución", "uv run python -m lake_lab cdc --output lake_incremental", "Extrae 0 cambios: así se comprueba la idempotencia."),
        ("Extracción parcial", "uv run python -m lake_lab cdc --cdc-limit 2 --output lake_incremental", "Simula un lote cortado a la mitad."),
        ("Ver el control", "cat lake_incremental/control/cdc_checkpoint.json", "La secuencia confirmada."),
    ],
    problemas=[
        ("El punto de control se avanza antes de publicar", "Si el proceso cae entre avanzar el control y escribir Silver, esos cambios se pierden para siempre.", "Avanzar el control sólo tras confirmar la publicación; es la regla que implementa este caso."),
        ("Los disparadores cargan la base de origen", "Cada escritura paga otra escritura en la tabla-diario y la latencia del sistema operativo sube.", "Preferir CDC por registro de transacciones; si no hay más remedio, medir el impacto y acotar las tablas."),
        ("Se pierde un DELETE", "Si sólo se consultan filas existentes, la baja es invisible y el destino conserva un registro fantasma.", "Capturar la operación como evento explícito, con marca de borrado."),
        ("Dos cambios comparten el mismo instante", "Ordenar por fecha de modificación mezcla el orden real y la reconstrucción queda mal.", "Ordenar por número de secuencia monótono, no por tiempo; el caso 10 desarrolla el cursor compuesto."),
        ("El esquema de origen cambia", "Una columna nueva o renombrada rompe la interpretación del diario en marcha.", "Versionar el contrato y tratar la evolución como un despliegue coordinado, no como un accidente."),
    ],
    nuevas=[
        ("CDC como producto de datos", "Los cambios se publican con contrato y contrato de servicio, no como un volcado interno.", "En adopción."),
        ("Debezium Server y motor embebido", "CDC sin un clúster completo de Kafka Connect.", "Maduro para despliegues pequeños."),
        ("Formatos de tabla con *merge on read*", "Aplicar altas y bajas al lago sin reescribir la partición entera.", "Maduro en Hudi e Iceberg; cambia la economía del CDC sobre un lago."),
    ],
    nube={
        "aws": "DMS o Debezium sobre MSK, S3 para el diario, Glue para reconstruir la instantánea.",
        "azure": "Data Factory con CDC o Debezium sobre Event Hubs, ADLS Gen2, Synapse.",
        "gcp": "Datastream hacia Cloud Storage o BigQuery, Dataflow para la reconstrucción.",
        "pasos": [
            "Habilitar replicación lógica en el motor de origen y crear un usuario de réplica con privilegios mínimos.",
            "Publicar los cambios en un tema con retención suficiente para rehacer un lote.",
            "Guardar el punto de control fuera del proceso, con el mismo orden de confirmación.",
            "Reconstruir la instantánea con una operación de combinación sobre un formato de tabla transaccional.",
        ],
        "cuidados": [
            "La replicación lógica retiene segmentos de registro: un consumidor parado puede llenar el disco del servidor de origen.",
            "La instantánea inicial de una tabla grande es la parte cara y delicada de todo el proyecto.",
            "El orden sólo está garantizado dentro de una partición: si se reparte por clave, hay que elegir bien la clave.",
        ],
    },
    simulado="El CDC es **simulado con disparadores**. Un Debezium real lee el registro de "
             "transacciones sin tocar la tabla de origen, no pierde cambios si el disparador "
             "falla y no añade coste de escritura. La diferencia es sustancial y se declara.",
    demo={
        "comando": "uv run python -m lake_lab cdc",
        "esperado": ["5 cambios extraídos", "2 tarjetas vigentes en Silver",
                     "punto de control en 5", "1 modificación y 1 baja aplicadas"],
    },
    sim=dict(
        pregunta="¿Cómo se reconstruye el estado actual desde los cambios?",
        campos=["seq", "op", "card_id", "estado"],
        mecanismo=("Punto de control", "Se avanza a la secuencia máxima sólo después de publicar Silver: si el proceso cae antes, el lote se repite entero."),
        registros=[
            {"d": ["1", "INSERT", "C-001", "vigente"], "e": "ok"},
            {"d": ["2", "INSERT", "C-002", "vigente"], "e": "ok"},
            {"d": ["3", "INSERT", "C-003", "vigente"], "e": "ok"},
            {"d": ["4", "UPDATE", "C-002", "vigente"], "e": "ok"},
            {"d": ["5", "DELETE", "C-003", "baja"], "e": "rechazado", "m": "baja: sale de la instantánea"},
        ],
        gold=("Tarjetas vigentes", ["Tarjeta", "Estado"], [["C-001", "vigente"], ["C-002", "vigente (actualizada)"]]),
    ),
)


caso(
    num="04", slug="stream", titulo="Eventos y flujo continuo", familia="Incremental",
    codigo="lake_lab/pipeline.py",
    resumen="Los validadores de los buses emiten un evento por cada abordaje. Los eventos "
            "llegan desordenados, a veces repetidos y a veces muy tarde. Este caso enseña a "
            "distinguir cuándo ocurrió algo de cuándo nos enteramos.",
    contenido=[
        "Diferencia entre tiempo de evento y tiempo de proceso, y por qué confundirlos falsea los informes.",
        "Qué es una marca de agua y cómo decide qué se considera tardío.",
        "Por qué un evento tardío se aparta pero no se tira.",
        "Deduplicación por identificador de evento cuando el transporte entrega al menos una vez.",
        "Por qué una ventana cerrada demasiado pronto subestima siempre.",
    ],
    implementacion=[
        ("Captura", "El archivo JSONL se conserva íntegro en Raw: es el registro de llegada."),
        ("Bronze", "Un registro por línea, con su posición en el archivo como procedencia."),
        ("Deduplicación", "Se descarta el evento cuyo `event_id` ya se vio en este lote."),
        ("Marca de agua", "Se calcula el máximo tiempo de evento observado; lo que llega por debajo del umbral se considera tardío."),
        ("Silver", "Los eventos válidos y puntuales van a Parquet; los tardíos a `late/stream/records.jsonl`, aparte y contados."),
        ("Gold", "Conteo de abordajes aceptados por ruta y día: un abordaje no es un pago."),
    ],
    software=[
        ("JSONL", "Un evento por línea: formato que admite lectura incremental y corte por líneas."),
        ("`datetime` con zona UTC", "Comparar instantes sin ambigüedad de zona."),
        ("PyArrow", "Contrato y Parquet para la salida puntual."),
    ],
    hardware="En local, nada. En producción un flujo continuo se dimensiona por eventos "
             "por segundo y por retención: guardar siete días de un flujo de 10.000 ev/s son "
             "decenas de terabytes, y eso decide la arquitectura mucho antes que la CPU.",
    produccion=[
        ("Apache Kafka, Pulsar, Redpanda", "Transporte duradero con particiones, grupos de consumo y retención."),
        ("Amazon Kinesis, Azure Event Hubs, Pub/Sub", "El mismo papel, gestionado por el proveedor."),
        ("Apache Flink, Spark Structured Streaming", "Ventanas, marcas de agua y estado distribuido de verdad."),
        ("RabbitMQ, NATS", "Cuando el patrón es mensajería y no reproducción de un registro."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m lake_lab stream", "Procesa el archivo de eventos completo."),
        ("Ver los tardíos", "cat lake/late/stream/records.jsonl", "El evento separado por la marca de agua."),
        ("Ver los rechazados", "cat lake/quarantine/stream/records.jsonl", "Duplicado y evento inválido."),
        ("Repetir", "uv run python -m lake_lab stream", "Mismo resultado: la reproducción es idempotente."),
    ],
    problemas=[
        ("Se agrupa por tiempo de proceso", "El informe diario cambia según la hora a la que se ejecute el trabajo, y nadie entiende por qué.", "Agrupar siempre por tiempo de evento y declarar la zona de negocio antes de agrupar."),
        ("La ventana se cierra demasiado pronto", "Los eventos que llegan después quedan fuera y el total siempre queda corto.", "Marca de agua con margen explícito y un camino de reproceso para lo tardío."),
        ("El transporte entrega dos veces", "Casi todos los sistemas garantizan *al menos una vez*, no *exactamente una vez*.", "Deduplicar por identificador de evento en el destino; la idempotencia es responsabilidad del consumidor."),
        ("Se pierde el orden entre particiones", "El orden sólo está garantizado dentro de una partición; repartir por ronda lo destruye.", "Particionar por la clave cuyo orden importa, asumiendo el desequilibrio que eso provoque."),
        ("Un pico satura al consumidor", "El productor acelera y el consumidor acumula retraso hasta agotar la retención.", "Contrapresión, escalado por retraso y alerta sobre el retraso, no sobre la tasa."),
    ],
    nuevas=[
        ("Apache Iceberg y Delta como destino de flujo", "Permiten ingestión continua y consulta transaccional sobre la misma tabla.", "Maduro y en rápida adopción."),
        ("Redpanda", "Compatible con el protocolo de Kafka, sin JVM ni ZooKeeper, con menor latencia de cola.", "Maduro."),
        ("Arquitectura Kappa", "Un único camino de flujo, sin la duplicación de lógica de la arquitectura Lambda.", "Consolidada donde las herramientas de flujo son fiables."),
    ],
    nube={
        "aws": "Kinesis Data Streams o MSK, Firehose hacia S3, Flink gestionado para las ventanas.",
        "azure": "Event Hubs, Stream Analytics o Databricks, ADLS Gen2 como destino.",
        "gcp": "Pub/Sub, Dataflow con marcas de agua nativas, BigQuery para la consulta.",
        "pasos": [
            "Sustituir la lectura del archivo por un consumidor con grupo y confirmación de posición.",
            "Llevar la marca de agua al motor de flujo en lugar de calcularla a mano.",
            "Escribir Silver en un formato de tabla transaccional para que la consulta no vea escrituras a medias.",
            "Definir el camino de reproceso de lo tardío antes de poner el flujo en producción.",
        ],
        "cuidados": [
            "La retención es una decisión de coste y de recuperación: define cuánto se puede rehacer.",
            "Confirmar la posición antes de publicar provoca pérdida silenciosa; confirmar después provoca duplicados, que sí se pueden deduplicar.",
            "El reloj de los productores no está sincronizado: el tiempo de evento puede venir del futuro.",
        ],
    },
    simulado="El flujo es **una reproducción secuencial de un archivo**, no un transporte "
             "distribuido. No hay particiones, ni grupos de consumo, ni rebalanceo, ni "
             "retención, ni entrega garantizada entre nodos.",
    demo={
        "comando": "uv run python -m lake_lab stream",
        "esperado": ["6 eventos en Bronze", "3 válidos en Silver",
                     "1 tardío separado", "2 rechazados"],
    },
    sim=dict(
        pregunta="¿Qué pasa con un evento que llega tarde o repetido?",
        campos=["event_id", "route_id", "ocurrió", "llegó"],
        mecanismo=("Marca de agua", "Se fija en el mayor tiempo de evento visto; lo anterior al umbral se aparta como tardío en lugar de falsear la ventana."),
        registros=[
            {"d": ["E-001", "R01", "10:02", "10:02"], "e": "ok"},
            {"d": ["E-002", "R01", "10:04", "10:04"], "e": "ok"},
            {"d": ["E-002", "R01", "10:04", "10:05"], "e": "rechazado", "m": "event_id duplicado"},
            {"d": ["E-003", "R02", "10:06", "10:06"], "e": "ok"},
            {"d": ["E-004", "R01", "09:30", "10:07"], "e": "tardío", "m": "anterior a la marca de agua"},
        ],
        gold=("Abordajes aceptados por ruta", ["Ruta", "Abordajes"], [["R01", "2"], ["R02", "1"]]),
    ),
)


caso(
    num="05", slug="excel", titulo="Excel y evolución de esquema", familia="Almacenamiento",
    codigo="lake_lab/pipeline.py",
    resumen="El catálogo de rutas vive en una planilla que alguien mantiene a mano, y que "
            "ha cambiado de columnas entre versiones. Este caso enseña a absorber un cambio "
            "de esquema sin romper el consumidor ni perder el historial.",
    contenido=[
        "Por qué una planilla es una interfaz de datos aunque nadie la haya diseñado como tal.",
        "Cómo se mapea explícitamente cada versión de esquema a un contrato común.",
        "Diferencia entre un cambio compatible y uno que rompe.",
        "Por qué el tipo de una celda de planilla no es de fiar.",
        "Cómo se mantiene una dimensión vigente cuando llegan correcciones.",
    ],
    implementacion=[
        ("Captura", "El libro `.xlsx` se conserva completo en Raw: es un binario, y se guarda como tal."),
        ("Lectura", "openpyxl recorre las hojas; cada hoja declara su versión de esquema."),
        ("Bronze", "Un registro por fila, anotando de qué hoja y de qué fila salió."),
        ("Mapeo de versiones", "Un diccionario explícito traduce los nombres de columna de v1 y de v2 al contrato común; no hay adivinación por posición."),
        ("Silver", "Se aplica el contrato único y se resuelve la vigencia: la última versión de cada ruta gana."),
        ("Gold", "Dimensión de rutas vigente, lista para unirse con los hechos."),
    ],
    software=[
        ("openpyxl", "Leer `.xlsx` respetando hojas, tipos y celdas vacías."),
        ("PyArrow", "Contrato común y Parquet."),
        ("Diccionario de mapeo en código", "Traducción explícita y revisable entre versiones."),
    ],
    hardware="openpyxl carga el libro en memoria: un archivo de 100 MB puede pedir varios "
             "cientos de MB. Para planillas muy grandes conviene el modo de sólo lectura o "
             "convertir a CSV antes.",
    produccion=[
        ("Microsoft Graph API, Google Sheets API", "Leer la planilla donde vive, con permisos y versionado."),
        ("Power Query, Data Factory", "Ingesta con transformación visual cuando el mantenedor es de negocio."),
        ("dbt", "Formalizar el mapeo de versiones como modelo versionado y probado."),
        ("Great Expectations, Soda", "Validar el contrato de la planilla antes de dejarla entrar."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m lake_lab excel", "Lee las dos versiones de hoja."),
        ("Ver la dimensión", "uv run python -c \"import pyarrow.parquet as p; print(p.read_table('lake/silver/routes/data.parquet').to_pylist())\"", "Rutas vigentes con el contrato común."),
        ("Ver el rechazo", "cat lake/quarantine/excel/records.jsonl", "La fila que no cumple el contrato."),
    ],
    problemas=[
        ("El tipo de la celda miente", "Un código de ruta como `0012` se guarda como número y pierde el cero; una fecha se convierte en número de serie.", "Forzar texto en el contrato y normalizar explícitamente; nunca confiar en el tipo que devuelve la planilla."),
        ("Alguien añade una columna en medio", "Un mapeo por posición desplaza todos los campos sin avisar.", "Mapear por nombre de columna y validar que estén todas las esperadas."),
        ("Dos versiones conviven", "El proveedor manda v1 y v2 en el mismo libro, o a destiempo.", "Declarar la versión por hoja y mapear cada una a su contrato, como hace este caso."),
        ("Celdas combinadas y filas de título", "La lectura automática toma encabezados como datos.", "Declarar la fila de encabezado y el rango; rechazar lo que no encaje."),
        ("La planilla es la única fuente de verdad", "Alguien la edita, la mueve o la borra y el proceso se queda sin origen.", "Conservar cada captura en Raw con su hash: aunque desaparezca el original, el historial queda."),
    ],
    nuevas=[
        ("Catálogo con evolución de esquema", "Iceberg y Delta admiten añadir, renombrar y reordenar columnas sin reescribir los datos.", "Maduro; cambia por completo el coste de un cambio de esquema."),
        ("Registro de esquemas", "El contrato se versiona en un servicio y la compatibilidad se comprueba antes de publicar.", "Maduro en el mundo de eventos; en adopción sobre archivos."),
        ("Contratos como código en integración continua", "El cambio de esquema se detecta en el *pull request*, no en producción.", "En adopción."),
    ],
    nube={
        "aws": "S3 para el libro, Glue con evolución de esquema, Lake Formation para los permisos.",
        "azure": "SharePoint o ADLS como origen, Data Factory para el mapeo, Purview para el catálogo.",
        "gcp": "Drive o Cloud Storage, Dataflow para el mapeo, BigQuery con esquema flexible.",
        "pasos": [
            "Leer la planilla por API en lugar de esperar un archivo adjunto.",
            "Guardar cada captura con su hash y su versión de esquema detectada.",
            "Materializar el mapeo de versiones como modelo versionado y probado.",
            "Publicar Silver en un formato de tabla con evolución de esquema nativa.",
        ],
        "cuidados": [
            "Los permisos de la planilla suelen ser personales: si se va quien la mantiene, se corta la ingesta.",
            "Una planilla no tiene control de concurrencia: dos ediciones simultáneas se pisan.",
            "Conviene negociar el paso a un formato con contrato; la planilla debería ser el principio, no el final.",
        ],
    },
    simulado="Nada: el libro Excel es real y openpyxl lo lee de verdad, con sus dos "
             "versiones de hoja.",
    demo={
        "comando": "uv run python -m lake_lab excel",
        "esperado": ["5 filas en Bronze", "3 rutas vigentes en Silver",
                     "1 rechazada", "1 actualización de versión aplicada"],
    },
    sim=dict(
        pregunta="¿Cómo se unifican dos versiones de la misma planilla?",
        campos=["hoja", "route_id", "nombre", "versión"],
        mecanismo=("Mapeo explícito de versiones", "Cada hoja declara su versión y un diccionario traduce sus columnas al contrato común; nada se mapea por posición."),
        registros=[
            {"d": ["v1", "R01", "Ruta Norte", "1"], "e": "ok"},
            {"d": ["v1", "R02", "Ruta Centro", "1"], "e": "ok"},
            {"d": ["v2", "R02", "Ruta Centro actualizada", "2"], "e": "ok"},
            {"d": ["v2", "R03", "Ruta Sur", "1"], "e": "ok"},
            {"d": ["v2", "", "Sin identificador", "1"], "e": "rechazado", "m": "route_id vacío"},
        ],
        gold=("Dimensión de rutas vigente", ["Ruta", "Nombre vigente"],
              [["R01", "Ruta Norte"], ["R02", "Ruta Centro actualizada"], ["R03", "Ruta Sur"]]),
    ),
)


caso(
    num="06", slug="integracion-sql", titulo="Integración SQL y capa Gold", familia="Explotación",
    codigo="lake_lab/pipeline.py",
    resumen="Cinco fuentes ya validadas tienen que convertirse en una tabla que alguien "
            "pueda leer y creer. Aquí está el error más caro de todo el oficio: unir "
            "tablas de grano distinto y multiplicar los hechos sin darse cuenta.",
    contenido=[
        "Qué es el grano de una tabla y por qué se declara antes de escribir la consulta.",
        "Por qué unir dos tablas de hechos multiplica filas y falsea los totales.",
        "Preagregar cada hecho a su grano común antes de unir.",
        "Cómo se trata un hecho que referencia una dimensión ya no vigente.",
        "Qué es reconciliar y por qué un producto Gold sin reconciliación no es fiable.",
    ],
    implementacion=[
        ("Carga", "Los cinco Parquet Silver se cargan a SQLite como tablas separadas; no se mezclan antes de tiempo."),
        ("Preagregación", "Cada hecho —pagos, abordajes, observaciones— se agrega por su cuenta al grano día/ruta."),
        ("Unión", "Sólo entonces se unen los agregados entre sí y con la dimensión de rutas."),
        ("Integridad referencial", "Un pago cuya tarjeta ya no está vigente se cuenta igual: el hecho histórico no se borra, se reporta aparte."),
        ("Gold", "La vista `daily_route_metrics` y su exportación CSV."),
        ("Reconciliación", "La suma de ingresos de Gold se compara con la suma de los pagos aceptados en Silver."),
    ],
    software=[
        ("SQLite", "Motor analítico suficiente para el volumen del laboratorio."),
        ("SQL (`sql/gold.sql`)", "La lógica de negocio vive en SQL legible, no escondida en código."),
        ("PyArrow", "Puente entre Parquet y el motor."),
    ],
    hardware="SQLite rinde bien hasta algunos GB en un solo nodo. A partir de ahí el "
             "cuello es el disco y la falta de ejecución en paralelo: ahí entran DuckDB, un "
             "almacén columnar o un motor distribuido.",
    produccion=[
        ("dbt", "Modelar Gold como transformaciones versionadas, documentadas y probadas."),
        ("DuckDB", "La misma analítica en un nodo, con ejecución vectorizada y lectura directa de Parquet."),
        ("BigQuery, Snowflake, Redshift, Synapse", "Cuando el volumen o la concurrencia superan un nodo."),
        ("Apache Spark", "Transformación distribuida sobre el lago."),
    ],
    puesta_en_marcha=[
        ("Ejecutar todo", "uv run python -m lake_lab all", "Los seis casos en orden; Gold necesita los anteriores."),
        ("Consultar Gold", "uv run python -c \"import sqlite3; c=sqlite3.connect('lake/gold/analytics.sqlite'); print(c.execute('SELECT * FROM daily_route_metrics').fetchall())\"", "La tabla final."),
        ("Ver el CSV", "cat lake/gold/daily_route_metrics.csv", "La exportación para quien no usa SQL."),
        ("Leer la consulta", "cat sql/gold.sql", "La regla de negocio, legible."),
    ],
    problemas=[
        ("Se unen dos tablas de hechos directamente", "Un día con 2 pagos y 3 abordajes produce 6 filas y duplica los ingresos. Es el error más frecuente y más caro del oficio.", "Preagregar cada hecho a su grano antes de unir; es exactamente lo que hace este caso."),
        ("Un hecho apunta a una dimensión caducada", "El pago existe pero su tarjeta ya se dio de baja.", "No borrar el hecho: contarlo y reportar la excepción (`payments_without_current_card`)."),
        ("La zona horaria se aplica después de agrupar", "Se agrupa en UTC y se rotula en hora local: los días quedan corridos y nadie lo nota hasta el cierre de mes.", "Convertir a la zona de negocio antes de agrupar y declararlo en el contrato del producto."),
        ("Un día sin hechos desaparece", "La unión interna elimina las rutas sin actividad y el informe parece tener huecos.", "Decidir explícitamente si se muestran ceros o se omiten, y documentarlo."),
        ("Nadie reconcilia", "Gold publica un total que no cuadra con Silver y la confianza se pierde de golpe.", "Comparar siempre el producto contra su origen y publicar el resultado de esa comparación."),
    ],
    nuevas=[
        ("Capa semántica", "El grano y las métricas se definen una vez y todos los consumidores heredan la misma definición.", "En rápida adopción."),
        ("Productos de datos con contrato", "Gold deja de ser una tabla y pasa a ser un producto con responsable, contrato de servicio y versión.", "En adopción."),
        ("Tablas materializadas incrementales", "Recalcular sólo las particiones afectadas en lugar de toda la tabla.", "Maduro en dbt y en los formatos de tabla."),
    ],
    nube={
        "aws": "Athena o Redshift sobre S3, dbt para el modelado, QuickSight para el consumo.",
        "azure": "Synapse o Fabric, dbt, Power BI.",
        "gcp": "BigQuery, dbt, Looker.",
        "pasos": [
            "Trasladar `sql/gold.sql` a modelos dbt con sus pruebas de unicidad y de no nulos.",
            "Declarar el grano y las claves en la documentación del modelo, no en un comentario.",
            "Materializar incrementalmente por partición de fecha.",
            "Publicar la reconciliación como una prueba que falla el despliegue si no cuadra.",
        ],
        "cuidados": [
            "En un almacén por consumo, una consulta mal escrita cuesta dinero de verdad.",
            "La capa semántica debe ser única: dos definiciones de «ingreso» destruyen la confianza.",
            "Los permisos a nivel de fila se diseñan junto con el modelo, no después.",
        ],
    },
    simulado="Nada: Parquet, SQL y SQLite son reales. Lo que no hay es ejecución "
             "distribuida ni concurrencia de varios escritores.",
    demo={
        "comando": "uv run python -m lake_lab gold",
        "esperado": ["R01: 2 pagos, $1.600, ocupación media 25",
                     "R02: 1 pago, $750, ocupación media 12",
                     "1 pago sin tarjeta vigente, reportado aparte"],
    },
    sim=dict(
        pregunta="¿Por qué unir tablas de distinto grano multiplica los ingresos?",
        campos=["día", "ruta", "hecho", "valor"],
        mecanismo=("Preagregación al grano común", "Cada hecho se agrega primero por día y ruta; sólo después se unen entre sí. Unirlos antes multiplica las filas."),
        registros=[
            {"d": ["2026-12-30", "R01", "pago", "$850"], "e": "ok"},
            {"d": ["2026-12-30", "R01", "pago", "$750"], "e": "ok"},
            {"d": ["2026-12-30", "R01", "abordaje", "2"], "e": "ok"},
            {"d": ["2026-12-30", "R02", "pago", "$750"], "e": "ok"},
            {"d": ["2026-12-30", "R02", "pago sin tarjeta vigente", "incluido"], "e": "tardío", "m": "hecho histórico: se cuenta y se reporta"},
        ],
        gold=("daily_route_metrics", ["Ruta", "Pagos", "Ingresos", "Abordajes"],
              [["R01", "2", "$1.600", "2"], ["R02", "1", "$750", "1"]]),
    ),
)


caso(
    num="07", slug="erp-crm", titulo="ERP y CRM", familia="Adquisición",
    resumen="Los pedidos están en el ERP, relacionales y normalizados; los clientes en el "
            "CRM, en JSON anidado. Integrarlos obliga a resolver identidad entre sistemas "
            "y a decidir qué dato personal no debe llegar nunca a la capa de consumo.",
    contenido=[
        "Cómo se captura cada sistema por separado, con su propio contrato y su propia cadencia.",
        "Resolución de identidad: unir por clave de cliente cuando cada sistema la escribe distinto.",
        "Aplanado de JSON anidado sin perder la estructura original.",
        "Minimización: el segmento viaja a Gold, el cliente no.",
        "Por qué una integración directa entre sistemas operacionales acaba siendo inmantenible.",
    ],
    implementacion=[
        ("ERP", "`SELECT` real sobre SQLite con los pedidos; la extracción se conserva en Raw."),
        ("CRM", "Exportación JSON con clientes anidados, capturada de forma independiente."),
        ("Bronze", "Dos conjuntos separados, cada uno con su procedencia: no se mezclan en la captura."),
        ("Resolución", "Se unen pedido y cliente por la clave de cliente, ya normalizada."),
        ("Silver", "Pedido con su segmento; el identificador de cliente se queda aquí."),
        ("Gold", "Ingresos por segmento. Ningún campo que identifique a una persona cruza a Gold."),
    ],
    software=[
        ("SQLite", "Simular el ERP relacional con consultas auténticas."),
        ("`json`", "Interpretar el export anidado del CRM."),
        ("PyArrow", "Contrato de la tabla integrada."),
    ],
    hardware="Despreciable aquí. En producción el límite lo pone el sistema de origen: "
             "una consulta pesada contra el ERP en horario laboral degrada la operación, y "
             "ese es el riesgo real a gestionar.",
    produccion=[
        ("Fivetran, Airbyte, Stitch", "Conectores mantenidos para SAP, Salesforce, Dynamics, HubSpot."),
        ("SAP Datasphere, Salesforce Data Cloud", "Extracción nativa del propio proveedor."),
        ("Debezium sobre la base del ERP", "Cuando se necesita incremental y el proveedor no lo ofrece."),
        ("MDM (gestión de datos maestros)", "Cuando la identidad del cliente debe resolverse de forma canónica y gobernada."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 07 --profile demo", "Captura las dos fuentes e integra."),
        ("Instancia de mayor volumen", "uv run python -m advanced_lab 07 --profile real", "366 pedidos, 360 integrados."),
        ("Ver Gold", "cat runs/demo/gold/07-sales-by-segment.json", "Ingresos por segmento, sin datos de cliente."),
    ],
    problemas=[
        ("La extracción tumba el ERP", "Una consulta sin índice en hora punta bloquea tablas de la operación.", "Leer de una réplica, acotar la ventana e irse a incremental; nunca escanear la tabla entera en producción."),
        ("La clave de cliente no coincide", "El ERP guarda `C-001`, el CRM `c001` y un tercero el correo electrónico.", "Normalizar la clave en Silver con una regla explícita y medir la tasa de coincidencia como indicador de calidad."),
        ("El JSON anidado se aplana a ciegas", "Una lista de contactos convierte un pedido en cinco filas y multiplica los ingresos.", "Decidir el grano antes de aplanar y conservar el anidado original en Bronze."),
        ("Llegan datos personales a Gold", "El aplanado arrastra nombre, correo y teléfono hasta el informe que ve todo el mundo.", "Minimizar por diseño: a Gold sólo llega el segmento. El caso 14 desarrolla la seudonimización."),
        ("Los dos sistemas se contradicen", "El ERP dice que el pedido está cerrado y el CRM que sigue abierto.", "Declarar cuál es la fuente autoritativa por campo, y reportar las discrepancias en lugar de taparlas."),
    ],
    nuevas=[
        ("Zero-copy data sharing", "Snowflake, Databricks y BigQuery comparten la tabla sin copiarla entre organizaciones.", "Maduro dentro de un mismo proveedor."),
        ("Resolución de identidad probabilística", "Casar entidades sin clave común con modelos de similitud.", "Maduro, pero exige medir falsos positivos y gobernarlos."),
        ("Capa de acceso federada", "Consultar el origen sin replicarlo, cuando la latencia lo permite.", "En adopción; no sustituye a la ingesta para analítica pesada."),
    ],
    nube={
        "aws": "AppFlow o DMS para extraer, S3 para Raw, Glue para integrar, Lake Formation para los permisos.",
        "azure": "Data Factory con conectores SAP y Dynamics, ADLS Gen2, Purview para el catálogo.",
        "gcp": "Datastream o Cloud Data Fusion, Cloud Storage, BigQuery con control por columna.",
        "pasos": [
            "Sustituir la consulta directa por una réplica de lectura o por CDC.",
            "Guardar cada extracción con su marca temporal y su hash.",
            "Resolver la identidad en una tabla puente versionada, no en la consulta final.",
            "Aplicar enmascarado por columna antes de exponer la tabla integrada.",
        ],
        "cuidados": [
            "Los conectores de SaaS tienen límites de tasa y modelos de licencia que condicionan la frecuencia.",
            "Los datos de cliente suelen caer bajo normativa de protección de datos: residencia, acceso y borrado dejan de ser opcionales.",
            "Un conector gestionado esconde la complejidad, pero su fallo sigue siendo tu incidencia.",
        ],
    },
    simulado="El ERP y el CRM son **bases y archivos locales** que imitan su estructura; no "
             "hay SAP ni Salesforce, ni sus reglas de negocio, ni sus límites de API.",
    demo={
        "comando": "uv run python -m advanced_lab 07 --profile demo",
        "esperado": ["12 registros en Bronze", "6 pedidos integrados en Silver",
                     "2 sistemas de origen", "$7.500 CLP en total"],
    },
    sim=dict(
        pregunta="¿Cómo se une el pedido del ERP con el cliente del CRM?",
        campos=["origen", "pedido", "cliente", "segmento"],
        mecanismo=("Minimización de datos", "El identificador de cliente se queda en Silver; a Gold sólo cruza el segmento. Ningún campo personal llega al informe."),
        registros=[
            {"d": ["ERP", "PED-01", "C-001", "—"], "e": "ok"},
            {"d": ["CRM", "—", "C-001", "corporativo"], "e": "ok"},
            {"d": ["ERP", "PED-02", "C-002", "—"], "e": "ok"},
            {"d": ["CRM", "—", "C-002", "particular"], "e": "ok"},
            {"d": ["ERP", "PED-03", "C-009", "—"], "e": "rechazado", "m": "cliente inexistente en el CRM"},
        ],
        gold=("Ingresos por segmento", ["Segmento", "Pedidos", "Ingresos"],
              [["corporativo", "4", "$5.000"], ["particular", "2", "$2.500"]]),
    ),
)


caso(
    num="08", slug="formatos", titulo="Formatos y archivos comprimidos", familia="Adquisición",
    resumen="Tres socios entregan lo mismo de tres maneras: XML, TSV dentro de un ZIP y "
            "texto de ancho fijo comprimido con GZIP. Hay que normalizar las tres, "
            "reconciliar lo que está repetido y no abrir un archivo comprimido a ciegas.",
    contenido=[
        "Por qué un archivo comprimido es una superficie de ataque y cómo se abre con seguridad.",
        "Texto de ancho fijo: cuándo aparece y por qué sobrevive en sistemas antiguos.",
        "XML con espacios de nombres frente a JSON: cuándo conviene cada uno.",
        "Reconciliar la misma entidad entregada por tres canales distintos.",
        "Diferencia entre formato de intercambio y formato de almacenamiento analítico.",
    ],
    implementacion=[
        ("Captura", "Los tres archivos se conservan tal cual llegan, comprimidos incluidos."),
        ("Apertura segura", "El ZIP se lee por entradas conocidas, sin extraer rutas arbitrarias: un nombre como `../../etc/passwd` no debe poder escribir fuera del destino."),
        ("Interpretación", "Un lector por formato: `xml.etree`, `csv` con tabulador y corte por posiciones para el ancho fijo."),
        ("Bronze", "Tres variantes anotadas con su formato de origen."),
        ("Silver", "Se normalizan identificador y severidad a un contrato común y se reconcilian los duplicados idénticos entre canales."),
        ("Gold", "Conteo de incidentes por severidad."),
    ],
    software=[
        ("`zipfile`, `gzip`", "Lectura de comprimidos de la biblioteca estándar."),
        ("`xml.etree.ElementTree`", "Interpretación de XML."),
        ("Corte por posiciones", "Lectura de ancho fijo según el mapa de columnas acordado."),
        ("PyArrow", "Contrato común de los tres canales."),
    ],
    hardware="La descompresión es intensiva en CPU y en memoria. Un archivo pequeño puede "
             "expandirse miles de veces (*zip bomb*): hay que acotar el tamaño descomprimido "
             "antes de confiar en él.",
    produccion=[
        ("Apache NiFi", "Rutas de adquisición con lectores por formato y contrapresión."),
        ("AWS Glue, Azure Data Factory", "Lectores gestionados para formatos heredados."),
        ("Apache Avro, Protobuf", "Cuando se puede negociar el formato de intercambio con el socio."),
        ("Parquet, ORC", "Formato de destino analítico, nunca de intercambio con el socio."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 08 --profile demo", "Lee los tres formatos."),
        ("Mayor volumen", "uv run python -m advanced_lab 08 --profile real", "300 registros, 200 duplicados reconciliados."),
        ("Ver el resultado", "cat runs/demo/gold/08-incidents-by-severity.json", "Incidentes por severidad."),
    ],
    problemas=[
        ("El ZIP contiene rutas de escape", "Una entrada llamada `../../config` escribe fuera del destino al extraer sin validar.", "No extraer: leer la entrada por nombre conocido, validar la ruta resultante y acotar el tamaño."),
        ("Expansión desproporcionada", "Un archivo de kilobytes se descomprime en gigabytes y agota el disco.", "Límite explícito de tamaño descomprimido y de número de entradas."),
        ("El ancho fijo cambia una posición", "Un campo crece un carácter y todas las columnas siguientes se desplazan.", "Versionar el mapa de posiciones y validar longitud total de línea antes de cortar."),
        ("El XML trae espacios de nombres", "Las rutas sin prefijo dejan de encontrar los nodos y el lote entra vacío sin error.", "Declarar el espacio de nombres y fallar si el nodo esperado no aparece."),
        ("La misma entidad llega por dos canales", "Se cuenta dos veces y el informe infla los incidentes.", "Reconciliar por clave lógica y registrar cuántos duplicados se fusionaron."),
    ],
    nuevas=[
        ("Zstandard", "Mejor relación compresión/velocidad que GZIP; ya es el valor por defecto en este laboratorio para Parquet.", "Maduro."),
        ("Apache Arrow Flight", "Transporte de datos columnar sin serializar a un formato de texto.", "Maduro para integraciones internas."),
        ("Formatos de archivo con autodescripción", "Parquet y Avro llevan su esquema dentro: desaparece el mapa de posiciones externo.", "Maduro; el objetivo al que migrar los canales heredados."),
    ],
    nube={
        "aws": "S3 con notificación de evento, Lambda por formato, Glue para normalizar.",
        "azure": "Blob Storage con Event Grid, Functions, Data Factory.",
        "gcp": "Cloud Storage con Pub/Sub, Cloud Functions, Dataflow.",
        "pasos": [
            "Recibir en una zona de aterrizaje con permisos de sólo escritura para el socio.",
            "Analizar el archivo en un entorno aislado antes de procesarlo.",
            "Normalizar al contrato común y escribir Parquet particionado.",
            "Publicar el informe de reconciliación junto al dato, no aparte.",
        ],
        "cuidados": [
            "Un archivo de un tercero es entrada no confiable: aislamiento y límites antes que confianza.",
            "Muchos archivos pequeños disparan el coste por petición y degradan la lectura.",
            "Conviene acordar con el socio una migración a un formato autodescriptivo; el heredado es deuda.",
        ],
    },
    simulado="Nada: los tres formatos se leen de verdad, con sus bibliotecas reales. Lo "
             "sintético son los datos y el hecho de que los «socios» sean archivos locales.",
    demo={
        "comando": "uv run python -m advanced_lab 08 --profile demo",
        "esperado": ["12 registros en Bronze", "4 incidentes en Silver",
                     "3 formatos distintos", "8 duplicados reconciliados"],
    },
    sim=dict(
        pregunta="¿Cómo se normalizan tres formatos distintos del mismo hecho?",
        campos=["canal", "formato", "incidente", "severidad"],
        mecanismo=("Reconciliación entre canales", "La misma entidad entregada por dos socios se fusiona por clave lógica y se cuenta una vez, dejando constancia del duplicado."),
        registros=[
            {"d": ["Socio A", "XML", "INC-01", "alta"], "e": "ok"},
            {"d": ["Socio B", "TSV en ZIP", "INC-02", "media"], "e": "ok"},
            {"d": ["Socio C", "ancho fijo GZIP", "INC-03", "baja"], "e": "ok"},
            {"d": ["Socio B", "TSV en ZIP", "INC-01", "alta"], "e": "tardío", "m": "duplicado entre canales: se fusiona"},
            {"d": ["Socio C", "ancho fijo GZIP", "INC-04", "ninguna"], "e": "rechazado", "m": "severidad fuera del dominio"},
        ],
        gold=("Incidentes por severidad", ["Severidad", "Incidentes"],
              [["alta", "1"], ["media", "1"], ["baja", "1"]]),
    ),
)


caso(
    num="09", slug="webhook", titulo="API con webhook firmado", familia="Adquisición",
    resumen="En vez de preguntar cada cinco minutos si hay novedades, el proveedor avisa. "
            "Eso invierte la responsabilidad: ahora hay que exponer un extremo, verificar "
            "que quien llama es quien dice ser y responder rápido sin perder nada.",
    contenido=[
        "Diferencia entre sondeo y suscripción, y cuándo conviene cada uno.",
        "Verificación de firma HMAC: por qué el secreto no viaja y la firma sí.",
        "Por qué un extremo de recepción debe aceptar rápido y procesar después.",
        "Reintentos del proveedor y por qué la recepción tiene que ser idempotente.",
        "Contratos alternativos: GraphQL, OData y SOAP frente a REST.",
    ],
    implementacion=[
        ("Servidor real", "Se levanta un `ThreadingHTTPServer` en `127.0.0.1` con puerto efímero: HTTP auténtico, no una simulación."),
        ("Firma", "El emisor calcula HMAC sobre el cuerpo y lo manda en una cabecera; el receptor recalcula y compara antes de aceptar."),
        ("Recepción", "Se responde `202 Accepted` y se conservan los bytes aceptados en Raw."),
        ("Contratos alternativos", "Se interpretan además tres respuestas de ejemplo con forma GraphQL, OData y SOAP."),
        ("Silver", "Identificador único de alerta y tipo validados."),
        ("Gold", "Conteo de alertas, que alimenta el caso integrador."),
    ],
    software=[
        ("`http.server` (`ThreadingHTTPServer`)", "Servidor HTTP real en bucle local."),
        ("`hmac` y `hashlib`", "Firma y verificación con comparación en tiempo constante."),
        ("`urllib`", "Emisor que publica el evento firmado."),
        ("PyArrow", "Contrato de las alertas."),
    ],
    hardware="Un extremo de recepción se dimensiona por eventos por segundo y por el "
             "tiempo máximo de respuesta que tolera el proveedor. Si se procesa dentro de la "
             "petición, la latencia del destino se convierte en latencia del emisor.",
    produccion=[
        ("API Gateway + Lambda, Azure Functions, Cloud Run", "Recepción gestionada con escalado automático."),
        ("Kafka, SQS, Pub/Sub", "Encolar el evento aceptado y procesarlo fuera de la petición."),
        ("FastAPI tras un proxy inverso", "Cuando se opera la recepción en infraestructura propia."),
        ("Svix, Hookdeck", "Gestión de entrega, reintentos y firma de webhooks como servicio."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 09 --profile demo", "Levanta el servidor, firma y publica tres eventos."),
        ("Mayor volumen", "uv run python -m advanced_lab 09 --profile real", "48 publicaciones por webhook."),
        ("Ver las alertas", "cat runs/demo/gold/09-alerts.json", "El producto final."),
    ],
    problemas=[
        ("No se verifica la firma", "Cualquiera que conozca la URL puede inyectar eventos falsos en el lago.", "HMAC sobre el cuerpo con comparación en tiempo constante, y rechazo con `401` si no cuadra."),
        ("Se procesa dentro de la petición", "Si el destino se ralentiza, el proveedor agota su espera, reintenta y multiplica la carga.", "Aceptar, persistir y encolar; procesar fuera de la petición."),
        ("El proveedor reintenta y duplica", "Un `202` perdido en la red provoca un reenvío del mismo evento.", "Deduplicar por identificador de evento: la recepción tiene que ser idempotente."),
        ("No hay historial de lo recibido", "Si el procesamiento falla, el evento ya no existe en ningún sitio.", "Guardar los bytes aceptados en Raw antes de interpretarlos."),
        ("El extremo queda expuesto sin límite", "Una avalancha, intencionada o no, tumba el servicio.", "Límite de tasa, tamaño máximo de cuerpo y autenticación antes de cualquier trabajo."),
    ],
    nuevas=[
        ("CloudEvents", "Sobre estándar para metadatos de eventos: facilita interoperar entre proveedores.", "Maduro."),
        ("AsyncAPI", "Especificación de interfaces dirigidas por eventos, análoga a OpenAPI.", "En adopción."),
        ("Webhooks con mTLS y firmas rotables", "Autenticación mutua y rotación de secretos sin cortar el servicio.", "Maduro en proveedores grandes."),
    ],
    nube={
        "aws": "API Gateway, Lambda para validar la firma, SQS para desacoplar, S3 para Raw.",
        "azure": "API Management, Functions, Service Bus, ADLS Gen2.",
        "gcp": "Cloud Endpoints o Cloud Run, Pub/Sub, Cloud Storage.",
        "pasos": [
            "Publicar el extremo tras una pasarela con límite de tasa y tamaño máximo.",
            "Validar la firma en el borde y rechazar antes de consumir recursos.",
            "Persistir el cuerpo aceptado y encolar; responder de inmediato.",
            "Procesar desde la cola con reintentos y cola de mensajes fallidos.",
        ],
        "cuidados": [
            "El secreto de firma necesita rotación sin interrupción: dos secretos válidos durante la ventana de cambio.",
            "Una cola de fallidos sin nadie que la vigile es pérdida de datos diferida.",
            "El proveedor no garantiza orden: el consumidor debe tolerar eventos desordenados.",
        ],
    },
    simulado="El HTTP, la firma HMAC y los códigos de estado son **reales**. Lo que no hay "
             "es una pasarela, ni límite de tasa, ni autenticación mutua, ni un proveedor "
             "externo de verdad al otro lado.",
    demo={
        "comando": "uv run python -m advanced_lab 09 --profile demo",
        "esperado": ["6 registros en Bronze", "6 alertas en Silver",
                     "3 publicaciones por webhook firmado", "3 contratos alternativos interpretados"],
    },
    sim=dict(
        pregunta="¿Qué hace el receptor antes de aceptar un evento?",
        campos=["evento", "firma", "tipo", "respuesta"],
        mecanismo=("Firma HMAC", "El secreto nunca viaja: el emisor firma el cuerpo y el receptor recalcula la firma. Si no coincide, el evento se rechaza antes de tocar el lago."),
        registros=[
            {"d": ["ALT-01", "válida", "avería", "202"], "e": "ok"},
            {"d": ["ALT-02", "válida", "retraso", "202"], "e": "ok"},
            {"d": ["ALT-03", "válida", "incidencia", "202"], "e": "ok"},
            {"d": ["ALT-02", "válida", "retraso", "202"], "e": "tardío", "m": "reintento del proveedor: se deduplica"},
            {"d": ["ALT-99", "inválida", "—", "401"], "e": "rechazado", "m": "firma HMAC incorrecta"},
        ],
        gold=("Alertas por tipo", ["Tipo", "Alertas"],
              [["avería", "1"], ["retraso", "1"], ["incidencia", "1"]]),
    ),
)


caso(
    num="10", slug="sql-incremental", titulo="Extracción SQL incremental", familia="Incremental",
    resumen="Una base operativa de activos crece cada día. Releerla entera es caro y "
            "lento; releerla «desde la última fecha» pierde filas en silencio cuando varias "
            "comparten el mismo instante. La solución es un cursor compuesto.",
    contenido=[
        "Por qué un cursor por fecha sola pierde filas y no se nota hasta mucho después.",
        "Cursor compuesto `(updated_at, id)`: orden total y reanudación exacta.",
        "Paginación con tamaño de lote y confirmación del cursor al final.",
        "Diferencia entre extracción incremental y captura de cambios.",
        "Por qué el cursor se guarda fuera del proceso.",
    ],
    implementacion=[
        ("Consulta", "`SELECT` paginado con condición sobre `(updated_at, id)` mayor que el cursor guardado, ordenado por esa misma pareja."),
        ("Raw", "Cada lote de consulta se conserva con su posición."),
        ("Bronze", "Un registro por fila, con el número de lote y la posición dentro del lote."),
        ("Silver", "Instantánea de activos validada contra contrato."),
        ("Control", "El cursor se guarda sólo al terminar la publicación, igual que en el caso 03."),
        ("Gold", "Conteo de activos por estado."),
    ],
    software=[
        ("SQLite", "Base operativa de origen, con consultas reales."),
        ("SQL con cursor compuesto", "Orden total y reanudación sin pérdidas."),
        ("JSON de control", "Persistencia del cursor entre ejecuciones."),
        ("PyArrow", "Contrato e instantánea en Parquet."),
    ],
    hardware="El coste real es el índice: sin un índice sobre `(updated_at, id)` la "
             "consulta escanea la tabla entera en cada lote y el incremental sale más caro "
             "que la carga completa.",
    produccion=[
        ("Airbyte, Fivetran en modo incremental", "Cursor gestionado por el conector."),
        ("dbt snapshots", "Materializar el historial de cambios como dimensión lenta."),
        ("Debezium", "Cuando hace falta capturar bajas, que el cursor por fecha nunca ve."),
        ("Réplica de lectura", "Para no cargar la base de producción con la extracción."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 10 --profile demo", "Extrae 6 filas y guarda el cursor."),
        ("Mayor volumen", "uv run python -m advanced_lab 10 --profile real", "180 filas; cursor final visible en la salida."),
        ("Ver el cursor", "cat runs/demo/control/10-cursor.json 2>/dev/null || ls runs/demo/control/", "La pareja (fecha, id) confirmada."),
    ],
    problemas=[
        ("Dos filas comparten el mismo instante", "Con cursor por fecha sola, `WHERE updated_at > X` salta las filas restantes de ese instante. Se pierden sin error.", "Cursor compuesto `(updated_at, id)` y comparación lexicográfica; es justo lo que implementa este caso."),
        ("El incremental no ve las bajas", "Una fila borrada deja de aparecer en la consulta y el destino conserva un fantasma.", "Borrado lógico con marca en origen, o pasar a CDC por registro de transacciones."),
        ("El reloj del origen se mueve", "Un ajuste de hora o una zona distinta hace que el cursor salte hacia atrás o hacia delante.", "Usar una columna monótona generada por la base, no la hora del cliente."),
        ("Sin índice, el incremental es más caro", "Cada lote escanea la tabla completa.", "Índice sobre la pareja del cursor, verificado con el plan de ejecución."),
        ("El cursor se guarda antes de publicar", "Un fallo entre ambos deja un hueco permanente.", "Guardar el cursor al final, asumiendo repetir el lote si hay caída."),
    ],
    nuevas=[
        ("Tablas de cambios nativas", "Varios motores exponen ya el historial de cambios como una tabla consultable.", "Maduro en Snowflake y Databricks."),
        ("Captura incremental sobre formatos de tabla", "Iceberg y Delta permiten leer sólo las instantáneas nuevas.", "Maduro."),
        ("dbt incremental con `merge`", "Combinar lotes sin reescribir la tabla destino.", "Maduro."),
    ],
    nube={
        "aws": "Glue con marcadores de trabajo, S3 para los lotes, Athena para consultar.",
        "azure": "Data Factory con marca de agua, ADLS Gen2, Synapse.",
        "gcp": "Dataflow o Data Fusion, Cloud Storage, BigQuery.",
        "pasos": [
            "Crear el índice del cursor en el origen antes de nada.",
            "Externalizar el cursor a un almacén de estado del orquestador.",
            "Leer de una réplica para no afectar a la operación.",
            "Combinar los lotes en la tabla destino con una operación `merge`.",
        ],
        "cuidados": [
            "El marcador de trabajo gestionado es cómodo pero opaco: hay que saber reiniciarlo.",
            "Una recarga histórica compite con el incremental por los recursos del origen.",
            "Si el origen no tiene columna fiable de modificación, el incremental no es viable: hay que ir a CDC.",
        ],
    },
    simulado="Nada en el mecanismo: la consulta, la paginación y el cursor son reales. El "
             "origen es SQLite en lugar de una base operativa de producción.",
    demo={
        "comando": "uv run python -m advanced_lab 10 --profile demo",
        "esperado": ["6 filas extraídas", "6 en Silver",
                     "cursor final (2026-12-02T00:00:00Z, A005)"],
    },
    sim=dict(
        pregunta="¿Por qué un cursor por fecha sola pierde filas?",
        campos=["updated_at", "id", "estado", "cursor"],
        mecanismo=("Cursor compuesto", "Se compara la pareja (updated_at, id): con tres filas en el mismo instante, el cursor por fecha sola saltaría las dos últimas."),
        registros=[
            {"d": ["2026-12-01T00:00Z", "A001", "activo", "avanza"], "e": "ok"},
            {"d": ["2026-12-02T00:00Z", "A003", "activo", "avanza"], "e": "ok"},
            {"d": ["2026-12-02T00:00Z", "A004", "mantenimiento", "avanza"], "e": "ok"},
            {"d": ["2026-12-02T00:00Z", "A005", "activo", "confirmado"], "e": "ok"},
            {"d": ["2026-12-02T00:00Z", "A006", "baja", "—"], "e": "rechazado", "m": "las bajas no las ve el incremental"},
        ],
        gold=("Activos por estado", ["Estado", "Activos"],
              [["activo", "3"], ["mantenimiento", "1"]]),
    ),
)


caso(
    num="11", slug="iot", titulo="IoT y mensajería", familia="Incremental",
    resumen="Los buses llevan sensores de temperatura que emiten sin parar. El dato es "
            "pequeño pero constante, la red es mala y el dispositivo no puede guardar mucho. "
            "Aquí entra la cola: desacopla a quien produce de quien consume.",
    contenido=[
        "Por qué una cola desacopla productor y consumidor, y qué problema resuelve eso.",
        "Qué es una posición de lectura y por qué permite reanudar sin perder mensajes.",
        "Diferencia entre MQTT, AMQP y un registro particionado como Kafka.",
        "Telemetría: series de tiempo, frecuencia de muestreo y agregación en el borde.",
        "Por qué el dispositivo no debe hablar directamente con el almacén analítico.",
    ],
    implementacion=[
        ("Productor", "Genera lecturas sintéticas de temperatura por dispositivo y las encola."),
        ("Cola durable", "Tabla SQLite con posición monótona: sobrevive a la caída del proceso."),
        ("Consumidor", "Lee en orden de posición y confirma al final del lote."),
        ("Raw", "Los mensajes consumidos se conservan como captura."),
        ("Silver", "Lecturas validadas con dispositivo, instante y temperatura."),
        ("Gold", "Temperatura media por dispositivo."),
    ],
    software=[
        ("SQLite como cola durable", "Persistencia y orden con la biblioteca estándar."),
        ("JSONL", "Formato de los mensajes capturados."),
        ("PyArrow", "Contrato de la telemetría."),
    ],
    hardware="Aquí sí importa: un dispositivo de borde tiene memoria y batería limitadas. "
             "La frecuencia de muestreo, el tamaño del mensaje y si se agrega antes de "
             "enviar deciden la autonomía y el coste de datos móviles.",
    produccion=[
        ("MQTT (Mosquitto, EMQX)", "Protocolo ligero pensado para redes intermitentes y dispositivos pequeños."),
        ("Apache Kafka, Pulsar, Redpanda", "Registro particionado con retención, cuando hay muchos consumidores."),
        ("AWS IoT Core, Azure IoT Hub, Cloud IoT", "Gestión de dispositivos, identidad y certificados a escala."),
        ("InfluxDB, TimescaleDB", "Almacenes especializados en series de tiempo."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 11 --profile demo", "Produce y consume 6 mensajes."),
        ("Mayor volumen", "uv run python -m advanced_lab 11 --profile real", "400 mensajes, posición final 399."),
        ("Probar MQTT real", "uv run --with 'paho-mqtt>=2.2.0' python optional/real_connectors.py mqtt runs/real/bronze/11/records.jsonl", "Requiere un broker propio en red aislada."),
    ],
    problemas=[
        ("El dispositivo pierde la red", "Sin conexión, las lecturas se pierden si no hay memoria intermedia local.", "Memoria intermedia en el dispositivo con política de descarte explícita; decidir qué se pierde antes de que se pierda."),
        ("La posición se confirma antes de procesar", "Un fallo posterior deja mensajes consumidos pero no publicados.", "Confirmar después de publicar; se duplica, y el duplicado sí se puede deduplicar."),
        ("Un pico desborda al consumidor", "Mil dispositivos emiten a la vez y el retraso crece hasta agotar la retención.", "Escalar por retraso, aplicar contrapresión y alertar sobre el retraso, no sobre la tasa."),
        ("El reloj del dispositivo va mal", "La marca temporal viene del futuro o del pasado y rompe las ventanas.", "Registrar tiempo de dispositivo y de recepción, y usar el segundo como salvaguarda."),
        ("Cada dispositivo manda a máxima frecuencia", "El coste de red y almacenamiento crece sin que mejore la decisión.", "Agregar en el borde y enviar por excepción: no todo dato merece viajar."),
    ],
    nuevas=[
        ("Computación en el borde", "Filtrar y agregar en el dispositivo reduce coste y latencia.", "Maduro."),
        ("Sparkplug B sobre MQTT", "Semántica de estado y descubrimiento para telemetría industrial.", "En adopción en entornos industriales."),
        ("OPC UA sobre MQTT", "Interoperabilidad industrial con modelo de información tipado.", "En adopción."),
    ],
    nube={
        "aws": "IoT Core con reglas, Kinesis o MSK, S3 vía Firehose, Timestream para series.",
        "azure": "IoT Hub, Event Hubs, ADLS Gen2, Data Explorer para series.",
        "gcp": "Pub/Sub, Dataflow, Cloud Storage, Bigtable para series.",
        "pasos": [
            "Dar identidad por dispositivo con certificados y rotación, no una credencial compartida.",
            "Sustituir la cola SQLite por un transporte con particiones y grupos de consumo.",
            "Decidir la retención según cuánto se quiere poder rehacer.",
            "Agregar en el borde lo que no aporte valor en crudo.",
        ],
        "cuidados": [
            "Una credencial compartida entre miles de dispositivos es imposible de revocar selectivamente.",
            "La factura de datos móviles suele superar a la de cómputo: el tamaño del mensaje importa.",
            "Actualizar el firmware de la flota es un proyecto en sí mismo; el formato del mensaje debe ser compatible hacia atrás.",
        ],
    },
    simulado="La mensajería es **una cola SQLite local**. No hay broker, ni particiones, ni "
             "grupos de consumo, ni rebalanceo, ni replicación, ni entrega garantizada entre "
             "nodos. El conector MQTT opcional sí usa un broker real, pero no se ha ejecutado aquí.",
    demo={
        "comando": "uv run python -m advanced_lab 11 --profile demo",
        "esperado": ["6 mensajes en Bronze", "6 en Silver",
                     "posición final 5", "transporte: cola SQLite durable (local)"],
    },
    sim=dict(
        pregunta="¿Cómo se consume una cola sin perder ni repetir mensajes?",
        campos=["offset", "dispositivo", "temperatura", "estado"],
        mecanismo=("Confirmación de posición", "La posición se confirma después de publicar: si el proceso cae antes, el mensaje se vuelve a leer, y el duplicado se resuelve en el destino."),
        registros=[
            {"d": ["0", "BUS-01", "21.4 °C", "consumido"], "e": "ok"},
            {"d": ["1", "BUS-01", "21.9 °C", "consumido"], "e": "ok"},
            {"d": ["2", "BUS-02", "19.8 °C", "consumido"], "e": "ok"},
            {"d": ["3", "BUS-02", "20.1 °C", "consumido"], "e": "ok"},
            {"d": ["4", "BUS-03", "—", "ilegible"], "e": "rechazado", "m": "lectura sin temperatura"},
        ],
        gold=("Temperatura media por dispositivo", ["Dispositivo", "Lecturas", "Media"],
              [["BUS-01", "2", "21.6 °C"], ["BUS-02", "2", "19.9 °C"]]),
    ),
)


caso(
    num="12", slug="object-storage", titulo="Object storage, particiones y compactación", familia="Almacenamiento",
    resumen="La telemetría ya validada hay que guardarla de forma que se pueda consultar "
            "sin leerlo todo. Aquí se decide cómo se nombra cada objeto, cómo se parte por "
            "fecha y por qué miles de archivos diminutos arruinan el rendimiento.",
    contenido=[
        "Qué es un almacén de objetos y en qué se diferencia de un sistema de archivos.",
        "Diseño de la clave del objeto: el prefijo es el índice.",
        "Particionado por fecha y poda de particiones al consultar.",
        "El problema de los archivos pequeños y qué hace la compactación.",
        "Por qué columnar con compresión cambia el coste de leer.",
    ],
    implementacion=[
        ("Diseño de clave", "Las claves se construyen por fecha: `objects/dt=2026-12-01/part-0.parquet`; el prefijo permite descartar particiones sin abrirlas."),
        ("Escritura", "Parquet comprimido con ZSTD, que mejora la relación tamaño/velocidad frente a GZIP."),
        ("Manifiesto", "Se registra clave, tamaño, SHA-256 y número de registros por partición."),
        ("Compactación", "Las partes pequeñas de una misma partición se fusionan en archivos mayores."),
        ("Reconciliación", "La suma de registros del manifiesto se compara con el total de Silver."),
        ("Gold", "Inventario de objetos y reconciliación de filas."),
    ],
    software=[
        ("PyArrow con ZSTD", "Escritura columnar comprimida y lectura por columnas."),
        ("Sistema de archivos local", "Sustituye al almacén de objetos; misma lógica de clave."),
        ("`hashlib`", "Huella por objeto para el manifiesto."),
    ],
    hardware="El equilibrio está entre tamaño de archivo y paralelismo: archivos de 128 a "
             "512 MB suelen ser el punto dulce. Muchos pequeños saturan de peticiones; pocos "
             "enormes impiden repartir el trabajo.",
    produccion=[
        ("Amazon S3, Azure ADLS Gen2, Google Cloud Storage", "Almacén de objetos gestionado con durabilidad replicada."),
        ("MinIO, Ceph", "Almacén compatible con S3 en infraestructura propia."),
        ("Apache Iceberg, Delta Lake", "Compactación y mantenimiento gestionados sobre el almacén."),
        ("Parquet, ORC", "Formatos columnares con estadísticas por bloque."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 12 --profile demo", "Escribe y cataloga las particiones."),
        ("Mayor volumen", "uv run python -m advanced_lab 12 --profile real", "400 filas en 9 objetos."),
        ("Ver el manifiesto", "cat runs/demo/gold/12-object-manifest.json", "Clave, tamaño, hash y filas por partición."),
        ("Probar S3 real", "uv run --with boto3 python optional/real_connectors.py s3 runs/real/silver/11/part.parquet", "Requiere bucket propio; no ejecutado aquí."),
    ],
    problemas=[
        ("Miles de archivos diminutos", "Cada consulta paga una petición por archivo y los metadatos dominan el tiempo total.", "Compactar por partición hasta un tamaño objetivo y evitar escribir por cada mensaje."),
        ("La partición elegida no se usa al filtrar", "Se parte por dispositivo pero siempre se consulta por fecha: no se descarta nada.", "Particionar por la columna por la que realmente se filtra, y medirlo."),
        ("Sobreparticionado", "Partir por hora y por dispositivo genera millones de prefijos con pocos bytes cada uno.", "Partir por la granularidad mínima útil; el resto se resuelve con estadísticas del fichero."),
        ("Se asume un sistema de archivos", "Renombrar un «directorio» en un almacén de objetos no es atómico ni barato: es copiar y borrar.", "Tratar la clave como identificador inmutable y publicar cambios con un puntero, como en el caso 13."),
        ("Nadie borra nada", "Las versiones antiguas y los intentos fallidos se acumulan y la factura crece en silencio.", "Políticas de ciclo de vida y mantenimiento periódico con retención declarada."),
    ],
    nuevas=[
        ("Apache Iceberg con compactación automática", "El mantenimiento deja de ser un trabajo propio y pasa a ser parte de la tabla.", "Maduro y en rápida adopción."),
        ("Clases de almacenamiento inteligentes", "Los objetos migran solos a niveles más baratos según el acceso.", "Maduro."),
        ("Parquet con índices y estadísticas enriquecidas", "Descarte de bloques más fino sin necesidad de más particiones.", "En evolución activa."),
    ],
    nube={
        "aws": "S3 con prefijos por fecha, políticas de ciclo de vida, Athena con poda de particiones.",
        "azure": "ADLS Gen2 con espacio de nombres jerárquico, niveles de acceso, Synapse Serverless.",
        "gcp": "Cloud Storage con clases Nearline y Coldline, BigQuery con tablas externas.",
        "pasos": [
            "Sustituir la ruta local por una clave de objeto, conservando el mismo diseño de prefijo.",
            "Registrar la tabla en el catálogo para que el motor pode particiones.",
            "Programar compactación y limpieza de versiones antiguas.",
            "Aplicar políticas de ciclo de vida acordes a la retención acordada.",
        ],
        "cuidados": [
            "El listado de objetos se factura y es lento con millones de claves: el catálogo evita listar.",
            "Sacar datos de la nube (tráfico de salida) suele costar más que guardarlos.",
            "El cifrado y el versionado de objetos cambian el coste; conviene decidirlos al principio.",
        ],
    },
    simulado="El almacén de objetos es **el sistema de archivos local**. Falta la "
             "durabilidad replicada, la consistencia distribuida, el control de acceso por "
             "objeto y el modelo de coste por petición, que es justamente lo que decide el diseño.",
    demo={
        "comando": "uv run python -m advanced_lab 12 --profile demo",
        "esperado": ["1 objeto en DEMO (9 en REAL)", "400 filas totales en REAL",
                     "compresión ZSTD", "manifiesto con hash por partición"],
    },
    sim=dict(
        pregunta="¿Por qué el diseño de la clave decide el coste de la consulta?",
        campos=["clave del objeto", "filas", "tamaño", "al filtrar por fecha"],
        mecanismo=("Poda de particiones", "El prefijo `dt=` es el índice: una consulta por fecha descarta las demás particiones sin abrirlas."),
        registros=[
            {"d": ["dt=2026-12-01/part-0.parquet", "150", "42 KB", "se lee"], "e": "ok"},
            {"d": ["dt=2026-12-02/part-0.parquet", "150", "41 KB", "se descarta"], "e": "ok"},
            {"d": ["dt=2026-12-03/part-0.parquet", "100", "31 KB", "se descarta"], "e": "ok"},
            {"d": ["dt=2026-12-01/part-1.parquet", "3", "2 KB", "archivo pequeño"], "e": "tardío", "m": "se compacta con part-0"},
            {"d": ["sin prefijo de fecha", "400", "110 KB", "se lee entero"], "e": "rechazado", "m": "sin partición no hay poda"},
        ],
        gold=("Manifiesto de objetos", ["Partición", "Objetos", "Filas"],
              [["2026-12-01", "1", "153"], ["2026-12-02", "1", "150"], ["2026-12-03", "1", "100"]]),
    ),
)


caso(
    num="13", slug="lakehouse", titulo="Lakehouse y versiones de tabla", familia="Almacenamiento",
    resumen="Negocio detecta que una corrección cambia los totales de ayer. ¿Se sobrescribe "
            "y se pierde lo anterior, o se publica una versión nueva y se conserva la "
            "anterior? Esta es la pregunta que responde un formato de tabla.",
    contenido=[
        "Qué añade un formato de tabla sobre un montón de archivos Parquet.",
        "Qué es una instantánea y en qué consiste la consulta histórica.",
        "Publicación atómica mediante puntero: los lectores no ven escrituras a medias.",
        "Por qué ACID multi-escritor es un problema distinto y mucho más difícil.",
        "Mantenimiento: compactación, limpieza de versiones y coste del historial.",
    ],
    implementacion=[
        ("Versión 0", "Se publica el Parquet inicial de pedidos y se registra su hash."),
        ("Corrección", "Se aplica el cambio de negocio y se escribe la versión 1 como archivo nuevo, sin tocar el anterior."),
        ("Puntero", "Un archivo de puntero indica cuál es la versión vigente; cambiarlo es la publicación."),
        ("Historial", "Se conserva el manifiesto de versiones con hash y número de filas."),
        ("Comparación", "Se calculan las diferencias de totales entre v0 y v1."),
        ("Gold", "Historial de instantáneas y diferencias."),
    ],
    software=[
        ("Parquet", "Cada versión es un conjunto inmutable de archivos."),
        ("Puntero en archivo JSON", "Publicación atómica dentro del supuesto de un único escritor."),
        ("`hashlib`", "Identidad verificable de cada versión."),
    ],
    hardware="El historial cuesta espacio: conservar N versiones de una tabla multiplica "
             "el almacenamiento. La política de retención es una decisión económica, no técnica.",
    produccion=[
        ("Delta Lake", "ACID, consulta histórica y evolución de esquema; el ecosistema de Databricks."),
        ("Apache Iceberg", "Formato abierto con evolución de partición y amplio soporte de motores."),
        ("Apache Hudi", "Fuerte en cargas con muchas actualizaciones y *merge on read*."),
        ("Catálogos: Unity, Polaris, Nessie, Glue", "Quien arbitra las confirmaciones entre varios escritores."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 13 --profile demo", "Publica v0 y v1 con su puntero."),
        ("Ver el historial", "cat runs/demo/gold/13-versions.json", "Versiones, hashes y diferencias."),
        ("Probar Delta real", "uv run --with deltalake python optional/real_connectors.py delta runs/real/silver/07/part.parquet", "Confirmación y consulta histórica reales; requiere instalación, no ejecutado aquí."),
    ],
    problemas=[
        ("Se sobrescribe la tabla", "La corrección pisa el dato anterior y ya no se puede reconstruir el informe de ayer ni explicar por qué cambió.", "Versionar: escribir archivos nuevos y mover el puntero; nunca sobrescribir en sitio."),
        ("Un lector ve la tabla a medias", "La escritura directa deja archivos visibles antes de terminar y una consulta devuelve datos incompletos.", "Publicación atómica por puntero o confirmación transaccional del formato de tabla."),
        ("Dos escritores a la vez", "Sin árbitro, el segundo pisa al primero y se pierden confirmaciones.", "Catálogo con control de concurrencia optimista. **Este caso no lo resuelve: asume un único escritor.**"),
        ("El historial crece sin control", "Guardar todas las versiones multiplica la factura.", "Retención declarada y limpieza periódica, sabiendo que eso limita hasta dónde se puede volver atrás."),
        ("La consulta histórica se usa como copia de seguridad", "No lo es: la limpieza borra las versiones antiguas.", "Copias de seguridad aparte, con su propia política y su prueba de restauración."),
    ],
    nuevas=[
        ("Apache Iceberg v3", "Vectores de borrado y actualizaciones más eficientes sobre el lago.", "En adopción."),
        ("Delta UniForm e interoperabilidad de formatos", "Una tabla legible como Delta, Iceberg y Hudi a la vez.", "En adopción; reduce el riesgo de quedar atado a un formato."),
        ("Catálogos abiertos (Polaris, Nessie)", "Control de confirmaciones y ramas sobre el lago, estilo control de versiones.", "En adopción."),
    ],
    nube={
        "aws": "S3 con Iceberg en Glue Catalog, Athena y EMR como motores.",
        "azure": "ADLS Gen2 con Delta en Unity Catalog, Databricks o Fabric.",
        "gcp": "Cloud Storage con Iceberg en BigLake, BigQuery como motor.",
        "pasos": [
            "Sustituir el puntero propio por el registro de confirmaciones del formato de tabla.",
            "Registrar la tabla en un catálogo que arbitre la concurrencia.",
            "Definir retención de instantáneas y programar la limpieza.",
            "Programar compactación para que el historial no degrade la lectura.",
        ],
        "cuidados": [
            "La limpieza rompe la consulta histórica más allá de la retención: hay que anunciarlo a los consumidores.",
            "La concurrencia optimista hace fallar confirmaciones bajo contención: el escritor debe reintentar.",
            "Migrar de un formato a otro es un proyecto, no un cambio de configuración.",
        ],
    },
    simulado="El lakehouse es **un puntero de versión en un archivo, con un único "
             "escritor**. No hay ACID multi-escritor, ni resolución de conflictos, ni "
             "aislamiento de instantánea real, ni compactación coordinada. Es la simulación "
             "que más se diferencia de su equivalente real.",
    demo={
        "comando": "uv run python -m advanced_lab 13 --profile demo",
        "esperado": ["2 versiones publicadas", "versión vigente: 1",
                     "alcance transaccional: puntero en un archivo, un escritor"],
    },
    sim=dict(
        pregunta="¿Qué pasa cuando una corrección cambia los totales de ayer?",
        campos=["versión", "filas", "total", "puntero"],
        mecanismo=("Publicación por puntero", "La versión nueva se escribe aparte y sólo entonces se mueve el puntero. Nadie lee una tabla a medias; la versión anterior sigue consultable."),
        registros=[
            {"d": ["v0", "6", "$7.500", "vigente → después histórica"], "e": "ok"},
            {"d": ["v1", "6", "$7.200", "vigente"], "e": "ok"},
            {"d": ["v0", "—", "consulta histórica", "legible"], "e": "tardío", "m": "se conserva: se puede reconstruir el informe de ayer"},
            {"d": ["v2 (otro escritor)", "6", "$7.300", "conflicto"], "e": "rechazado", "m": "no hay árbitro: un solo escritor"},
        ],
        gold=("Historial de versiones", ["Versión", "Filas", "Total"],
              [["v0", "6", "$7.500"], ["v1 (vigente)", "6", "$7.200"]]),
    ),
)


caso(
    num="14", slug="gobierno", titulo="Gobierno, seguridad y calidad", familia="Gobierno",
    resumen="Los pagos llevan identificadores de tarjeta. ¿Quién puede verlos? ¿De dónde "
            "salió esta tabla? ¿Cumple sus reglas? Sin respuesta a esas tres preguntas, un "
            "lago se convierte en un pantano del que nadie se fía.",
    contenido=[
        "Catálogo, metadatos y linaje: qué es cada cosa y para qué sirve.",
        "Seudonimización con HMAC: por qué no es lo mismo que anonimizar.",
        "Control de acceso basado en roles y en atributos.",
        "Reglas de calidad ejecutables (unicidad, no negatividad) y su evidencia.",
        "Por qué el gobierno se diseña con el dato, no se añade después.",
    ],
    implementacion=[
        ("Contrato y huella", "Se lee el contrato de Silver y la huella del conjunto de origen para fijar el linaje."),
        ("Seudonimización", "El identificador de tarjeta se sustituye por un HMAC con clave; el dato original no cruza a la tabla publicada."),
        ("Política", "Se evalúa una política de roles declarada en JSON y se deja evidencia de qué rol accedió a qué."),
        ("Calidad", "Reglas de unicidad de clave y de no negatividad del importe, con su resultado registrado."),
        ("Catálogo", "Se publica una entrada con esquema, responsable, linaje y clasificación."),
        ("Gold", "Informe de calidad y tabla seudonimizada."),
    ],
    software=[
        ("`hmac` con clave", "Seudonimización reproducible pero no reversible sin la clave."),
        ("JSON", "Catálogo, linaje y política, legibles y versionables."),
        ("PyArrow", "Contrato como artefacto verificable."),
    ],
    hardware="Despreciable. El coste del gobierno es organizativo: alguien tiene que ser "
             "responsable de cada conjunto de datos y mantener la clasificación al día.",
    produccion=[
        ("OpenMetadata, DataHub, Microsoft Purview, Glue Catalog", "Catálogo con búsqueda, clasificación y responsables."),
        ("OpenLineage y Marquez", "Linaje estándar capturado desde los propios trabajos."),
        ("Great Expectations, Soda, dbt tests", "Reglas de calidad ejecutables en la canalización."),
        ("IAM, KMS, Lake Formation, Unity Catalog", "Permisos efectivos, cifrado y gestión de claves."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 14 --profile demo", "Produce catálogo, linaje, calidad y evidencia."),
        ("Ver la calidad", "cat runs/demo/gold/14-quality.json", "Resultado de las reglas."),
        ("Ver el catálogo", "ls runs/demo/catalog/", "Entrada de catálogo y política simulada."),
    ],
    problemas=[
        ("Se confunde seudonimizar con anonimizar", "Un HMAC es reversible si se filtra la clave, y sigue permitiendo correlacionar. Legalmente sigue siendo dato personal.", "Tratar la clave como secreto crítico, rotarla y documentar que el resultado no es anónimo."),
        ("El linaje se documenta a mano", "Se escribe una vez, el proceso cambia y el documento miente desde el segundo despliegue.", "Capturar el linaje desde la ejecución (OpenLineage) y no desde un diagrama."),
        ("Las reglas de calidad no cortan nada", "Se miden, se grafican y nadie actúa; el dato malo llega igual al informe.", "Definir qué regla bloquea la publicación y qué regla sólo avisa, y cumplirlo."),
        ("Los permisos se dan sobre el almacenamiento", "Alguien sin acceso a la tabla lee el archivo directamente en el bucket.", "Permisos en el catálogo y en el almacenamiento, coherentes entre sí: el más laxo es el efectivo."),
        ("Datos personales en entornos de prueba", "Se copia producción a desarrollo «para probar» y el dato personal se multiplica sin control.", "Generación sintética o seudonimización irreversible antes de salir de producción."),
    ],
    nuevas=[
        ("Malla de datos con gobierno federado", "Cada dominio es responsable de su producto, con reglas comunes y cumplimiento automático.", "En adopción; exige madurez organizativa."),
        ("Políticas como código (OPA)", "Los permisos se versionan, se revisan y se prueban como el resto del código.", "Maduro."),
        ("Cifrado y computación que preservan la privacidad", "Permiten calcular sobre datos protegidos sin exponerlos.", "Emergente; aplicable a casos concretos, no general."),
    ],
    nube={
        "aws": "Lake Formation para permisos finos, Glue Catalog, Macie para clasificación, KMS para claves.",
        "azure": "Purview para catálogo y clasificación, Unity Catalog, Key Vault.",
        "gcp": "Dataplex, Data Catalog, DLP API para detección, Cloud KMS.",
        "pasos": [
            "Registrar cada conjunto con responsable, clasificación y contrato.",
            "Emitir linaje desde los trabajos con un estándar abierto.",
            "Llevar la seudonimización a un servicio de claves con rotación y auditoría.",
            "Hacer que una regla crítica de calidad bloquee la publicación.",
        ],
        "cuidados": [
            "La residencia de datos puede obligar a una región concreta: afecta a la arquitectura entera.",
            "Los registros de auditoría también son datos personales y tienen su propia retención.",
            "El derecho de supresión obliga a poder borrar de verdad, incluso en instantáneas históricas.",
        ],
    },
    simulado="El **IAM está simulado**: la política se evalúa en memoria y se registra la "
             "decisión, pero nada impide realmente el acceso al archivo. Un IAM real aplica "
             "permisos efectivos, audita y no se puede eludir leyendo el almacenamiento.",
    demo={
        "comando": "uv run python -m advanced_lab 14 --profile demo",
        "esperado": ["3 registros procesados", "entrada de catálogo publicada",
                     "linaje: base/silver/fare_payments → silver/14",
                     "reglas de unicidad y no negatividad evaluadas"],
    },
    sim=dict(
        pregunta="¿Quién puede ver qué, y cómo se demuestra de dónde viene el dato?",
        campos=["rol", "columna", "decisión", "regla de calidad"],
        mecanismo=("Seudonimización con HMAC", "El identificador de tarjeta se sustituye por su HMAC con clave: reproducible para unir, pero no reversible sin el secreto. No es anonimizar."),
        registros=[
            {"d": ["analista", "route_id", "permitido", "unicidad ✓"], "e": "ok"},
            {"d": ["analista", "amount_clp", "permitido", "no negativo ✓"], "e": "ok"},
            {"d": ["analista", "card_id", "seudonimizado", "—"], "e": "tardío", "m": "sólo ve el HMAC, nunca el original"},
            {"d": ["auditor", "card_id", "permitido", "—"], "e": "ok"},
            {"d": ["invitado", "card_id", "denegado", "—"], "e": "rechazado", "m": "rol sin autorización"},
        ],
        gold=("Informe de calidad", ["Regla", "Resultado"],
              [["clave única", "cumple"], ["importe no negativo", "cumple"], ["linaje registrado", "sí"]]),
    ),
)


caso(
    num="15", slug="orquestacion", titulo="Orquestación y recuperación", familia="Gobierno",
    resumen="Un proceso de varias etapas falla en la segunda. ¿Se repite todo? ¿Se queda a "
            "medias? ¿Alguien se entera? Orquestar es declarar las dependencias y decidir, "
            "antes de que falle, qué pasa cuando falle.",
    contenido=[
        "Qué es un grafo dirigido acíclico de tareas y por qué se declara la dependencia, no el orden.",
        "Reintento con espera creciente: qué errores conviene reintentar y cuáles no.",
        "Diferencia entre tarea idempotente y tarea que no se puede repetir.",
        "Recarga histórica: rehacer un periodo pasado sin romper lo ya publicado.",
        "Por qué el estado de la ejecución tiene que sobrevivir a la caída del proceso.",
    ],
    implementacion=[
        ("Grafo", "Tres etapas encadenadas: extraer → validar → publicar."),
        ("Fallo inyectado", "La etapa de validación falla la primera vez con un error transitorio deliberado."),
        ("Reintento", "Se reintenta la etapa fallida y se registra el intento; el resto no se repite."),
        ("Preparación", "Los resultados intermedios se dejan en JSON de preparación, no en el destino final."),
        ("Publicación", "Sólo al final se publica el total, de forma que un fallo intermedio no deja producto a medias."),
        ("Registro", "Se guarda el estado de cada etapa y el número de reintentos."),
    ],
    software=[
        ("Python con control de excepciones", "Grafo y reintentos explícitos, sin dependencias."),
        ("JSON", "Preparación intermedia y registro de ejecución."),
        ("PyArrow", "Contrato del producto publicado."),
    ],
    hardware="El orquestador casi no consume; lo que consume es lo que lanza. El riesgo "
             "real es de concurrencia: dos ejecuciones solapadas del mismo trabajo sobre el "
             "mismo destino.",
    produccion=[
        ("Apache Airflow", "El estándar más extendido; programación, reintentos y recarga histórica."),
        ("Dagster", "Orientado a activos de datos, con tipado y linaje de primera clase."),
        ("Prefect, Argo Workflows", "Alternativas ligeras o nativas de Kubernetes."),
        ("dbt Cloud, Step Functions, Data Factory", "Orquestación gestionada integrada con el resto de la plataforma."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 15 --profile demo", "Ejecuta el grafo con el fallo inyectado."),
        ("Ver el registro", "cat runs/demo/gold/15-orchestrated-sales.json", "Producto final y estado."),
        ("Ver los estados", "ls runs/demo/orchestration/", "Registro por etapa, con reintentos."),
    ],
    problemas=[
        ("Se reintenta una tarea no idempotente", "El reintento duplica inserciones o vuelve a cobrar algo.", "Hacer idempotente cada tarea (clave lógica, combinación en vez de inserción) antes de permitir reintentos."),
        ("Se reintenta un error permanente", "Un fallo de esquema se reintenta cinco veces con espera creciente y sólo retrasa la alerta.", "Distinguir error transitorio de permanente y fallar rápido en el segundo."),
        ("El estado vive en memoria", "El proceso cae y nadie sabe qué etapas se completaron.", "Persistir el estado fuera del proceso; es lo que aporta un orquestador real frente a este caso."),
        ("Dos ejecuciones se solapan", "El trabajo de hoy empieza antes de que acabe el de ayer y ambos escriben en el mismo destino.", "Exclusión mutua por conjunto de datos y límite de concurrencia por trabajo."),
        ("La recarga histórica pisa lo bueno", "Rehacer un mes sobrescribe particiones correctas con datos parciales.", "Recarga por partición, idempotente, y publicación atómica al final."),
    ],
    nuevas=[
        ("Orquestación orientada a activos", "Se declara el activo de datos que debe existir, no la tarea que hay que correr.", "Maduro en Dagster; influyendo en todo el sector."),
        ("Ejecución dirigida por eventos", "El trabajo arranca cuando llega el dato, no cuando marca el reloj.", "En adopción."),
        ("Contratos de datos en la canalización", "El incumplimiento del contrato detiene el grafo antes de publicar.", "En adopción."),
    ],
    nube={
        "aws": "Managed Workflows for Apache Airflow o Step Functions, con CloudWatch para alertas.",
        "azure": "Data Factory o Databricks Workflows, con Monitor para alertas.",
        "gcp": "Cloud Composer o Workflows, con Cloud Monitoring.",
        "pasos": [
            "Trasladar el grafo a un orquestador con estado persistido y programación.",
            "Declarar reintentos y tiempos límite por tarea, no de forma global.",
            "Definir alertas sobre el retraso del producto, no sólo sobre el fallo de la tarea.",
            "Habilitar recarga histórica por partición desde el primer día.",
        ],
        "cuidados": [
            "Un orquestador gestionado también se cae: el proceso debe poder reanudarse a mano.",
            "Los secretos de las tareas van al gestor de secretos, nunca a las variables del grafo.",
            "Demasiadas alertas equivalen a ninguna: alertar sobre el incumplimiento del contrato de servicio.",
        ],
    },
    simulado="La orquestación es **en proceso**. No hay programador, ni estado persistido, "
             "ni aislamiento entre tareas, ni recarga histórica, ni alertas. Si el proceso "
             "muere, no queda nada que reanudar.",
    demo={
        "comando": "uv run python -m advanced_lab 15 --profile demo",
        "esperado": ["4 registros procesados", "1 reintento registrado",
                     "estado final: success"],
    },
    sim=dict(
        pregunta="¿Qué ocurre cuando una etapa del proceso falla?",
        campos=["etapa", "intento", "resultado", "efecto"],
        mecanismo=("Reintento con publicación al final", "Sólo se repite la etapa que falló. El producto se publica al terminar, de modo que un fallo intermedio nunca deja un resultado a medias."),
        registros=[
            {"d": ["extraer", "1", "correcto", "preparación escrita"], "e": "ok"},
            {"d": ["validar", "1", "error transitorio", "sin efecto"], "e": "rechazado", "m": "fallo inyectado: se reintenta"},
            {"d": ["validar", "2", "correcto", "preparación validada"], "e": "ok"},
            {"d": ["publicar", "1", "correcto", "producto publicado"], "e": "ok"},
        ],
        gold=("Registro de la ejecución", ["Etapa", "Intentos", "Estado"],
              [["extraer", "1", "success"], ["validar", "2", "success"], ["publicar", "1", "success"]]),
    ),
)


caso(
    num="16", slug="dwh-bi", titulo="Data Warehouse y BI", familia="Explotación",
    resumen="El dato ya está limpio, pero una tabla no es un informe. Aquí se modela en "
            "estrella —hechos y dimensiones—, se declara el grano del hecho y se deja listo "
            "lo que una herramienta de BI puede importar sin reinterpretar nada.",
    contenido=[
        "Esquema en estrella: tabla de hechos, dimensiones y por qué se desnormaliza a propósito.",
        "El grano del hecho: una fila por pago, y qué implica eso al agregar.",
        "Dimensiones lentamente cambiantes: tipo 1 frente a tipo 2.",
        "Dimensión de fecha: por qué se construye y no se calcula al vuelo.",
        "Modelo semántico: una definición de métrica para todos los consumidores.",
    ],
    implementacion=[
        ("Carga", "Los pagos y la dimensión de rutas se cargan desde Parquet a SQLite."),
        ("Modelo", "`fact_payment` con grano de un pago, más `dim_route` y `dim_date`."),
        ("Validación", "Se comprueba que cada hecho tenga su dimensión y que el grano se respete."),
        ("Indicadores", "Consultas SQL agregadas que materializan los indicadores."),
        ("Exportación", "CSV de hechos y dimensiones con la forma que Power BI importa directamente."),
        ("Gold", "Base SQLite, archivos de importación e indicadores."),
    ],
    software=[
        ("SQLite", "Almacén analítico del laboratorio."),
        ("SQL", "Modelado y cálculo de indicadores."),
        ("CSV", "Formato de importación para la herramienta de BI."),
        ("PyArrow", "Lectura de Silver."),
    ],
    hardware="Un almacén se dimensiona por concurrencia y por volumen explorado, no por "
             "el tamaño de la tabla: cien analistas haciendo consultas abiertas pesan más "
             "que un lote nocturno enorme.",
    produccion=[
        ("Snowflake, BigQuery, Redshift, Synapse, Fabric", "Almacén en la nube con separación de cómputo y almacenamiento."),
        ("Power BI, Tableau, Looker, Metabase", "Capa de visualización y modelo semántico."),
        ("dbt", "Modelado en estrella versionado y probado."),
        ("DuckDB", "La misma estrella en un nodo cuando el volumen lo permite."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 16 --profile demo", "Construye la estrella y los indicadores."),
        ("Mayor volumen", "uv run python -m advanced_lab 16 --profile real", "300 hechos, $232.500 CLP."),
        ("Ver los indicadores", "cat runs/demo/gold/16-kpis.csv", "Los indicadores calculados."),
        ("Importar en Power BI", "runs/demo/gold/16-powerbi-fact.csv y 16-powerbi-dim-route.csv", "Importar ambos y relacionar por route_id."),
    ],
    problemas=[
        ("Se mezcla el grano en la tabla de hechos", "Filas de pago y filas de resumen diario en la misma tabla: toda suma queda mal.", "Una tabla de hechos, un grano, declarado en la documentación del modelo."),
        ("La dimensión se actualiza en sitio", "Se corrige el nombre de una ruta y los informes históricos cambian retroactivamente.", "Decidir tipo 1 o tipo 2 por atributo. **Este caso implementa tipo 1 y lo declara.**"),
        ("Un hecho se queda sin dimensión", "Una ruta nueva aún no está en la dimensión y el hecho desaparece de la unión interna.", "Miembro desconocido en la dimensión y recuento de huérfanos como indicador de calidad."),
        ("Cada informe define la métrica a su manera", "«Ingreso» significa tres cosas distintas en tres paneles y la dirección deja de creer en ninguno.", "Modelo semántico único; la métrica se define una vez."),
        ("El panel consulta el detalle en vivo", "Cada filtro lanza una consulta cara sobre millones de filas.", "Agregados materializados al grano de consulta y actualización programada."),
    ],
    nuevas=[
        ("Capa semántica independiente del BI", "Las métricas se definen una vez y las consumen Power BI, notebooks y APIs por igual.", "En rápida adopción."),
        ("Almacén directamente sobre el lago", "Consultar Iceberg o Delta sin cargar previamente al almacén.", "Maduro."),
        ("Análisis en lenguaje natural", "Preguntas en lenguaje corriente sobre el modelo semántico.", "Emergente; sólo fiable si el modelo semántico es sólido."),
    ],
    nube={
        "aws": "Redshift o Athena, QuickSight, dbt para el modelado.",
        "azure": "Synapse o Fabric, Power BI con modo directo, dbt.",
        "gcp": "BigQuery, Looker con su capa semántica, dbt.",
        "pasos": [
            "Trasladar el modelo en estrella a dbt con pruebas de unicidad y de relación.",
            "Materializar incrementalmente la tabla de hechos por partición de fecha.",
            "Publicar las métricas en la capa semántica, no en cada informe.",
            "Configurar seguridad por fila antes de dar acceso.",
        ],
        "cuidados": [
            "En un almacén por consumo, un panel con actualización automática puede costar mucho dinero.",
            "La importación duplica el dato en la herramienta de BI: hay que gobernar también esa copia.",
            "La seguridad por fila se diseña con el modelo; añadirla después obliga a rehacerlo.",
        ],
    },
    simulado="El almacén es **SQLite** y el BI es **un CSV listo para importar**. No hay "
             "modelo semántico, ni actualización programada, ni seguridad por fila, ni "
             "concurrencia de usuarios. Power BI no está instalado ni se ha ejecutado.",
    demo={
        "comando": "uv run python -m advanced_lab 16 --profile demo",
        "esperado": ["3 filas de hechos en DEMO (300 en REAL)",
                     "$2.350 CLP en DEMO ($232.500 en REAL)",
                     "archivos de importación para Power BI generados"],
    },
    sim=dict(
        pregunta="¿Cómo se relacionan hechos y dimensiones sin romper el grano?",
        campos=["tabla", "grano", "clave", "filas"],
        mecanismo=("Grano declarado", "La tabla de hechos tiene una fila por pago. Las dimensiones nunca multiplican filas porque se unen por una clave única."),
        registros=[
            {"d": ["fact_payment", "un pago", "payment_id", "3"], "e": "ok"},
            {"d": ["dim_route", "una ruta", "route_id", "2"], "e": "ok"},
            {"d": ["dim_date", "un día", "date", "1"], "e": "ok"},
            {"d": ["fact_payment", "ruta sin dimensión", "R99", "1"], "e": "rechazado", "m": "hecho huérfano: se cuenta aparte"},
        ],
        gold=("Indicadores", ["Indicador", "Valor"],
              [["Ingresos", "$2.350"], ["Pagos", "3"], ["Ticket medio", "$783"]]),
    ),
)


caso(
    num="17", slug="ml", titulo="Machine learning sobre datos del lago", familia="Explotación",
    resumen="Con el histórico de demanda se ajusta un modelo y se predicen los días "
            "siguientes. Lo importante aquí no es el modelo —es una regresión lineal— sino "
            "no hacer trampa: no mirar el futuro al entrenar y comparar contra un baseline.",
    contenido=[
        "Separación temporal entrenamiento/prueba: por qué no vale una división aleatoria.",
        "Fuga de información: cómo se cuela el futuro en el entrenamiento sin darse cuenta.",
        "Por qué un modelo sin baseline no significa nada.",
        "MAE: qué mide y qué no mide.",
        "Deriva: por qué un modelo que funcionaba deja de funcionar.",
    ],
    implementacion=[
        ("Conjunto", "Se construye la serie histórica de demanda diaria."),
        ("División temporal", "El primer 75 % entrena, el 25 % final evalúa; nunca al revés y nunca aleatorio."),
        ("Ajuste", "Regresión por mínimos cuadrados calculada de verdad, con sus parámetros registrados."),
        ("Evaluación", "MAE sobre el tramo de prueba, comparado con un baseline que repite la última observación."),
        ("Silver", "Tabla con día, valor real y valor estimado."),
        ("Gold", "Métricas, parámetros y comparación contra el baseline."),
    ],
    software=[
        ("Álgebra con la biblioteca estándar", "Mínimos cuadrados sin dependencias."),
        ("PyArrow", "Conjunto de entrenamiento y predicciones en Parquet."),
        ("JSON", "Métricas y parámetros del modelo."),
    ],
    hardware="Una regresión no pide nada. El coste real del aprendizaje automático está "
             "en preparar los atributos y en reentrenar: esa es la parte que escala mal, no "
             "el ajuste.",
    produccion=[
        ("scikit-learn", "Modelos clásicos con validación y canalizaciones."),
        ("MLflow", "Registro de experimentos, parámetros, métricas y modelos."),
        ("Feast, Tecton", "Almacén de atributos coherente entre entrenamiento y servicio."),
        ("SageMaker, Azure ML, Vertex AI", "Entrenamiento, registro y despliegue gestionados."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 17 --profile demo", "12 días, ajuste y evaluación."),
        ("Mayor volumen", "uv run python -m advanced_lab 17 --profile real", "90 días, 67 de entrenamiento y 23 de prueba."),
        ("Ver la evaluación", "cat runs/demo/gold/17-evaluation.json", "MAE, parámetros y baseline."),
    ],
    problemas=[
        ("División aleatoria en una serie temporal", "El modelo entrena con días posteriores a los que evalúa; el resultado es excelente y completamente falso.", "División estrictamente temporal; es lo que implementa este caso."),
        ("Fuga por atributos calculados sobre todo el conjunto", "Normalizar con la media global mete información del futuro en el entrenamiento.", "Calcular las estadísticas sólo sobre el tramo de entrenamiento y aplicarlas al de prueba."),
        ("No hay baseline", "Un MAE de 8 no dice nada si repetir el último valor da 7.", "Comparar siempre contra un baseline trivial y publicar ambos."),
        ("Los atributos de entrenamiento no son los de producción", "En producción un atributo no está disponible a tiempo y el modelo recibe otra cosa.", "Almacén de atributos o, como mínimo, el mismo código de preparación en ambos caminos."),
        ("El modelo envejece sin que nadie mire", "Cambia el comportamiento y el error crece mes a mes en silencio.", "Vigilar la deriva de entrada y de predicción, con umbral de reentrenamiento declarado."),
    ],
    nuevas=[
        ("Almacén de atributos", "Elimina la diferencia entre entrenamiento y servicio, que es la causa más común de fallo.", "Maduro."),
        ("Validación temporal deslizante", "Evaluación más honesta en series, con varios cortes sucesivos.", "Maduro; pendiente en este laboratorio."),
        ("Modelos base para series temporales", "Modelos preentrenados que predicen sin ajuste específico.", "Emergente; prometedores, aún poco contrastados en producción."),
    ],
    nube={
        "aws": "SageMaker para entrenar y registrar, Feature Store, S3 para los conjuntos.",
        "azure": "Azure ML con registro de modelos y puntos de servicio gestionados.",
        "gcp": "Vertex AI con canalizaciones, almacén de atributos y vigilancia de modelos.",
        "pasos": [
            "Versionar el conjunto de entrenamiento junto con el código que lo genera.",
            "Registrar cada experimento con sus parámetros y métricas.",
            "Publicar el modelo en un registro con etapas y aprobación.",
            "Instrumentar la vigilancia de deriva antes de servir predicciones.",
        ],
        "cuidados": [
            "Un modelo sin conjunto de entrenamiento versionado no es reproducible, y por tanto no es auditable.",
            "El coste de inferencia en continuo suele superar al de entrenamiento.",
            "Si la predicción afecta a personas, hacen falta explicabilidad y revisión de sesgo, no sólo exactitud.",
        ],
    },
    simulado="Nada en el método: el ajuste por mínimos cuadrados, la división temporal y "
             "el MAE son reales. Lo que no hay es registro de experimentos, almacén de "
             "atributos, vigilancia de deriva ni despliegue del modelo.",
    demo={
        "comando": "uv run python -m advanced_lab 17 --profile demo",
        "esperado": ["12 días en Bronze", "9 de entrenamiento y 3 de prueba",
                     "MAE 3,63 comparado con el baseline"],
    },
    sim=dict(
        pregunta="¿Cómo se evita que el modelo mire el futuro?",
        campos=["día", "uso", "real", "estimado"],
        mecanismo=("División temporal", "Los primeros días entrenan y los últimos evalúan. Una división aleatoria dejaría días futuros en el entrenamiento y el resultado sería falso."),
        registros=[
            {"d": ["día 1", "entrenamiento", "40", "—"], "e": "ok"},
            {"d": ["día 5", "entrenamiento", "48", "—"], "e": "ok"},
            {"d": ["día 9", "entrenamiento", "56", "—"], "e": "ok"},
            {"d": ["día 11", "prueba", "61", "59,4"], "e": "tardío", "m": "no se usa para ajustar"},
            {"d": ["día 12", "prueba (aleatoria)", "63", "—"], "e": "rechazado", "m": "división aleatoria: fuga temporal"},
        ],
        gold=("Evaluación", ["Métrica", "Valor"],
              [["MAE del modelo", "3,63"], ["MAE del baseline", "comparado"], ["Días de prueba", "3"]]),
    ),
)


caso(
    num="18", slug="documentos", titulo="Documentos no estructurados", familia="No tabular",
    resumen="Los manuales de mantenimiento y los partes de operación son PDF y texto. No "
            "tienen filas ni columnas, pero contienen información valiosa. El reto es "
            "extraerla sin perder de dónde salió cada párrafo.",
    contenido=[
        "Qué significa que un dato sea no estructurado y por qué la procedencia importa más aún.",
        "PDF con capa de texto frente a PDF escaneado: por qué uno se lee y el otro necesita OCR.",
        "Extracción por página y conservación de la ubicación exacta.",
        "Por qué el tipo declarado de un archivo no basta y hay que comprobar el contenido.",
        "Troceado: por qué se corta un documento y cómo afecta a la recuperación posterior.",
    ],
    implementacion=[
        ("Captura", "Los bytes de cada documento se conservan íntegros en Raw con su hash."),
        ("Extracción", "pypdf recorre el PDF página a página; el texto plano se lee como UTF-8."),
        ("Bronze", "Un registro por página, con identificador de documento, número de página y ruta original."),
        ("Silver", "Texto, página y procedencia validados contra contrato."),
        ("Límite declarado", "Si el PDF no tiene capa de texto, la salida lo indica: `\"ocr\": \"not performed\"`."),
        ("Gold", "Inventario de documentos y páginas, que alimenta el caso 19."),
    ],
    software=[
        ("pypdf", "Extracción de texto por página de PDF reales."),
        ("Lectura UTF-8", "Documentos de texto plano."),
        ("`hashlib`", "Identidad del documento."),
        ("PyArrow", "Contrato del corpus."),
    ],
    hardware="La extracción de texto es intensiva en CPU y el OCR mucho más: un escaneo "
             "de 300 páginas puede tardar minutos y pedir GPU si se usan modelos modernos. "
             "Ese es el factor que decide la arquitectura.",
    produccion=[
        ("Tesseract", "OCR de código abierto para documentos escaneados."),
        ("AWS Textract, Azure Document Intelligence, Google Document AI", "OCR gestionado con comprensión de formularios y tablas."),
        ("Apache Tika", "Extracción unificada de decenas de formatos ofimáticos."),
        ("Unstructured.io, Docling", "Troceado con conciencia de la estructura del documento."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 18 --profile demo", "Lee los PDF y el texto."),
        ("Mayor volumen", "uv run python -m advanced_lab 18 --profile real", "3 documentos, 6 páginas."),
        ("Ver el inventario", "cat runs/demo/gold/18-document-inventory.json", "Documentos, páginas y el aviso de OCR."),
    ],
    problemas=[
        ("El PDF es un escaneo", "No tiene capa de texto; la extracción devuelve vacío sin error y el documento entra «procesado» pero inútil.", "Detectar el texto vacío, marcarlo y encaminarlo a OCR. **Este laboratorio no hace OCR y lo declara en su salida.**"),
        ("Se pierde la ubicación", "Se extrae todo el texto en una cadena y luego no se puede citar de dónde salió una afirmación.", "Conservar documento, página y posición desde Bronze: sin eso no hay atribución posible en el caso 19."),
        ("La extensión miente", "Un `.pdf` que en realidad es una imagen, o un `.txt` en Latin-1.", "Comprobar el contenido real del archivo, no su nombre, y declarar la codificación."),
        ("El troceado parte una frase por la mitad", "Un corte por número de caracteres rompe el sentido y la recuperación empeora.", "Trocear por estructura (párrafo, sección) con solapamiento, no por longitud fija."),
        ("Los documentos contienen datos personales", "Un parte de operación puede llevar nombres, matrículas o direcciones.", "Clasificar y detectar datos sensibles antes de indexar; el caso 14 cubre el mecanismo."),
    ],
    nuevas=[
        ("Modelos de comprensión de documentos", "Entienden tablas, formularios y disposición, no sólo texto corrido.", "Maduro en servicios gestionados."),
        ("Troceado con conciencia de estructura", "Mejora notablemente la recuperación frente al corte por longitud.", "En rápida adopción."),
        ("Modelos multimodales", "Interpretan la página como imagen y texto a la vez, sin OCR previo.", "Emergente; caro pero muy prometedor para documentos difíciles."),
    ],
    nube={
        "aws": "S3 para los binarios, Textract para OCR, OpenSearch para el índice.",
        "azure": "Blob Storage, Document Intelligence, AI Search.",
        "gcp": "Cloud Storage, Document AI, Vertex AI Search.",
        "pasos": [
            "Guardar el binario original y tratarlo siempre como la fuente de verdad.",
            "Encaminar a OCR lo que no tenga capa de texto, en lugar de dejarlo vacío.",
            "Conservar documento, página y posición en cada fragmento extraído.",
            "Clasificar datos sensibles antes de indexar el contenido.",
        ],
        "cuidados": [
            "El OCR se factura por página: un corpus histórico grande es una partida de coste a planificar.",
            "Los documentos suelen ser lo más sensible de una organización: el control de acceso es prioritario.",
            "La calidad del OCR condiciona todo lo que venga después; conviene medirla con un conjunto de referencia.",
        ],
    },
    simulado="**No hay OCR.** Los PDF del laboratorio tienen capa de texto y pypdf los lee "
             "de verdad; un escaneo quedaría vacío y el propio caso lo declara.",
    demo={
        "comando": "uv run python -m advanced_lab 18 --profile demo",
        "esperado": ["2 documentos en DEMO (3 en REAL)", "3 páginas extraídas",
                     "aviso explícito: OCR no realizado"],
    },
    sim=dict(
        pregunta="¿Cómo se extrae texto sin perder de dónde salió?",
        campos=["documento", "página", "tipo", "texto extraído"],
        mecanismo=("Procedencia por página", "Cada fragmento conserva documento, página y ruta original. Sin eso, el caso 19 no podría citar la fuente de una respuesta."),
        registros=[
            {"d": ["maintenance.pdf", "1", "PDF con texto", "sí"], "e": "ok"},
            {"d": ["maintenance.pdf", "2", "PDF con texto", "sí"], "e": "ok"},
            {"d": ["operations.pdf", "1", "PDF con texto", "sí"], "e": "ok"},
            {"d": ["routes.txt", "1", "texto UTF-8", "sí"], "e": "ok"},
            {"d": ["escaneo.pdf", "1", "PDF sin capa de texto", "vacío"], "e": "rechazado", "m": "necesitaría OCR: no se realiza"},
        ],
        gold=("Inventario de documentos", ["Documento", "Páginas"],
              [["maintenance.pdf", "2"], ["operations.pdf", "1"], ["routes.txt", "1"]]),
    ),
)


caso(
    num="19", slug="rag", titulo="Recuperación y RAG", familia="No tabular",
    resumen="Alguien pregunta en lenguaje corriente y el sistema debe encontrar los "
            "párrafos pertinentes del corpus y responder citando la fuente. La parte difícil "
            "no es generar la respuesta: es recuperar bien y poder demostrar de dónde salió.",
    contenido=[
        "Qué es la generación aumentada por recuperación y qué problema resuelve.",
        "Vectorización por frecuencia de términos y similitud coseno: el mecanismo base.",
        "Diferencia entre búsqueda léxica (BM25) y búsqueda semántica con embeddings.",
        "Por qué la atribución de la fuente es obligatoria y no un adorno.",
        "Alucinación: por qué ocurre y por qué recuperar bien la reduce pero no la elimina.",
    ],
    implementacion=[
        ("Corpus", "Se parte de los documentos tipados del caso 18, con su página y procedencia."),
        ("Vectorización", "Se tokeniza y se construye el vector de frecuencias de términos de cada fragmento."),
        ("Recuperación", "Se ordena por similitud coseno con la consulta y se seleccionan las tres mejores evidencias."),
        ("Respuesta", "Respuesta extractiva: se devuelven los fragmentos recuperados, no texto inventado."),
        ("Trazabilidad", "Se guarda la consulta, los documentos identificados y su puntuación."),
        ("Generación opcional", "El conector de Ollama permitiría redactar con un modelo local; **no se ha ejecutado aquí**."),
    ],
    software=[
        ("Tokenización y frecuencias propias", "Mecanismo transparente, sin dependencias."),
        ("Similitud coseno", "Ordenación por pertinencia."),
        ("JSON", "Consulta, evidencias y puntuaciones."),
    ],
    hardware="La frecuencia de términos corre en cualquier equipo. Los embeddings "
             "modernos piden GPU para indexar grandes volúmenes, y una base vectorial con "
             "millones de vectores necesita memoria abundante.",
    produccion=[
        ("pgvector, Qdrant, Milvus, Chroma, Weaviate", "Bases de datos vectoriales con índices aproximados."),
        ("OpenSearch y Elasticsearch", "Búsqueda híbrida: léxica y vectorial combinadas."),
        ("Modelos de embeddings", "Representación semántica muy superior a la frecuencia de términos."),
        ("Ollama, vLLM", "Servicio de modelos de lenguaje propio cuando el dato no puede salir."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 19 --profile demo", "Recupera las tres evidencias."),
        ("Ver el resultado", "cat runs/demo/gold/19-retrieval.json", "Consulta, evidencias y puntuaciones."),
        ("Generación con Ollama", "uv run python optional/real_connectors.py ollama runs/real/gold/19-retrieval.json", "Requiere Ollama en local; no ejecutado aquí."),
    ],
    problemas=[
        ("La respuesta no cita la fuente", "El usuario no puede verificarla y el sistema deja de ser auditable.", "Devolver siempre documento, página y fragmento; es lo que permite la procedencia del caso 18."),
        ("La frecuencia de términos no capta sinónimos", "Preguntar por «avería» no encuentra el párrafo que dice «falla».", "Embeddings semánticos o búsqueda híbrida. **Este caso usa frecuencia de términos y lo declara.**"),
        ("Se recupera mal y el modelo rellena", "Con evidencias malas, un modelo generativo inventa con total aplomo.", "Medir la recuperación antes de añadir generación, y negarse a responder sin evidencia suficiente."),
        ("El troceado rompe el contexto", "El fragmento recuperado no contiene la frase que da sentido a la respuesta.", "Trocear por estructura con solapamiento y devolver contexto alrededor del fragmento."),
        ("El índice se queda obsoleto", "El documento cambia y el índice sigue devolviendo la versión antigua.", "Reindexar al cambiar el origen y versionar el índice junto con el corpus."),
    ],
    nuevas=[
        ("Búsqueda híbrida con reordenación", "Combinar léxica y semántica y reordenar con un modelo mejora mucho la precisión.", "Maduro."),
        ("RAG con grafos", "Usar relaciones entre entidades para responder preguntas que un fragmento suelto no resuelve.", "Emergente."),
        ("Marcos de evaluación de RAG", "Medir fidelidad, pertinencia y atribución en lugar de confiar en la impresión.", "En rápida adopción; imprescindible antes de producción."),
    ],
    nube={
        "aws": "Bedrock Knowledge Bases, OpenSearch Serverless, S3 para el corpus.",
        "azure": "AI Search con vectorial, Azure OpenAI, Blob Storage.",
        "gcp": "Vertex AI Search, Cloud Storage, embeddings gestionados.",
        "pasos": [
            "Sustituir la frecuencia de términos por embeddings y una base vectorial.",
            "Añadir búsqueda híbrida y una fase de reordenación.",
            "Conservar la atribución de extremo a extremo, desde el fragmento hasta la respuesta.",
            "Montar un conjunto de evaluación antes de exponer el sistema a usuarios.",
        ],
        "cuidados": [
            "Enviar documentos a un modelo gestionado es sacar datos de la organización: hay que revisarlo legalmente.",
            "El coste crece con el número de fragmentos enviados en cada consulta.",
            "Los permisos del usuario deben aplicarse a la recuperación: nadie debe recuperar lo que no puede leer.",
        ],
    },
    simulado="La recuperación es **por frecuencia de términos con similitud coseno**, no "
             "por embeddings semánticos; no hay base vectorial ni índice aproximado. La "
             "generación con modelo de lenguaje es opcional y **no se ha ejecutado**.",
    demo={
        "comando": "uv run python -m advanced_lab 19 --profile demo",
        "esperado": ["3 evidencias recuperadas", "método: coseno sobre frecuencia de términos",
                     "cada evidencia con su documento y página"],
    },
    sim=dict(
        pregunta="¿Cómo se recupera la evidencia y se cita la fuente?",
        campos=["fragmento", "documento", "página", "similitud"],
        mecanismo=("Similitud coseno", "Se compara el vector de la consulta con el de cada fragmento. Se devuelven los tres mejores, cada uno con su documento y página."),
        registros=[
            {"d": ["procedimiento de mantenimiento…", "maintenance.pdf", "1", "0,82"], "e": "ok"},
            {"d": ["revisión de frenos cada…", "maintenance.pdf", "2", "0,64"], "e": "ok"},
            {"d": ["parte de operación diario…", "operations.pdf", "1", "0,41"], "e": "ok"},
            {"d": ["catálogo de rutas…", "routes.txt", "1", "0,08"], "e": "tardío", "m": "por debajo del corte: no se usa"},
            {"d": ["respuesta sin evidencia", "—", "—", "—"], "e": "rechazado", "m": "sin fuente no se responde"},
        ],
        gold=("Respuesta con atribución", ["Evidencia", "Fuente", "Similitud"],
              [["1.ª", "maintenance.pdf p.1", "0,82"], ["2.ª", "maintenance.pdf p.2", "0,64"], ["3.ª", "operations.pdf p.1", "0,41"]]),
    ),
)


caso(
    num="20", slug="geodatos", titulo="Geodatos", familia="No tabular",
    resumen="Las paradas tienen coordenadas. Parece una tabla con dos números más, pero no "
            "lo es: el orden de los ejes, el sistema de referencia y el tipo de geometría "
            "deciden si el mapa sale bien o las paradas aparecen en el océano.",
    contenido=[
        "GeoJSON: colección de entidades, geometría y propiedades.",
        "El orden es longitud y luego latitud, al revés de como se dice en voz alta.",
        "Sistema de referencia: WGS84 frente a proyecciones métricas, y por qué importa al medir.",
        "Índices espaciales: por qué una consulta por proximidad necesita algo más que un B-tree.",
        "Vectorial frente a ráster: qué problema resuelve cada uno.",
    ],
    implementacion=[
        ("Captura", "El GeoJSON original se conserva íntegro en Raw."),
        ("Lectura", "Se recorre la colección de entidades, se comprueba que cada geometría sea de tipo `Point` y se extraen sus propiedades."),
        ("Validación", "Se verifica el rango: longitud entre −180 y 180, latitud entre −90 y 90, y se declara el orden de los ejes."),
        ("Bronze", "Una entidad por registro, con su posición en la colección."),
        ("Silver", "Longitud, latitud y ruta validados contra contrato."),
        ("Gold", "Paradas por ruta, insumo del caso integrador."),
    ],
    software=[
        ("`json`", "GeoJSON es JSON con una estructura acordada."),
        ("Validación de rango propia", "Comprobación explícita de coordenadas."),
        ("PyArrow", "Contrato de las paradas."),
    ],
    hardware="Los puntos no piden nada. El ráster sí: una imagen satelital de una región "
             "ocupa gigabytes y su procesamiento se parece más al tratamiento de imagen que "
             "a la analítica tabular.",
    produccion=[
        ("PostGIS", "El estándar en bases relacionales con capacidades espaciales e índices GiST."),
        ("GeoParquet", "Geometrías en formato columnar, interoperable con el lago."),
        ("GeoPandas, GDAL/OGR", "Procesamiento y conversión entre decenas de formatos espaciales."),
        ("WFS/WMS, Mapbox, deck.gl", "Publicación y visualización de capas."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 20 --profile demo", "Lee las paradas y valida rangos."),
        ("Mayor volumen", "uv run python -m advanced_lab 20 --profile real", "100 puntos sintéticos."),
        ("Ver el resultado", "cat runs/demo/gold/20-stops-by-route.json", "Paradas por ruta."),
    ],
    problemas=[
        ("Se invierten longitud y latitud", "GeoJSON exige [lon, lat] pero casi todo el mundo dice «latitud y longitud»; las paradas de Santiago aparecen en China.", "Declarar el orden en el contrato y validar rangos: una latitud de 120 es imposible y delata la inversión."),
        ("Se mezclan sistemas de referencia", "Unos datos en WGS84 y otros en una proyección local: las distancias salen mal sin que nada falle.", "Declarar el sistema de cada conjunto y reproyectar explícitamente antes de operar."),
        ("Se miden distancias en grados", "Un grado de longitud mide distinto en el ecuador que en Punta Arenas.", "Reproyectar a un sistema métrico antes de medir, o usar funciones geodésicas."),
        ("Geometrías inválidas", "Polígonos que se cruzan a sí mismos rompen las operaciones espaciales.", "Validar la geometría al ingerir y repararla o rechazarla, nunca propagarla."),
        ("Consulta por proximidad sin índice", "Comparar cada punto con todos es cuadrático y no escala.", "Índice espacial (GiST, R-tree) o rejilla de teselas."),
    ],
    nuevas=[
        ("GeoParquet", "Lleva las geometrías al lago sin perder interoperabilidad.", "Maduro y en rápida adopción."),
        ("H3 y S2: índices jerárquicos de celdas", "Convierten la proximidad en comparación de cadenas y simplifican la agregación.", "Maduro."),
        ("Apache Sedona", "Procesamiento espacial distribuido sobre Spark.", "Maduro para volúmenes grandes."),
    ],
    nube={
        "aws": "S3 con GeoParquet, Athena con funciones espaciales, Location Service.",
        "azure": "ADLS Gen2, Synapse con datos espaciales, Azure Maps.",
        "gcp": "BigQuery GIS con funciones espaciales nativas, Earth Engine para ráster.",
        "pasos": [
            "Declarar el sistema de referencia como metadato obligatorio del conjunto.",
            "Migrar a GeoParquet para conservar la geometría tipada en el lago.",
            "Indexar con H3 o S2 si la consulta habitual es por proximidad.",
            "Validar y reparar geometrías en la ingesta, no al consultar.",
        ],
        "cuidados": [
            "Los datos de localización de personas son especialmente sensibles y a menudo reidentificables.",
            "El ráster multiplica el coste de almacenamiento: conviene definir resolución y retención.",
            "Las licencias de cartografía de terceros restringen el uso; revisarlas antes de integrarlas.",
        ],
    },
    simulado="Nada en el mecanismo: el GeoJSON es real y la validación de rangos también. "
             "Lo que no hay es índice espacial, reproyección ni operaciones geométricas; "
             "sólo puntos.",
    demo={
        "comando": "uv run python -m advanced_lab 20 --profile demo",
        "esperado": ["4 entidades en DEMO (100 en REAL)",
                     "sistema de referencia: WGS84 lon/lat",
                     "puntos sintéticos validados por rango"],
    },
    sim=dict(
        pregunta="¿Por qué una parada acaba en mitad del océano?",
        campos=["parada", "longitud", "latitud", "validación"],
        mecanismo=("Orden de ejes declarado", "GeoJSON exige [lon, lat]. La validación de rangos detecta la inversión: una latitud de 120 no existe."),
        registros=[
            {"d": ["PAR-01", "-70,65", "-33,45", "en rango"], "e": "ok"},
            {"d": ["PAR-02", "-70,62", "-33,44", "en rango"], "e": "ok"},
            {"d": ["PAR-03", "-70,60", "-33,47", "en rango"], "e": "ok"},
            {"d": ["PAR-04", "-33,45", "-70,65", "ejes invertidos"], "e": "rechazado", "m": "latitud −70,65 fuera del rango válido"},
            {"d": ["PAR-05", "190,0", "-33,45", "fuera de rango"], "e": "rechazado", "m": "longitud mayor que 180"},
        ],
        gold=("Paradas por ruta", ["Ruta", "Paradas"], [["R01", "2"], ["R02", "1"]]),
    ),
)


caso(
    num="21", slug="serving", titulo="Serving y reverse ETL", familia="Explotación",
    resumen="Los indicadores ya calculados tienen que volver a los sistemas operacionales "
            "donde se usan: el CRM, una API, un panel. Devolver el dato al origen es la "
            "última milla, y es donde una escritura repetida puede hacer daño de verdad.",
    contenido=[
        "Qué es reverse ETL y por qué el dato analítico vuelve al sistema operacional.",
        "Idempotencia en la escritura: por qué se usa inserción-o-actualización y no inserción.",
        "Servir un producto de datos por HTTP con contrato explícito.",
        "Control de exposición: qué se publica, a quién y con qué garantía.",
        "Por qué escribir en un sistema operacional es más delicado que leerlo.",
    ],
    implementacion=[
        ("Producto", "Los indicadores por ruta se publican como JSON con su contrato."),
        ("Servicio HTTP", "Se levanta un servidor local real en `127.0.0.1` que sirve el producto."),
        ("Reverse ETL", "Se escribe en un CRM SQLite de laboratorio mediante inserción-o-actualización por `route_id`."),
        ("Idempotencia", "Repetir la escritura deja el mismo número de filas: la clave manda."),
        ("Comprobación", "Se cuentan las filas escritas y se comparan con el producto."),
        ("Gold", "Producto JSON servido y tabla operacional actualizada."),
    ],
    software=[
        ("`http.server`", "Servicio HTTP real del producto."),
        ("SQLite con `INSERT … ON CONFLICT`", "Escritura idempotente por clave."),
        ("JSON", "Formato del producto con su contrato."),
    ],
    hardware="El servicio se dimensiona por concurrencia y latencia, no por volumen. El "
             "reverse ETL, por los límites de la API de destino: muchos CRM admiten unas "
             "pocas llamadas por segundo, y eso marca el ritmo.",
    produccion=[
        ("FastAPI tras un proxy inverso", "Servir productos de datos con contrato y validación."),
        ("API Gateway, APIM, Cloud Endpoints", "Exposición gestionada con autenticación y límite de tasa."),
        ("Hightouch, Census", "Reverse ETL como servicio hacia CRM y herramientas de negocio."),
        ("Compartición de datos (Snowflake, Delta Sharing)", "Compartir sin copiar, cuando el consumidor está en la misma plataforma."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 21 --profile demo", "Sirve el producto y escribe en el CRM."),
        ("Mayor volumen", "uv run python -m advanced_lab 21 --profile real", "5 filas escritas por clave."),
        ("Ver el producto", "cat runs/demo/gold/21-data-product.json", "El JSON servido."),
        ("Ver el destino", "ls runs/demo/serving/", "La tabla operacional resultante."),
    ],
    problemas=[
        ("La escritura no es idempotente", "Un reintento duplica contactos o registros en el CRM, y limpiarlo es un trabajo manual costoso.", "Inserción-o-actualización por clave de negocio; es lo que implementa este caso."),
        ("Se satura la API del destino", "El volcado masivo supera el límite de tasa y el destino empieza a rechazar.", "Lotes, límite de tasa en origen y escritura sólo de lo que cambió."),
        ("Se sobrescribe un dato que el usuario editó", "El analítico pisa un campo que alguien corrigió a mano en el CRM.", "Declarar qué campos son autoritativos del lado analítico y no tocar el resto."),
        ("El producto cambia de forma sin avisar", "Se renombra un campo y el consumidor se rompe en producción.", "Contrato versionado y periodo de compatibilidad antes de retirar la versión anterior."),
        ("Se expone de más", "El producto incluye campos que ese consumidor no debería ver.", "Vista por consumidor y revisión de exposición, no una única tabla para todos."),
    ],
    nuevas=[
        ("Delta Sharing y compartición sin copia", "El consumidor lee la tabla sin que se duplique el dato.", "Maduro dentro de plataformas compatibles."),
        ("Productos de datos con contrato y contrato de servicio", "El producto declara frescura, disponibilidad y responsable.", "En adopción."),
        ("CDC de salida desde el lago", "Publicar sólo los cambios hacia el operacional en lugar de volcar todo.", "En adopción; reduce drásticamente el coste de la última milla."),
    ],
    nube={
        "aws": "API Gateway con Lambda, DynamoDB como capa de servicio, AppFlow hacia el CRM.",
        "azure": "API Management con Functions, Cosmos DB, Data Factory hacia Dynamics.",
        "gcp": "Cloud Run, Firestore, conectores hacia el destino operacional.",
        "pasos": [
            "Publicar el producto tras una pasarela con autenticación y límite de tasa.",
            "Versionar el contrato y anunciar la retirada con antelación.",
            "Escribir sólo los registros que cambiaron, no el conjunto entero.",
            "Registrar cada escritura para poder auditar y revertir.",
        ],
        "cuidados": [
            "Escribir en un sistema operacional puede disparar automatismos de negocio: avisos, correos, flujos de trabajo.",
            "Una reversión no es trivial: conviene poder deshacer un volcado antes de hacerlo.",
            "El contrato de servicio del producto obliga a vigilar su frescura, no sólo su corrección.",
        ],
    },
    simulado="El HTTP y la escritura idempotente son **reales** en local. El «CRM» es una "
             "base SQLite: no hay API de terceros, ni límite de tasa, ni automatismos de "
             "negocio, que es justo lo que hace delicada la última milla.",
    demo={
        "comando": "uv run python -m advanced_lab 21 --profile demo",
        "esperado": ["2 filas escritas en DEMO (5 en REAL)",
                     "servicio HTTP local activo",
                     "repetir la ejecución no duplica filas"],
    },
    sim=dict(
        pregunta="¿Qué pasa si el volcado al CRM se ejecuta dos veces?",
        campos=["route_id", "ingresos", "operación", "filas en destino"],
        mecanismo=("Inserción-o-actualización por clave", "La clave de negocio decide: si la fila existe se actualiza, si no se inserta. Repetir la ejecución deja el mismo número de filas."),
        registros=[
            {"d": ["R01", "$1.600", "insert", "1"], "e": "ok"},
            {"d": ["R02", "$750", "insert", "2"], "e": "ok"},
            {"d": ["R01", "$1.600", "update", "2"], "e": "tardío", "m": "segunda ejecución: actualiza, no duplica"},
            {"d": ["R02", "$750", "update", "2"], "e": "tardío", "m": "segunda ejecución: actualiza, no duplica"},
            {"d": ["R01", "$1.600", "insert ciego", "3"], "e": "rechazado", "m": "sin clave se duplicaría el registro"},
        ],
        gold=("Tabla operacional", ["Ruta", "Ingresos"], [["R01", "$1.600"], ["R02", "$750"]]),
    ),
)


caso(
    num="22", slug="observabilidad", titulo="Logs y observabilidad", familia="Gobierno",
    resumen="La propia plataforma de datos genera datos: registros de solicitudes, "
            "latencias y errores. Tratarlos como un caso más permite saber si el sistema "
            "funciona antes de que lo diga el usuario.",
    contenido=[
        "Registros, métricas y trazas: qué aporta cada señal y por qué no se sustituyen.",
        "Indicador, objetivo y acuerdo de nivel de servicio: la diferencia entre medir y comprometerse.",
        "Percentil 95 por rango más cercano: por qué la media esconde el problema.",
        "Identificador de correlación: seguir una solicitud a través de varios servicios.",
        "Por qué se alerta sobre el síntoma del usuario y no sobre la causa técnica.",
    ],
    implementacion=[
        ("Captura", "El archivo JSONL de registros se conserva íntegro en Raw."),
        ("Interpretación", "Se extraen evento, código de estado y latencia de cada línea."),
        ("Silver", "Tabla de eventos validada con su contrato."),
        ("Indicadores", "Tasa de error y percentil 95 de latencia calculado por rango más cercano, sin interpolar."),
        ("Gold", "Indicadores de nivel de servicio: solicitudes, errores y latencia."),
    ],
    software=[
        ("JSONL", "Formato de registro estructurado, una entrada por línea."),
        ("Cálculo de percentiles propio", "Percentil 95 por rango más cercano, explícito y reproducible."),
        ("PyArrow", "Contrato de los eventos."),
    ],
    hardware="Los registros suelen ser el conjunto más voluminoso de una plataforma: "
             "fácilmente más que los datos de negocio. El muestreo y la retención son "
             "decisiones de coste que hay que tomar pronto.",
    produccion=[
        ("OpenTelemetry", "Estándar para instrumentar registros, métricas y trazas de una sola vez."),
        ("Prometheus y Grafana", "Métricas y visualización; el par más extendido."),
        ("Loki, Elasticsearch, OpenSearch", "Almacenamiento e indexación de registros."),
        ("Datadog, New Relic, Honeycomb", "Observabilidad gestionada con correlación entre señales."),
    ],
    puesta_en_marcha=[
        ("Ejecutar", "uv run python -m advanced_lab 22 --profile demo", "Procesa los registros y calcula indicadores."),
        ("Mayor volumen", "uv run python -m advanced_lab 22 --profile real", "240 eventos, 35 errores, p95 de 95 ms."),
        ("Ver los indicadores", "cat runs/demo/gold/22-sli.json", "Solicitudes, errores y p95."),
    ],
    problemas=[
        ("Se vigila la media de latencia", "La media sale estupenda mientras el 5 % de usuarios sufre esperas de segundos.", "Percentiles (p95, p99), que es lo que calcula este caso; la media casi nunca sirve."),
        ("Los registros no están estructurados", "Texto libre que obliga a expresiones regulares frágiles y rompe el análisis al cambiar un mensaje.", "Registro estructurado con campos fijos desde el primer día."),
        ("No hay identificador de correlación", "Una solicitud atraviesa cinco servicios y no hay forma de seguirla.", "Propagar un identificador de traza por todo el recorrido."),
        ("Se alerta sobre la causa, no sobre el síntoma", "Cien alertas de CPU y ninguna que diga que el usuario no puede pagar.", "Alertar sobre el incumplimiento del objetivo de servicio y usar lo demás para diagnosticar."),
        ("Se guarda todo para siempre", "El coste de los registros supera al del dato de negocio sin que nadie lo note.", "Muestreo, niveles de retención y agregación de lo antiguo a métricas."),
    ],
    nuevas=[
        ("OpenTelemetry como estándar único", "Una instrumentación para las tres señales, sin atarse a un proveedor.", "Maduro y ya dominante."),
        ("Trazas con muestreo por cola", "Guardar las trazas interesantes (lentas o con error) en vez de un porcentaje al azar.", "Maduro."),
        ("Observabilidad de datos", "Vigilar frescura, volumen y distribución de las tablas, no sólo la salud de los servicios.", "En rápida adopción."),
    ],
    nube={
        "aws": "CloudWatch con registros y métricas, X-Ray para trazas, OpenSearch para búsqueda.",
        "azure": "Monitor, Application Insights, Log Analytics.",
        "gcp": "Cloud Logging, Cloud Monitoring, Cloud Trace.",
        "pasos": [
            "Instrumentar con OpenTelemetry en lugar de escribir registros a mano.",
            "Definir los objetivos de servicio del producto de datos y alertar sobre ellos.",
            "Separar retención: registros poco tiempo, métricas agregadas mucho tiempo.",
            "Correlacionar la salud de los trabajos con la frescura de las tablas.",
        ],
        "cuidados": [
            "Los registros pueden contener datos personales: se clasifican y se retienen como cualquier otro dato.",
            "La facturación por volumen ingerido hace que un registro de depuración olvidado sea caro.",
            "Si falla el propio sistema de observabilidad, nadie se entera: conviene una señal mínima independiente.",
        ],
    },
    simulado="Los registros son **un archivo sintético**; no hay instrumentación en vivo, "
             "ni métricas en tiempo real, ni trazas distribuidas, ni alertas. Prometheus y "
             "Grafana se citan como referencia, no están instalados.",
    demo={
        "comando": "uv run python -m advanced_lab 22 --profile demo",
        "esperado": ["8 eventos en DEMO (240 en REAL)",
                     "2 errores en DEMO (35 en REAL)",
                     "p95 de 27 ms en DEMO (95 ms en REAL)"],
    },
    sim=dict(
        pregunta="¿Por qué la media de latencia engaña y el p95 no?",
        campos=["solicitud", "estado", "latencia", "efecto en el indicador"],
        mecanismo=("Percentil 95 por rango más cercano", "Se ordenan las latencias y se toma la posición del 95 %, sin interpolar. La media quedaría en 24 ms y escondería la cola."),
        registros=[
            {"d": ["REQ-01", "200", "12 ms", "dentro del objetivo"], "e": "ok"},
            {"d": ["REQ-02", "200", "15 ms", "dentro del objetivo"], "e": "ok"},
            {"d": ["REQ-03", "200", "18 ms", "dentro del objetivo"], "e": "ok"},
            {"d": ["REQ-04", "500", "27 ms", "cuenta como error"], "e": "rechazado", "m": "error del servidor"},
            {"d": ["REQ-05", "500", "27 ms", "define el p95"], "e": "rechazado", "m": "la cola que la media esconde"},
        ],
        gold=("Indicadores de servicio", ["Indicador", "Valor"],
              [["Solicitudes", "8"], ["Errores", "2"], ["Latencia p95", "27 ms"]]),
    ),
)


caso(
    num="23", slug="integrador", titulo="Caso integrador: torre de control", familia="Integración",
    resumen="Todo lo anterior converge en un único producto por ruta: ingresos, "
            "incidentes, paradas y actividad. Es la prueba de fuego, porque obliga a unir "
            "hechos de granos distintos sin multiplicarlos y a cuadrar el total con el origen.",
    contenido=[
        "Cómo se componen productos de datos que vienen de casos independientes.",
        "Por qué cada hecho se preagrega a su grano antes de unirse con los demás.",
        "Reconciliación de extremo a extremo: el total de la torre contra el Gold inicial.",
        "Dependencias entre casos y qué significa que el orden de ejecución importe.",
        "Qué es una torre de control y qué debe poder responder de un vistazo.",
    ],
    implementacion=[
        ("Dependencias", "El CLI resuelve qué casos deben ejecutarse antes; la torre no inventa dato, consume productos ya publicados."),
        ("Integración", "Se unen por `route_id` indicadores ya agregados: ingresos, incidentes, paradas y actividad."),
        ("Grano", "Cada fuente llega ya al grano de ruta: la unión no multiplica filas."),
        ("Reconciliación", "Los ingresos de la torre se comparan con el Gold de recaudación; la diferencia debe ser cero."),
        ("Producto", "`23-control-tower.csv`, una fila por ruta, legible por dirección."),
        ("Evidencia", "`23-reconciliation.json` publica el resultado de la comprobación."),
    ],
    software=[
        ("PyArrow y SQLite", "Lectura de los productos y agregación final."),
        ("CSV", "Formato del producto ejecutivo."),
        ("JSON", "Evidencia de reconciliación."),
    ],
    hardware="Despreciable en el laboratorio. En producción, lo que se dimensiona es la "
             "ventana: la torre debe estar lista antes de que alguien la mire, y eso es un "
             "compromiso de frescura, no de potencia.",
    produccion=[
        ("Arquitectura medallion distribuida", "Las mismas capas sobre almacenamiento de objetos y motores distribuidos."),
        ("dbt con pruebas de reconciliación", "La comprobación de cuadre como prueba que bloquea el despliegue."),
        ("Capa semántica y BI", "Consumo gobernado con una sola definición de cada métrica."),
        ("Malla de datos", "Cuando cada dominio publica su producto y la torre los compone."),
    ],
    puesta_en_marcha=[
        ("Ejecutar todo", "uv run python -m advanced_lab all --profile demo", "Los 23 casos en orden."),
        ("Instancia de mayor volumen", "uv run python -m advanced_lab all --profile real", "300 pagos, $232.500 CLP, 5 rutas."),
        ("Ver la torre", "column -s, -t runs/real/gold/23-control-tower.csv | head", "Una fila por ruta."),
        ("Ver la reconciliación", "cat runs/demo/gold/23-reconciliation.json", "La evidencia del cuadre."),
    ],
    problemas=[
        ("Se unen productos de distinto grano", "Un producto por ruta y otro por ruta y día: la unión multiplica y los ingresos se inflan.", "Llevar cada fuente al grano de ruta antes de unir, y declararlo."),
        ("No se reconcilia con el origen", "La torre publica un total que no cuadra con recaudación y la dirección pierde la confianza de golpe.", "Comparar siempre contra el Gold inicial y publicar la evidencia junto al producto."),
        ("Una dependencia se ejecuta tarde", "La torre se construye con el producto de ayer de uno de los casos y nadie lo nota.", "Comprobar la frescura de cada insumo y fallar si alguno está obsoleto."),
        ("Una ruta sin actividad desaparece", "La unión interna la elimina y la dirección cree que no existe.", "Partir del catálogo de rutas con unión externa y mostrar ceros explícitos."),
        ("La torre crece sin control", "Cada petición añade una columna hasta que nadie sabe qué mira.", "Pocas métricas, bien definidas, con su responsable y su definición única."),
    ],
    nuevas=[
        ("Contratos entre productos de datos", "Cada caso publica su contrato y la torre falla pronto si alguno lo incumple.", "En adopción."),
        ("Observabilidad de datos sobre la composición", "Vigilar frescura y volumen de cada insumo, no sólo el resultado final.", "En rápida adopción."),
        ("Malla de datos con gobierno federado", "Dominios autónomos que publican productos componibles.", "En adopción; exige madurez organizativa más que tecnológica."),
    ],
    nube={
        "aws": "S3 con Iceberg, Athena o EMR, dbt, QuickSight para la torre.",
        "azure": "ADLS con Delta, Fabric o Databricks, dbt, Power BI.",
        "gcp": "Cloud Storage con Iceberg, BigQuery, dbt, Looker.",
        "pasos": [
            "Publicar cada caso como producto con contrato, responsable y frescura declarada.",
            "Componer la torre a partir de contratos, no de rutas de archivos.",
            "Convertir la reconciliación en una prueba que bloquea la publicación.",
            "Exponer la torre en la capa semántica con una única definición de cada métrica.",
        ],
        "cuidados": [
            "Un producto compuesto hereda la peor frescura y la peor calidad de sus insumos.",
            "La dependencia entre dominios necesita acuerdos de servicio explícitos, no buena voluntad.",
            "El coste se multiplica al recalcular toda la cadena: conviene materializar por partes.",
        ],
    },
    simulado="La composición y la reconciliación son **reales**. Lo simulado es lo que "
             "heredan los casos de origen: CDC por disparadores, cola SQLite, lakehouse con "
             "puntero, IAM evaluado en memoria.",
    demo={
        "comando": "uv run python -m advanced_lab all --profile demo",
        "esperado": ["DEMO: 3 pagos, $2.350 CLP, 2 rutas",
                     "REAL: 300 pagos, $232.500 CLP, 5 rutas, 140 filas Gold",
                     "reconciliación: cuadra"],
    },
    sim=dict(
        pregunta="¿Cómo se compone un producto sin multiplicar los hechos?",
        campos=["ruta", "ingresos", "incidentes", "paradas"],
        mecanismo=("Reconciliación de extremo a extremo", "Los ingresos de la torre se comparan con el Gold de recaudación. Si no cuadra, el producto no se publica."),
        registros=[
            {"d": ["R01", "$1.600", "1", "2"], "e": "ok"},
            {"d": ["R02", "$750", "1", "1"], "e": "ok"},
            {"d": ["R03", "$0", "0", "1"], "e": "tardío", "m": "sin actividad: se muestra con ceros, no desaparece"},
            {"d": ["R01 (unión sin preagregar)", "$4.800", "3", "6"], "e": "rechazado", "m": "grano mezclado: multiplica los hechos"},
        ],
        gold=("Torre de control", ["Ruta", "Ingresos", "Incidentes", "Paradas"],
              [["R01", "$1.600", "1", "2"], ["R02", "$750", "1", "1"]]),
    ),
)
