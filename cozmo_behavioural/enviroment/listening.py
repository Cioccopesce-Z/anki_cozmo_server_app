# COME FUNZIONA listen()
#
# Invece di registrare 5 secondi fissi, il programma ascolta a pezzettini di
# 32 millisecondi e per ognuno chiede a Silero: "qui c'è una voce?".
# Silero risponde con un numero da 0 a 1, e da 0,5 in su lo consideriamo voce.
#
# Il ciclo ha due fasi:
#
# 1. Aspetta la voce. Finché nessuno parla, tiene in memoria solo l'ultimo
#    terzo di secondo (pre_roll), perché quando si accorge della voce la prima
#    sillaba potrebbe essere già iniziata.
# 2. Registra. Appena sente la voce mette someone_is_talking = True e accumula
#    i pezzi. Ogni pezzo senza voce fa salire il contatore silenzio, e ogni
#    pezzo con voce lo riporta a zero.
#
# Quando il silenzio dura circa 1 secondo di fila (o la registrazione arriva a
# 30 secondi), esce dal ciclo, rimette someone_is_talking = False, unisce i
# pezzi e salva l'audio in LAST_AUDIO_LISTENED.
#
# Per esempio, se dici "accendi... la luce" con mezzo secondo di pausa, resta
# tutto in un'unica registrazione, perché la pausa è più corta di 1 secondo.
#
# Le cose che puoi regolare sono tre:
#
# - SOGLIA: se scatta con i rumori alzala (es. 0,7), se non ti sente
#   abbassala (es. 0,3).
# - SILENZIO_FINE: se ti taglia mentre pensi aumentalo, se risponde troppo
#   tardi diminuiscilo.
# - MAX_SEC: la durata massima di una registrazione.

import sounddevice as sd
from collections import deque
from silero_vad_lite import SileroVAD
import numpy as np
from faster_whisper import WhisperModel
from shared.constants import (deb, WAKE_WORD, STOP_LISTENING_WORD)
from shared.enviroments_variables import enviroment_state


print("Caricamento modello...", flush=True)

model = WhisperModel("medium", device="cpu", compute_type="int8")

print("Modello caricato!", flush=True)

#qui in poi in unaltro thread 

SAMPLE_RATE = 16000
CHUNK = 512           # 32 ms, la dimensione richiesta da Silero
SOGLIA = 0.8          # alzala se scatta con i rumori
SILENZIO_FINE = 3.0   # secondi di silenzio che chiudono l'ascolto
MAX_SEC = 30          # sicurezza, per non registrare all'infinito

vad = SileroVAD(SAMPLE_RATE)

def ecoute():
    listen()
    transcribe(enviroment_state.LAST_AUDIO_LISTENED)

def listen():


    if deb: print("[listen] in ascolto...", flush=True)

    vad.reset()
    pre_roll = deque(maxlen=10)
    registrazione = []
    silenzio = 0
    max_silenzio = int(SILENZIO_FINE * SAMPLE_RATE / CHUNK)
    max_chunk = int(MAX_SEC * SAMPLE_RATE / CHUNK)

    enviroment_state.someone_is_talking = False
    #claude has done the dedub print, thats why the flush
    try:
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32", blocksize=CHUNK) as stream:
            while True:
                chunk, overflow = stream.read(CHUNK)
                if deb and overflow: print("[listen] attenzione: audio perso (overflow)", flush=True)

                prob = vad.process(chunk.tobytes())
                voce = prob >= SOGLIA

                if not enviroment_state.someone_is_talking:
                    pre_roll.append(chunk)
                    if voce:

                        enviroment_state.someone_is_talking = True
                        enviroment_state.someone_talking_and_transcribed = False
                        
                        registrazione = list(pre_roll)
                        if deb: print(f"[listen] voce rilevata (prob {prob:.2f})", flush=True)
                else:
                    registrazione.append(chunk)
                    if voce:
                        if deb: print("[listen] riprende a parlare", flush=True)
                        silenzio = 0
                    else:
                        silenzio += 1
                        if deb: print("[listen] pausa...", flush=True)

                    if silenzio >= max_silenzio:
                        if deb: print("[listen] fine: silenzio", flush=True)
                        break
                    if len(registrazione) >= max_chunk:
                        if deb: print("[listen] fine: durata massima raggiunta", flush=True)
                        break
    finally:
        enviroment_state.someone_is_talking = False
        if deb: print("someone is no longer talking")

    enviroment_state.LAST_AUDIO_LISTENED = np.concatenate(registrazione)
    
    if deb:
        durata = len(enviroment_state.LAST_AUDIO_LISTENED) / SAMPLE_RATE
        print(f"[listen] salvati {durata:.1f} s di audio", flush=True)

def transcribe(audio):

    if deb: print("Trascrizione in corso...", flush=True)

    segments, info = model.transcribe(
        audio.flatten(),
        language="it"
    )
    
    text = "".join(segment.text for segment in segments)

    #it use to allucinate and print something about QTSS or some
    if "QTSS" in text:
        text = ""

    if text == "": enviroment_state.someone_talking_and_transcribed = False
    else: enviroment_state.someone_talking_and_transcribed = True

    if STOP_LISTENING_WORD.fullmatch(text.lower()) and enviroment_state.wake_word_prounaunced == True:
        enviroment_state.asks_to_stop_listen = True
        enviroment_state.wake_word_prounaunced = False

    #i prefer to get it confused more when someone calling him than when asking hiim to stop listening
    if text.lower().strip() in WAKE_WORD and enviroment_state.wake_word_prounaunced == False:
        enviroment_state.wake_word_prounaunced = True
        enviroment_state.asks_to_stop_listen = False

    
    enviroment_state.LAST_AUDIO_TRANSCRIBED_TEXT = text
    if deb: print("Hai detto:", text, flush=True)
