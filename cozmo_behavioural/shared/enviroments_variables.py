import pycozmo
import time
from shared.constants import ON_WHEEL_OR, VALID_STATUS_OF_ORIENTATION


class enviroment_and_self:
    def __init__(self):

        #a brief sum of the robot state as variables setted by the handler
        self.cli = None
        self.expression: str = "procedural"
        self.face_is_clear: bool = True
        self.is_moving: bool = False
        self.is_up: bool = False
        self.is_falling: bool = False
        self.fall_intensity: float = 0
        self.fall_duration: int = 0
        self.battery_voltage: float = 0
        self.is_poked: bool = False
        self.is_button_pressed: bool = False
        self.is_on_charge: bool = False
        self.is_on_a_cliff: bool = False
        self.orientation: int = ON_WHEEL_OR
        self.accel_x: float = 0
        self.accel_y: float = 0
        self.LATEST_IMAGE_SEEN = None
        self.ENABLE_FOLLOW: bool = False
        self.someone_is_talking: bool = False
        self.someone_talking_and_transcribed: bool = False
        self.LAST_AUDIO_LISTENED = None
        self.LAST_AUDIO_TRANSCRIBED_TEXT: str = ""
        self.wake_word_prounaunced: bool = False
        self.asks_to_stop_listen: bool = False
        self.look_x: float = 0.0
        self.look_y: float = 0.0
        self.oggetti_tracked: dict = {}

    def __str__(self) -> str:
        si_no = lambda v: "sì" if v else "no"
        orientamenti = ["sulle ruote", "sulla schiena", "a faccia in giù",
                        "sul fianco sinistro", "sul fianco destro"]

        immagine = "nessuna" if self.LATEST_IMAGE_SEEN is None else "{}x{}".format(*self.LATEST_IMAGE_SEEN.size)
        audio = "nessuno" if self.LAST_AUDIO_LISTENED is None else f"{len(self.LAST_AUDIO_LISTENED) / 16000:.1f} s"

        # list() fa una copia, così il thread del tracking può modificare il dizionario intanto
        oggetti = [f"    #{o.id} {o.nome}: x={o.x} y={o.y} raggio={o.raggio}"
                   for o in list(self.oggetti_tracked.values())]

        return "\n".join([
            "===== STATO DI COZMO =====",
            "Corpo",
            f"  batteria: {self.battery_voltage:.2f} V | in carica: {si_no(self.is_on_charge)}",
            f"  orientamento: {orientamenti[self.orientation]} | accel x={self.accel_x} y={self.accel_y}",
            f"  in movimento: {si_no(self.is_moving)} | sollevato: {si_no(self.is_up)} | sul bordo: {si_no(self.is_on_a_cliff)}",
            f"  sta cadendo: {si_no(self.is_falling)} | ultima caduta: intensità {self.fall_intensity:.1f}, {self.fall_duration} ms",
            f"  toccato: {si_no(self.is_poked)} | pulsante premuto: {si_no(self.is_button_pressed)}",
            "Faccia",
            f"  espressione: {self.expression} | schermo libero: {si_no(self.face_is_clear)}",
            "Vista",
            f"  sguardo: x={self.look_x:+.1f} y={self.look_y:+.1f} | follow: {si_no(self.ENABLE_FOLLOW)}",
            f"  ultima immagine: {immagine}",
            f"  oggetti tracciati: {len(oggetti)}",
            *oggetti,
            "Udito",
            f"  qualcuno parla: {si_no(self.someone_is_talking)} | trascritto: {si_no(self.someone_talking_and_transcribed)}",
            f"  wake word: {si_no(self.wake_word_prounaunced)} | chiede stop: {si_no(self.asks_to_stop_listen)}",
            f"  ultimo audio: {audio}",
            f"  ultimo testo: {self.LAST_AUDIO_TRANSCRIBED_TEXT!r}",
        ])

    

#jhonny as the name of my trusted drug dealer is the robot client
enviroment_state = enviroment_and_self()

ENVIROMENT_DICT: dict = {}


def update_enviroment_dict() -> dict:
    """Crea (alla prima chiamata) e aggiorna il dizionario globale."""
    ENVIROMENT_DICT.update(vars(enviroment_state))
    ENVIROMENT_DICT["updated_at"] = time.time()
    return ENVIROMENT_DICT