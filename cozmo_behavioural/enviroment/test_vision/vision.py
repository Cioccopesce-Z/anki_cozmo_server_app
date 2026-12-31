import cv2
from ultralytics import YOLO
from shared.enviroments_variables import enviroment_state
import time
from shared.constants import frame_rate

enviroment_state.LATEST_IMAGE_SEEN = None

enviroment_state.ENABLE_FOLLOW = False

num_of_sec_of_minimum_example_values                      = 5
percentage_of_spikes_per_frames_needed_to_change_the_bias = 55


def enable_follow(client,following: bool):

    enviroment_state.ENABLE_FOLLOW = following
    client.enable_camera(following, False)

    #thread
    trace_object(1)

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

        self.history_delta: dict = {}

    def update(self, x, y, raggio, frame):
        self.dx = x - self.x
        self.dy = y - self.y

        self.x = x
        self.y = y
        self.raggio = raggio

        self.ultimo_avvistamento = frame
    
    

def filter_delta(dx:int, dy:int, conf: float) -> dict:

    #this variable should be static and not redefined every call
    certanty_roof_x                      = 50
    certanty_roof_y                      = 50
    bias_x                               = 0
    bias_y                               = 0

    num_delta_seen       += 1

    # usefull for the mean/average
    sum_of_deltas_x_seen += dx
    sum_deltas_y_seen    += dy

    if dx > highest_dx_seen: highest_dx_seen = dx
    if dy > highest_dy_seen: highest_dy_seen = dy

    #usefull for adjusting the bias after having calculated the percentage
    if dx > certanty_roof_x: num_of_spikes_x_seen =+ 1
    elif dx < -certanty_roof_x: num_of_spikes_x_seen =+ 1

    if dy > certanty_roof_y: num_of_spikes_y_seen =+ 1
    elif dy < -certanty_roof_y: num_of_spikes_y_seen =+ 1


    # this enable the filtering process only when the necessary number of frame, 
    # so of deltas, since theres a delta for each frame, is reached  (2 incisi)
    if num_delta_seen >= num_of_sec_of_minimum_example_values * frame_rate:
        pass
        


# Caricamento YOLO
model = YOLO("yolo26n.pt")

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

    frame_count = 0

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
                if identita in enviroment_state.oggetti_tracked:
                    obj = enviroment_state.oggetti_tracked[identita]
                    obj.update(centro_x, centro_y, raggio, frame_count)
                else:
                    enviroment_state.oggetti_tracked[identita] = TrackedObject(
                        identita,
                        nome,
                        centro_x,
                        centro_y,
                        raggio,
                        frame_count
                    )

                # Recupera l'oggetto aggiornato
                obj = enviroment_state.oggetti_tracked[identita]

                #follow_obj(obj,cli)  <-- come faccio a far si che si esegua sempre in background senza che la chiami?
                print(
                    "ID:", obj.id,
                    "\n| Nome:", obj.nome,
                    "\n| Delta:", obj.dx, obj.dy,
                    "\n| Raggio:", obj.raggio,
                    "\n| Confidenza:", round(conf, 2)
                )

        # Elimina gli oggetti non più avvistati da oltre 60 frame
        for identita in list(enviroment_state.oggetti_tracked.keys()):
            obj = enviroment_state.oggetti_tracked[identita]

            if frame_count - obj.ultimo_avvistamento > 60:
                del enviroment_state.oggetti_tracked[identita]

        # Mostra il video con le rilevazioni
        immagine = result.plot()
        cv2.imshow("Cozmo tracking", immagine)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()