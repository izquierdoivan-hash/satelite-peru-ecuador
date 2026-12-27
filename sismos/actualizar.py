"""Actualiza sismos_igp.csv con los reportes del año en curso del IGP (Censis).
Uso: python3 sismos/actualizar.py"""
import csv, datetime as dt, json, pathlib, urllib.request

CSV = pathlib.Path(__file__).with_name("sismos_igp.csv")
URL = "https://ultimosismo.igp.gob.pe/api/ultimo-sismo/ajaxb/{}"


def leer(anio):
    with urllib.request.urlopen(URL.format(anio), timeout=60) as r:
        for x in json.load(r):
            if x["fecha_utc"] and x["hora_utc"]:
                t = dt.datetime.fromisoformat(x["fecha_utc"][:10] + "T" + x["hora_utc"][11:19])
            else:  # algunos reportes solo traen la hora local (UTC-5)
                t = dt.datetime.fromisoformat(x["fecha_local"][:10] + "T" + x["hora_local"][11:19]) + dt.timedelta(hours=5)
            yield [f"{t:%Y-%m-%dT%H:%M:%S}Z", float(x["latitud"]), float(x["longitud"]), round(float(x["profundidad"])),
                   float(x["magnitud"]), " ".join((x["referencia"] or "").split()), x.get("codigo") or ""]


with CSV.open(newline="", encoding="utf-8") as f:
    cab, *filas = csv.reader(f)
# Se vuelve a leer desde el año del último dato, para no perder el cambio de año.
desde = int(filas[-1][0][:4])
nuevas = [q for a in range(desde, dt.datetime.now(dt.timezone.utc).year + 1) for q in leer(a)]
if not nuevas:
    raise SystemExit("El IGP no devolvió datos: no se cambia nada.")
ini = min(q[0] for q in nuevas)
todas = sorted([q for q in filas if q[0] < ini] + nuevas, key=lambda q: q[0])
with CSV.open("w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([cab, *todas])
print(f"{len(filas)} -> {len(todas)} sismos; último: {todas[-1][0]} M{todas[-1][4]} {todas[-1][5]}")
