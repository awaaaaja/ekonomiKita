from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import DimWaktu
from schemas import WaktuBase

router = APIRouter(prefix="/api/waktu", tags=["Waktu"])


@router.get("", response_model=list[WaktuBase])
def list_waktu(db: Session = Depends(get_db)):
    return db.query(DimWaktu).order_by(DimWaktu.id_waktu).all()


@router.get("/{id_waktu}", response_model=WaktuBase)
def get_waktu(id_waktu: int, db: Session = Depends(get_db)):
    w = db.query(DimWaktu).filter(DimWaktu.id_waktu == id_waktu).first()
    if not w:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Waktu not found")
    return w
