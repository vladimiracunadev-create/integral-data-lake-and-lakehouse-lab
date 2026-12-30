# Selección de arquitecturas y diseño integral

## Esquema de referencia
```mermaid
flowchart TD
 F1[ERP / CRM / SQL] --> A[Obtención controlada]
 F2[API / IoT / broker] --> A
 F3[Archivos / geo / documentos] --> A
 A --> R[Raw: originales y capturas]
 R --> B[Bronze: parseo y procedencia]
 B --> S[Silver: contrato y calidad]
 S --> G[Gold: datos de negocio]
 G --> W[DW / BI / SQL]
 G --> M[ML y RAG]
 G --> P[API / reverse ETL]
 B -.-> Q[Cuarentena]
 S -.-> Q
 C[Catálogo / IAM / linaje / observabilidad] -.-> R
 C -.-> S
 C -.-> G
```

| Arquitectura | Seleccionar cuando | Cuidado |
|---|---|---|
| ETL hacia DWH | Pocas fuentes tabulares, contratos definidos, BI estable. | Conservar original y auditoría cuando haga falta reprocesar. |
| ELT lake + warehouse | Diversidad, gran volumen, cambios de esquemas y consumo SQL. | Costos de consulta, calidad y catálogo. |
| Medallion lakehouse | Necesidad de refinamiento y gestión consistente de tablas en lake. | La estructura Bronze/Silver/Gold es opcional; transacciones y catálogo no aparecen solo por crear carpetas. |
| Lambda | Lote histórico y vista rápida con requisitos de latencia diferentes. | Duplicación de lógica y reconciliación. |
| Kappa | Flujo de eventos durable y replay para construir vistas. | Retención, estado, reordenamiento, cambios de contrato. |
| Data Mesh | Dominios con autonomía y productos gobernados. | Interoperabilidad y responsabilidades reales. |
| Data Fabric | Necesidad de integración, descubrimiento y acceso heterogéneo gestionado. | No es un único producto ni un sustituto de decisión organizacional. |

## Controles obligatorios del proyecto productivo
Definir propietario y clasificación, contrato versionado, frecuencia de actualización, SLA/SLO, cifrado, acceso mínimo, auditar cambios, cuarentena, idempotencia, backups, RPO/RTO, retención, capacidad de reprocesar, costo de almacenamiento y consultas, pruebas de failover y manejo de secretos.
Ejemplo cuantitativo: volumen diario = registros/segundo × bytes/registro × 86.400. Añadir retención y replicación; estimar costo de almacenamiento y consultas con los precios reales del proveedor. Diferenciar bytes crudos de comprimidos.
