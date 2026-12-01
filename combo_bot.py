
import random
import time
import pydirectinput

# Klawiş kombinasiýalary
COMBOS = [
    ["x", "a"],
    ["z", "s"],
    ["left", "x"],
    ["right", "a"],
    ["down", "z"],
    ["down", "s"],
    ["left", "right", "x"],
    ["down", "right", "a"],
    ["right", "down", "x"],
    ["left", "down", "z"],
    ["x", "a", "z"],
    ["s", "x", "a"],
]

PRESS_TIME = 0.09
COMBO_DELAY = 0.12

def execute_combo(combo):
    print("Combo:", " + ".join(combo))

    for key in combo:
        pydirectinput.keyDown(key)

    time.sleep(PRESS_TIME)

    for key in combo:
        pydirectinput.keyUp(key)

    time.sleep(COMBO_DELAY)


print("TEKKEN 3 COMBO BOT")
print("5 sekuntdan soň başlanýar.")
print("Saklamak: CTRL + C")

pydirectinput.PAUSE = 0
time.sleep(5)

try:
    while True:
        combo = random.choice(COMBOS)
        execute_combo(combo)

        # Käwagt gysga arakesme
        time.sleep(random.uniform(0.1, 0.3))

except KeyboardInterrupt:
    print("\nBot saklandy.")

finally:
    for key in [
        "up", "down", "left", "right",
        "a", "s", "z", "x"
    ]:
        pydirectinput.keyUp(key)
