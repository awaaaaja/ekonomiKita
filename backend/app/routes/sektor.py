from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import DimSektor
from schemas import SektorBase

router = APIRouter(prefix="/api/sektor", tags=["Sektor"])


@router.get("", response_model=list[SektorBase])
def list_sektor(db: Session = Depends(get_db)):
    return db.query(DimSektor).order_by(DimSektor.id_sektor).all()


@router.get("/{id_sektor}", response_model=SektorBase)
def get_sektor(id_sektor: int, db: Session = Depends(get_db)):
    sek = db.query(DimSektor).filter(DimSektor.id_sektor == id_sektor).first()
    if not sek:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Sektor not found")
    return sek
