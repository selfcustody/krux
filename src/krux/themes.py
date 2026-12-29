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

from krux.krux_settings import Settings, ThemeSettings
from krux.kboard import kboard

# To create new colors from RGB values use firmware/scripts/rgbconv.py script

BLACK = 0x0000
LIGHTBLACK = 0x0842
DARKGREY = 0xEF7B
GREY = 0x14A5
DARKWHITE = 0x1CE7
WHITE = 0xFFFF
GREEN = 0xE007
DARKGREEN = 0x8005
DARKERGREEN = 0x4004
LIGHT_GREEN = 0x1005
DARKTEAL = 0x6B03
RED = 0x00F8
DARKERRED = 0x00C0
LIGHT_PINK = 0xDFFC
PINK = 0x1FF8
DARKPINK = 0x1AD0
DARKERPINK = 0x14A0
ORANGE = 0x20FD
DARKORANGE = 0xA0CA
DARKERORANGE = 0xE0B2
YELLOW = 0x85F6
BLUE = 0xF800
LIGHTBLUE = 0xBD0E
CYAN = 0xFF07


THEMES = {
    ThemeSettings.DARK_THEME_NAME: {
        "background": BLACK,
        "info_background": LIGHTBLACK,
        "foreground": WHITE,
        "frame": GREY,
        "disabled": DARKGREY,
        "go": GREEN,
        "esc_no": RED,
        "del": YELLOW,
        "toggle": CYAN,
        "error": RED,
        "highlight": LIGHTBLUE,
        "main": ORANGE,
        "test": GREEN,
        "signet": LIGHT_PINK,
        "regtest": LIGHT_GREEN,
    },
    ThemeSettings.LIGHT_THEME_NAME: {
        "background": WHITE,
        "info_background": DARKWHITE,
        "foreground": BLACK,
        "frame": DARKGREY,
        "disabled": DARKWHITE,
        "go": DARKERGREEN,
        "esc_no": RED,
        "del": DARKORANGE,
        "toggle": BLUE,
        "error": DARKERRED,
        "highlight": BLUE,
        "main": DARKERORANGE,
        "test": DARKERGREEN,
        "signet": DARKERPINK,
        "regtest": DARKTEAL,
    },
    ThemeSettings.ORANGE_THEME_NAME: {
        "background": BLACK,
        "info_background": LIGHTBLACK,
        "foreground": ORANGE,
        "frame": DARKORANGE,
        "disabled": DARKGREY,
        "go": GREEN,
        "esc_no": RED,
        "del": YELLOW,
        "toggle": CYAN,
        "error": RED,
        "highlight": YELLOW,
        "main": ORANGE,
        "test": GREEN,
        "signet": LIGHT_PINK,
        "regtest": LIGHT_GREEN,
    },
    ThemeSettings.PINK_THEME_NAME: {
        "background": BLACK,
        "info_background": LIGHTBLACK,
        "foreground": LIGHT_PINK,
        "frame": DARKPINK,
        "disabled": DARKGREY,
        "go": PINK,
        "esc_no": RED,
        "del": YELLOW,
        "toggle": CYAN,
        "error": RED,
        "highlight": PINK,
        "main": ORANGE,
        "test": GREEN,
        "signet": PINK,
        "regtest": LIGHT_GREEN,
    },
    ThemeSettings.GREEN_THEME_NAME: {
        "background": BLACK,
        "info_background": LIGHTBLACK,
        "foreground": GREEN,
        "frame": DARKGREEN,
        "disabled": DARKGREY,
        "go": GREEN,
        "esc_no": RED,
        "del": YELLOW,
        "toggle": CYAN,
        "error": RED,
        "highlight": CYAN,
        "main": ORANGE,
        "test": GREEN,
        "signet": LIGHT_PINK,
        "regtest": LIGHT_GREEN,
    },
}


# pylint: disable=too-many-instance-attributes
class Theme:
    """Themes handler"""

    def __init__(self) -> None:
        self.update()

    def update(self):
        """Updates theme colors"""
        current_theme = Settings().appearance.theme
        self.bg_color = THEMES[current_theme]["background"]
        self.info_bg_color = THEMES[current_theme]["info_background"]
        if kboard.is_amigo:
            # Amigo has darker grays, so we will use a lighter one
            self.info_bg_color = THEMES[current_theme]["disabled"]
        self.fg_color = THEMES[current_theme]["foreground"]
        self.frame_color = THEMES[current_theme]["frame"]
        self.disabled_color = THEMES[current_theme]["disabled"]
        self.go_color = THEMES[current_theme]["go"]
        self.no_esc_color = THEMES[current_theme]["esc_no"]
        self.del_color = THEMES[current_theme]["del"]
        self.toggle_color = THEMES[current_theme]["toggle"]
        self.error_color = THEMES[current_theme]["error"]
        self.highlight_color = THEMES[current_theme]["highlight"]
        self.main_color = THEMES[current_theme]["main"]
        self.test_color = THEMES[current_theme]["test"]
        self.signet_color = THEMES[current_theme]["signet"]
        self.regtest_color = THEMES[current_theme]["regtest"]


theme = Theme()
