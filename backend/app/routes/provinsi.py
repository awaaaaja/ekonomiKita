from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import DimProvinsi
from schemas import ProvinsiBase

router = APIRouter(prefix="/api/provinsi", tags=["Provinsi"])


@router.get("", response_model=list[ProvinsiBase])
def list_provinsi(db: Session = Depends(get_db)):
    return db.query(DimProvinsi).order_by(DimProvinsi.id_provinsi).all()


@router.get("/{id_provinsi}", response_model=ProvinsiBase)
def get_provinsi(id_provinsi: int, db: Session = Depends(get_db)):
    prov = db.query(DimProvinsi).filter(DimProvinsi.id_provinsi == id_provinsi).first()
    if not prov:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Provinsi not found")
    return prov
