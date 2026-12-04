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
import gc
import time
import lcd
import _thread
from krux.context import Context
from krux.pages.keypads import Keypad
from krux.themes import theme, WHITE, GREEN, DARKGREY
from krux.input import (
    BUTTON_ENTER,
    BUTTON_PAGE,
    BUTTON_PAGE_PREV,
    BUTTON_TOUCH,
    SWIPE_DOWN,
    SWIPE_UP,
    FAST_FORWARD,
    FAST_BACKWARD,
    SWIPE_LEFT,
    SWIPE_RIGHT,
    ONE_MINUTE,
)
from krux.display import (
    DEFAULT_PADDING,
    MINIMAL_PADDING,
    FLASH_MSG_TIME,
    FONT_HEIGHT,
    STATUS_BAR_HEIGHT,
    BOTTOM_LINE,
)
from krux.qr import to_qr_codes, FORMAT_NONE
from krux.krux_settings import t, Settings
from krux.sd_card import SDHandler
from krux.kboard import kboard

MENU_CONTINUE = 0
MENU_EXIT = 1
MENU_SHUTDOWN = 2
MENU_RESTART = 3

ESC_KEY = 1

SHUTDOWN_WAIT_TIME = 300

TOGGLE_BRIGHTNESS = (BUTTON_PAGE, BUTTON_PAGE_PREV)
PROCEED = (BUTTON_ENTER, BUTTON_TOUCH)

LETTERS = "abcdefghijklmnopqrstuvwxyz"
UPPERCASE_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NUM_SPECIAL_1 = "1234567890 !#$%()&*'"
NUM_SPECIAL_2 = '<>.,"[]:;/{}^~|-+=_\\?@`'
DIGITS = "1234567890"

BATTERY_WIDTH = 22
BATTERY_HEIGHT = 7
BATTERY_CHECK_PERIOD = 5000  # milliseconds

LOAD_FROM_CAMERA = 0
LOAD_FROM_SD = 1

EXTRA_MNEMONIC_LENGTH_FLAG = 48

SWIPE_R_CHAR = "»"
SWIPE_L_CHAR = "«"

BASE_DEC_SUFFIX = "DEC"
BASE_HEX_SUFFIX = "HEX"
BASE_OCT_SUFFIX = "OCT"


class Page:
    """Represents a page in the app, with helper methods for common display and
    input operations.

    Must be subclassed.
    """

    def __init__(self, ctx: Context, menu=None):
        self.ctx = ctx
        self.menu = menu
        # context has its own keypad mapping in case touch is not used
        self.y_keypad_map = []
        self.x_keypad_map = []

    def esc_prompt(self):
        """Prompts user for leaving"""
        self.ctx.display.clear()
        answer = self.prompt(t("Are you sure?"), self.ctx.display.height() // 2)
        if kboard.has_touchscreen:
            self.ctx.input.touch.clear_regions()
        return ESC_KEY if answer else None

    def load_method(self):
        """Prompts user to choose a method to load data from"""
        load_menu = Menu(
            self.ctx,
            [
                (t("Load from camera"), lambda: None),
                (
                    t("Load from SD card"),
                    None if not self.has_sd_card() else lambda: None,
                ),
            ],
            back_status=lambda: None,
        )
        index, _ = load_menu.run_loop()
        return index

    def flash_text(
        self, text, color=theme.fg_color, duration=FLASH_MSG_TIME, highlight_prefix=""
    ):
        """Flashes text centered on the display for duration ms"""
        self.ctx.display.flash_text(
            text, color, duration, highlight_prefix=highlight_prefix
        )
        # Discard button presses that occurred during the message
        self.ctx.input.reset_ios_state()

    def flash_error(self, text):
        """Flashes text centered on the display for duration ms"""
        self.flash_text(text, theme.error_color)

    def flash_success(self, text, duration=FLASH_MSG_TIME, highlight_prefix=""):
        """Flashes success text centered on the display for duration ms"""
        self.flash_text(
            text, theme.go_color, duration, highlight_prefix=highlight_prefix
        )

    # pylint: disable=too-many-arguments
    def capture_from_keypad(
        self,
        title,
        keysets,
        autocomplete_fn=None,
        possible_keys_fn=None,
        delete_key_fn=None,
        progress_bar_fn=None,
        go_on_change=False,
        starting_buffer="",
        esc_prompt=True,
        buffer_title="",
        buffer_suffix="",
        buffer_short_suffix="",
    ):
        """Displays a key pad and captures a series of keys until the user returns.
        Returns a string.
        """
        buffer = starting_buffer
        pad = Keypad(self.ctx, keysets, possible_keys_fn)
        swipe_has_not_been_used = True
        show_swipe_hint = False
        while True:
            self.ctx.display.clear()
            self._print_keypad_header(
                title,
                show_swipe_hint,
                buffer,
                buffer_title,
                buffer_suffix,
                buffer_short_suffix,
            )
            if progress_bar_fn:
                progress_bar_fn()
            pad.compute_possible_keys(buffer)
            pad.get_valid_index()
            pad.draw_keys()
            pad.draw_keyset_index()
            show_swipe_hint = False  # unless overridden by a particular key,
            # don't show the swipe hint after a key press

            btn = self.ctx.input.wait_for_fastnav_button()
            if btn == BUTTON_TOUCH:
                btn = pad.touch_to_physical()
            if btn == BUTTON_ENTER:
                pad.moving_forward = True
                changed = False
                if pad.cur_key_index == pad.del_index:
                    buffer = delete_key_fn(buffer) if delete_key_fn else buffer[:-1]
                    changed = True
                elif pad.cur_key_index == pad.esc_index:
                    if esc_prompt:
                        if self.esc_prompt() == ESC_KEY:
                            return ESC_KEY
                        if kboard.has_touchscreen:
                            self.ctx.input.touch.set_regions(
                                pad.layout.x_keypad_map, pad.layout.y_keypad_map
                            )
                    else:
                        return ESC_KEY
                elif pad.cur_key_index == pad.go_index:
                    break
                elif pad.cur_key_index == pad.more_index:
                    swipeable = kboard.has_touchscreen
                    if swipeable and swipe_has_not_been_used:
                        show_swipe_hint = True
                    pad.next_keyset()
                elif pad.cur_key_index < len(pad.keys):
                    buffer += pad.keys[pad.cur_key_index]
                    changed = True

                    # Don't autocomplete if deleting
                    if autocomplete_fn is not None:
                        new_buffer = autocomplete_fn(buffer)
                        if new_buffer is not None:
                            buffer = new_buffer
                            break  # auto-Go for load "Via Text"

                if changed and go_on_change:
                    break
            else:
                if btn in (SWIPE_UP, SWIPE_LEFT, SWIPE_DOWN, SWIPE_RIGHT):
                    swipe_has_not_been_used = False
                pad.navigate(btn)
        if kboard.has_touchscreen:
            self.ctx.input.touch.clear_regions()
        return buffer

    def _print_keypad_header(
        self,
        title,
        show_swipe_hint,
        buffer,
        buffer_title,
        buffer_suffix="",
        buffer_short_suffix="",
    ):
        big_title = len(self.ctx.display.to_lines(title)) > 1
        swipe_hint = SWIPE_L_CHAR + " " + t("swipe") + " " + SWIPE_R_CHAR
        offset_y = MINIMAL_PADDING if big_title else DEFAULT_PADDING
        display_buffer = buffer
        display_width = self.ctx.display.width()
        buffer_fits = lcd.string_width_px(buffer) < display_width
        if not buffer_title:
            separator = " " if buffer else ""
            buffer_candidates = (
                buffer + separator + buffer_suffix if buffer_suffix else buffer,
                (
                    buffer + separator + buffer_short_suffix
                    if buffer_short_suffix
                    else buffer
                ),
                buffer,
            )
            for candidate in buffer_candidates:
                candidate_fits = (
                    buffer_fits
                    if candidate == buffer
                    else lcd.string_width_px(candidate) < display_width
                )
                if candidate_fits:
                    display_buffer = candidate
                    break
        if buffer_title:
            self.ctx.display.draw_hcentered_text(buffer_title, offset_y)
        if buffer_fits:
            text_to_show = title if not show_swipe_hint else swipe_hint
            self.ctx.display.draw_hcentered_text(
                text_to_show, offset_y, color=theme.highlight_color, max_lines=1
            )
            offset_y += 2 * FONT_HEIGHT if big_title else (FONT_HEIGHT * 3 // 2)
        if not buffer_title:
            self.ctx.display.draw_hcentered_text(display_buffer, offset_y)

    def display_qr_codes(
        self,
        data,
        qr_format=FORMAT_NONE,
        title="",
        offset_x=0,
        offset_y=0,
        width=0,
        highlight_prefix="",
    ):
        """Displays a QR code or an animated series of QR codes to the user, encoding them
        in the specified format
        """

        # Precompute display-related values
        display_width = self.ctx.display.width()
        display_height = self.ctx.display.height()
        is_portrait = width != 0 or display_height > display_width
        qr_offset_val = self.ctx.display.qr_offset(offset_y + width)
        qr_data_width = self.ctx.display.qr_data_width()

        self.ctx.display.clear()

        # Prepare subtitle components
        subtitle_template = None
        if not title:
            self.ctx.display.draw_hcentered_text(t("Part"), qr_offset_val)
            qr_offset_val += FONT_HEIGHT
            subtitle_template = "{} / {}"
            tit_len = 1
        else:
            # Draws permanent title
            tit_len = self.ctx.display.draw_hcentered_text(
                title, qr_offset_val, highlight_prefix=highlight_prefix
            )
        cursor_y = qr_offset_val + tit_len * FONT_HEIGHT
        if cursor_y < BOTTOM_LINE and is_portrait:
            cursor_y += BOTTOM_LINE
            cursor_y //= 2
            self.ctx.display.draw_hcentered_text(
                t("PAGE to toggle brightness"), cursor_y, theme.frame_color
            )

        code_generator = to_qr_codes(data, qr_data_width, qr_format)
        qr_foreground = WHITE if theme.bg_color == WHITE else None
        extra_debounce_flag = True
        self.ctx.input.buttons_active = True
        code = None
        num_parts = 0
        btn = None
        i = 0
        done = False
        while not done:
            try:
                code, num_parts = next(code_generator)
            except StopIteration:
                code_generator = to_qr_codes(data, qr_data_width, qr_format)
                code, num_parts = next(code_generator)

            # Draw QR code
            if qr_foreground:
                self.ctx.display.draw_qr_code(
                    code, offset_x, offset_y, width, light_color=qr_foreground
                )
            else:
                self.ctx.display.draw_qr_code(code, offset_x, offset_y, width)

            # Handle subtitle
            if subtitle_template and is_portrait:
                subtitle = subtitle_template.format(i + 1, num_parts)
                self.ctx.display.fill_rectangle(
                    0, qr_offset_val, display_width, FONT_HEIGHT, theme.bg_color
                )
                self.ctx.display.draw_hcentered_text(subtitle, qr_offset_val)
                i = (i + 1) % num_parts

            # Debounce handling
            if extra_debounce_flag:
                time.sleep_ms(self.ctx.input.debounce_value)
                self.ctx.input.reset_ios_state()
                extra_debounce_flag = False

            # Button processing
            btn = self.ctx.input.wait_for_button(num_parts == 1)

            if btn in TOGGLE_BRIGHTNESS:
                if qr_foreground == WHITE:
                    qr_foreground = DARKGREY
                elif qr_foreground is None:
                    qr_foreground = WHITE
                else:
                    qr_foreground = None
                extra_debounce_flag = True
            elif btn in PROCEED:
                if kboard.has_touchscreen:
                    self.ctx.input.buttons_active = False
                done = True

    def display_mnemonic(
        self,
        mnemonic: str,
        title=None,
        suffix="",
        display_mnemonic: str = None,
        fingerprint="",
    ):
        """Displays the 12 or 24-word list of words to the user"""
        from krux.wallet import is_double_mnemonic

        display_mnemonic = display_mnemonic or mnemonic
        words = display_mnemonic.split(" ")
        word_list = ["{:>2}. {}".format(i + 1, word) for i, word in enumerate(words)]
        if is_double_mnemonic(mnemonic):
            suffix += "*"
        if fingerprint:
            fingerprint = "\n" + fingerprint
        header = (
            "BIP39 {}{}".format(suffix, fingerprint)
            if not title
            else "{} {}{}".format(title, suffix, fingerprint)
        )
        self.ctx.display.clear()
        self.ctx.display.draw_hcentered_text(header)
        if fingerprint:
            self.ctx.display.draw_hcentered_text(
                fingerprint, color=theme.highlight_color
            )
        lines = self.ctx.display.to_lines(header)
        starting_y_offset = DEFAULT_PADDING // 4 + (
            len(lines) * FONT_HEIGHT + FONT_HEIGHT
        )
        for i, word in enumerate(word_list[:12]):
            self.ctx.display.draw_string(
                DEFAULT_PADDING, starting_y_offset + (i * FONT_HEIGHT), word
            )
        if len(word_list) > 12:
            if kboard.is_m5stickv:
                self.ctx.input.wait_for_button()
                self.ctx.display.clear()
                self.ctx.display.draw_hcentered_text(header)
                if fingerprint:
                    self.ctx.display.draw_hcentered_text(
                        fingerprint, color=theme.highlight_color
                    )
                for i, word in enumerate(word_list[12:]):
                    self.ctx.display.draw_string(
                        DEFAULT_PADDING, starting_y_offset + (i * FONT_HEIGHT), word
                    )
            else:
                for i, word in enumerate(word_list[12:]):
                    self.ctx.display.draw_string(
                        self.ctx.display.width() // 2,
                        starting_y_offset + (i * FONT_HEIGHT),
                        word,
                    )

    def print_prompt(self, text, check_printer=True):
        """Prompts the user to print a QR code in the specified format
        if a printer is connected
        """
        if not self.has_printer() and check_printer:
            return False
        self.ctx.display.clear()
        prompt_text = (text + "\n\n%s\n\n") % Settings().hardware.printer.driver
        return self.prompt(prompt_text, self.ctx.display.height() // 2)

    def prompt(self, text, offset_y=0, highlight_prefix=""):
        """Prompts user to answer Yes or No"""
        lines = self.ctx.display.to_lines(text)
        offset_y -= (len(lines) - 1) * FONT_HEIGHT
        self.ctx.display.draw_hcentered_text(
            text,
            offset_y,
            theme.fg_color,
            theme.bg_color,
            highlight_prefix=highlight_prefix,
        )
        self.y_keypad_map = []
        self.x_keypad_map = []
        if kboard.has_minimal_display:
            return self.ctx.input.wait_for_button() == BUTTON_ENTER
        offset_y += (len(lines) + 1) * FONT_HEIGHT
        self.x_keypad_map.extend(
            [0, self.ctx.display.width() // 2, self.ctx.display.width()]
        )
        y_key_map = offset_y - (3 * FONT_HEIGHT // 2)
        self.y_keypad_map.append(y_key_map)
        y_key_map += 4 * FONT_HEIGHT
        self.y_keypad_map.append(min(y_key_map, self.ctx.display.height()))
        if kboard.has_touchscreen:
            self.ctx.input.touch.set_regions(self.x_keypad_map, self.y_keypad_map)
        btn = None
        answer = True
        while btn != BUTTON_ENTER:
            go_str = t("Yes")
            no_str = t("No")
            offset_x = (self.ctx.display.width() * 3) // 4 - (
                lcd.string_width_px(go_str) // 2
            )
            self.ctx.display.draw_string(
                offset_x, offset_y, go_str, theme.go_color, theme.bg_color
            )
            offset_x = self.ctx.display.width() // 4 - (
                lcd.string_width_px(no_str) // 2
            )
            self.ctx.display.draw_string(
                offset_x, offset_y, no_str, theme.no_esc_color, theme.bg_color
            )
            if self.ctx.input.buttons_active:
                if answer:
                    self.ctx.display.outline(
                        self.ctx.display.width() // 2,
                        offset_y - FONT_HEIGHT // 2,
                        self.ctx.display.usable_width() // 2,
                        2 * FONT_HEIGHT - 2,
                        theme.go_color,
                    )
                else:
                    self.ctx.display.outline(
                        DEFAULT_PADDING,
                        offset_y - FONT_HEIGHT // 2,
                        self.ctx.display.usable_width() // 2,
                        2 * FONT_HEIGHT - 2,
                        theme.no_esc_color,
                    )
            elif kboard.has_touchscreen:
                self.ctx.display.draw_vline(
                    self.ctx.display.width() // 2,
                    self.y_keypad_map[0] + FONT_HEIGHT,
                    2 * FONT_HEIGHT,
                    theme.frame_color,
                )
            btn = self.ctx.input.wait_for_button()
            if btn in (BUTTON_PAGE, BUTTON_PAGE_PREV):
                answer = not answer
                # erase yes/no area for next loop
                self.ctx.display.fill_rectangle(
                    0,
                    offset_y - FONT_HEIGHT,
                    self.ctx.display.width(),
                    3 * FONT_HEIGHT,
                    theme.bg_color,
                )
            elif btn == BUTTON_TOUCH:
                self.ctx.input.touch.clear_regions()
                # index 0 = No
                # index 1 = Yes
                if self.ctx.input.touch.current_index():
                    return True
                return False
        # BUTTON_ENTER
        return answer

    def fit_to_line(self, text, prefix="", fixed_chars=0, crop_middle=True):
        """Fits text with prefix plus fixed_chars at the beginning into one line,
        removing the central content and leaving the ends"""
        usable_chars = self.ctx.display.ascii_chars_per_line()
        if len(prefix) + len(text) <= usable_chars:
            return prefix + text

        if len(prefix) >= usable_chars - 4:
            if len(prefix) <= usable_chars:
                return prefix
            text = prefix
            prefix = ""
            fixed_chars = 0
        if not crop_middle:
            return "{}{}…".format(prefix, text[: usable_chars - len(prefix) - 1])
        usable_chars -= len(prefix) + fixed_chars + 1
        half = usable_chars // 2
        return "{}{}…{}".format(prefix, text[: half + fixed_chars], text[-half:])

    def has_printer(self):
        """Checks if the device has a printer setup"""
        return Settings().hardware.printer.driver != "none"

    def has_sd_card(self):
        """Checks if the device has an SD card inserted"""
        self.ctx.display.clear()
        self.ctx.display.draw_centered_text(t("Checking for SD card…"))
        try:
            # Check for SD hot-plug
            with SDHandler():
                return True
        except Exception:
            return False

    def shutdown(self):
        """Handler for the 'shutdown' menu item"""
        if self.prompt(t("Are you sure?"), self.ctx.display.height() // 2):
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(t("Shutting down…"))
            time.sleep_ms(SHUTDOWN_WAIT_TIME)
            return MENU_SHUTDOWN
        return MENU_CONTINUE

    def run(self, start_from_index=None):
        """Runs the page's menu loop"""
        _, status = self.menu.run_loop(start_from_index)
        return status != MENU_SHUTDOWN

    def draw_proceed_menu(
        self, go_txt, esc_txt, y_offset=0, menu_index=None, go_enabled=True
    ):
        """Reusable 'Esc' and 'Go' menu choice"""
        go_x_offset = (
            self.ctx.display.width() // 2 - lcd.string_width_px(go_txt)
        ) // 2 + self.ctx.display.width() // 2
        esc_x_offset = (
            self.ctx.display.width() // 2 - lcd.string_width_px(esc_txt)
        ) // 2
        go_esc_y_offset = (
            self.ctx.display.height() - (y_offset + FONT_HEIGHT + MINIMAL_PADDING)
        ) // 2 + y_offset
        if menu_index == 0 and self.ctx.input.buttons_active:
            self.ctx.display.outline(
                DEFAULT_PADDING,
                go_esc_y_offset - FONT_HEIGHT // 2,
                self.ctx.display.width() // 2 - 2 * DEFAULT_PADDING,
                FONT_HEIGHT + FONT_HEIGHT,
                theme.no_esc_color,
            )
        self.ctx.display.draw_string(
            esc_x_offset, go_esc_y_offset, esc_txt, theme.no_esc_color
        )
        if menu_index == 1 and self.ctx.input.buttons_active:
            self.ctx.display.outline(
                self.ctx.display.width() // 2 + DEFAULT_PADDING,
                go_esc_y_offset - FONT_HEIGHT // 2,
                self.ctx.display.width() // 2 - 2 * DEFAULT_PADDING,
                FONT_HEIGHT + FONT_HEIGHT,
                theme.go_color,
            )
        go_color = theme.go_color if go_enabled else theme.disabled_color
        self.ctx.display.draw_string(go_x_offset, go_esc_y_offset, go_txt, go_color)
        if not self.ctx.input.buttons_active:
            self.ctx.display.draw_vline(
                self.ctx.display.width() // 2,
                go_esc_y_offset,
                FONT_HEIGHT,
                theme.frame_color,
            )

    def choose_len_mnemonic(self, extra_option=""):
        """Reusable '12 or 24 words?" menu choice"""
        items = [
            (t("12 words"), lambda: 12),
            (t("24 words"), lambda: 24),
        ]
        if extra_option:
            items.append((extra_option, lambda: EXTRA_MNEMONIC_LENGTH_FLAG))
        submenu = Menu(self.ctx, items, back_status=lambda: None)
        _, num_words = submenu.run_loop()
        self.ctx.display.clear()
        return num_words


class ListView:
    """Acts as a fixed-size, sliding window over an underlying list"""

    def __init__(self, lst, max_size):
        self.list = lst
        self.max_size = max_size
        self.offset = 0
        self.iter_index = 0

    def __getitem__(self, key):
        return self.list[self.offset + key]

    def __iter__(self):
        self.iter_index = 0
        return self

    def __next__(self):
        if self.iter_index < len(self):
            item = self.__getitem__(self.iter_index)
            self.iter_index += 1
            return item
        raise StopIteration

    def __len__(self):
        return min(self.max_size, len(self.list) - self.offset)

    def move_forward(self):
        """Slides the window one size-increment forward, wrapping around"""
        self.offset += self.max_size
        if self.offset >= len(self.list):
            self.offset = 0

    def move_backward(self):
        """Slides the window one size-increment backward, wrapping around"""
        self.offset -= self.max_size
        if self.offset < 0:
            self.offset = (
                (len(self.list) + self.max_size - 1) // self.max_size - 1
            ) * self.max_size

    def index(self, i):
        """Returns the true index of an element in the underlying list"""
        return self.offset + i


class Menu:
    """Represents a menu that can render itself to the screen, handle item selection,
    and invoke menu item callbacks that return a status
    """

    def __init__(
        self,
        ctx: Context,
        menu,
        offset=None,
        disable_statusbar=False,
        back_label="Back",
        back_status=lambda: MENU_EXIT,
    ):
        self.ctx = ctx
        self.menu = menu
        if back_label:
            back_label = t("Back") if back_label == "Back" else back_label
            self.menu += [("< " + back_label, back_status)]
        self.disable_statusbar = disable_statusbar or (
            self.ctx.wallet is None and not kboard.has_battery
        )
        if offset is None:
            self.menu_offset = (
                STATUS_BAR_HEIGHT if not self.disable_statusbar else DEFAULT_PADDING
            )
        else:
            # Always disable status bar if menu has non standard offset
            self.disable_statusbar = True
            self.menu_offset = offset if offset >= 0 else DEFAULT_PADDING
        max_viewable = min(
            self.ctx.display.max_menu_lines(self.menu_offset, self.menu), len(self.menu)
        )
        self.menu_view = ListView(self.menu, max_viewable)
        self._battery_icon = None
        self._next_battery_check = 0

    @property
    def back_index(self):
        """returns the menu last entry index"""
        return len(self.menu) - 1

    def screensaver(self):
        """Loads and starts screensaver"""
        from krux.pages.screensaver import ScreenSaver

        ScreenSaver(self.ctx).start()

    def _process_page(self, selected_item_index):
        selected_item_index = (selected_item_index + 1) % len(self.menu_view)
        if selected_item_index == 0:
            self.menu_view.move_forward()
        return selected_item_index

    def _move_back(self):
        self.menu_view.move_backward()
        # Update selected item index to be the last viewable item,
        # which may be a different index than before we moved backward
        return len(self.menu_view) - 1

    def _process_page_prev(self, selected_item_index):
        selected_item_index = (selected_item_index - 1) % len(self.menu_view)
        if selected_item_index == len(self.menu_view) - 1:
            selected_item_index = self._move_back()
        return selected_item_index

    def _process_swipe_up(self, selected_item_index, swipe_up_fnc=None):
        if swipe_up_fnc:
            index, status = swipe_up_fnc()
            if status != MENU_CONTINUE:
                return (index, status)
        else:
            selected_item_index = 0
            self.menu_view.move_forward()
        return selected_item_index

    def _process_swipe_down(self, selected_item_index, swipe_down_fnc=None):
        if swipe_down_fnc:
            index, status = swipe_down_fnc()
            if status != MENU_CONTINUE:
                return (index, status)
        else:
            selected_item_index = self._move_back()
        return selected_item_index

    def run_loop(self, start_from_index=None, swipe_up_fnc=None, swipe_down_fnc=None):
        """Runs the menu loop until one of the menu items returns either a MENU_EXIT
        or MENU_SHUTDOWN status
        """
        start_from_submenu = False
        selected_item_index = 0
        if start_from_index is not None:
            start_from_submenu = True
            selected_item_index = start_from_index
        while True:
            gc.collect()
            if self.menu_offset > STATUS_BAR_HEIGHT:
                # Clear only the menu area
                self.ctx.display.fill_rectangle(
                    0,
                    self.menu_offset,
                    self.ctx.display.width(),
                    self.ctx.display.height() - self.menu_offset,
                    theme.bg_color,
                )
            else:
                self.ctx.display.clear()
            if kboard.has_touchscreen:
                self._draw_touch_menu(selected_item_index)
            else:
                self._draw_menu(selected_item_index)
            self.draw_status_bar()
            self.ctx.input.reset_ios_state()
            if start_from_submenu:
                status = self._clicked_item(selected_item_index)
                if status != MENU_CONTINUE:
                    return (self.menu_view.index(selected_item_index), status)
                start_from_submenu = False
            else:
                screensaver_time = Settings().appearance.screensaver_time
                idle_fnc = None
                if kboard.has_battery and not self.disable_statusbar:
                    self._next_battery_check = time.ticks_ms() + BATTERY_CHECK_PERIOD
                    idle_fnc = self._refresh_battery_indicator
                btn = self.ctx.input.wait_for_fastnav_button(
                    # Block if screen saver not active
                    screensaver_time == 0,
                    screensaver_time * ONE_MINUTE,
                    idle_fnc,
                )
                if kboard.has_touchscreen:
                    if btn == BUTTON_TOUCH:
                        selected_item_index = self.ctx.input.touch.current_index()
                        btn = BUTTON_ENTER
                    self.ctx.input.touch.clear_regions()
                if btn == BUTTON_ENTER:
                    status = self._clicked_item(selected_item_index)
                    if status != MENU_CONTINUE:
                        return (self.menu_view.index(selected_item_index), status)
                elif btn in (BUTTON_PAGE, FAST_FORWARD):
                    selected_item_index = self._process_page(selected_item_index)
                elif btn in (BUTTON_PAGE_PREV, FAST_BACKWARD):
                    selected_item_index = self._process_page_prev(selected_item_index)
                elif btn in (SWIPE_UP, SWIPE_DOWN, SWIPE_LEFT, SWIPE_RIGHT):
                    if btn in (SWIPE_UP, SWIPE_LEFT):
                        selected_item_index = self._process_swipe_up(
                            selected_item_index, swipe_up_fnc
                        )
                    else:
                        selected_item_index = self._process_swipe_down(
                            selected_item_index, swipe_down_fnc
                        )
                    if isinstance(selected_item_index, tuple):
                        return selected_item_index
                elif btn is None and self.menu_offset <= STATUS_BAR_HEIGHT:
                    # Activates screensaver if there's no info_box(other things draw on the screen)
                    self.screensaver()

    def _clicked_item(self, selected_item_index):
        item = self.menu_view[selected_item_index]
        if item[1] is None:
            return MENU_CONTINUE
        try:
            self.ctx.display.clear()
            status = item[1]()
            if status != MENU_CONTINUE:
                return status
        except Exception as e:
            self.ctx.display.to_portrait()
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(
                t("Error:") + "\n%s" % repr(e), theme.error_color
            )
            self.ctx.input.wait_for_button()
        return MENU_CONTINUE

    def draw_status_bar(self):
        """Draws a status bar along the top of the UI"""
        if not self.disable_statusbar:
            self.ctx.display.fill_rectangle(
                0, 0, self.ctx.display.width(), STATUS_BAR_HEIGHT, theme.info_bg_color
            )
            self.draw_network_indicator()
            self.draw_wallet_indicator()
            if kboard.has_battery:
                _thread.start_new_thread(self.draw_battery_indicator, ())

    #     self.draw_ram_indicator()

    # def draw_ram_indicator(self):
    #     """Draws the amount of free RAM in the status bar +recently-collected"""

    #     def strnum(_in):
    #         large_units = ("", "K", "M")

    #         value = _in
    #         for i in range(len(large_units)):
    #             unit = large_units[i]
    #             if value < 2**10:
    #                 break
    #             if i + 1 < len(large_units):
    #                 value /= 2**10

    #         if value == int(value):
    #             fmt = "%d" + unit
    #         else:
    #             if value < 1:
    #                 fmt = "%0.3f" + unit
    #             elif value < 10:
    #                 fmt = "%.2f" + unit
    #             elif value < 100:
    #                 fmt = "%.1f" + unit
    #             else:
    #                 fmt = "%d" + unit

    #         return fmt % value

    #     pre_collect = gc.mem_free()
    #     gc.collect()
    #     post_collect = gc.mem_free()
    #     ram_text = (
    #         "RAM: " + strnum(post_collect) + " +" + strnum(post_collect - pre_collect)
    #     )
    #     self.ctx.display.draw_string(12, 0, ram_text, GREEN)

    def _battery_icon_state(self):
        """Returns the (charge_length, color) the battery icon should show,
        or None if either power reading failed"""
        # Do both reads before using either, so a failed read never leads
        # to drawing a mix of new and stale values
        try:
            charge = self.ctx.power_manager.battery_charge_remaining()
            usb_connected = self.ctx.power_manager.usb_connected()
        except Exception:
            return None
        if usb_connected:
            battery_color = theme.go_color
        else:
            battery_color = theme.error_color if charge < 0.3 else theme.fg_color
        return (int((BATTERY_WIDTH - 3) * charge), battery_color)

    def _refresh_battery_indicator(self):
        """Called while the menu is idle: every BATTERY_CHECK_PERIOD, redraws
        only the battery icon, and only if what it shows has changed"""
        now = time.ticks_ms()
        if now < self._next_battery_check:
            return
        self._next_battery_check = now + BATTERY_CHECK_PERIOD
        state = self._battery_icon_state()
        if state is None or state == self._battery_icon:
            # Failed read: keep the icon already on screen and retry later
            return
        # Clear the old icon (body + tip) before drawing the new one
        x_padding = FONT_HEIGHT // 3
        y_padding = (STATUS_BAR_HEIGHT // 2) - (BATTERY_HEIGHT // 2)
        self.ctx.display.fill_rectangle(
            self.ctx.display.width() - x_padding - BATTERY_WIDTH,
            y_padding,
            BATTERY_WIDTH + 3,
            BATTERY_HEIGHT,
            theme.info_bg_color,
        )
        self.draw_battery_indicator(state)

    def draw_battery_indicator(self, state=None):
        """Draws a battery icon with depletion proportional to battery voltage"""
        if state is None:
            state = self._battery_icon_state()
            if state is None:
                # The status bar was just cleared, so no icon is on screen:
                # forget the cached one so the next idle check redraws it
                self._battery_icon = None
                return
        self._battery_icon = state
        charge_length, battery_color = state
        width = self.ctx.display.width()
        x_padding = FONT_HEIGHT // 3
        y_padding = (STATUS_BAR_HEIGHT // 2) - (BATTERY_HEIGHT // 2)
        self.ctx.display.outline(
            width - x_padding - BATTERY_WIDTH,
            y_padding,
            BATTERY_WIDTH,
            BATTERY_HEIGHT,
            battery_color,
        )
        self.ctx.display.fill_rectangle(
            width - x_padding + 1, y_padding + 2, 2, BATTERY_HEIGHT - 3, battery_color
        )
        self.ctx.display.fill_rectangle(
            width - x_padding - BATTERY_WIDTH + 2,
            y_padding + 2,
            charge_length,
            BATTERY_HEIGHT - 3,
            battery_color,
        )

    def draw_wallet_indicator(self):
        """Draws wallet fingerprint or BIP85 child at top if wallet is loaded"""
        if self.ctx.is_logged_in():
            fingerprint = self.ctx.wallet.key.fingerprint_hex_str(True)
            if not kboard.is_m5stickv:
                self.ctx.display.draw_hcentered_text(
                    fingerprint,
                    STATUS_BAR_HEIGHT - FONT_HEIGHT - 1,
                    theme.highlight_color,
                    theme.info_bg_color,
                )
            else:
                self.ctx.display.draw_string(
                    24,
                    STATUS_BAR_HEIGHT - FONT_HEIGHT - 1,
                    fingerprint,
                    theme.highlight_color,
                    theme.info_bg_color,
                )

    def draw_network_indicator(self):
        """Draws test at top if testnet is enabled"""
        if self.ctx.is_logged_in() and self.ctx.wallet.key.network["name"] == "Testnet":
            if not kboard.is_m5stickv:
                self.ctx.display.draw_string(
                    12,
                    STATUS_BAR_HEIGHT - FONT_HEIGHT - 1,
                    "Test",
                    GREEN,
                    theme.info_bg_color,
                )
            else:
                self.ctx.display.draw_string(
                    6,
                    STATUS_BAR_HEIGHT - FONT_HEIGHT - 1,
                    "T",
                    GREEN,
                    theme.info_bg_color,
                )

    def _draw_touch_menu(self, selected_item_index):
        # map regions with dynamic height to fill screen
        self.ctx.input.touch.clear_regions()
        offset_y = 0
        y_keypad_map = [offset_y]
        for menu_item in self.menu_view:
            offset_y += len(self.ctx.display.to_lines(menu_item[0])) + 1
            y_keypad_map.append(offset_y)
        height_multiplier = (
            self.ctx.display.height() - self.menu_offset - DEFAULT_PADDING
        ) / max(offset_y, 1)
        y_keypad_map = [
            int(n * height_multiplier) + self.menu_offset for n in y_keypad_map
        ]
        # Expand first region to fill the screen if there's nothing above it
        if y_keypad_map[0] < STATUS_BAR_HEIGHT:
            y_keypad_map[0] = 0
        # Expand last region to fill the screen
        y_keypad_map[-1] = self.ctx.display.height()
        self.ctx.input.touch.y_regions = y_keypad_map

        # Draw dividers
        for i, y in enumerate(y_keypad_map[:-1]):
            if i and not self.ctx.input.buttons_active:
                self.ctx.display.draw_line(
                    0, y, self.ctx.display.width(), y, theme.frame_color
                )

        # draw centralized strings in regions
        for i, menu_item in enumerate(self.menu_view):
            menu_item_lines = self.ctx.display.to_lines(menu_item[0])
            region_height = y_keypad_map[i + 1] - y_keypad_map[i]
            offset_y_item = (
                region_height - len(menu_item_lines) * FONT_HEIGHT
            ) // 2 + y_keypad_map[i]
            fg_color = (
                theme.fg_color if menu_item[1] is not None else theme.disabled_color
            )
            if selected_item_index == i and self.ctx.input.buttons_active:
                self.ctx.display.fill_rectangle(
                    0,
                    offset_y_item + 1 - FONT_HEIGHT // 2,
                    self.ctx.display.width(),
                    (len(menu_item_lines) + 1) * FONT_HEIGHT,
                    fg_color,
                )
            for j, text in enumerate(menu_item_lines):
                if selected_item_index == i and self.ctx.input.buttons_active:
                    self.ctx.display.draw_hcentered_text(
                        text, offset_y_item + FONT_HEIGHT * j, theme.bg_color, fg_color
                    )
                else:
                    self.ctx.display.draw_hcentered_text(
                        text, offset_y_item + FONT_HEIGHT * j, fg_color
                    )

    def _draw_menu(self, selected_item_index):
        extra_lines = sum(
            len(self.ctx.display.to_lines(item[0])) - 1 for item in self.menu_view
        )
        if self.menu_offset > STATUS_BAR_HEIGHT:
            offset_y = self.menu_offset + FONT_HEIGHT
        else:
            offset_y = self.ctx.display.height() - (
                (len(self.menu_view) * 2 + extra_lines) * FONT_HEIGHT
            )
            offset_y //= 2
            offset_y += FONT_HEIGHT // 2
        offset_y = (
            max(offset_y, STATUS_BAR_HEIGHT) + 2
        )  # add 2 because of small devices
        items_pad = max(
            self.ctx.display.height()
            - STATUS_BAR_HEIGHT
            - (len(self.menu_view) + extra_lines) * FONT_HEIGHT,
            0,
        )
        items_pad //= max(len(self.menu_view) - 1, 1)
        items_pad = min(items_pad, FONT_HEIGHT)
        for i, menu_item in enumerate(self.menu_view):
            fg_color = (
                theme.fg_color if menu_item[1] is not None else theme.disabled_color
            )
            menu_item_lines = self.ctx.display.to_lines(menu_item[0])
            delta_y = len(menu_item_lines) * FONT_HEIGHT + items_pad
            if selected_item_index == i:
                self.ctx.display.fill_rectangle(
                    0,
                    offset_y + 1 - items_pad // 2,
                    self.ctx.display.width(),
                    delta_y - 2,
                    fg_color,
                )
                for j, text in enumerate(menu_item_lines):
                    self.ctx.display.draw_hcentered_text(
                        text, offset_y + FONT_HEIGHT * j, theme.bg_color, fg_color
                    )
            else:
                for j, text in enumerate(menu_item_lines):
                    self.ctx.display.draw_hcentered_text(
                        text, offset_y + FONT_HEIGHT * j, fg_color
                    )
            offset_y += delta_y
