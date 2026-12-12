"""Respaldo completo de la nube de la Plataforma de Montaje (lo usa .github/workflows/respaldo.yml).
Guarda cada tabla en JSON, la lista de usuarios y todos los archivos de los depósitos, con un resumen.
Uso: SB_URL=... SB_KEY=<service_role> python3 scripts/respaldo.py carpeta_destino"""
import json, os, sys, urllib.request, urllib.parse, datetime

URL, KEY, OUT = os.environ['SB_URL'].rstrip('/'), os.environ['SB_KEY'], sys.argv[1]
H = {'apikey': KEY, 'Authorization': 'Bearer ' + KEY}
TABLAS = ['obras', 'obra_miembros', 'perfiles', 'perfiles_acceso', 'campos_obra', 'estado_obra', 'estado_obra_hist', 'modelos_ifc',
          'fotos', 'documentos', 'remisiones', 'remision_items', 'planeacion', 'montaje', 'obras_respaldo']
DEPOSITOS = ['modelos-ifc', 'fotos-obra', 'documentos-obra']

def pedir(ruta, datos=None, extra=None, crudo=False):
    h = dict(H); h.update(extra or {})
    if datos is not None: h['Content-Type'] = 'application/json'
    r = urllib.request.Request(URL + ruta, data=None if datos is None else json.dumps(datos).encode(), headers=h, method='POST' if datos is not None else 'GET')
    with urllib.request.urlopen(r, timeout=300) as f:
        b = f.read()
        return b if crudo else json.loads(b or b'null')

def guardar(rel, contenido):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f: f.write(contenido if isinstance(contenido, bytes) else json.dumps(contenido, ensure_ascii=False, indent=1).encode())

resumen = {'fecha': datetime.datetime.utcnow().isoformat() + 'Z', 'tablas': {}, 'archivos': {}, 'errores': []}
for t in TABLAS:
    filas, desde = [], 0
    try:
        while True:
            lote = pedir('/rest/v1/%s?select=*' % t, extra={'Range-Unit': 'items', 'Range': '%d-%d' % (desde, desde + 999)})
            filas += lote; desde += 1000
            if len(lote) < 1000: break
        guardar('tablas/%s.json' % t, filas); resumen['tablas'][t] = len(filas)
    except Exception as e: resumen['errores'].append('%s: %s' % (t, e))
try:
    usuarios, pag = [], 1
    while True:
        r = pedir('/auth/v1/admin/users?page=%d&per_page=200' % pag); lote = r.get('users', []) if isinstance(r, dict) else r
        usuarios += [{k: u.get(k) for k in ('id', 'email', 'created_at', 'last_sign_in_at', 'banned_until', 'user_metadata', 'app_metadata')} for u in lote]
        if len(lote) < 200: break
        pag += 1
    guardar('usuarios.json', usuarios); resumen['usuarios'] = len(usuarios)
except Exception as e: resumen['errores'].append('usuarios: %s' % e)

def listar(dep, prefijo=''):
    salida, desde = [], 0
    while True:
        lote = pedir('/storage/v1/object/list/' + dep, {'prefix': prefijo, 'limit': 1000, 'offset': desde, 'sortBy': {'column': 'name', 'order': 'asc'}})
        for o in lote:
            ruta = (prefijo + '/' if prefijo else '') + o['name']
            if o.get('id') is None: salida += listar(dep, ruta)          # carpeta
            else: salida.append((ruta, (o.get('metadata') or {}).get('size', 0)))
        if len(lote) < 1000: break
        desde += 1000
    return salida

for d in DEPOSITOS:
    n = b = 0
    try:
        for ruta, tam in listar(d):
            try:
                guardar('archivos/%s/%s' % (d, ruta), pedir('/storage/v1/object/%s/%s' % (d, urllib.parse.quote(ruta)), crudo=True)); n += 1; b += tam or 0
            except Exception as e: resumen['errores'].append('%s/%s: %s' % (d, ruta, e))
    except Exception as e: resumen['errores'].append('%s: %s' % (d, e))
    resumen['archivos'][d] = {'archivos': n, 'bytes': b}
guardar('resumen.json', resumen)
print(json.dumps(resumen, ensure_ascii=False, indent=1)[:3000])
if resumen['errores']: print('::warning::El respaldo terminó con %d errores (ver resumen.json)' % len(resumen['errores']))
