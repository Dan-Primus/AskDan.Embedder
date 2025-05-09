# embed_server.py
from fastapi import FastAPI, Request
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
import uvicorn

from transformers import AutoTokenizer

# Load the same tokenizer used for embeddings
tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")

class TextInput(BaseModel):
    text: str

app = FastAPI()
model = SentenceTransformer("all-MiniLM-L6-v2")

class EmbedRequest(BaseModel):
    text: str

@app.post("/embed")
async def embed(req: EmbedRequest):
    embedding = model.encode(req.text).tolist()
    return {"embedding": embedding}
@app.post("/count_tokens")
async def count_tokens(input: TextInput):
    tokens = tokenizer.encode(input.text, add_special_tokens=False)
    return {"tokens": len(tokens)}

@app.get("/ping")
def ping():
    return {"status": "ok"}

if __name__ == "__main__":
    # This is designed to be run as a separate Python service alongside your .NET application.
    # It is not part of the Visual Studio solution — consider using a separate folder or tool like VS Code or PyCharm.
    uvicorn.run("embed_server:app", host="0.0.0.0", port=8001, reload=False)