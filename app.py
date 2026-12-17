"""Локальний вебдодаток для ПЗ-11–13."""
import os
from pathlib import Path
from uuid import uuid4

os.environ.setdefault("ANONYMIZED_TELEMETRY", "FALSE")

import chromadb
from chromadb.config import Settings
import cv2
import face_recognition
from facedb import FaceDB
from flask import Flask, jsonify, render_template, request
import numpy as np
from werkzeug.exceptions import RequestEntityTooLarge

ROOT = Path(__file__).resolve().parent
LIMIT = 8 * 1024 * 1024


def read_embedding():
    photo = request.files.get("image")
    if not photo or not photo.filename:
        raise ValueError("Виберіть зображення.")
    payload = photo.read()
    if not payload:
        raise ValueError("Завантажений файл порожній.")
    frame = cv2.imdecode(np.frombuffer(payload, dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("Файл не є коректним зображенням.")
    height, width = frame.shape[:2]
    if max(height, width) > 1600:
        scale = 1600 / max(height, width)
        frame = cv2.resize(frame, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    boxes = face_recognition.face_locations(rgb)
    if len(boxes) != 1:
        raise ValueError("На зображенні має бути одне обличчя.")
    values = face_recognition.face_encodings(rgb, boxes, model="small")[0]
    return (values / np.linalg.norm(values)).tolist()


def create_app(data_dir=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = LIMIT
    path = Path(data_dir or os.environ.get("FACE_DATA_DIR", ROOT / "facedata"))
    path.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(
        path=str(path), settings=Settings(anonymized_telemetry=False)
    )
    db = FaceDB(
        path=str(path), metric="euclidean", embedding_dim=128,
        module="face_recognition", client=client,
    )

    @app.errorhandler(RequestEntityTooLarge)
    def too_large(_error):
        return jsonify(message="Файл перевищує ліміт 8 МБ.", category="danger"), 413

    @app.get("/")
    def index():
        return render_template("index.html", count=db.count())

    @app.post("/")
    def add_face():
        name = request.form.get("name", "").strip()
        if not name or len(name) > 80:
            return jsonify(message="Введіть ім’я або мітку до 80 символів.", category="danger"), 400
        try:
            embedding = read_embedding()
            # Зберігаємо мітку та вектор без файлу вихідного зображення.
            identifier = db.add(name, embedding=embedding, id=uuid4().hex)
        except (ValueError, cv2.error) as error:
            message = str(error) if isinstance(error, ValueError) else "Не вдалося прочитати зображення."
            return jsonify(message=message, category="danger"), 400
        return jsonify(
            message="Зразок опрацьовано.", category="success", id=identifier, count=db.count()
        )

    @app.post("/recognize")
    def recognize():
        try:
            embedding = read_embedding()
            match = db.recognize(embedding=embedding, include=["name", "confidence"])
        except (ValueError, cv2.error) as error:
            message = str(error) if isinstance(error, ValueError) else "Не вдалося прочитати зображення."
            return jsonify(message=message, category="danger"), 400
        if not match or not match.id:
            return jsonify(name=None, message="Невідоме обличчя", category="warning")
        return jsonify(
            name=match.name, confidence=float(match.confidence),
            distance=float(match.distance), message="Збіг знайдено", category="success",
        )

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("FACE_PORT", "5000")))
