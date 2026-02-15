from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.infrastructure.database import get_db
from app.infrastructure.repository import SQLAlchemyExpedienteRepository
from app.application.services import ExpedienteService
from app.domain.schemas import ExpedienteCreate, ExpedienteResponse
from app.domain.exceptions import ExpedienteAlreadyExistsError, ExpedienteNotFoundError

router = APIRouter(prefix="/api/v1/expedientes", tags=["expedientes"])

def get_service(db: Session = Depends(get_db)) -> ExpedienteService:
    repository = SQLAlchemyExpedienteRepository(db)
    return ExpedienteService(repository)

@router.post("/", response_model=ExpedienteResponse, status_code=status.HTTP_201_CREATED)
def create(expediente: ExpedienteCreate, service: ExpedienteService = Depends(get_service)):
    try:
        return service.create_expediente(expediente)
    except ExpedienteAlreadyExistsError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El ID del expediente ya existe")

@router.get("/{id}", response_model=ExpedienteResponse)
def get_by_id(id: str, service: ExpedienteService = Depends(get_service)):
    try:
        return service.get_expediente(id)
    except ExpedienteNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expediente no encontrado")

@router.get("/", response_model=List[ExpedienteResponse])
def get_all(service: ExpedienteService = Depends(get_service)):
    return service.get_all_expedientes()

@router.put("/{id}", response_model=ExpedienteResponse)
def update(id: str, expediente: ExpedienteCreate, service: ExpedienteService = Depends(get_service)):
    try:
        # Override the id in the body with the id from path if necessary, but repo usually expects consistency or ignores body id.
        # Ensure consistency:
        if expediente.id_expediente != id:
            # Depending on business rule, enable to change ID or not. Usually ID is immutable.
            # Assuming ID in body must match or we ignore it and use path ID.
            # But update method in service takes ID and body.
            # Let's enforce that we are updating the ID specified in path.
            # Actually, my service update looks up by 'id_expediente' (arg 1) and updates with 'expediente_update' (arg 2).
            # The repository implementation ignores 'id_expediente' field updates: `if key != 'id_expediente':`
            pass
        return service.update_expediente(id, expediente)
    except ExpedienteNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expediente no encontrado")

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(id: str, service: ExpedienteService = Depends(get_service)):
    try:
        service.delete_expediente(id)
    except ExpedienteNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expediente no encontrado")
