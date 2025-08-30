from fastapi import FastAPI, Depends, File, UploadFile
from sqlalchemy.orm import Session

from .firebase_utils import upload_image_to_firebase
from . import models, schemas
from .database import engine, Base, get_db

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(username=user.username, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/leaderboard/", response_model=list[schemas.User])
def get_leaderboard(db: Session = Depends(get_db)):
    # Get top users by report count
    return db.query(models.User).order_by(models.User.credits.desc()).limit(10).all()


@app.post("/reports/", response_model=schemas.Report)
def create_report(report: schemas.ReportCreate, user_id: int, db: Session = Depends(get_db)):
    db_report = models.Report(
        user_id=user_id,
        photo_url=report.photo_url,
        latitude=report.latitude,
        longitude=report.longitude
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)

    # Example: deduct credits when submitting
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        # decrement credits using a SQL expression to avoid assigning to a ColumnElement
        db.query(models.User).filter(models.User.id == user_id).update(
            {"credits": models.User.credits - 1}
        )
        db.commit()

    return db_report


@app.get("/users/{user_id}", response_model=schemas.User)
def get_user(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.User).filter(models.User.id == user_id).first()


@app.post("/upload-image/")
async def upload_image(user_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    # Upload to Firebase
    filename = file.filename or "untitled"
    public_url = upload_image_to_firebase(file.file, filename)

    # Save to DB
    report = models.Report(
        user_id=user_id,
        photo_url=public_url,
        latitude=0.0,   # TODO: from frontend
        longitude=0.0
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {"message": "Upload successful", "url": public_url}
