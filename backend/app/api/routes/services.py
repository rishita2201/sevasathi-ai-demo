from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.government import GovernmentService, GovernmentScheme
from app.api.deps import get_current_user
from app.models.user import User
from app.services.scheme_engine import recommend_schemes
from app.schemas.profile import BusinessProfileIn

router = APIRouter(prefix="/api", tags=["services-schemes"])


@router.get("/services")
def list_services(category: str | None = None, search: str | None = None, db: Session = Depends(get_db)):
    query = db.query(GovernmentService)
    if category:
        query = query.filter(GovernmentService.category == category)
    services = query.all()
    if search:
        s = search.lower()
        services = [x for x in services if s in x.name.lower() or s in x.description.lower()]
    return services


@router.get("/services/{service_id}")
def get_service(service_id: str, db: Session = Depends(get_db)):
    return db.query(GovernmentService).filter(GovernmentService.id == service_id).first()


@router.get("/schemes")
def list_schemes(category: str | None = None, db: Session = Depends(get_db)):
    query = db.query(GovernmentScheme)
    if category:
        query = query.filter(GovernmentScheme.category == category)
    return query.all()


@router.get("/schemes/{scheme_id}")
def get_scheme(scheme_id: str, db: Session = Depends(get_db)):
    return db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()


@router.post("/schemes/recommend")
def recommend(profile: BusinessProfileIn, db: Session = Depends(get_db)):
    schemes = [s.__dict__ for s in db.query(GovernmentScheme).all()]
    return recommend_schemes(schemes, profile.model_dump())
