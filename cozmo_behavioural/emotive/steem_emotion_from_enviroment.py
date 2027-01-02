import random
from pathlib import Path

from shared.behavioural_variables import emotions
from shared.enviroments_variables import enviroment_state

# u need to change the name of the config file used to change his temperament
SETTINGS_FILE = Path(__file__).parent / "temperament_config_files" / "emotion_settings.txt"


def load_settings_behavioural(path=SETTINGS_FILE):

    values = {}

    # each line of the file is:  name = number
    for line in path.read_text().splitlines():
        line = line.split("#")[0].strip()

        if not line:
            continue

        name, number = line.split("=")
        values[name.strip()] = max(0.0, float(number))

    return values


settings = load_settings_behavioural()


def random_factor():
    """A random number close to 1: with randomness = 0.2 it is between 0.8 and 1.2."""

    amount = min(settings.get("randomness", 0.2), 0.5)  # never more than 50%

    return random.uniform(1 - amount, 1 + amount)


def increase(base_name, emotion_name):
    """
    base value * temperament multiplier * a bit of randomness
    got from the settings
    """
    return settings[base_name] * settings[emotion_name] * random_factor()


# the level each emotion goes back to when nothing happens
RESTING = {
    "rage": 5, "imatient": 10, "joy": 30, "fear": 5, "curiosity": 30,
    "boredom": 15, "tiredness": 10, "agitation": 10, "need_a_rest": 10, "suspicious": 10,
}


def calm_down(emotion_var_class):
    """Move towards the resting level, plus a random step up or down."""

    pull = settings.get("pull", 0.02)      # how fast it returns
    wobble = settings.get("wobble", 1.0)   # size of the random step

    for name, rest in RESTING.items():
        value = getattr(emotion_var_class, name)
        value += (rest - value) * pull
        value += random.uniform(-wobble, wobble)
        setattr(emotion_var_class, name, value)


def update_emotions(emotion_var_class=emotions, state=enviroment_state):

    # POKE
    if state.is_poked and not emotion_var_class.was_poked:
        emotion_var_class.imatient += increase("base_poke_imatient_value", "imatient")
        emotion_var_class.suspicious += increase("base_poke_suspicious_value", "suspicious")
        emotion_var_class.rage += increase("base_poke_rage_value", "rage")
        emotion_var_class.boredom -= 20
        emotion_var_class.joy -= 10
        emotion_var_class.agitation += increase("base_poke_agitation_value", "agitation")
        emotion_var_class.curiosity += increase("base_poke_curiosity_value", "curiosity")

    # BUTTON PRESSED
    if state.is_button_pressed and not emotion_var_class.was_button_pressed:
        emotion_var_class.curiosity += increase("base_button_curiosity_value", "curiosity")
        emotion_var_class.boredom -= 10
        emotion_var_class.agitation += increase("base_button_agitation_value", "agitation")

    # PICKED UP
    if state.is_up and not emotion_var_class.was_up:
        emotion_var_class.curiosity += increase("base_picked_up_curiosity_value", "curiosity")
        emotion_var_class.fear += increase("base_picked_up_fear_value", "fear")
        emotion_var_class.suspicious += increase("base_picked_up_suspicious_value", "suspicious")
        emotion_var_class.agitation += increase("base_picked_up_agitation_value", "agitation")
        emotion_var_class.boredom -= 10

    # FALL
    if state.is_falling and not emotion_var_class.was_falling:
        emotion_var_class.fear += increase("base_fall_fear_value", "fear")
        emotion_var_class.joy -= 20
        emotion_var_class.agitation += increase("base_fall_agitation_value", "agitation")
        emotion_var_class.rage += increase("base_fall_rage_value", "rage")
        emotion_var_class.boredom -= 20
        emotion_var_class.curiosity -= 10

    # CLIFF
    if state.is_on_a_cliff and not emotion_var_class.was_on_a_cliff:
        emotion_var_class.fear += increase("base_cliff_fear_value", "fear")
        emotion_var_class.suspicious += increase("base_cliff_suspicious_value", "suspicious")
        emotion_var_class.agitation += increase("base_cliff_agitation_value", "agitation")
        emotion_var_class.joy -= 5
        emotion_var_class.curiosity -= 10
        emotion_var_class.boredom -= 10

    # WAKE WORD
    if state.wake_word_prounaunced and not emotion_var_class.had_wake_word:
        emotion_var_class.joy += increase("base_wake_word_joy_value", "joy")
        emotion_var_class.suspicious -= 15
        emotion_var_class.curiosity += increase("base_wake_word_curiosity_value", "curiosity")
        emotion_var_class.boredom -= 15
        emotion_var_class.imatient -= 10
        emotion_var_class.agitation += increase("base_wake_word_agitation_value", "agitation")

    # SENTENCE UNDERSTOOD
    if state.someone_talking_and_transcribed and not emotion_var_class.had_transcription:
        emotion_var_class.joy += increase("base_understood_joy_value", "joy")
        emotion_var_class.suspicious -= 10
        emotion_var_class.curiosity += increase("base_understood_curiosity_value", "curiosity")
        emotion_var_class.boredom -= 10
        emotion_var_class.imatient -= 5

    # ASKED TO STOP LISTENING
    if state.asks_to_stop_listen and not emotion_var_class.had_stop_request:
        emotion_var_class.joy -= 10
        emotion_var_class.curiosity -= 10
        emotion_var_class.boredom += increase("base_stop_boredom_value", "boredom")

    # SOMEONE IS TALKING
    if state.someone_is_talking:
        emotion_var_class.curiosity += increase("base_talking_curiosity_value", "curiosity")
        emotion_var_class.boredom -= 0.1
        emotion_var_class.joy += increase("base_talking_joy_value", "joy")
        emotion_var_class.suspicious += increase("base_talking_suspicious_value", "suspicious")
    else:
        emotion_var_class.boredom += increase("base_silence_boredom_value", "boredom")

    # FOLLOW MODE
    if state.ENABLE_FOLLOW:
        emotion_var_class.joy += increase("base_follow_joy_value", "joy")
        emotion_var_class.curiosity += increase("base_follow_curiosity_value", "curiosity")
        emotion_var_class.boredom -= 0.05
        emotion_var_class.need_a_rest += increase("base_follow_need_a_rest_value", "need_a_rest")

    # MOVING
    if state.is_moving:
        emotion_var_class.boredom -= 0.02
        emotion_var_class.tiredness += increase("base_moving_tiredness_value", "tiredness")
        emotion_var_class.need_a_rest += increase("base_moving_need_a_rest_value", "need_a_rest")

    # CHARGING
    if state.is_on_charge:
        emotion_var_class.tiredness -= 2
        emotion_var_class.need_a_rest -= 2
        emotion_var_class.rage -= 1
        emotion_var_class.boredom += increase("base_charging_boredom_value", "boredom")
        emotion_var_class.agitation -= 1
        emotion_var_class.fear -= 1
    else:
        emotion_var_class.need_a_rest += increase("base_not_charging_need_a_rest_value", "need_a_rest")

    # BATTERY IS LOW
    if 3.7 < state.battery_voltage < 3.9:
        emotion_var_class.need_a_rest += increase("base_battery_low_need_a_rest_value", "need_a_rest")
        emotion_var_class.tiredness += increase("base_battery_low_tiredness_value", "tiredness")
        emotion_var_class.imatient += increase("base_battery_low_imatient_value", "imatient")
    elif 0 < state.battery_voltage <= 3.6:
        emotion_var_class.need_a_rest += increase("base_battery_critical_need_a_rest_value", "need_a_rest")
        emotion_var_class.tiredness += increase("base_battery_critical_tiredness_value", "tiredness")
        emotion_var_class.imatient += increase("base_battery_critical_imatient_value", "imatient")
        emotion_var_class.curiosity -= 0.5
        emotion_var_class.joy -= 0.5

    if 1 <= state.number_of_cubes_found < 3:
        emotion_var_class.joy += increase("base_between_one_and_two_cubes_conntecte_joy_value","joy")
    elif state.number_of_cubes_found >= 3: #idk if u can connect more then 3 cubes
        emotion_var_class.joy += increase("base_all_cubes_are_connected_joy_value","joy")


    # CALMING DOWN over time
    calm_down(emotion_var_class)
    emotion_var_class.need_a_rest += increase("base_calm_need_a_rest_value", "need_a_rest")

    # keep everything between 0 and 100
    emotion_var_class.rage = emotion_var_class.limit(emotion_var_class.rage)
    emotion_var_class.imatient = emotion_var_class.limit(emotion_var_class.imatient)
    emotion_var_class.joy = emotion_var_class.limit(emotion_var_class.joy)
    emotion_var_class.fear = emotion_var_class.limit(emotion_var_class.fear)
    emotion_var_class.curiosity = emotion_var_class.limit(emotion_var_class.curiosity)
    emotion_var_class.boredom = emotion_var_class.limit(emotion_var_class.boredom)
    emotion_var_class.tiredness = emotion_var_class.limit(emotion_var_class.tiredness)
    emotion_var_class.agitation = emotion_var_class.limit(emotion_var_class.agitation)
    emotion_var_class.need_a_rest = emotion_var_class.limit(emotion_var_class.need_a_rest)
    emotion_var_class.suspicious = emotion_var_class.limit(emotion_var_class.suspicious)

    # save the state for the next time
    emotion_var_class.was_poked = state.is_poked
    emotion_var_class.was_falling = state.is_falling
    emotion_var_class.was_on_a_cliff = state.is_on_a_cliff
    emotion_var_class.had_wake_word = state.wake_word_prounaunced
    emotion_var_class.was_button_pressed = state.is_button_pressed
    emotion_var_class.was_up = state.is_up
    emotion_var_class.had_stop_request = state.asks_to_stop_listen
    emotion_var_class.had_transcription = state.someone_talking_and_transcribed