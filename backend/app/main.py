from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.provinsi import router as provinsi_router
from routes.sektor import router as sektor_router
from routes.waktu import router as waktu_router
from routes.indikator import router as indikator_router
from routes.dashboard import router as dashboard_router

app = FastAPI(
    title="EkonomiKita API",
    description="API untuk data indikator ekonomi Indonesia (TPT, UMP, PDRB)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(provinsi_router)
app.include_router(sektor_router)
app.include_router(waktu_router)
app.include_router(indikator_router)
app.include_router(dashboard_router)


@app.get("/")
def root():
    return {
        "message": "EkonomiKita API",
        "docs": "/docs",
        "endpoints": [
            "/api/provinsi",
            "/api/sektor",
            "/api/waktu",
            "/api/indikator/tpt",
            "/api/indikator/ump",
            "/api/indikator/pdrb",
            "/api/dashboard/summary",
            "/api/dashboard/trend",
            "/api/dashboard/comparison",
        ],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
