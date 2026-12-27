"""FastAPI application for the reconstructed Smart Spam Guard backend."""
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import user_inputs_collection, blockchain_collection
from backend.blockchain import Blockchain
from backend.model import (
    get_model_status,
    initialize_model,
    predict_message,
    simulate_federated_learning,
)

app = FastAPI(title="Smart Spam Guard API", version="1.0")

# Local development: allow the original HTML page to call this API.
# For public deployment, replace "*" with your actual website origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

blockchain = Blockchain(db_collection=blockchain_collection)


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=20000)


@app.on_event("startup")
def startup_event():
    # Model loads lazily on the first prediction or training request.
    print("Smart Spam Guard API is ready.")


@app.get("/")
def health_check():
    return {"status": "ok", "service": "Smart Spam Guard API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/predict")
def predict(request: PredictRequest):
    try:
        result = predict_message(request.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}")
    if user_inputs_collection is not None:
        try:
            user_inputs_collection.insert_one({
                "text": request.text,
                "prediction": result["prediction"],
                "probability": result["probability"],
                "timestamp": time.time(),
            })
        except Exception as exc:
            print(f"Could not save prediction to MongoDB: {exc}")
    return result


@app.post("/train")
def train():
    try:
        fl_result = simulate_federated_learning()
        new_block = blockchain.add_block(fl_result["weights_hash"])
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Federated learning failed: {exc}")
    return {
        "message": "Federated Learning iteration complete",
        "global_accuracy": fl_result["global_accuracy"],
        "weights_hash": fl_result["weights_hash"],
        "clients": fl_result["clients"],
        "client_sizes": fl_result["client_sizes"],
        "block": new_block.to_dict(),
    }


@app.get("/fedavg")
def get_fedavg():
    return get_model_status()


@app.get("/blockchain")
def get_blockchain():
    return {
        "blockchain": [block.to_dict() for block in blockchain.chain],
        "is_valid": blockchain.is_chain_valid(),
    }


@app.get("/blockchain/validate")
def validate_blockchain():
    return {"is_valid": blockchain.is_chain_valid()}
