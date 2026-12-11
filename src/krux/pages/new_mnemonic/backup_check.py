# The MIT License (MIT)

# Copyright (c) 2021-2026 Krux contributors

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


import time
import urandom as random
from embit.wordlists.bip39 import WORDLIST
from krux.pages import Page, Menu, MENU_EXIT
from krux.themes import theme
from krux.krux_settings import t
from krux.display import DEFAULT_PADDING, FONT_HEIGHT

CHECKED_WORDS = 3
CHOICES = 4


class BackupCheck(Page):
    """Asks for a few words of a new mnemonic, picked from a short list,
    to check the user wrote it down before the wallet loads"""

    def __init__(self, ctx):
        super().__init__(ctx, None)

    def verify(self, mnemonic):
        """Returns True to load the wallet (check skipped or passed)
        and False to show the words again"""
        if not self._wants_check():
            return True
        words = mnemonic.split(" ")
        random.seed(time.ticks_ms())
        for position in self._pick_positions(len(words)):
            if not self._check_word(words, position):
                return False
        self.flash_success(t("Backup verified"))
        return True

    def _wants_check(self):
        """Asks whether to check the backup, Yes or No"""
        self.ctx.display.clear()
        lines = self.ctx.display.draw_hcentered_text(t("Verify backup?"))
        menu = Menu(
            self.ctx,
            [(t("Yes"), lambda: MENU_EXIT), (t("No"), lambda: MENU_EXIT)],
            offset=DEFAULT_PADDING + (lines + 1) * FONT_HEIGHT,
            back_label=None,
        )
        index, _ = menu.run_loop()
        return index == 0

    def _pick_positions(self, word_count):
        """Picks the word positions to ask for, in ascending order"""
        positions = []
        while len(positions) < CHECKED_WORDS:
            position = random.randrange(word_count)
            if position not in positions:
                positions.append(position)
        return sorted(positions)

    def _choices(self, words, position):
        """The right word and other words of the same mnemonic, falling back
        to the BIP39 word list when it has too few, in alphabetical order"""
        answer = words[position]
        others = []
        for word in words:
            if word != answer and word not in others:
                others.append(word)
        choices = [answer]
        while len(choices) < CHOICES:
            if others:
                word = others.pop(random.randrange(len(others)))
            else:
                word = WORDLIST[random.randrange(len(WORDLIST))]
            if word not in choices:
                choices.append(word)
        return sorted(choices)

    def _check_word(self, words, position):
        """Asks for one word. Returns False on Back or after a wrong pick"""
        title = t("Word %d") % (position + 1)
        choices = self._choices(words, position)
        self.ctx.display.clear()
        lines = self.ctx.display.draw_hcentered_text(title)
        menu = Menu(
            self.ctx,
            [(word, lambda: MENU_EXIT) for word in choices],
            offset=DEFAULT_PADDING + (lines + 1) * FONT_HEIGHT,
        )
        index, _ = menu.run_loop()
        if index == menu.back_index:
            return False
        if choices[index] == words[position]:
            return True
        self.ctx.display.clear()
        self.ctx.display.draw_centered_text(
            title + "\n\n" + t("Wrong word"), theme.error_color
        )
        self.ctx.input.wait_for_button()
        return False
