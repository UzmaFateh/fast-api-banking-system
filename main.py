from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# allow local static UI to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AuthRequest(BaseModel):
    name: str
    pin: str

class TransferRequest(BaseModel):
    sender_name: str
    sender_pin: str
    recipient_name: str
    amount: float

# In-memory accounts: name -> {pin, balance}
accounts: Dict[str, Dict] = {
    "zaid": {"pin": "1111", "balance": 1000.0},
    "khalid":   {"pin": "2222", "balance": 500.0},
    "umar": {"pin": "3333", "balance": 200.0},
}

@app.post('/authenticate')
def authenticate(req: AuthRequest):
    name = req.name.lower()
    pin = req.pin
    acc = accounts.get(name)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    if acc['pin'] != pin:
        raise HTTPException(status_code=401, detail="Invalid PIN")
    # Return basic account info (no PIN)
    return {"name": name, "balance": acc['balance']}

@app.post('/transfer')
def bank_transfer(req: TransferRequest):
    sname = req.sender_name.lower()
    rname = req.recipient_name.lower()
    amount = float(req.amount)

    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    sender = accounts.get(sname)
    recipient = accounts.get(rname)
    if not sender:
        raise HTTPException(status_code=404, detail="Sender account not found")
    if not recipient:
        raise HTTPException(status_code=404, detail="Recipient account not found")
    if sender['pin'] != req.sender_pin:
        raise HTTPException(status_code=401, detail="Invalid sender PIN")
    if sender['balance'] < amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    # perform transfer
    sender['balance'] -= amount
    recipient['balance'] += amount

    return {
        'message': f'Transferred {amount} from {sname} to {rname}',
        'sender_balance': sender['balance'],
        'recipient_balance': recipient['balance']
    }



