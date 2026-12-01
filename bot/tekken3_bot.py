
import random
import time
import pydirectinput

# Bot sazlamalary
MIN_HOLD = 0.05
MAX_HOLD = 0.20

MIN_WAIT = 0.03
MAX_WAIT = 0.12

# Diňe şu düwmeler ulanylýar
KEYS = [
    "a", "s", "z", "x",
    "up", "down", "left", "right"
]

# Bir wagtda basyljak düwmeleriň sany
MAX_COMBINATION = 3

pydirectinput.PAUSE = 0


def release_all():
    for key in KEYS:
        pydirectinput.keyUp(key)


def random_action():
    count = random.randint(1, MAX_COMBINATION)

    selected = random.sample(KEYS, count)
    hold_time = random.uniform(MIN_HOLD, MAX_HOLD)

    try:
        for key in selected:
            pydirectinput.keyDown(key)

        time.sleep(hold_time)

    finally:
        for key in selected:
            pydirectinput.keyUp(key)

    time.sleep(random.uniform(MIN_WAIT, MAX_WAIT))


def main():
    print("TEKKEN 3 KEYBOARD BOT")
    print("--------------------")
    print("Game penjiresini işjeňleşdir.")
    print("Bot 3 sekuntdan başlaýar.")
    print("CTRL + C bilen duruz.")

    time.sleep(3)

    try:
        while True:
            random_action()

    except KeyboardInterrupt:
        print("\nBot duruzylýar...")

    finally:
        release_all()
        print("Bot duruzdy.")


if __name__ == "__main__":
    main()
