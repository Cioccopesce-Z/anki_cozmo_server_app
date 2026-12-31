import cv2
from ultralytics import YOLO
from shared.enviroments_variables import enviroment_state
import time

enviroment_state.LATEST_IMAGE_SEEN = None

enviroment_state.ENABLE_FOLLOW = False

# Dizionario degli oggetti tracciati
#enviroment_state.oggetti_tracked = {}

def enable_follow(client,following: bool):

    enviroment_state.ENABLE_FOLLOW = following
    client.enable_camera(following, False)
    trace_object(1)
    #vorrei che aspettasse un 5 secondi, che riempie il dizionario, cosi da avere qualche id per poi
    #poter chiamare direttamente la funzione trace_object


class TrackedObject:
    def __init__(self, track_id, nome, x, y, raggio, frame):
        self.id = track_id
        self.nome = nome

        self.x = x
        self.y = y
        self.raggio = raggio

        self.dx = 0
        self.dy = 0

        self.ultimo_avvistamento = frame

    def update(self, x, y, raggio, frame):
        self.dx = x - self.x
        self.dy = y - self.y

        self.x = x
        self.y = y
        self.raggio = raggio

        self.ultimo_avvistamento = frame


# Caricamento YOLO
model = YOLO("yolo26n.pt")

# Contatore dei frame
frame_count = 0


def follow_obj(id: TrackedObject):
    x = id.dx
    y = id.dy

    if x > 2:
        print("andato a dx")
    elif x < -2:
        print("andato a sx")

    if y > 2:
        print("andato giu")

    elif y < -2:
        print("andato su")


def trace_object(id_to_follow: int):

    while enviroment_state.ENABLE_FOLLOW:

        frame = enviroment_state.LATEST_IMAGE_SEEN

        enviroment_state.LATEST_IMAGE_SEEN = None

        # Nessun frame nuovo: salta il giro
        if frame is None:
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            time.sleep(0.01)
            continue

        frame_count += 1

        # YOLO + ByteTrack
        result = model.track(
            frame,
            imgsz=320,
            persist=True,
            tracker="bytetrack.yaml",
            verbose=False
        )[0]

        boxes = result.boxes

        # Controlla se ByteTrack ha assegnato degli ID
        if boxes.id is not None:
            dati = zip(
                boxes.xyxy.cpu().tolist(),
                boxes.id.int().cpu().tolist(),
                boxes.cls.int().cpu().tolist(),
                boxes.conf.cpu().tolist()
            )

            for box, identita, classe, conf in dati:
                # Coordinate della bounding box
                x1, y1, x2, y2 = map(int, box)

                # Centro e raggio approssimativo
                centro_x = (x1 + x2) // 2
                centro_y = (y1 + y2) // 2

                larghezza = x2 - x1
                altezza = y2 - y1
                raggio = max(larghezza, altezza) // 2

                # Nome della classe
                nome = result.names[classe]

                # Aggiorna o crea l'oggetto
                if identita in oggetti:
                    obj = oggetti[identita]
                    obj.update(centro_x, centro_y, raggio, frame_count)
                else:
                    oggetti[identita] = TrackedObject(
                        identita,
                        nome,
                        centro_x,
                        centro_y,
                        raggio,
                        frame_count
                    )

                # Recupera l'oggetto aggiornato
                obj = oggetti[identita]

                #follow_obj(obj,cli)  <-- come faccio a far si che si esegua sempre in background senza che la chiami?
                print(
                    "ID:", obj.id,
                    "\n| Nome:", obj.nome,
                    "\n| Delta:", obj.dx, obj.dy,
                    "\n| Raggio:", obj.raggio,
                    "\n| Confidenza:", round(conf, 2)
                )

        # Elimina gli oggetti non più avvistati da oltre 30 frame
        for identita in list(oggetti.keys()):
            obj = oggetti[identita]

            if frame_count - obj.ultimo_avvistamento > 30:
                del oggetti[identita]

        # Mostra il video con le rilevazioni
        immagine = result.plot()
        cv2.imshow("Cozmo tracking", immagine)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()
