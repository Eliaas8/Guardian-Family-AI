import os
from datetime import datetime, timezone, timedelta
from secrets import compare_digest
from flask import Flask, request, jsonify, render_template
from sqlalchemy import text, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import HTTPException
from conexion import Sesion
from modelos import Regla
from simulador import evaluar, validar_perfil, sitios

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
token = os.environ["TOKEN"]
if len(token) < 20:
    raise RuntimeError("Configura una clave local segura")

@app.before_request
def acceso():
    if request.path.startswith("/api/"):
        clave = request.headers.get("Authorization","")
        if not compare_digest(clave.encode(), ("Bearer " + token).encode()):
            return jsonify(error="Clave incorrecta"), 401

@app.errorhandler(ValueError)
def invalido(error):
    return jsonify(error=str(error)), 400

@app.errorhandler(IntegrityError)
def duplicado(error):
    return jsonify(error="Registro duplicado o relación inválida"), 409

@app.errorhandler(SQLAlchemyError)
def falla_db(error):
    return jsonify(error="Revisa MariaDB y la configuración"), 503

@app.errorhandler(HTTPException)
def error_http(error):
    return jsonify(error=error.description), error.code

def cuerpo(campos):
    datos = request.get_json()
    if not isinstance(datos, dict) or set(datos) != set(campos):
        raise ValueError("Se requiere exactamente " + ", ".join(campos))
    return datos

def consultar(sql):
    with Sesion() as db:
        filas = db.execute(text(sql)).mappings()
        return jsonify([dict(fila) for fila in filas])

@app.get("/")
def inicio():
    return render_template("index.html", sitios=sitios)

@app.get("/api/equipos")
def equipos():
    return consultar("""SELECT q.id, q.nombre equipo, p.nombre perfil, p.id perfil_id,
                     p.tipo, t.nombre tutor FROM equipos q JOIN perfiles p ON p.equipo_id=q.id
                     JOIN tutores t ON t.id=q.tutor_id ORDER BY p.id""")

@app.get("/api/resumen")
def resumen():
    return consultar("""SELECT equipo, CAST(SUM(total) AS SIGNED) eventos,
                     CAST(SUM(bloqueos) AS SIGNED) bloqueos,
                     CAST(SUM(pendientes) AS SIGNED) pendientes
                     FROM v_tablero GROUP BY equipo ORDER BY equipo""")

@app.get("/api/eventos")
def eventos():
    return consultar("""SELECT id,DATE_FORMAT(fecha,'%Y-%m-%d %H:%i:%s') fecha,
                     equipo,perfil,dominio,categoria,riesgo,accion,origen
                     FROM v_detalle ORDER BY id DESC LIMIT 100""")

@app.post("/api/eventos")
def simular():
    datos = cuerpo(["perfil_id","dominio"])
    ahora = datetime.now(timezone(timedelta(hours=-5))).replace(tzinfo=None)
    with Sesion.begin() as db:
        resultado = evaluar(db, datos["perfil_id"], datos["dominio"], ahora, "panel")
        return jsonify(resultado), 201 if resultado["guardado"] else 200

@app.get("/api/alertas")
def alertas():
    return consultar("""SELECT id, perfil,dominio,riesgo FROM v_detalle
                     WHERE atendida IS NULL ORDER BY id DESC""")

@app.put("/api/alertas/<int:codigo>")
def atender(codigo):
    with Sesion.begin() as db:
        parametros = {"id":codigo}
        if not db.scalar(text("SELECT evento_id FROM alertas WHERE evento_id=:id"), parametros):
            return jsonify(error="Alerta inexistente"), 404
        db.execute(text("CALL atender(:id)"), parametros)
        return jsonify(id=codigo, estado="atendida")

@app.get("/api/reglas")
def reglas():
    with Sesion() as db:
        return jsonify([r.datos() for r in db.scalars(select(Regla).order_by(Regla.id))])

@app.route("/api/reglas", methods=["POST"])
@app.route("/api/reglas/<int:codigo>", methods=["GET","PUT","DELETE"])
def gestionar(codigo=None):
    with Sesion.begin() as db:
        if codigo is not None:
            regla = db.get(Regla, codigo)
            if regla is None:
                return jsonify(error="Regla inexistente"), 404
            if request.method == "GET":
                return jsonify(regla.datos())
            if request.method == "DELETE":
                db.delete(regla)
                return jsonify(eliminada=codigo)
        else:
            regla = Regla()
        d = cuerpo(["perfil_id","categoria","riesgo","accion"])
        validar_perfil(db,d["perfil_id"])
        if d["categoria"] not in ("apuestas","adultos","estafa","phishing"):
            raise ValueError("Categoría inválida")
        if d["riesgo"] not in ("medio","alto") or d["accion"] not in ("advertir","bloquear"):
            raise ValueError("Riesgo o acción inválidos")
        regla.perfil_id = d["perfil_id"]
        regla.categoria = d["categoria"]
        regla.riesgo = d["riesgo"]
        regla.accion = d["accion"]
        db.add(regla)
        db.flush()
        return jsonify(regla.datos()), 201 if codigo is None else 200

if __name__ == "__main__":
    app.run(host="127.0.0.1",port=5000)
