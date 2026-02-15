from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class ExpedienteBase(BaseModel):
    id_expediente: str = Field(..., description="N° de Expediente (ej. '003-2022')")
    fecha_registro: date
    tipo_documento: str
    num_documento: str
    nombre_solicitante: str
    dni_solicitante: str = Field(..., pattern=r"^[0-9]{8}$", description="DNI del solicitante (8 dígitos)")
    asunto: str
    dirigido_a: str
    folios: int = Field(..., ge=1, description="Número de folios (debe ser mayor a 0)")
    archivado_con: Optional[str] = None
    observaciones: Optional[str] = None
    activo: bool = True

    model_config = ConfigDict(from_attributes=True)

class ExpedienteCreate(ExpedienteBase):
    pass

class ExpedienteResponse(ExpedienteBase):
    pass
