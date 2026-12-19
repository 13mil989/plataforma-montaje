# Pruebas automáticas de la Plataforma de Montaje

Pruebas de regresión con Playwright y una nube simulada: no tocan la base de datos real.

## Requisitos
```
pip install playwright && playwright install chromium
```

## Cómo correrlas (desde la carpeta raíz del repositorio)
```
python3 -m http.server 8766 &      # sirve index.html en http://localhost:8766
python3 pruebas/t44.py             # cada prueba imprime lo que revisó y termina con "errors []"
```

| Prueba | Qué revisa |
|---|---|
| t24 | Versiones del IFC: la versión en uso queda protegida; borrar una versión borra sus archivos |
| t27 | Destajos: solo piezas montadas; preestimados |
| t28 | Anclaje por GUID: lo trabajado sobrevive al cambiar o borrar el IFC; historial de guardados |
| t30 | Ficha de obra configurable |
| t35, t36 | Accesos por puesto (ver / editar por pestaña) |
| t37 | Obras por usuario y ficha desde la lista de obras |
| t41 | Partidas (bolsas por kg, pieza o lote) |
| t44 | Monto de destajos calculado con Partidas |
| t51 | Sesión que termina mientras se trabaja: aviso y pantalla de entrada sin perder lo capturado |
| t52 | Portal 3D: encuadre, clic derecho, «En línea» con giro, Comparar y menú de pestañas en celular |
| t53 | Tablero de empresa: avance, pronóstico de término y resumen guardado con la obra |
| t54 | Avance con dron: nube PLY, alineación por pares y detección de piezas |
| t55 | Recursos de la empresa: alta manual, machote Excel, recursos en partidas y validación de costos |
| t57 | Remisiones: papelera e historial (quitar marca, remisión o todo, y recuperar)|
| t58 | Fantasma por pestaña, color a mano por pestaña, visor del contratista, contratistas en destajos, aislar destajo, ventana separada|
| t59 | Espacio de trabajo: piezas apagadas, cámara y rejilla por pestaña y al volver a entrar|
| t60 | Reporte de seguimiento de obra: anotaciones ligadas al modelo, fotos, seguimiento en la siguiente visita y reporte PDF|
| t61 | Bolsas alternas en Recursos (alta, pedido desde destajo, pago real, estado de cuenta) e incidencias en la pestaña 5 (piezas, colores, presupuesto, foto de antes, validación que entra a la bolsa) |
| t62 | Almacén e insumos: alta, entrada, solicitud surtida con entrega, semanas que alcanza, aviso de pedir, ajuste por conteo y lista de pedido |
| t63 | Pagos a contratistas: corte semanal en Destajos (destajo obtenido vs nómina), Recursos decide destajo o nómina, anticipo que se amortiza, pago real menor, saldo a favor/en contra; incidencia cobrada al causante |
| t64 | El contratista pide insumos desde el visor (📦); el supervisor aprueba o rechaza en Almacén; al surtir queda «Entregado» |
| t65 | Informe global rápido: peso, semana, proyección, nómina y recursos, obras entregadas con carta de entrega |
| t66 | Fases, etapas e hitos en la planeación: crear, meter pasos por número, arrastrar pasos y fases, ordenar por fase, guardar y recuperar |
| t67 | Vistas guardadas y compartidas: guardar la propia, cargar la de otro usuario (ocultas, colores, rejilla) sin modificarla, copiarla, dejar de compartir y borrar solo la propia |
| t68 | Enlace a la partida desde «Validar partidas» en Recursos: abre 5 · Partidas con la partida activa y sus piezas seleccionadas |
| t69 | Motor de captura de remisiones: cantidad y marca por columnas del encabezado, marcas del modelo, corrección de errores de OCR, aviso de marcas fuera del modelo y lectura de Excel |
| t70 | Comentarios de la obra: contador, publicar ligado a piezas y cámara, responder, ver las piezas, resolver (admin) y filtro, borrar solo lo propio |
| t71 | Ventana separada de la pestaña 5: Destajos, Partidas, Seguimiento, Incidencias y Almacén se consultan al día con la principal; el álbum se abre en la principal |
| t72 | Contratista extra de apoyo con destajo propio: la pérdida (nómina mayor al destajo) sale de la bolsa de pérdidas, no del principal ni en su contra |
| t73 | Pendientes de la obra en el visor del contratista y en la pestaña 9: observaciones de visitas e incidencias, solo consulta (el contratista solo ve lo suyo), sin notas de planeación ni dinero |
| t74 | El administrador liga la cuenta de un contratista con su nombre en Recursos (Accesos › Usuarios y puestos) |
| t75 | Cada sub-pestaña de 5 Montaje (Montaje, Destajos, Partidas…) guarda y retoma sus propias piezas apagadas, colores y cámara |
| t76 | Rueda del ratón normalizada (100/300 px, líneas, ráfagas) y pellizco del touchpad dan el mismo zoom; velocidad del zoom ajustable |
| t56 | Juego oculto: activación, catálogo, ciudad con todas las obras, velocidad y turbo, topes y charcos a alta velocidad, choque con obras, llegada, recién llegado a una ronda y reinicio para todos |
| t50 | Sin conexión: borrador en el equipo, aviso, guardado al volver la señal y recuperación al reabrir |

Una prueba pasa si termina con `errors []` y los valores impresos son los esperados.
En Administración → Almacenamiento, «🩺 Revisión de salud» revisa la base de datos real
(permisos, seguridad por filas, coherencia de puestos y tamaños).

## En GitHub
Las pruebas corren solas en cada publicación (Actions → «Pruebas»). Si alguna falla, la publicación queda marcada en rojo.
En las pruebas automáticas los diálogos de confirmación se aceptan solos (igual que antes con las ventanas del navegador).
| t76 | Rueda del ratón normalizada (100/300 px, líneas, ráfagas) y pellizco del touchpad dan el mismo zoom; velocidad del zoom ajustable |
| t77 | Zoom propio con la rueda: hacia la pieza, la caja del modelo o el piso bajo el cursor; mismo paso con cualquier ratón y centro de giro lejano |
| t78 | Inicio: panel de obras ajustable arrastrando su borde, se recuerda, doble clic lo restablece |
| t79 | Navegación tipo Trimble Connect: girar alrededor del punto del clic (queda fijo en pantalla), clic selecciona, rueda presionada desplaza, doble clic centra la pieza |
| t83 | Tema «Windows 10 · vidrio con degradado»: aparece en 🎨, degradado fijo con paneles de vidrio, el visor 3D sin teñir (claro y oscuro), se guarda por usuario en la nube y se trae al volver a entrar |
| t81 | Sin renglón propio para las sub-pestañas: en la pestaña 1 van en la barra del visor y en la 5 al inicio de la barra de la sub-pestaña activa |
| t82 | 👻 Fantasma prende y apaga bien en la pestaña 1 y en cada sub-pestaña de Montaje, también al cambiar de pestaña |
| t80 | 👻 Fantasma se activa y desactiva en cada sub-pestaña de Montaje con visor (Destajos, Partidas, Seguimiento, Incidencias, Almacén), dos rondas |
| t84 | Inicio: navegación como el visor (rueda hacia el punto bajo el cursor, girar alrededor del punto del clic, rueda presionada desplaza) |
| t85 | Copia local de todos los modelos abiertos: volver a abrir no descarga y se conservan los de otras obras; indicador en Espacio de trabajo |
| t86 | Modelo ya procesado en el equipo: la segunda vez se cargan la malla y el índice sin triangular ni leer el IFC; mismos datos; Liberar lo borra |
| t87 | Rueda de herramientas tipo Revit: N la abre en el ratón, centro Pieza/Ensamble, 7 botones con herramientas de la barra (listas con sus opciones), clic derecho para cambiar, se recuerda, Esc |
| t88 | Acotar como Trimble Connect: panel, marcas de ajuste, vista previa, componentes X·Y·Z, puntos morados que se arrastran, lista con borrar, unidades, ángulo |
| t89 | Selección por ventana: no toma piezas ocultas (Ocultar) en Planeación y Montaje |
| t90 | Selección por ventana como AutoCAD con ensambles: izquierda→derecha solo completos dentro, derecha→izquierda todo lo que toca (modelo nave_ensambles.ifc) |
- t91.py — V04.69: planeación tipo Project (Fase → Etapa → Paso), predecesoras FC/CC/FF/CF con desfase, ruta crítica, arrastrar/alargar/ligar en el Gantt, hitos cumplidos al montar
- t92.py — V04.70: armar la planeación por niveles (① fases en todo el modelo, ② aislar fase → etapas, ③ aislar etapa → maniobras individuales o en conjunto), aislar oculta lo demás, hitos con piezas sin maniobra
- t93.py — V04.71: Gantt a pantalla completa; reasignar fase/etapa/maniobra arrastrando renglones (dentro, antes, nivel superior), borrar con 🗑 y Supr, mover fase con todas sus etapas
- t94.py — V04.72: nivel Proyecto (mayor grado): Proyecto → Fase → Etapa → Maniobra en el armado (①–④), la lista y el Gantt; una fase previa entra completa al proyecto; mover/borrar por niveles
- t95.py — V04.73/78: animar por maniobra, etapa, fase, día, semana o mes (fase sin etapas = su propio paso); «Inicio modelo fantasma» (gris muy tenue) o arranque en blanco
- t96.py — V04.75: lista de planeación sin botones ＋ de grupos; condensar / expandir grupos (y todo), se recuerda en el equipo
- t97.py — V04.76: en Proyecto/Fases/Etapas lo no asignado se oculta; «👻 Ver sin asignar» lo muestra en fantasma; Pendientes selecciona aunque esté oculto
- t98.py — V04.77: «⟲ Reiniciar planeación» solo con la palabra BORRAR; borra grupos, maniobras y asignaciones; no toca lo montado
- t99.py — V04.83: dos entornos con el mismo archivo: raíz → montaje70 (autorizada), beta/ → montaje70-pruebas con aviso 🧪; carga librerías en ambos
- t87.py — V04.84: barra del visor tipo cinta (grupos, íconos, menús ▾, acomodo por ancho, ningún botón perdido) y ruedas N/M de 2 capas × 8 gajos
- t100: remisiones PDF — lectura estricta de la tabla y reparto exclusivo en el modelo (la última remisión ya no se queda con las faltantes); lista: condensar/extender todas, solo embarques, ordenar, agregar partida, estado en el modelo; V04.88 columnas de peso unitario y total del ensamble según el modelo (2 decimales)
- t101: remisiones — «Área de extracción» sobre el PDF (solo lo de adentro, todas las páginas, aplicar a las demás) y «Validar» (no se edita, no se borra, «Limpiar todo» la conserva, viaja en el guardado)
- t102: lector OCR de remisiones escaneadas — captura real de Josué (letra ~8 px) y hoja escaneada sintética de 40 renglones (chueca, borrosa, con ruido y recuadro): renglón por renglón, columnas, corrección y verificación por forma contra las marcas del modelo, «Revisar» en lo dudoso; también desde «Área de extracción».
  Requiere los archivos del OCR en /tmp/tess (npm pack tesseract.js@5.1.1 tesseract.js-core@5.1.1 @tesseract.js-data/eng y descomprimir cada uno en x_<archivo>.tgz/) y pdf.js en /tmp/pdfjs (npm pack pdfjs-dist@3.11.174). Datos: pruebas/datos/ocr/ y pruebas/datos/nave_ocr.ifc.
- t103: varios archivos a la vez (formato Tekla: cantidad y marca juntas/separadas, marcas que empiezan con número «2AR-19», encabezado de 2 renglones con «Peso Total»), escaneada 2AR por OCR, PDF sin piezas → remisión vacía, mensajes y avance visibles
- t104: área de extracción por página (la tabla cambia de lugar en cada hoja): áreas propias, páginas sin área heredan la anterior u se omiten, desglose por página, se recuerdan al reabrir
- t105: Montaje — panel de visibilidad: Suministro / Montaje / No suministrado combinables; color del suministro por remisión o uno; color del montaje por fecha (editable por fecha) o uno; se guardan con la obra
- t106: Suministro — al seleccionar piezas en el modelo el panel abre su remisión, resalta el renglón y dice en qué envío llegó (o que no está suministrada)
- t107: al abrir la obra en otra sesión, lo guardado (remisiones, validación y suministro aplicado) se recupera y NO aparece como «cambios sin aplicar»; el modelo sale pintado
- t108: paleta de 15 colores pastel en todos los selectores de color (más el selector normal en «Más colores…»); color elegible para lo NO suministrado en Montaje
- t109: al abrir la obra se ve el suministro del último «Actualizar» (antes la lista de GlobalId memorizada por nombre devolvía el suministro anterior); datos con GlobalId viejo no reemplazan las piezas
- t110: Versiones del IFC sin comparación A/B: lista para cargar nueva versión, trabajar con otra y eliminar; en uso la más reciente
- t111: con conexión lenta la versión nueva llega al volver a abrir (el service worker ya no abandona la descarga; el aviso de versión nueva la deja guardada)
- t112: Reporte de avance en PDF (gerencial: resumen ejecutivo, planta de producción, dirección de montaje); con o sin pesos en el modelo, con la foto del visor
- t113: Capas IFC «Por Fase (PHASE del IFC)»: ocultar, fantasma, aislar, identificar (seleccionar y encuadrar) y colorear cada fase
- t114: pestaña 2 «Planeación por fases» (PHASE del IFC): la planeación anterior queda oculta; en la cinta, la fase en una lista desplegable con 👁 🎯 🔍 ✨ y color, y «Secuencia por fase»; el visor usa todo el ancho
- (t115 → `pruebas/retiradas/`, V05.18: se retiró de la cinta el apartado «Maniobras») maniobras dentro de cada fase («fase-maniobra» 14-1, 14-2…): nueva con la selección, sumar (grupo), quitar, ⚡ Auto, más pesada / más larga (LENGTH), estructura ligera (< 500 kg) fuera, vista por maniobra con etiquetas 3D, reordenar y guardado con la obra
- t116: al abrir la obra el visor muestra siempre el modelo original (con remisiones aplicadas); «🎨 Pintado» sigue funcionando; letreros flotantes por fase (botón «Letreros fase» en la cinta del visor) en las pestañas con visor; fase oculta sin letrero
- t117: pestaña 2 · pasos de montaje «fase-paso»: 🔢 Asignar pasos (clic = siguiente paso, Ctrl + clic = grupo, Alt + clic = quitar, Esc = salir), cada fase empieza en 1, clic real sobre el modelo, secuencia en el panel lateral (fase elegida / todas), números 3D, reordenar, guardado con la obra
- t118: pestaña 2 · «🎯 Solo la fase» (clic y ventana solo toman piezas de la fase a la vista; lo fantasma se atraviesa); color de las piezas con paso (un color elegible / por paso / por fecha); fecha de pasos nuevos y de cada paso; agrupar por fecha; guardado con la obra
- t119: en «Asignar pasos» la fase sigue aislada (sin paso = color de la fase, otras fases en fantasma), la pieza asignada cambia de color (amarillo; el paso elegido en rojo) y lleva su etiqueta; una pieza solo puede tener un paso; al salir, el aislado sigue
- t120: pestaña 3 · «📊 Informe PDF» de suministro: para el cliente (sin aclaraciones, firmas entrega/recibe) o gerencial (con aclaraciones con el fabricante); anexo opcional con el detalle de cada remisión; avance por fase; en piezas si el modelo no trae pesos
- t121: Ctrl+Z / Ctrl+Y y arrastrar pasos; «Solo la fase» en pestañas 1 y 5; pestaña 5 «Montar por paso»; informe de suministro desde la pestaña 4 con vista 3D; etiquetas sin encimarse; pestañas angostas (ícono y número)
- t122: menú «Vistas» con las 7 vistas sin repetidos; menú «Mis vistas» (cargar con un clic, propias y compartidas); la vista guarda y restaura la selección
- t123: ejes del IFC (IfcGrid): posición sobre las columnas, globos, botón «Ejes»; también al abrir desde la copia local (y copias de antes, sin ejes); sin «Deseleccionar» en la cinta
- t124: pestaña 2 en 3 apartados (Fases · Pasos de montaje · Reproducir secuencia) y reproducción por fases completas, pasos del proyecto o pasos de la fase
- t125: árbol Proyecto › Etapas › Fases › Pasos; fase ⇤/⇥/lista de etapas; paso ⇥ (unir al anterior) y ⇤ (separar grupo); se guarda y se deshace
- t126: organizador (tablero): fases arrastradas entre etapas (varias con Ctrl), nueva etapa al soltar, renombrar; pasos: reordenar y unir arrastrando, separar, deshacer, Esc; nombre del proyecto, ⇧ etapa a principal, sub-etapas (⇥, ⇤, arrastrar encabezado, sin ciclos); diagrama de ramificaciones
- t127: apartado 4 (Organizar · Ramificaciones · Gantt); panel = estructura interactiva (clic en etapa/fase/proyecto la ve en el modelo, 👁 🎯 🔍 ✨ por nodo, nombre del proyecto editable); Gantt: filas, fecha por clic, arrastrar, escalas
- t128: la ventana separada lleva todo el programa (planeación por fases, organizador, Gantt) y sincroniza etapas y proyecto con la principal
- t129: «💥 Separar» (vista separada): correas de cubierta arriba y largueros de faldón hacia fuera (mapa de alturas con la geometría real; cubierta escalonada con anexo: muro intermedio hacia el lado abierto, lo encerrado abajo; orientación de la sección: alma vertical = cubierta, alma horizontal = faldón), barra de distancia en vivo, sin mover columnas; la pieza separada se selecciona en su nuevo lugar; separar la selección; «Juntar» regresa exacto
- (t66, t92, t94–t98 → `pruebas/retiradas/`: usaban la planeación anterior de la pestaña 2)
