from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.model_assortment import router as router_assortment
from app.api.v1.token import router as router_token
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
app.title = "API de Orden de corte"
app.description = "API para obtener información de la orden de corte"
app.version = "1.0.0"

origins=[
    "http://localhost:5500",
    "https://60786g2m-5500.brs.devtunnels.ms"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["Home"])
def read_root():
    return {"Hello": "World"}
    

app.include_router(router_token, prefix="/api/v1", tags=["Auth"])
app.include_router(router_assortment, prefix="/api/v1", tags=["Assortment"])
