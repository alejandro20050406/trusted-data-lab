# Seguimiento de la auditoría 001

Se aplicaron las propuestas de interfaz 1 a 6, 8 a 11 y 13. Para la 12 se quitaron los textos generales de los encabezados; su validación con el personal sigue pendiente. La 7 se realizó parcialmente: las pruebas y límites se detallan abajo.

- Se añadieron estados de carga y error con reintento para las rutas del área autenticada.
- Inventario distingue una lista vacía de una búsqueda sin coincidencias, permite limpiar la búsqueda y enlaza a registrar una compra cuando no hay insumos.
- El descuento muestra su propósito, sustituye «−N» por «Varios» y presenta etiquetas visibles y errores asociados a los campos.
- Los controles tienen reglas de cursor y el foco de las filas de pacientes usa un contorno interior.
- Las filas de inventario se compactan en escritorio. Los títulos de las tres pantallas son específicos.
- `consultorio/DESIGN.md` registra el propósito de tipografía, iconos, color, composición y densidad. Los valores de color de `app/globals.css` no se cambiaron.

## Verificación

- TypeScript y ESLint terminaron sin errores. Tres pruebas de componentes pasaron: estados vacíos y búsqueda, asociación del error de cantidad y reintento de error.
- Chromium renderizó inicio, inventario y pacientes a 320, 768, 1024 y 1440 px sin desbordamiento horizontal; se revisaron capturas a 320 y 1440 px. Los títulos de las tres rutas coincidieron con sus páginas.
- El servidor de desarrollo no pudo descargar Geist y usó una fuente alternativa. Una prueba de búsqueda de Playwright mostró el punto de ejecución completado, pero el proceso no finalizó y se detuvo; no se considera una batería E2E aprobada.
- Quedan sin comprobar la interacción completa con teclado y lector de pantalla, zoom al 200 %, teclado virtual y dispositivos físicos. Tampoco se pudo validar el contenido con el personal del consultorio. Las capturas de pacientes de esta ejecución corresponden al estado vacío.
