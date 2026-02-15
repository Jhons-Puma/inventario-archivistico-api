from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import date

from app.infrastructure.database import get_db
from app.infrastructure.repository import SQLAlchemyExpedienteRepository
from app.application.services import ExpedienteService
from app.application.reports import ReportService
from app.domain.schemas import ExpedienteResponse

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


def get_service(db: Session = Depends(get_db)) -> ExpedienteService:
    repository = SQLAlchemyExpedienteRepository(db)
    return ExpedienteService(repository)


def _apply_filters(
    expedientes: List[ExpedienteResponse],
    tipo_documento: Optional[str] = None,
    estado: Optional[str] = None,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
    busqueda: Optional[str] = None,
) -> List[ExpedienteResponse]:
    """Apply frontend-matching filters to the expediente list."""
    result = list(expedientes)

    if tipo_documento:
        result = [e for e in result if e.tipo_documento == tipo_documento]

    if estado == "activo":
        result = [e for e in result if e.activo is True]
    elif estado == "inactivo":
        result = [e for e in result if e.activo is False]

    if fecha_desde:
        result = [e for e in result if str(e.fecha_registro) >= fecha_desde]

    if fecha_hasta:
        result = [e for e in result if str(e.fecha_registro) <= fecha_hasta]

    if busqueda:
        term = busqueda.lower()
        result = [
            e for e in result
            if term in str(e.id_expediente).lower()
            or term in str(e.nombre_solicitante).lower()
            or term in str(e.dni_solicitante).lower()
            or term in str(e.asunto).lower()
            or term in str(e.dirigido_a).lower()
            or term in str(e.tipo_documento).lower()
            or term in str(e.num_documento).lower()
        ]

    return result


@router.get("/expedientes")
def download_expedientes_report(
    service: ExpedienteService = Depends(get_service),
    tipo_documento: Optional[str] = Query(None),
    estado: Optional[str] = Query(None),
    fecha_desde: Optional[str] = Query(None),
    fecha_hasta: Optional[str] = Query(None),
    busqueda: Optional[str] = Query(None),
):
    """
    Generates and returns a PDF report of expedientes.
    Accepts optional filter query parameters to match frontend filters.
    """
    expedientes = service.get_all_expedientes()
    expedientes = _apply_filters(expedientes, tipo_documento, estado, fecha_desde, fecha_hasta, busqueda)

    report_service = ReportService()
    pdf_buffer = report_service.generate_expedientes_report(expedientes)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=reporte_expedientes.pdf"
        },
    )


@router.get("/expedientes/preview")
def preview_expedientes_report(
    service: ExpedienteService = Depends(get_service),
    tipo_documento: Optional[str] = Query(None),
    estado: Optional[str] = Query(None),
    fecha_desde: Optional[str] = Query(None),
    fecha_hasta: Optional[str] = Query(None),
    busqueda: Optional[str] = Query(None),
):
    """
    Generates and returns a PDF report for inline preview (opens in browser).
    Accepts optional filter query parameters to match frontend filters.
    """
    expedientes = service.get_all_expedientes()
    expedientes = _apply_filters(expedientes, tipo_documento, estado, fecha_desde, fecha_hasta, busqueda)

    report_service = ReportService()
    pdf_buffer = report_service.generate_expedientes_report(expedientes)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "inline; filename=reporte_expedientes.pdf"
        },
    )

