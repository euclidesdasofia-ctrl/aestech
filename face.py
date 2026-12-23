"""Rosto: Haar + LBPH. Conveniência, NÃO é segurança (uma foto pode enganar)."""
import io, logging, time
import cv2, numpy as np
from config import DATA_DIR

FILE = DATA_DIR / "rosto.bin"
log = logging.getLogger("face")

def _faces(frame):
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return [cv2.resize(gray[y:y+h, x:x+w], (200, 200))
            for x, y, w, h in detector.detectMultiScale(gray, 1.2, 5, minSize=(100, 100))]

def enroll(samples=30):
    import win32crypt
    cam, faces, end = cv2.VideoCapture(0, cv2.CAP_DSHOW), [], time.time() + 60
    try:
        while len(faces) < samples and time.time() < end:
            ok, frame = cam.read()
            if not ok:
                break
            found = _faces(frame)
            if len(found) == 1:  # apenas uma pessoa na imagem
                faces.append(found[0])
            cv2.imshow("Cadastro AESTECH - ESC cancela", frame)
            if cv2.waitKey(150) == 27:
                return False
    finally:
        cam.release()
        cv2.destroyAllWindows()
    if len(faces) < samples:
        return False
    buf = io.BytesIO()
    np.savez_compressed(buf, faces=np.array(faces))
    # DPAPI: só a mesma conta do Windows consegue decifrar
    FILE.write_bytes(win32crypt.CryptProtectData(buf.getvalue(), "AESTECH", None, None, None, 0))
    return True

def recognize(limit, seconds=15):
    if not FILE.exists():
        return False
    import win32crypt
    cam = None
    try:
        raw = win32crypt.CryptUnprotectData(FILE.read_bytes(), None, None, None, 0)[1]
        faces = list(np.load(io.BytesIO(raw))["faces"])
        model = cv2.face.LBPHFaceRecognizer_create()
        model.train(faces, np.zeros(len(faces), dtype=np.int32))
        cam, hits, end = cv2.VideoCapture(0, cv2.CAP_DSHOW), 0, time.time() + seconds
        while time.time() < end:
            ok, frame = cam.read()
            if ok and any(model.predict(f)[1] < limit for f in _faces(frame)):
                hits += 1
                if hits >= 3:
                    return True
            time.sleep(0.5)
    except Exception:
        log.exception("falha no reconhecimento facial")
    finally:
        if cam:
            cam.release()
    return False
