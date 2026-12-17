# Entornos de la Plataforma de Montaje

| | Versión **autorizada** (usuarios) | Versión de **pruebas** |
|---|---|---|
| Dirección | https://13mil989.github.io/plataforma-montaje/ | https://13mil989.github.io/plataforma-montaje/beta/ |
| Archivos | raíz del repositorio (`index.html`, `sw.js`, `vendor/`, `app/`) | carpeta `beta/` (copia completa) |
| Base de datos (Supabase) | **montaje70** · `hclixocfikqfidduymwc` · datos reales | **montaje70-pruebas** · `fvecdinnaluwlxcihvhj` · obras de prueba |
| Aviso en pantalla | — | franja morada «🧪 PRUEBAS» y título con 🧪 |
| App Android / ícono instalado | abre la autorizada | (se puede instalar aparte desde /beta/: «Montaje 🧪») |

El **mismo** `index.html` sirve para los dos: elige la base de datos por la dirección (`/beta/` → pruebas).
Por eso publicar es solo copiar, sin cambiar nada.

## Flujo de trabajo
1. Todo cambio nuevo se hace y se prueba en `beta/` (pruebas automáticas en `pruebas/` apuntan a `beta/index.html`).
2. Si el cambio toca la base de datos, la migración se aplica primero en **montaje70-pruebas**.
3. Cuando el cambio está autorizado: GitHub › **Actions** › **Publicar versión autorizada** › *Run workflow* › escribir `PUBLICAR`.
   Copia `beta/` a la raíz y deja la etiqueta `autorizada-V04.xx-fecha` (para regresar a una versión anterior si hace falta).
4. Las migraciones probadas se aplican entonces también a **montaje70**.

## Notas
- Las cuentas de usuario son distintas en cada base de datos. En pruebas, la primera cuenta que se registra queda como Administrador.
- Las dos bases se mantienen despiertas con `mantener-activo.yml` (plan gratuito: se pausan tras 7 días sin uso).
- Los respaldos automáticos (`respaldo.yml`) son solo de la base autorizada.
