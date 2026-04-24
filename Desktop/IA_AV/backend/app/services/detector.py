from ultralytics import YOLO
import cv2
import numpy as np

# ==============================
# MODELO YOLOv8m (más preciso)
# ==============================
model = YOLO("yolov8m.pt")


# ==============================
# DETECCIÓN PRINCIPAL
# ==============================
def detect_objects(image_path: str):
    """
    Detecta personas en imagen enviada por ESP32-CAM
    """

    # leer imagen
    frame = cv2.imread(image_path)

    if frame is None:
        return {"persons": 0, "helmet_status": "unknown", "processed_image": image_path}

    # ==============================
    # PREPROCESAMIENTO (IMPORTANTE)
    # ==============================
    frame = cv2.resize(frame, (640, 640))
    frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=15)

    # ==============================
    # INFERENCIA YOLO
    # ==============================
    results = model(frame, conf=0.35, iou=0.5)

    persons = 0

    # ==============================
    # PROCESAR RESULTADOS
    # ==============================
    for r in results:
        for box in r.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            label = model.names[cls_id]

            # SOLO PERSONAS
            if label == "person" and conf > 0.35:
                persons += 1

                # dibujar caja
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(
                    frame,
                    f"Person {conf:.2f}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2,
                )

    # ==============================
    # GUARDAR IMAGEN PROCESADA
    # ==============================
    processed_path = image_path.replace(".jpg", "_processed.jpg")
    cv2.imwrite(processed_path, frame)

    # ==============================
    # RESPUESTA
    # ==============================
    return {
        "persons": persons,
        "helmet_status": "not_implemented",
        "processed_image": processed_path,
    }
