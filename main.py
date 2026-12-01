
import argparse
import logging
import signal
import sys
import time

import cv2

from config import (
    BOT_SETTINGS,
    SCREEN_SETTINGS,
    DRY_RUN,
    HEALTH_BAR_ROIS,
)

from vision.window_finder import find_game_window
from vision.capture import WindowCapture
from vision.analyzer import FrameAnalyzer
from vision.character_detector import CharacterDetector
from vision.health_detector import HealthDetector
from vision.combat_state import CombatStateAnalyzer

from ai.brain import CombatBrain
from controller.keyboard import KeyboardController
from learning.store import ExperienceStore
from app.instance_lock import SingleInstance
from app.stats import RuntimeStats


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )


def run(args):
    logger = logging.getLogger("TekkenAI")
    stop = False

    def request_stop(_sig, _frame):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGINT, request_stop)

    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, request_stop)

    with SingleInstance("Tekken3AI_Background_Mutex") as lock:

        if not lock.acquired:
            logger.error("Another AI instance is already running.")
            return 2

        window = find_game_window(args.window)

        if window is None:
            logger.error("Tekken 3 window not found.")
            return 1

        logger.info("Game window: %s", window.title)
        logger.info("Background Vision Engine started.")
        logger.info("Dry run: %s", args.dry_run)

        capture = WindowCapture(window)

        analyzer = FrameAnalyzer()

        character_detector = CharacterDetector(
            motion_threshold=22,
            minimum_area=100,
            max_candidates=10,
        )

        health_detector = HealthDetector(
            player_rois=HEALTH_BAR_ROIS
        )

        combat_analyzer = CombatStateAnalyzer()
        brain = CombatBrain(BOT_SETTINGS)

        controller = KeyboardController(
            BOT_SETTINGS,
            dry_run=args.dry_run,
        )

        store = ExperienceStore()
        stats = RuntimeStats()

        target_fps = max(1, int(SCREEN_SETTINGS["fps"]))
        frame_interval = 1.0 / target_fps

        last_log = 0.0
        last_action = 0.0
        screenshot_saved = False

        exit_code = 0

        try:
            while not stop:
                loop_start = time.perf_counter()

                frame = capture.read()

                if frame is None:
                    logger.warning(
                        "Game window unavailable: %s",
                        capture.last_error,
                    )
                    time.sleep(0.5)
                    continue

                # Save one frame only when explicitly requested.
                if args.save_frame and not screenshot_saved:
                    success = cv2.imwrite(
                        "tekken_capture.png",
                        frame,
                    )

                    if success:
                        logger.info(
                            "Screenshot saved: tekken_capture.png"
                        )
                        screenshot_saved = True
                    else:
                        logger.error("Could not save screenshot.")

                # 1. Analyze screen motion
                observation = analyzer.analyze(frame)

                # 2. Detect moving visual regions
                characters = character_detector.detect(frame)

                # 3. Estimate health bars
                health = health_detector.analyze(frame)

                # 4. Build combined combat state
                combat_state = combat_analyzer.build(
                    frame,
                    observation,
                    characters,
                    health,
                )

                # 5. Select action
                action = brain.choose_action(combat_state)

                now = time.monotonic()

                reaction_delay = max(
                    0.05,
                    float(BOT_SETTINGS["reaction_delay"]),
                )

                if now - last_action >= reaction_delay:
                    controller.execute(action)

                    last_action = now

                    store.record(
                        observation,
                        action,
                    )

                stats.add_frame()

                # 6. Periodic diagnostics
                if now - last_log >= 2.0:
                    logger.info(
                        "STATE=%s | ACTION=%s | "
                        "MOTION=%.3f | REGIONS=%d | "
                        "P1_HP=%s | P2_HP=%s | FRAMES=%d",
                        combat_state.motion_state,
                        action.name,
                        observation.motion,
                        len(combat_state.moving_regions),
                        combat_state.player_1_health,
                        combat_state.player_2_health,
                        stats.frames,
                    )

                    last_log = now

                elapsed = time.perf_counter() - loop_start

                if elapsed < frame_interval:
                    time.sleep(frame_interval - elapsed)

        except Exception:
            exit_code = 1
            logger.exception("Unexpected AI engine error.")

        finally:
            controller.release_all()
            capture.close()
            store.close()

            logger.info(
                "Bot stopped safely. Frames: %d",
                stats.frames,
            )

    return exit_code


def main():
    configure_logging()

    parser = argparse.ArgumentParser(
        description="Tekken 3 Background AI"
    )

    parser.add_argument(
        "--window",
        default=None,
        help="Game window title",
    )

    parser.add_argument(
        "--live",
        action="store_true",
        help="Request live keyboard control",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Force observation-only mode",
    )

    parser.add_argument(
        "--save-frame",
        action="store_true",
        help="Save the first captured frame",
    )

    args = parser.parse_args()

    args.dry_run = (
        not args.live
        or args.dry_run
        or DRY_RUN
    )

    return run(args)


if __name__ == "__main__":
    sys.exit(main())
