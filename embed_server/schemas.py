from pydantic import BaseModel
from typing import List, Dict

class Document(BaseModel):
    id: str
    text: str
    metadata: Dict[str, str]

class AddDocumentsRequest(BaseModel):
    documents: List[Document]
