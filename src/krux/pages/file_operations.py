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

import os
from krux.pages import (
    Page,
    ESC_KEY,
    LETTERS,
    UPPERCASE_LETTERS,
)
from krux.krux_settings import t
from krux.sd_card import SDHandler
from krux.display import BOTTOM_PROMPT_LINE
from krux.settings import SETTINGS_FILENAME, MNEMONICS_FILE

FILE_SPECIAL = "1234567890[]-._()~"

# Krux reads these from the SD card root on its own, so a save must not
# create or replace them
RESERVED_FILENAMES = (SETTINGS_FILENAME, MNEMONICS_FILE)


def fat_path(filename):
    """The folders and name FAT opens for filename: it ignores case and
    trailing dots and spaces, and resolves "." and ".."
    """
    path = []
    for part in filename.replace("\\", "/").split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if path:
                path.pop()
            continue
        path.append(part.rstrip(". ").lower())
    return path


def is_allowed_filename(filename):
    """False for a name FAT would cut short at a control character, or
    store as a reserved file in the card's root
    """
    if any(ord(c) < 0x20 for c in filename):
        return False
    path = fat_path(filename)
    return not (len(path) == 1 and path[0] in RESERVED_FILENAMES)


def is_listed_filename(filename):
    """False when filename reaches an existing root file by one of the short
    8.3 names FAT also matches (SETTIN~1.JSO for settings.json), and not by
    the name the card lists for it. Names are compared in ASCII lowercase
    """
    path = fat_path(filename)
    if len(path) != 1:
        # Reserved files are only in the root: other folders keep the
        # plain Overwrite? prompt
        return True
    try:
        listed = os.listdir(SDHandler.PATH_STR % ".")
    except OSError:
        return False
    return any(name.lower() == path[0] for name in listed)


class SaveFile(Page):
    """File saver user interface"""

    def __init__(self, ctx):
        super().__init__(ctx, None)

    def save_file(
        self,
        data,
        empty_name,
        filename="",
        file_description="",
        file_extension="",
        file_suffix="",
        save_as_binary=True,
        prompt=True,
    ):
        """File saver handler page"""
        persisted = False
        try:
            with SDHandler() as sd:
                # Wait until user defines a filename or select NO on the prompt
                while True:
                    self.ctx.display.clear()
                    if prompt:
                        self.ctx.display.draw_centered_text(
                            file_description,
                            highlight_prefix=":",
                        )
                    if not prompt or self.prompt(
                        t("Save to SD card?"),
                        BOTTOM_PROMPT_LINE,
                    ):
                        new_filename = self.set_filename(
                            filename,
                            empty_name,
                            file_suffix,
                            file_extension,
                        )

                        if new_filename == ESC_KEY:
                            break

                        # if user defined a filename and it is ok, save!
                        if new_filename:
                            # clear and say something to the user
                            self.ctx.display.clear()
                            self.ctx.display.draw_centered_text(t("Processing…"))

                            # Now save the file
                            if save_as_binary:
                                sd.write_binary(new_filename, data)
                            else:
                                sd.write(new_filename, data)

                            # Show the user the filename
                            self.flash_success(
                                t("Saved to SD card:") + "\n\n%s" % new_filename,
                                highlight_prefix=":",
                            )
                            persisted = True
                            break
                    else:
                        break
        except:
            self.flash_text(t("SD card not detected."))
        return persisted

    def set_filename(
        self, curr_filename="", empty_filename="some_file", suffix="", file_extension=""
    ):
        """
        Helper to set the filename based on a suggestion and the user input.
        Returns ESC_KEY if the user cancels the operation.
        Returns None if filename was not properly defined.
        """

        def remove_suffix(filename, suffix):
            return (
                filename[: -len(suffix)]
                if suffix and filename.endswith(suffix)
                else filename
            )

        # Remove file extension and suffix if they exist
        curr_filename = remove_suffix(
            remove_suffix(curr_filename, file_extension), suffix
        )

        while True:
            # Loop until user types a valid name or presses ESC
            # Capture filename from keypad
            new_filename = self.capture_from_keypad(
                t("Filename"),
                [LETTERS, UPPERCASE_LETTERS, FILE_SPECIAL],
                starting_buffer=(
                    (curr_filename + suffix)
                    if curr_filename
                    else (empty_filename + suffix)
                ),
            )

            if new_filename == ESC_KEY:
                return new_filename

            if new_filename == "" or all(c == "." for c in new_filename):
                continue

            final_filename = new_filename
            # Add file extension if not present
            if not final_filename.endswith(file_extension):
                final_filename += file_extension

            # Never create or replace a file Krux loads on its own
            if not is_allowed_filename(final_filename):
                self.flash_error(t("Error:") + "\n\n" + final_filename)
                continue

            # Check for existing file and prompt for overwrite if necessary
            if SDHandler.file_exists(SDHandler.PATH_STR % final_filename):
                # A short 8.3 name can reach a file listed under another
                # name, settings.json included: only overwrite listed names
                if not is_listed_filename(final_filename):
                    self.flash_error(t("Error:") + "\n\n" + final_filename)
                    continue
                self.ctx.display.clear()
                self.ctx.display.draw_centered_text(
                    t("Filename %s exists on SD card.") % final_filename
                )
                if not self.prompt(
                    t("Overwrite?"),
                    BOTTOM_PROMPT_LINE,
                ):
                    continue

            return final_filename
