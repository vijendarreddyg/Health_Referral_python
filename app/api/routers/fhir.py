from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Response

from app.api.deps import require_roles
from app.models.enums import Role

router = APIRouter(prefix="/fhir/R4", tags=["fhir"])
FHIR_ROLES = [Role.MEDICAL_OFFICER, Role.SPECIALIST, Role.MEDICAL_SUPERINTENDENT, Role.DISTRICT_HEALTH_OFFICER, Role.STATE_ADMIN]


def fhir_media(response: Response) -> None:
    response.headers["Content-Type"] = "application/fhir+json; charset=utf-8"


@router.get("/metadata")
async def metadata(response: Response):
    fhir_media(response)
    return {
        "resourceType": "CapabilityStatement",
        "id": "dhrs-capability",
        "status": "active",
        "date": datetime.now(UTC).date().isoformat(),
        "kind": "instance",
        "fhirVersion": "4.0.1",
        "format": ["application/fhir+json"],
    }


@router.get("/{resource_type}/{resource_id}")
async def read_resource(resource_type: str, resource_id: str, response: Response, _user=Depends(require_roles(*FHIR_ROLES))):
    fhir_media(response)
    return {"resourceType": resource_type, "id": resource_id}
