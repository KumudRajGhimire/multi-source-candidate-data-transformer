from fastapi import APIRouter, HTTPException
import json
import os

router = APIRouter()
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "services", "pipeline", "config.json")

@router.get("/config")
def get_config():
    try:
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/config")
def update_config(config: dict):
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(config, f, indent=2)
        return {"message": "Config updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
