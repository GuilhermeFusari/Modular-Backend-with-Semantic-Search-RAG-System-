from pydantic import BaseModel, ConfigDict
from datetime import datetime

class DocumentBase(BaseModel):
    filename: str
    content_type: str

class DocumentCreate(DocumentBase):
    pass

class DocumentResponse(DocumentBase):
    id: int
    status: str
    created_at: datetime
    owner_id: int

    model_config = ConfigDict(from_attributes=True)