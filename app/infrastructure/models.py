from sqlalchemy import Column, String, Date, Integer, Boolean, Text
from app.infrastructure.database import Base

class Expediente(Base):
    __tablename__ = "expedientes"

    id_expediente = Column(String, primary_key=True, index=True, autoincrement=False)
    fecha_registro = Column(Date, nullable=False)
    tipo_documento = Column(String, nullable=False)
    num_documento = Column(String, nullable=False)
    nombre_solicitante = Column(String, nullable=False)
    dni_solicitante = Column(String, nullable=False)
    asunto = Column(String, nullable=False)
    dirigido_a = Column(String, nullable=False)
    folios = Column(Integer, nullable=False)
    archivado_con = Column(String, nullable=True)
    observaciones = Column(Text, nullable=True)
    activo = Column(Boolean, default=True)
