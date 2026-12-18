from dronekit import connect
from sensors import HCSR04

# Capteur ultrason frontal
front_hcsr04_sensor = HCSR04(trig_pin=23, echo_pin=24)

THRESHOLD_CM = 60


def map_distance_to_rc_pitch(distance, threshold=THRESHOLD_CM,
                             pitch_neutral=1500, pitch_min=1000, pitch_max=2000):
    # Pas d'obstacle : pitch neutre
    if distance >= threshold:
        return pitch_neutral

    scale_factor = distance / threshold          # 0..1
    smooth_factor = (1 - scale_factor) ** 1      # augmenter l'exposant pour une courbe plus douce
    pitch_range = pitch_max - pitch_neutral
    pitch = pitch_neutral + smooth_factor * pitch_range
    return int(min(max(pitch, pitch_neutral), pitch_max))


if __name__ == "__main__":
    connection_string = '/dev/ttyAMA0'  # Port série vers le Pixhawk
    vehicle = connect(connection_string, wait_ready=True, baud=57600)
    print("Connected to Pixhawk")

    try:
        while True:
            mode = vehicle.mode.name
            distance = front_hcsr04_sensor.measure()

            if mode in ["LOITER", "ALT_HOLD"]:
                if distance < THRESHOLD_CM:
                    # Override du canal 2 (pitch)
                    vehicle.channels.overrides['2'] = map_distance_to_rc_pitch(distance)
                else:
                    # Libère le canal pour rendre la main au pilote
                    if vehicle.channels.overrides.get('2', None) is not None:
                        vehicle.channels.overrides['2'] = None

            # time.sleep(0.1)  # à réactiver si besoin de limiter la fréquence

    except KeyboardInterrupt:
        pass
    finally:
        vehicle.channels.overrides = {}
        vehicle.close()
        front_hcsr04_sensor.cleanup()
