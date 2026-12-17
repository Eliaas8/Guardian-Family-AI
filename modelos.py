from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Perfil(Base):
    __tablename__ = "perfiles"
    id = Column(Integer, primary_key=True)
    equipo_id = Column(Integer)
    nombre = Column(String(60))
    tipo = Column(String(10))

class Regla(Base):
    __tablename__ = "reglas"
    id = Column(Integer, primary_key=True)
    perfil_id = Column(Integer, ForeignKey("perfiles.id"))
    categoria = Column(String(20))
    riesgo = Column(String(10))
    accion = Column(String(12))

    def datos(self):
        return {"id":self.id, "perfil_id":self.perfil_id, "categoria":self.categoria,
                "riesgo":self.riesgo, "accion":self.accion}
