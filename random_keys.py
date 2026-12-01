
import random
import time
import pydirectinput

# Tekken üçin ulanylýan klawişler
KEYS = [
    "up",
    "down",
    "left",
    "right",
    "a",
    "s",
    "z",
    "x"
]

# Klawişiň basylýan wagty (sekunt)
MIN_PRESS_TIME = 0.08
MAX_PRESS_TIME = 0.25

# Klawişleriň arasyndaky arakesme
MIN_DELAY = 0.05
MAX_DELAY = 0.20

# Başlamakdan öň garaşylýan wagt
START_DELAY = 5

print("Tekken Random Key Presser")
print("-------------------------")
print("5 sekuntdan soň başlanýar...")
print("Programmany saklamak üçin CTRL + C bas.")

pydirectinput.PAUSE = 0

time.sleep(START_DELAY)

try:
    while True:
        # Tötänleýin klawiş saýla
        key = random.choice(KEYS)

        # Basylýan wagty saýla
        press_time = random.uniform(
            MIN_PRESS_TIME,
            MAX_PRESS_TIME
        )

        print(f"Pressed: {key}")

        pydirectinput.keyDown(key)
        time.sleep(press_time)
        pydirectinput.keyUp(key)

        # Indiki klawişe çenli garaş
        time.sleep(
            random.uniform(MIN_DELAY, MAX_DELAY)
        )

except KeyboardInterrupt:
    print("\nProgramma saklandy.")

finally:
    # Saklananda ähli klawişleri boşat
    for key in KEYS:
        try:
            pydirectinput.keyUp(key)
        except Exception:
            pass

    print("Ähli klawişler boşadyldy.")
