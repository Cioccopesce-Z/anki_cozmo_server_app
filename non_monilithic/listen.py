
import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel

print("Caricamento modello...", flush=True)

model = WhisperModel("small", device="cpu", compute_type="int8")

print("Modello caricato!", flush=True)

while True:

    print("Parla per 5 secondi...", flush=True)

    audio = sd.rec(
        16000 * 5,
        samplerate=16000,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    print("Trascrizione in corso...", flush=True)

    segments, info = model.transcribe(
        audio.flatten(),
        language="it"
    )
    
    text = " ".join(segment.text for segment in segments)

    if "QTSS" in text:
        text = ""

    print("Hai detto:", text, flush=True)
