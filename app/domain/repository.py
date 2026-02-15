from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.schemas import ExpedienteCreate, ExpedienteResponse

class ExpedienteRepository(ABC):
    @abstractmethod
    def save(self, expediente: ExpedienteCreate) -> ExpedienteResponse:
        pass

    @abstractmethod
    def find_by_id(self, id_expediente: str) -> Optional[ExpedienteResponse]:
        pass

    @abstractmethod
    def find_all(self) -> List[ExpedienteResponse]:
        pass

    @abstractmethod
    def update(self, id_expediente: str, expediente: ExpedienteCreate) -> Optional[ExpedienteResponse]:
        pass

    @abstractmethod
    def delete(self, id_expediente: str) -> bool:
        pass
