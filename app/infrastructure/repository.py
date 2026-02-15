from sqlalchemy.orm import Session
from typing import List, Optional
from app.domain.repository import ExpedienteRepository
from app.domain.schemas import ExpedienteCreate, ExpedienteResponse
from app.infrastructure.models import Expediente

class SQLAlchemyExpedienteRepository(ExpedienteRepository):
    def __init__(self, db: Session):
        self.db = db

    def save(self, expediente: ExpedienteCreate) -> ExpedienteResponse:
        db_expediente = Expediente(**expediente.model_dump())
        self.db.add(db_expediente)
        self.db.commit()
        self.db.refresh(db_expediente)
        return ExpedienteResponse.model_validate(db_expediente)

    def find_by_id(self, id_expediente: str) -> Optional[ExpedienteResponse]:
        db_expediente = self.db.query(Expediente).filter(Expediente.id_expediente == id_expediente).first()
        if db_expediente:
            return ExpedienteResponse.model_validate(db_expediente)
        return None

    def find_all(self) -> List[ExpedienteResponse]:
        expedientes = self.db.query(Expediente).filter(Expediente.activo == True).all()
        return [ExpedienteResponse.model_validate(exp) for exp in expedientes]

    def update(self, id_expediente: str, expediente: ExpedienteCreate) -> Optional[ExpedienteResponse]:
        db_expediente = self.db.query(Expediente).filter(Expediente.id_expediente == id_expediente).first()
        if db_expediente:
            # Update fields
            exp_data = expediente.model_dump(exclude_unset=True)
            for key, value in exp_data.items():
                if key != 'id_expediente': # Don't update PK
                    setattr(db_expediente, key, value)
            
            self.db.commit()
            self.db.refresh(db_expediente)
            return ExpedienteResponse.model_validate(db_expediente)
        return None

    def delete(self, id_expediente: str) -> bool:
        db_expediente = self.db.query(Expediente).filter(Expediente.id_expediente == id_expediente).first()
        if db_expediente:
            db_expediente.activo = False
            self.db.commit()
            return True
        return False
