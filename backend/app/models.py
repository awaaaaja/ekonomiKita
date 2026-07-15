from sqlalchemy import Column, Integer, String, BigInteger
from sqlalchemy.types import DECIMAL, Enum
from database import Base


class DimProvinsi(Base):
    __tablename__ = "dim_provinsi"

    id_provinsi = Column(Integer, primary_key=True)
    nama_provinsi = Column(String(100), nullable=False)
    kode_bps = Column(String(10))
    pulau = Column(String(50))
    latitude = Column(DECIMAL(10, 6))
    longitude = Column(DECIMAL(10, 6))


class DimSektor(Base):
    __tablename__ = "dim_sektor"

    id_sektor = Column(Integer, primary_key=True)
    nama_sektor = Column(String(150), nullable=False)
    kategori_lapangan_usaha = Column(String(100))
    kode_klu = Column(String(20))


class DimWaktu(Base):
    __tablename__ = "dim_waktu"

    id_waktu = Column(Integer, primary_key=True)
    tahun = Column(Integer, nullable=False)
    semester = Column(Integer)
    periode_label = Column(String(20))


class FactEkonomi(Base):
    __tablename__ = "fact_ekonomi"

    id_fact = Column(BigInteger, primary_key=True)
    id_provinsi = Column(Integer, nullable=False)
    id_sektor = Column(Integer)
    id_waktu = Column(Integer, nullable=False)
    jenis_indikator = Column(Enum("TPT", "UMP", "PDRB"), nullable=False)
    nilai = Column(DECIMAL(15, 2), nullable=False)
    satuan = Column(String(30))
    pertumbuhan_persen = Column(DECIMAL(6, 2))
