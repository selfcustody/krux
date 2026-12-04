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

from krux.display import FONT_HEIGHT
from krux.krux_settings import t, Settings, THERMAL_ADAFRUIT_TXT
from krux.pages import (
    Page,
    Menu,
    MENU_CONTINUE,
)
from krux.kboard import kboard


class MnemonicsView(Page):
    """UI to show mnemonic in different formats"""

    def mnemonic(self):
        """Menu with export mnemonic formats"""
        submenu = Menu(
            self.ctx,
            [
                (t("QR Code"), self.qr_code_backup),
                (t("Encrypted"), self.encrypt_mnemonic_menu),
                (t("Other Formats"), self.other_backup_formats),
            ],
        )
        submenu.run_loop()
        return MENU_CONTINUE

    def qr_code_backup(self):
        """Handler for the 'QR Code Backup' menu item"""
        submenu = Menu(
            self.ctx,
            [
                (t("Plaintext QR"), self.display_standard_qr),
                ("Compact SeedQR", lambda: self.display_seed_qr(True)),
                ("SeedQR", self.display_seed_qr),
                (t("Encrypted QR Code"), self.encrypt_qr_code),
            ],
        )
        submenu.run_loop()
        return MENU_CONTINUE

    def other_backup_formats(self):
        """Handler for the 'Other Formats' menu item"""
        submenu = Menu(
            self.ctx,
            [
                (
                    t("Words"),
                    lambda: self.show_mnemonic(
                        self.ctx.wallet.key.mnemonic, t("Mnemonic")
                    ),
                ),
                (t("Numbers"), self.display_mnemonic_numbers),
                ("Stackbit 1248", self.stackbit),
                ("Tinyseed", self.tiny_seed),
                (t("Binary Grid"), lambda: self.tiny_seed(t("Binary Grid"))),
            ],
        )
        submenu.run_loop()
        return MENU_CONTINUE

    def encrypt_mnemonic_menu(self):
        """Handler for Mnemonic > Encrypt Mnemonic menu item"""
        from krux.pages.encryption_ui import EncryptMnemonic

        encrypt_mnemonic_menu = EncryptMnemonic(self.ctx)
        return encrypt_mnemonic_menu.encrypt_menu()

    def encrypt_qr_code(self):
        """Handler for Encrypted QR Code menu item"""
        from krux.pages.encryption_ui import EncryptMnemonic

        encrypt_qr_code = EncryptMnemonic(self.ctx)
        return encrypt_qr_code.encrypted_qr_code()

    def show_mnemonic(self, mnemonic, suffix="", display_mnemonic=None):
        """Displays only the mnemonic words or indexes"""
        self.display_mnemonic(
            mnemonic, suffix=suffix, display_mnemonic=display_mnemonic
        )
        self.ctx.input.wait_for_button()

        # Avoid printing text on a cnc
        if Settings().hardware.printer.driver == THERMAL_ADAFRUIT_TXT:
            self.ctx.display.clear()
            if self.prompt(
                t("Print?") + "\n\n" + Settings().hardware.printer.driver + "\n\n",
                self.ctx.display.height() // 2,
            ):
                from krux.pages.print_page import PrintPage

                print_page = PrintPage(self.ctx)
                mnemonic = display_mnemonic or mnemonic
                print_page.print_mnemonic_text(mnemonic, suffix)
        return MENU_CONTINUE

    def display_mnemonic_numbers(self):
        """Handler for the 'numbers' menu item"""
        from krux.pages.utils import Utils
        from krux.pages import BASE_DEC_SUFFIX, BASE_HEX_SUFFIX, BASE_OCT_SUFFIX

        submenu = Menu(
            self.ctx,
            [
                (
                    t("Decimal"),
                    lambda: self.show_mnemonic(
                        self.ctx.wallet.key.mnemonic,
                        BASE_DEC_SUFFIX,
                        Utils.get_mnemonic_numbers(
                            self.ctx.wallet.key.mnemonic, Utils.BASE_DEC
                        ),
                    ),
                ),
                (
                    t("Hexadecimal"),
                    lambda: self.show_mnemonic(
                        self.ctx.wallet.key.mnemonic,
                        BASE_HEX_SUFFIX,
                        Utils.get_mnemonic_numbers(
                            self.ctx.wallet.key.mnemonic, Utils.BASE_HEX
                        ),
                    ),
                ),
                (
                    t("Octal"),
                    lambda: self.show_mnemonic(
                        self.ctx.wallet.key.mnemonic,
                        BASE_OCT_SUFFIX,
                        Utils.get_mnemonic_numbers(
                            self.ctx.wallet.key.mnemonic, Utils.BASE_OCT
                        ),
                    ),
                ),
            ],
        )
        submenu.run_loop()
        return MENU_CONTINUE

    def display_standard_qr(self):
        """Displays regular words QR code"""
        title = t("Plaintext QR")
        data = self.ctx.wallet.key.mnemonic
        self.display_qr_codes(data, title=title)

        from krux.pages.utils import Utils

        utils = Utils(self.ctx)
        utils.print_standard_qr(data, title=title)
        return MENU_CONTINUE

    def display_seed_qr(self, binary=False):
        """Display Seed QR with with different view modes"""

        from krux.pages.qr_view import SeedQRView

        seed_qr_view = SeedQRView(self.ctx, binary)
        return seed_qr_view.display_qr()

    def stackbit(self):
        """Displays layout selection submenu for Stackbit 1248 backup"""
        submenu = Menu(
            self.ctx,
            [
                (t("Standard"), self._stackbit_standard),
                (t("Vertical"), self._stackbit_vertical),
            ],
        )
        submenu.run_loop()
        return MENU_CONTINUE

    def _stackbit_standard(self):
        """Displays Stackbit 1248 in standard (horizontal) format — 6 words per page"""
        from krux.pages.stack_1248 import Stackbit

        stackbit = Stackbit(self.ctx)
        word_index = 1
        words = self.ctx.wallet.key.mnemonic.split(" ")

        while word_index < len(words):
            y_offset = 2 * FONT_HEIGHT
            for _ in range(6):
                stackbit.export_1248(word_index, y_offset, words[word_index - 1])
                if not kboard.has_minimal_display:
                    y_offset += 3 * FONT_HEIGHT
                else:
                    y_offset += 5 + 2 * FONT_HEIGHT
                word_index += 1
            self.ctx.input.wait_for_button()
            self.ctx.display.clear()
        return MENU_CONTINUE

    def _stackbit_vertical(self):
        """Dispatches to the grouped or minimal layout based on the current device"""
        if kboard.has_minimal_display:
            return self._stackbit_vertical_compact()
        return self._stackbit_vertical_default()

    def _stackbit_vertical_default(self):
        """Draws vertical Stackbit 1248 layout with 2 words per group, 4 words per page"""
        from krux.pages.stack_1248 import Stackbit

        stackbit = Stackbit(self.ctx)
        words = self.ctx.wallet.key.mnemonic.split(" ")
        total_words = len(words)

        words_per_group = 2

        groups_per_page = 2
        block_h = 7 * FONT_HEIGHT + 2
        group_gap = max(2, FONT_HEIGHT // 4)

        word_index = 1
        while word_index <= total_words:
            self.ctx.display.draw_hcentered_text("Stackbit 1248")
            y_offset = 2 * FONT_HEIGHT
            for _ in range(groups_per_page):
                if word_index > total_words:
                    break
                group = []
                for _ in range(words_per_group):
                    if word_index > total_words:
                        break
                    group.append((word_index, words[word_index - 1]))
                    word_index += 1
                stackbit.export_1248_vertical_grouped(y_offset, group)
                y_offset += block_h + group_gap
            self.ctx.input.wait_for_button()
            self.ctx.display.clear()
        return MENU_CONTINUE

    def _stackbit_vertical_compact(self):
        """Draws compact Stackbit 1248 layout for M5StickV, 6 words per page"""
        from krux.pages.stack_1248 import Stackbit

        stackbit = Stackbit(self.ctx)
        words = self.ctx.wallet.key.mnemonic.split(" ")
        total_words = len(words)
        words_per_page = 6
        word_index = 0

        while word_index < total_words:
            self.ctx.display.draw_hcentered_text("Stackbit 1248")
            page_words = []
            for _ in range(words_per_page):
                if word_index < total_words:
                    page_words.append((word_index + 1, words[word_index]))
                    word_index += 1
            stackbit.export_1248_vertical_compact(page_words, 2 * FONT_HEIGHT)
            self.ctx.input.wait_for_button()
            self.ctx.display.clear()
        return MENU_CONTINUE

    def tiny_seed(self, label="Tinyseed"):
        """Displays the seed in Tinyseed format, titled with label
        (e.g. Binary Grid, which uses the same layout)"""
        from krux.pages.tiny_seed import TinySeed

        tiny_seed = TinySeed(self.ctx, label=label)
        tiny_seed.export()

        # Allow to print on thermal printer only
        if (
            Settings().hardware.printer.driver == THERMAL_ADAFRUIT_TXT
            and self.ctx.camera.mode is not None
        ):
            # TinySeed printing requires a camera frame buffer to draw in.
            if self.print_prompt(t("Print Tinyseed?")):
                tiny_seed.print_tiny_seed()
        return MENU_CONTINUE
