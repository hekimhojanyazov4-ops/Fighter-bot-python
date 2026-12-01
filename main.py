import cv2
import time

from vision.capture import ScreenCapture
from config import SCREEN_SETTINGS


def main():

    capture = ScreenCapture(
        SCREEN_SETTINGS["monitor"]
    )

    print("Tekken 3 AI Vision Engine started")
    print("Press Q to exit")
    print("Press S to save a screenshot")

    while True:

        start = time.time()

        frame = capture.get_frame()

        cv2.imshow(
            "Tekken 3 AI Vision",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        if key == ord("s"):
            cv2.imwrite(
                "logs/tekken_screen.png",
                frame
            )
            print("Screenshot saved!")

        elapsed = time.time() - start

        if elapsed < 1 / SCREEN_SETTINGS["fps"]:
            time.sleep(
                1 / SCREEN_SETTINGS["fps"] - elapsed
            )

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()