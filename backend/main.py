from fastapi import FastAPI, UploadFile, File
from backend.model import predict_image
from backend.database import SessionLocal, Prediction, init_db
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from fastapi.staticfiles import StaticFiles
from tempfile import TemporaryDirectory
from uuid import uuid4
from PIL import Image, UnidentifiedImageError
from fastapi import HTTPException
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Vision Platform",
    description="YOLOv8 Image Recognition Platform with PostgreSQL History Tracking",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    init_db()

os.makedirs("uploads", exist_ok=True)
app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("ALLOWED_ORIGINS", "*").split(",")],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "AI Vision Platform API is running", "status": "healthy"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Predict objects in uploaded image using YOLOv8
    - **file**: Image file to analyze
    """

    with TemporaryDirectory() as tmp:
        file_path = os.path.join(tmp, f"{uuid4().hex}.jpg")
        try:
            with Image.open(file.file) as image:
                if image.width * image.height > 16_000_000:
                    raise HTTPException(413, "Image exceeds 16 megapixels")
                image.convert("RGB").save(file_path, "JPEG")
        except (OSError, UnidentifiedImageError, Image.DecompressionBombError):
            raise HTTPException(400, "Please upload a valid image")

        predictions, annotated_image = predict_image(file_path)

    # Save predictions to PostgreSQL database
    db = SessionLocal()

    try:
        for item in predictions:
            record = Prediction(
                filename=file.filename,
                prediction=item["class"],
                confidence=float(item["confidence"]),
                timestamp=datetime.now()  # Use local time instead of UTC
            )
            db.add(record)

        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

    return {
        "filename": file.filename,
        "predictions": predictions,
        "annotated_image": annotated_image,
        "status": "success"
    }


@app.get("/history")
def history():
    """
    Get prediction history from database
    - Returns all stored predictions with metadata
    """

    db = SessionLocal()

    try:
        records = (db.query(Prediction).order_by(Prediction.timestamp.desc()).limit(50).all())

        result = []

        for item in records:
            result.append({
                "id": item.id,
                "filename": item.filename,
                "prediction": item.prediction,
                "confidence": item.confidence,
                "timestamp": item.timestamp.isoformat()  # Convert datetime to ISO format string
            })

        return {"status": "success", "count": len(result), "data": result}
    finally:
        db.close()


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "AI Vision Platform"}