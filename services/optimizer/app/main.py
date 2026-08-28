"""HTTP API for the paper-faithful WildGuard reconstruction."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field

from paper_model.model import PaperModel, PaperModelConfig

app = FastAPI(
    title="WildGuard paper-faithful reproduction",
    version="1.0.0",
    description="Executable reconstruction of the paper's equations (1)-(27).",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
config_path = Path(__file__).resolve().parents[1] / "config" / "paper-reproduction.json"
model = PaperModel(PaperModelConfig.from_json(config_path))

class Resources(BaseModel):
    model_config = ConfigDict(extra="forbid")
    personnel: int = Field(ge=0, le=295)
    uavs: int = Field(ge=0, le=200)
    cameras: int = Field(ge=0, le=1000)

class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid")
    month: int = Field(ge=1, le=12)
    budget: int = Field(ge=0, le=100000)
    resources: Resources

@app.get("/health")
def health():
    return {"status": "ok", "model": "paper-faithful-reproduction"}

@app.post("/api/simulate")
def simulate(scenario: Scenario):
    return model.simulate(month=scenario.month, resources=scenario.resources.model_dump(), budget=scenario.budget)
