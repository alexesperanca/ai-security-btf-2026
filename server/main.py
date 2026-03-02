"""FastAPI Server"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="AI Security API", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Item(BaseModel):
    """Item model"""
    name: str
    description: str = None


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "AI Security API Running"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/items")
async def create_item(item: Item):
    """Create a new item"""
    return {"id": 1, **item.dict()}


@app.get("/items")
async def get_items():
    """Get all items"""
    return {"items": []}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
