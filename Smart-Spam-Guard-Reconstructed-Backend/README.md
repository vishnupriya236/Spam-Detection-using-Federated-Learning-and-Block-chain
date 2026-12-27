# Smart Spam Guard — Reconstructed Backend

This backend was reconstructed from the code fragments in the user's project
document. It is not claimed to be the exact original backend.

## Files
- `backend/main.py`: FastAPI routes used by the website.
- `backend/model.py`: UCI SMS Spam Collection, TF-IDF, Logistic Regression,
  prediction, and a three-client FedAvg simulation.
- `backend/database.py`: optional MongoDB collections; the API can run without MongoDB.
- `backend/blockchain.py`: SHA-256 proof-of-work chain.

## Run on Windows PowerShell

Open PowerShell in this folder, then:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to test the API.

## Website API routes
- `POST /predict` with JSON body `{"text":"your message"}`
- `POST /train` to run the simulated federated round and add a blockchain block
- `GET /fedavg` to read model training status and global accuracy
- `GET /blockchain` to read the chain
- `GET /blockchain/validate` to validate the chain
- `GET /` health check

The HTML fragments in the project document show requests to
`http://localhost:8000/predict` and `http://localhost:8000/fedavg`.
Keep the HTML file in a separate frontend folder and do not overwrite it.

## Notes
- First prediction downloads the public UCI dataset, so it needs internet access.
- Three clients are simulated in one process; they are not separate devices.
- This is a student-project demonstration, not a production-secure FL deployment.
- MongoDB is optional. Without it, predictions and blocks remain in memory
  for the running process only.
- The HTML file extracted from the DOCX appears fragmented, so this backend
  may need small API adjustments after checking the complete original HTML.
