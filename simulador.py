import re
from sqlalchemy import text, select
from modelos import Perfil, Regla

sitios = {"apuestas":"apuestas", "casino":"apuestas", "adultos":"adultos",
          "premio":"estafa", "sorteo":"estafa", "banco-falso":"phishing",
          "clave":"phishing", "escuela":None, "biblioteca":None, "museo":None}

def validar_perfil(db, codigo):
    if type(codigo) != int or not 0 < codigo <= 2147483647 or not db.get(Perfil, codigo):
        raise ValueError("Perfil inexistente o inválido")

def evaluar(db, codigo, dominio, fecha, origen):
    validar_perfil(db, codigo)
    if not isinstance(dominio, str):
        raise ValueError("Escribe un dominio de prueba")
    dominio = dominio.lower().strip()
    if not re.fullmatch(r"[a-z-]+\.test", dominio) or dominio[:-5] not in sitios:
        raise ValueError("Dominio fuera del catálogo de simulación")
    categoria = sitios[dominio[:-5]]
    if not categoria:
        return {"accion":"permitir", "guardado":False}
    regla = db.scalar(select(Regla).filter_by(perfil_id=codigo, categoria=categoria))
    riesgo = regla.riesgo if regla else "medio"
    accion = regla.accion if regla else "advertir"
    valores = dict(perfil=codigo, sitio=dominio, fecha=fecha, categoria=categoria,
                   riesgo=riesgo, accion=accion, origen=origen)
    db.execute(text("CALL registrar(:perfil,:sitio,:fecha,:categoria,:riesgo,:accion,:origen)"), valores)
    evento = db.scalar(text("SELECT LAST_INSERT_ID()"))
    return dict(id=evento, categoria=categoria, riesgo=riesgo, accion=accion, guardado=True)
