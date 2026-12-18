# Pruebas retiradas

Desde la beta V05.13 la pestaña 2 dejó de usar la planeación anterior (EDT / WBS, maniobras, secuencia por clic
y animación 4D por pasos): ahora es «Planeación por fases», a partir de la propiedad PHASE del IFC.
La planeación anterior sigue en el código y en los datos de las obras, pero oculta. Estas pruebas usaban su
interfaz; se guardan aquí (fuera de `pruebas/t*.py`, no las corre GitHub) por si esa planeación se recupera.
- t115 (V05.18): maniobras dentro de cada fase; su apartado se retiró de la cinta (el código y las maniobras guardadas se conservan).
- t93 (V05.26): cronograma EDT de la planeación anterior (oculta desde la V05.13).
- t91 (V05.26): lista de etapas dentro de fases de la planeación anterior (su lista ya no se calcula desde la V05.25).
