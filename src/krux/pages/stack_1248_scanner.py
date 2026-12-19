# The MIT License (MIT)

# Copyright (c) 2021-2024 Krux contributors

# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:

# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.

# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

import lcd
import math
import sensor
import time
from krux.pages import Page, FLASH_MSG_TIME
from krux.wdt import wdt
from krux.krux_settings import t, Settings
from krux.camera import BINARY_GRID_MODE
from krux.kboard import kboard
from krux.pages.tiny_seed import to_words, check_sum_bg

# Stackbit 1248 full plate: 85mm x 54mm, 16 columns x 12 rows, 12 words
GRID_COLS = 16
GRID_ROWS = 12
# Cells on the plate borders are wider than the inner ones. Fractions of
# the plate size, measured on Stackbit's seed recovery template
EDGE_COL_FRACTION = 0.070
EDGE_ROW_FRACTION = 0.0946
# Each half stores 6 words, one per pair of rows: an engraved index column,
# a thousands column and three column pairs in 1248 code
WORDS_PER_HALF = 6
HALF_COL_OFFSETS = (0, 8)
# Plate aspect ratio = 85 / 54 ~ 1.57
ASPECT_LOW = 1.3
ASPECT_HIGH = 1.85
# Checksum masks: 4 bits for 12 words, 8 bits for 24 words
CHECKSUM_12W_MASK = 0b00000001111
CHECKSUM_24W_MASK = 0b00011111111
# Each word takes the value read in most of the last VOTE_FRAMES frames,
# and the voted reading must repeat in STABLE_READINGS frames to be accepted
VOTE_FRAMES = 5
STABLE_READINGS = 3
# The central 60% of each cell is evaluated: away from grid lines, while
# still finding punches made a bit off the cell center
EVAL_FRACTION = 0.6
# The plate's borders and rounded corners look dark on camera, so evaluated
# areas keep these margins, as fractions of the plate, from them. The side
# margin is narrower: border columns hold punches closer to the edge
BORDER_MARGIN_X = 0.02
BORDER_MARGIN_Y = 0.03
# Punches are darker than the digits engraved under them: the level that
# splits punched from unpunched cells is found on each frame, but a punch is
# never less than MIN_PUNCH_CONTRAST darker than its own cell
MIN_PUNCH_CONTRAST = 0x30


def cell_edges(cells, edge_fraction):
    """Cell boundaries as fractions of the plate, with wider first and last cells"""
    inner_fraction = (1 - 2 * edge_fraction) / (cells - 2)
    return [0] + [edge_fraction + i * inner_fraction for i in range(cells - 1)] + [1]


COL_EDGES = cell_edges(GRID_COLS, EDGE_COL_FRACTION)
ROW_EDGES = cell_edges(GRID_ROWS, EDGE_ROW_FRACTION)


def split_level(values):
    """Value that best splits values into a low and a high group (Otsu)"""
    values = sorted(values)
    total = sum(values)
    best_score, level = 0, values[-1]
    low_sum = 0
    for low_count in range(1, len(values)):
        low_sum += values[low_count - 1]
        high_count = len(values) - low_count
        low_mean = low_sum / low_count
        high_mean = (total - low_sum) / high_count
        score = low_count * high_count * (high_mean - low_mean) ** 2
        if score > best_score:
            best_score = score
            level = (values[low_count - 1] + values[low_count]) / 2
    return level


class StackbitScanner(Page):
    """Uses the camera to read the punch pattern of a Stackbit 1248 metal plate"""

    def __init__(self, ctx):
        super().__init__(ctx, None)
        self.ctx = ctx
        self.plate_center = (0, 0)
        self.plate_size = (0, 0)
        self.plate_cos, self.plate_sin = 1, 0
        self.blob_otsu = 0x80
        self.previous_numbers = None
        self.stable_readings = 0
        self.recent_numbers = []

    def _detect_plate(self, img):
        """Detects the plate as a bright blob with the 1248 plate aspect ratio"""
        try:
            self.blob_otsu = img.get_histogram().get_threshold().value()
        except Exception:
            pass
        blobs = img.find_blobs(
            [(self.blob_otsu, 255)], x_stride=10, y_stride=10, area_threshold=5000
        )
        best_blob = None
        best_diff = float("inf")
        medium_aspect = (ASPECT_LOW + ASPECT_HIGH) / 2
        for blob in blobs:
            rect = blob.rect()
            if not rect[3]:
                continue
            aspect = rect[2] / rect[3]
            if (
                rect[0] >= 0
                and rect[1] >= 0
                and rect[0] + rect[2] < img.width()
                and rect[1] + rect[3] < img.height()
                and ASPECT_LOW < aspect < ASPECT_HIGH
            ):
                diff = abs(aspect - medium_aspect)
                if diff < best_diff:
                    best_diff = diff
                    best_blob = blob
        if best_blob:
            img.draw_rectangle(best_blob.rect(), lcd.WHITE, thickness=2)
        return best_blob

    def _map_punches_region(self, plate):
        """Measures the plate's center, size and rotation from its blob"""
        x, y, w, h = plate.rect()
        # Blob rotation is the angle of the plate's long side, kept near 0
        angle = plate.rotation()
        if angle > math.pi / 2:
            angle -= math.pi
        cos, sin = math.cos(angle), abs(math.sin(angle))
        # The bounding box of a rotated plate is larger than the plate
        cos_2 = cos * cos - sin * sin
        self.plate_size = ((w * cos - h * sin) / cos_2, (h * cos - w * sin) / cos_2)
        self.plate_center = (x + w / 2, y + h / 2)
        self.plate_cos, self.plate_sin = math.cos(angle), math.sin(angle)

    def _plate_rect(self, left, top, right, bottom):
        """Rect centered on a region of the rotated plate, given in plate fractions"""
        plate_w, plate_h = self.plate_size
        # Region center offset from the plate center, rotated with the plate
        offset_x = ((left + right) / 2 - 0.5) * plate_w
        offset_y = ((top + bottom) / 2 - 0.5) * plate_h
        x = self.plate_center[0] + offset_x * self.plate_cos - offset_y * self.plate_sin
        y = self.plate_center[1] + offset_x * self.plate_sin + offset_y * self.plate_cos
        w = (right - left) * plate_w
        h = (bottom - top) * plate_h
        return (round(x - w / 2), round(y - h / 2), round(w), round(h))

    def _cell_rect(self, col, row):
        """Rect of a whole plate cell"""
        return self._plate_rect(
            COL_EDGES[col], ROW_EDGES[row], COL_EDGES[col + 1], ROW_EDGES[row + 1]
        )

    def _eval_rect(self, col, row):
        """Rect of a cell's central part, kept away from the plate borders"""
        left, right = COL_EDGES[col], COL_EDGES[col + 1]
        top, bottom = ROW_EDGES[row], ROW_EDGES[row + 1]
        inset_x = (right - left) * (1 - EVAL_FRACTION) / 2
        inset_y = (bottom - top) * (1 - EVAL_FRACTION) / 2
        return self._plate_rect(
            max(left + inset_x, BORDER_MARGIN_X),
            max(top + inset_y, BORDER_MARGIN_Y),
            min(right - inset_x, 1 - BORDER_MARGIN_X),
            min(bottom - inset_y, 1 - BORDER_MARGIN_Y),
        )

    def _cell_darkness(self, img, col, row):
        """How much darker a cell's center is than the cell itself

        Comparing each cell with its own plate level, instead of a global
        threshold, ignores shadows and uneven light over the plate
        """
        cell_rect = self._cell_rect(col, row)
        eval_rect = self._eval_rect(col, row)
        plate_level = img.get_statistics(roi=cell_rect).median()
        darkness = plate_level - img.get_statistics(roi=eval_rect).min()
        return darkness, eval_rect

    def _decode_word(self, punched, col_offset, row):
        """Decodes one word number from its pair of rows, 0 if punches are invalid"""
        # Thousands digit: upper row=1, lower row=2
        col = col_offset + 1
        digits = [((col, row) in punched) + 2 * ((col, row + 1) in punched)]
        # Hundreds, tens and units digits: upper row=1|2, lower row=4|8
        for col in range(col_offset + 2, col_offset + 8, 2):
            digits.append(
                ((col, row) in punched)
                + 2 * ((col + 1, row) in punched)
                + 4 * ((col, row + 1) in punched)
                + 8 * ((col + 1, row + 1) in punched)
            )
        if digits[0] > 2 or max(digits[1:]) > 9:
            return 0
        return digits[0] * 1000 + digits[1] * 100 + digits[2] * 10 + digits[3]

    def _detect_punches(self, img):
        """Reads all plate cells, draws the punched ones and returns 12 word numbers"""
        cells = {}
        for col_offset in HALF_COL_OFFSETS:
            # The engraved index column of each half is skipped
            for col in range(col_offset + 1, col_offset + 8):
                for row in range(GRID_ROWS):
                    cells[(col, row)] = self._cell_darkness(img, col, row)
        level = split_level([darkness for darkness, _ in cells.values()])
        level = max(level, MIN_PUNCH_CONTRAST)
        punched = set()
        for cell, (darkness, eval_rect) in cells.items():
            if darkness > level:
                punched.add(cell)
                img.draw_rectangle(eval_rect, color=lcd.WHITE)
        numbers = []
        for col_offset in HALF_COL_OFFSETS:
            for word in range(WORDS_PER_HALF):
                numbers.append(self._decode_word(punched, col_offset, 2 * word))
        return numbers

    def _checksum_ok(self, numbers):
        """Checks the BIP39 checksum bits punched on the last word"""
        mask = CHECKSUM_12W_MASK if len(numbers) == 12 else CHECKSUM_24W_MASK
        return check_sum_bg(numbers) == (numbers[-1] - 1) & mask

    def _vote(self, numbers):
        """Each word takes the value read in most of the recent frames, or 0"""
        if not numbers:
            self.recent_numbers = []
            return None
        self.recent_numbers = (self.recent_numbers + [numbers])[-VOTE_FRAMES:]
        voted = []
        for readings in zip(*self.recent_numbers):
            value = max(set(readings), key=readings.count)
            voted.append(value if 2 * readings.count(value) > VOTE_FRAMES else 0)
        return voted

    def _stable(self, numbers):
        """True once the same reading repeats in STABLE_READINGS frames in a row"""
        if numbers and numbers == self.previous_numbers:
            self.stable_readings += 1
        else:
            self.previous_numbers = numbers
            self.stable_readings = 1
        return self.stable_readings >= STABLE_READINGS

    def _check_buttons(self):
        """True when the user presses any button to leave the scanner"""
        return (
            self.ctx.input.enter_event()
            or self.ctx.input.touch_event(validate_position=False)
            or self.ctx.input.page_event()
            or self.ctx.input.page_prev_event()
        )

    def _run_camera(self):
        """Turns camera on and rotates screen to landscape"""
        sensor.run(1)
        self.ctx.display.clear()
        self.ctx.display.to_landscape()

    def _exit_camera(self):
        sensor.run(0)
        self.ctx.display.to_portrait()
        self.ctx.display.clear()

    def _turn_plate(self, message):
        """Pauses the camera so the user can turn the plate to the other face"""
        self.previous_numbers = None
        self.recent_numbers = []
        self._exit_camera()
        self.flash_text(message + "\n\n" + t("Wait for the capture"))
        self._run_camera()

    def scanner(self, w24=False):
        """Scans a Stackbit 1248 plate, one face for 12 words or both for 24"""
        page = 0
        first_page_numbers = []
        rejected_numbers = None
        self.ctx.display.clear()
        message = t("Wait for the capture")
        if w24:
            message = t("Scan words 1-12 first") + "\n\n" + message
        self.ctx.display.draw_centered_text(message)
        precamera_ticks = time.ticks_ms()
        self.ctx.camera.initialize_run(mode=BINARY_GRID_MODE)
        self.ctx.camera.zoom_mode()
        self.ctx.display.to_landscape()
        postcamera_ticks = time.ticks_ms()
        delay = precamera_ticks + FLASH_MSG_TIME - postcamera_ticks
        if delay > 0:
            time.sleep_ms(delay)
        self.ctx.input.reset_ios_state()
        self.ctx.display.clear()

        words = None
        while True:
            wdt.feed()
            numbers = None
            img = self.ctx.camera.snapshot()
            plate = self._detect_plate(img)
            if plate:
                self._map_punches_region(plate)
                numbers = self._detect_punches(img)
            numbers = self._vote(numbers)
            if kboard.is_m5stickv:
                img.lens_corr(strength=1.0, zoom=0.56)
            if kboard.is_amigo:
                lcd.display(img, oft=(80, 40))
            else:
                lcd.display(img)
            # Every frame counts, so an invalid one restarts the stable readings
            stable = self._stable(numbers)
            if stable and all(0 < number <= 2048 for number in numbers):
                if not w24:
                    if self._checksum_ok(numbers):
                        words = to_words(numbers)
                        break
                elif page == 0:
                    # The first face is captured once stable, the 24 words
                    # checksum validates it together with the second face
                    if numbers != rejected_numbers:
                        first_page_numbers = numbers
                        page = 1
                        self._turn_plate(t("Scanning words 13-24"))
                # Until the plate is turned, the camera still sees the first face
                elif numbers != first_page_numbers:
                    if self._checksum_ok(first_page_numbers + numbers):
                        words = to_words(first_page_numbers + numbers)
                        break
                    if self._checksum_ok(numbers + first_page_numbers):
                        # Words 13-24 were captured first, so words 1-12 in
                        # view are taken next and words 13-24 skipped
                        rejected_numbers = first_page_numbers
                        message = t("Scan words 1-12 first")
                    else:
                        # A face was misread, so both are scanned again. The
                        # face in view is skipped until the plate is turned back
                        rejected_numbers = numbers
                        message = t("Scanning words 1-12 again")
                    page = 0
                    self._turn_plate(message)
            if self._check_buttons():
                break

        self._exit_camera()
        # With hide mnemonic on, words are loaded with no review
        if words and not Settings().security.hide_mnemonic:
            self.ctx.display.draw_centered_text(
                t("Review scanned data, edit if necessary")
            )
            self.ctx.input.wait_for_button()
            self.ctx.display.clear()
        return words
