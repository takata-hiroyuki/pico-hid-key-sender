import time
import board
import digitalio
import pwmio
import busio
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS
from adafruit_ssd1306 import SSD1306_I2C
from digitalio import DigitalInOut, Direction

i2c = busio.I2C(scl=board.GP1, sda=board.GP0)
oled = SSD1306_I2C(128, 64, i2c)

BIOS_PASSWORD = 'HOGE-HOGEHOGE'
EMAIL = 'FUGAFUGA@PIYOPIYO'
PASSWORD = 'HIDEBU'

kbd = Keyboard(usb_hid.devices)
layout = KeyboardLayoutUS(kbd)

sw1 = digitalio.DigitalInOut(board.GP21)
sw1.direction = digitalio.Direction.INPUT
sw1.pull = digitalio.Pull.UP

sw2 = digitalio.DigitalInOut(board.GP20)
sw2.direction = digitalio.Direction.INPUT
sw2.pull = digitalio.Pull.UP

sw3 = digitalio.DigitalInOut(board.GP19)
sw3.direction = digitalio.Direction.INPUT
sw3.pull = digitalio.Pull.UP

buzzer = pwmio.PWMOut(board.GP16, frequency=2300)
led = pwmio.PWMOut(board.GP25, frequency=5000)

old_sw1_value = True
old_sw2_value = True
old_sw2_value = True

# 初期表示用関数
def oledDefaultDisplay():
    oled.fill(0)

    # タイトル風
    oled.text("=== My Pico Board ===", 0, 0, 1)

    # 区切り線
    oled.line(0, 10, 127, 10, 1)

    # メニュー風テキスト
    oled.text("SW1: BIOS PASS", 0, 15, 1)
    oled.text("SW2: EMAIL     ", 0, 25, 1)
    oled.text("SW3: PASSWORD  ", 0, 35, 1)

    # 下段にスクロール用デコレーション
    oled.text("> Ready to send key <", 0, 50, 1)

    oled.show()

# --- JIS記号テーブル（US → JIS変換） ---
jis_map = {
    "@": (False, Keycode.LEFT_BRACKET),       # @ = [
    "[": (False, Keycode.RIGHT_BRACKET),      # [ = ]
    "]": (True,  Keycode.BACKSLASH),          # ] = Shift + \
    "{": (True,  Keycode.RIGHT_BRACKET),      # { = Shift + ]
    "}": (True,  Keycode.BACKSLASH),          # } = Shift + \
    ":": (True,  Keycode.SEMICOLON),          # : = Shift + ;
    ";": (False, Keycode.SEMICOLON),          # ; = ;
    '"': (True,  Keycode.QUOTE),              # " = Shift + '
    "'": (False, Keycode.QUOTE),              # ' = '
    "+": (True,  Keycode.EQUALS),             # + = Shift + =
    "=": (False, Keycode.EQUALS),             # = = =
    "*": (True,  Keycode.EIGHT),              # * = Shift + 8
    "&": (True,  Keycode.SEVEN),              # & = Shift + 7
    "%": (True,  Keycode.FIVE),               # % = Shift + 5
    "$": (True,  Keycode.FOUR),               # $ = Shift + 4
    "#": (True,  Keycode.THREE),              # # = Shift + 3
    "!": (True,  Keycode.ONE),                # ! = Shift + 1
    "(": (True,  Keycode.NINE),               # ( = Shift + 9
    ")": (True,  Keycode.ZERO),               # ) = Shift + 0
    "-": (False, Keycode.MINUS),              # - = -
    "_": (True,  Keycode.MINUS),              # _ = Shift + -
    "/": (False, Keycode.FORWARD_SLASH),      # / = /
    "?": (True,  Keycode.FORWARD_SLASH),      # ? = Shift + /
    "\\": (False, Keycode.BACKSLASH),         # \ = \
    "|": (True,  Keycode.BACKSLASH),          # | = Shift + \
    "<": (True,  Keycode.COMMA),              # < = Shift + ,
    ">": (True,  Keycode.PERIOD),             # > = Shift + .
    ",": (False, Keycode.COMMA),              # , = ,
    ".": (False, Keycode.PERIOD),             # . = .
    "~": (True,  Keycode.GRAVE_ACCENT),       # ~ = Shift + `
    "`": (False, Keycode.GRAVE_ACCENT),       # ` = `
}

digit_map = {
    "0": Keycode.ZERO,
    "1": Keycode.ONE,
    "2": Keycode.TWO,
    "3": Keycode.THREE,
    "4": Keycode.FOUR,
    "5": Keycode.FIVE,
    "6": Keycode.SIX,
    "7": Keycode.SEVEN,
    "8": Keycode.EIGHT,
    "9": Keycode.NINE,
}

def jis_write(text: str):
    """日本語(JIS)配列として文字列を入力する"""
    for ch in text:
        # 1) 大文字
        if "A" <= ch <= "Z":
            kbd.press(Keycode.SHIFT, getattr(Keycode, ch))
            kbd.release_all()
            continue

        # 2) 小文字
        if "a" <= ch <= "z":
            k = getattr(Keycode, ch.upper())
            kbd.press(k)
            kbd.release_all()
            continue

        # 3) 数字
        if ch.isdigit():
            kbd.press(digit_map[ch])
            kbd.release_all()
            continue

        # 4) JIS変換表にある記号
        if ch in jis_map:
            need_shift, key = jis_map[ch]
            if need_shift:
                kbd.press(Keycode.SHIFT, key)
            else:
                kbd.press(key)
            kbd.release_all()
            continue

        # 5) スペースなど
        if ch == " ":
            kbd.press(Keycode.SPACE)
            kbd.release_all()
            continue

        # 6) 未対応記号（必要なら追加できます）
        print("未対応の記号:", ch)

def oledDisplayWithBuzzerAndInput(displayText: str, text: str):
    # ディスプレイ表示とブザー、キーボード入力を行う
    oled.fill(0)
    oled.text(displayText, 0,0,1)
    oled.text(text, 0,10,1)
    oled.show()

    buzzer.duty_cycle = 10000
    time.sleep(0.1)
    buzzer.duty_cycle = 0

    jis_write(text)
    kbd.press(Keycode.ENTER)
    kbd.release_all()

while True:
    oledDefaultDisplay()
    if sw1.value == False and old_sw1_value == True:
        oledDisplayWithBuzzerAndInput('BIOS PASSWORD:', BIOS_PASSWORD)

    if sw2.value == False and old_sw2_value == True:
        oledDisplayWithBuzzerAndInput('EMAIL:', EMAIL)

    if sw3.value == False and old_sw3_value == True:
        oledDisplayWithBuzzerAndInput('PASSWORD:', PASSWORD)

    old_sw1_value = sw1.value
    old_sw2_value = sw2.value
    old_sw3_value = sw3.value
    time.sleep(0.1)
