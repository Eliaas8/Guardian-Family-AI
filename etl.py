import csv
from datetime import datetime
from pathlib import Path
from sqlalchemy.exc import IntegrityError
from conexion import Sesion
from simulador import evaluar

def convertir(valor):
    for formato in ("%d/%m/%Y %H:%M","%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(valor.strip(), formato)
        except ValueError:
            continue
    raise ValueError("Fecha inválida")

def importar():
    ruta = Path(__file__).parent / "datos/eventos.csv"
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        if lector.fieldnames != ["perfil_id","dominio","fecha"]:
            raise ValueError("Encabezado incorrecto")
        filas = list(lector)
    print("1. Extracción",len(filas),"filas")
    print("2. Transformación y validación por fila")
    conteo = dict(cargadas=0, duplicadas=0, invalidas=0, seguras=0)
    for numero,fila in enumerate(filas,2):
        try:
            if None in fila or not all(fila.values()):
                raise ValueError("Campos incompletos")
            fecha = convertir(fila["fecha"])
            with Sesion.begin() as db:
                r = evaluar(db,int(fila["perfil_id"]),fila["dominio"],fecha,"csv")
            conteo["cargadas" if r["guardado"] else "seguras"] += 1
        except ValueError as error:
            conteo["invalidas"] += 1
            print("Línea",numero,error)
        except IntegrityError as error:
            if error.orig.args[0] != 1062:
                raise
            conteo["duplicadas"] += 1
            print("Línea",numero,"duplicada")
    print("3. Carga",conteo)

if __name__ == "__main__":
    importar()
