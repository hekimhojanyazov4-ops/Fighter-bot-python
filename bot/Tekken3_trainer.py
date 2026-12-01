#!/usr/bin/env python3
"""
Tekken 3 Move Trainer / Input Display
======================================

Bu programma PS1 "Tekken 3" oyny ucin duzulen hereket (command) bazasyny
(tekken3_movedb.json) okap, klawiatura arkaly basylan toketleri Tekken
belgilerine (notation) owurup, haysy hereketiň (ýa-da hereketleriň)
yerine yetirilenligini ekranda real wagtda gorkezyar.

AHMIYETLI DUSUNDIRIS
---------------------
Bu program hic bir emulyatora ya-da oyun prosesine goni "basyp" girip
bilmeyar (hic hili process-injection ýa-da emulyator-hack ýok). Ol diňe:
  1) Siziň basýan klawisalaryňyzy okaýar (a/x/z/s + arrow keys),
  2) Olary Tekken aňlatmasyna (1 2 3 4 / f b d u df db uf ub / +) owurýar,
  3) JSON bazadaky hereket yzygiderlikleri bilen deňeşdirip, tapylan
     hereketi ekranda görkezýär (hereket trenažýory / "input display").

Hakyky PS1 Tekken 3 oýnunda bu hereketleri ýerine ýetirmek üçin,
görkezilen "notation" setirini öz emulýatoryňyzyň klawiatura
birikdirmesinde (kontroller konfigurasiýasynda) özüňiz basmaly bolarsyňyz.

KLAWIATURA BIRIKDIRMESI (JSON-daky "controls.buttons" bilen gabat gelyar)
  A  -> 1  (çep ýumruk / left punch)
  X  -> 2  (sag ýumruk / right punch)
  Z  -> 3  (çep aýak / left kick)
  S  -> 4  (sag aýak / right kick)
  Arrow Up/Down/Left/Right -> ugur toketleri (facing-a gora f/b cozulyar)
  TAB -> gahrymanyň "duran tarapyny" (facing) cal-de-cuwur (flip)
  F1..F9 / character saylamak: programma başlanda sanaw gorkezilyar

Gerekli kitaphana:
    pip install pynput

Ulanmak:
    python3 tekken3_trainer.py
"""

import json
import os
import sys
import time
import threading
from collections import deque

try:
    from pynput import keyboard
except ImportError:
    print("Bu program 'pynput' kitaphanasyny talap edyar.")
    print("Gurnamak ucin:  pip install pynput")
    sys.exit(1)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tekken3_movedb.json")

TICK_HZ = 60            # oyun-stil sample rate
TICK_DT = 1.0 / TICK_HZ
SIMULTANEOUS_WINDOW = 0.07   # shu wagt araligynda basylan dugmalar "+" hasaplanyar
BUFFER_MAX_TOKENS = 24       # yatda saklanjak iň soňky toketleriň sany
IDLE_RESET_SEC = 2.5         # hic zat basylmasa buferi arassalamak ucin garasylýan wagt


# ---------------------------------------------------------------------
# JSON bazany yukle
# ---------------------------------------------------------------------
def load_db(path=DB_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_move_index(db):
    """
    Har bir hereketi (character ady, kategoriya [moves/throws], hereket
    maglumaty, token-lere bolunen notation) öz icine alyan sanawa öwür.
    """
    index = []

    def tokenize(notation):
        # "close", "CH", "LAND" yaly sart belgilerini we "!" (hold)
        # yaly bezeg belgilerini aýryp, arassa hereket toketlerini al.
        raw = notation.replace(",", " ").split()
        tokens = []
        for t in raw:
            if t in ("close", "CH", "LAND", "or"):
                continue
            tokens.append(t.rstrip("!"))
        return [t for t in tokens if t]

    for cname, cdata in db.get("characters", {}).items():
        for bucket in ("moves", "throws"):
            for mv in cdata.get(bucket, []):
                notation = mv.get("notation", "")
                if not notation or " " not in notation and notation in ("1", "2", "3", "4"):
                    pass  # single-button moves are still indexed below
                tokens = tokenize(notation)
                if not tokens:
                    continue
                index.append({
                    "character": cname,
                    "display_name": cdata.get("display_name", cname),
                    "name": mv.get("name"),
                    "notation": notation,
                    "tokens": tokens,
                    "category": mv.get("category"),
                    "required_stance": mv.get("required_stance"),
                    "hit_level": mv.get("hit_level"),
                    "verified": mv.get("verified_against_source", False),
                })

    # shared_movement hem goş
    for mv in db.get("shared_movement", []):
        notation = mv.get("notation", "")
        tokens = [t.rstrip("!") for t in notation.split()]
        index.append({
            "character": "ALL",
            "display_name": "Shared",
            "name": mv.get("name"),
            "notation": notation,
            "tokens": tokens,
            "category": mv.get("category"),
            "required_stance": None,
            "hit_level": None,
            "verified": mv.get("verified_against_source", False),
        })
    return index


# ---------------------------------------------------------------------
# Klawiatura -> Tekken token owrulisi
# ---------------------------------------------------------------------
BUTTON_KEYS = {"a": "1", "x": "2", "z": "3", "s": "4"}

DIR_FROM_ARROWS = {
    frozenset(): None,
    frozenset({"up"}): "u",
    frozenset({"down"}): "d",
    frozenset({"left"}): "L",   # placeholder, resolved to f/b by facing
    frozenset({"right"}): "R",  # placeholder, resolved to f/b by facing
    frozenset({"up", "left"}): "UL",
    frozenset({"up", "right"}): "UR",
    frozenset({"down", "left"}): "DL",
    frozenset({"down", "right"}): "DR",
}


class InputState:
    def __init__(self):
        self.lock = threading.Lock()
        self.pressed = set()         # physically-held keys right now
        self.facing_right = True     # True: opponent is to the right (Right arrow = f)
        self.buffer = deque(maxlen=BUFFER_MAX_TOKENS)
        self.last_token = None
        self.last_token_time = 0.0
        self.last_activity = time.time()
        self.stance = None           # e.g. "AOP", "BT", "HSP", "RLX" - toggled manually (F5..F8)
        self.character = None
        self.running = True

    def resolve_direction(self):
        arrows = frozenset(k for k in ("up", "down", "left", "right") if k in self.pressed)
        raw = DIR_FROM_ARROWS.get(arrows)
        if raw is None:
            return None
        side = 1 if self.facing_right else -1

        def lr(tag):
            # tag: "L" or "R" meaning the *screen* arrow pressed
            is_forward = (tag == "R" and side == 1) or (tag == "L" and side == -1)
            return "f" if is_forward else "b"

        mapping = {
            "u": "u", "d": "d",
            "L": lr("L"), "R": lr("R"),
            "UL": "uf" if lr("L") == "f" else "ub",
            "UR": "uf" if lr("R") == "f" else "ub",
            "DL": "df" if lr("L") == "f" else "db",
            "DR": "df" if lr("R") == "f" else "db",
        }
        return mapping.get(raw)

    def resolve_buttons(self):
        btns = sorted(BUTTON_KEYS[k] for k in self.pressed if k in BUTTON_KEYS)
        return "+".join(btns) if btns else None

    def current_token(self):
        d = self.resolve_direction()
        b = self.resolve_buttons()
        if d and b:
            return f"{d}+{b}"
        if d:
            return d
        if b:
            return b
        return None


# ---------------------------------------------------------------------
# Moves matching
# ---------------------------------------------------------------------
def match_buffer(buffer_tokens, move_index, state):
    """
    Buferiñ soñky toketleri bilen gabat gelyan hereketleri (iñ uzynyndan
    iñ gyskasyna cenli) tapyar. required_stance bar bolsa, häzirki
    stance bilen deñeşdirilýär.
    """
    matches = []
    buf = list(buffer_tokens)
    for mv in move_index:
        toks = mv["tokens"]
        n = len(toks)
        if n == 0 or n > len(buf):
            continue
        if buf[-n:] == toks:
            if mv["required_stance"] and mv["required_stance"] != state.stance:
                continue
            if state.character and mv["character"] not in (state.character, "ALL"):
                continue
            matches.append(mv)
    # iñ uzyn (has takyk) gabat gelmäni ileri tut
    matches.sort(key=lambda m: -len(m["tokens"]))
    return matches


# ---------------------------------------------------------------------
# Esasy loop
# ---------------------------------------------------------------------
KEY_NAME_MAP = {
    keyboard.Key.up: "up",
    keyboard.Key.down: "down",
    keyboard.Key.left: "left",
    keyboard.Key.right: "right",
}

STANCE_HOTKEYS = {
    keyboard.Key.f5: "AOP",
    keyboard.Key.f6: "BT",
    keyboard.Key.f7: "HSP",
    keyboard.Key.f8: "RLX",
    keyboard.Key.f9: None,   # stance-i arassala
}


def main():
    db = load_db()
    move_index = build_move_index(db)
    state = InputState()

    chars = list(db.get("characters", {}).keys())
    print("=" * 64)
    print(" TEKKEN 3 HEREKET TRENAŽÝORY (klawiatura -> notation eşlesmesi)")
    print("=" * 64)
    print("Elyeterli gahrymanlar:")
    for i, c in enumerate(chars, 1):
        print(f"  {i:>2}. {c} ({db['characters'][c].get('display_name')})")
    print()
    sel = input("Gahryman saýlaň (san giriziň, ya-da bos goýup hemmesini ulanyn): ").strip()
    if sel.isdigit() and 1 <= int(sel) <= len(chars):
        state.character = chars[int(sel) - 1]
        print(f"-> Saýlandy: {state.character}")
    else:
        print("-> Ähli gahrymanlaryň hereketleri gözlener.")

    print()
    print("Dolandyrys: A=1(cep yumruk) X=2(sag yumruk) Z=3(cep ayak) S=4(sag ayak)")
    print("Arrow keys = ugur, TAB = facing cal-de-cuwur, F5-F8 = stance (AOP/BT/HSP/RLX), F9=stance arassala")
    print("Cykmak ucin: ESC")
    print()

    def on_press(key):
        with state.lock:
            if key == keyboard.Key.esc:
                state.running = False
                return False
            if key == keyboard.Key.tab:
                state.facing_right = not state.facing_right
                side = "sag (right)" if state.facing_right else "cep (left)"
                print(f"[facing cal-de-cuwur edildi -> öňe tarap indi: {side}]")
                return
            if key in STANCE_HOTKEYS:
                state.stance = STANCE_HOTKEYS[key]
                print(f"[stance -> {state.stance}]")
                return
            name = KEY_NAME_MAP.get(key)
            if name:
                state.pressed.add(name)
                return
            ch = getattr(key, "char", None)
            if ch and ch.lower() in BUTTON_KEYS:
                state.pressed.add(ch.lower())

    def on_release(key):
        with state.lock:
            name = KEY_NAME_MAP.get(key)
            if name:
                state.pressed.discard(name)
                return
            ch = getattr(key, "char", None)
            if ch and ch.lower() in BUTTON_KEYS:
                state.pressed.discard(ch.lower())

    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()

    try:
        while state.running:
            t0 = time.time()
            with state.lock:
                tok = state.current_token()
                if tok:
                    state.last_activity = time.time()
                    if tok != state.last_token:
                        # HER BASYLAN TOKEN GONI CONSOLA CYKARYLYAR
                        print(f">> basyldy: {tok}")
                        state.buffer.append(tok)
                        state.last_token = tok
                        matches = match_buffer(state.buffer, move_index, state)
                        if matches:
                            best = matches[0]
                            tag = "OK" if best["verified"] else "?? (barlanmadyk)"
                            print(
                                f"   [{tag}] {best['display_name']}: {best['name']}  "
                                f"({best['notation']})  [hit:{best['hit_level']}]"
                            )
                else:
                    state.last_token = None
                    if time.time() - state.last_activity > IDLE_RESET_SEC and state.buffer:
                        state.buffer.clear()

            dt = time.time() - t0
            time.sleep(max(0.0, TICK_DT - dt))
    except KeyboardInterrupt:
        pass
    finally:
        listener.stop()
        print("\nCykyldy.")


if __name__ == "__main__":
    main()