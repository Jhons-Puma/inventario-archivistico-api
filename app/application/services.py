from typing import List
from app.domain.repository import ExpedienteRepository
from app.domain.schemas import ExpedienteCreate, ExpedienteResponse
from app.domain.exceptions import ExpedienteAlreadyExistsError, ExpedienteNotFoundError

class ExpedienteService:
    def __init__(self, repository: ExpedienteRepository):
        self.repository = repository

    def create_expediente(self, expediente: ExpedienteCreate) -> ExpedienteResponse:
        if self.repository.find_by_id(expediente.id_expediente):
            raise ExpedienteAlreadyExistsError(f"Expediente with id {expediente.id_expediente} already exists")
        return self.repository.save(expediente)

    def get_expediente(self, id_expediente: str) -> ExpedienteResponse:
        expediente = self.repository.find_by_id(id_expediente)
        if not expediente:
            raise ExpedienteNotFoundError(f"Expediente with id {id_expediente} not found")
        return expediente

    def get_all_expedientes(self) -> List[ExpedienteResponse]:
        return self.repository.find_all()

    def update_expediente(self, id_expediente: str, expediente_update: ExpedienteCreate) -> ExpedienteResponse:
        updated = self.repository.update(id_expediente, expediente_update)
        if not updated:
            raise ExpedienteNotFoundError(f"Expediente with id {id_expediente} not found")
        return updated

    def delete_expediente(self, id_expediente: str):
        success = self.repository.delete(id_expediente)
        if not success:
            raise ExpedienteNotFoundError(f"Expediente with id {id_expediente} not found")
