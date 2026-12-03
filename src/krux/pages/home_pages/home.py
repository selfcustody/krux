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
from krux.pages import (
    Page,
    Menu,
    MENU_CONTINUE,
    ESC_KEY,
    LOAD_FROM_CAMERA,
    LOAD_FROM_SD,
)
from krux.display import BOTTOM_PROMPT_LINE
from krux.qr import FORMAT_NONE, FORMAT_PMOFN
from krux.krux_settings import t, Settings
from krux.format import replace_decimal_separator
from krux.key import TYPE_SINGLESIG
from krux.kboard import kboard

PSBT_MAGIC = b"psbt\xff"
PSBT_B64_MAGIC = b"cHNidP8"
PSBT_UR_TYPES = ("crypto-psbt", "psbt")
DESCRIPTOR_UR_TYPES = ("crypto-output", "crypto-account")
DESCRIPTOR_PREFIXES = ("wpkh(", "wsh(", "sh(", "pkh(", "tr(")
DESCRIPTOR_KV_KEYS = ("Format:", "Policy:", "Derivation:")


def _starts_with_psbt_magic(data):
    return data.startswith(PSBT_MAGIC) or data.startswith(PSBT_B64_MAGIC)


def _parses(parse, data):
    """True if parse(data) does not raise"""
    try:
        parse(data)
        return True
    except:
        return False


def _is_psbt_data(data):
    """True if data loaded from the camera is a PSBT (UR, raw, base64/58/43)"""
    from uUR import UR, Types

    if isinstance(data, UR):
        if data.type == "bytes":
            try:
                return Types.bytes_from_cbor(data.cbor).startswith(PSBT_MAGIC)
            except:
                return False
        return data.type in PSBT_UR_TYPES
    head = data[: len(PSBT_B64_MAGIC)]  # a slice, encoding all of data copies it
    if _starts_with_psbt_magic(head if isinstance(head, bytes) else head.encode()):
        return True
    if not isinstance(data, str):
        return False
    from krux.baseconv import base_decode

    for base in (58, 43):
        try:
            if base_decode(data, base).startswith(PSBT_MAGIC):
                return True
        except:
            # decoders raise different exception types on MaixPy
            pass
    return False


def _is_descriptor_text(text):
    """True if text looks like a wallet output descriptor (by shape only)"""
    # only check a slice: strip() and lower() of a large message copy it
    head = text[:64].lstrip()
    if head.startswith("{"):
        return '"descriptor"' in text
    if all(key in text for key in DESCRIPTOR_KV_KEYS):
        return True
    head = head.lower()
    # MaixPy str.startswith does not take a tuple
    return any(head.startswith(prefix) for prefix in DESCRIPTOR_PREFIXES)


def _decode_text(data):
    """Returns data as str, or None if it is not text"""
    if not isinstance(data, bytes):
        return data
    try:
        return data.decode()
    except:
        # CPython raises UnicodeDecodeError, MaixPy raises TypeError
        return None


def _is_seed_qr(data):
    """True if camera data is a 12 or 24 word SeedQR or CompactSeedQR.
    CompactSeedQR has no checksum: any 16 or 32 bytes that are not plain
    text count, so a binary hash is refused too"""
    if len(data) > 96:
        return False
    if isinstance(data, str):
        try:
            data = data.encode("latin-1")
        except:
            try:
                data = data.encode("shift-jis")
            except:
                return False
    if len(data) in (16, 32):
        return not all(32 <= b < 127 for b in data)
    if len(data) not in (48, 96):
        return False
    from embit.bip39 import mnemonic_is_valid
    from embit.wordlists.bip39 import WORDLIST

    try:
        text = data.decode()
        words = [WORDLIST[int(text[i : i + 4])] for i in range(0, len(text), 4)]
    except:
        return False
    return text.isdigit() and mnemonic_is_valid(" ".join(words))


def _is_psbt_file(filename):
    """True if an SD file is a PSBT, by extension or by its first bytes"""
    from krux.sd_card import SDHandler, PSBT_FILE_EXTENSION, B64_FILE_EXTENSION

    name = filename.lower()
    if name.endswith(PSBT_FILE_EXTENSION) or name.endswith(
        PSBT_FILE_EXTENSION + B64_FILE_EXTENSION
    ):
        return True
    try:
        with open(SDHandler.PATH_STR % filename, "rb") as file:
            return _starts_with_psbt_magic(file.read(7))
    except OSError:
        return False


class Home(Page):
    """Home is the main menu page of the app"""

    def __init__(self, ctx):
        shtn_reboot_label = t("Shutdown") if kboard.has_battery else t("Reboot")
        super().__init__(
            ctx,
            Menu(
                ctx,
                [
                    (t("Scan / Load"), self.scan),
                    (t("Wallet"), self.wallet),
                    (t("Address"), self.addresses_menu),
                    (t("Extended Public Key"), self.public_key),
                    (
                        t("Backup Mnemonic"),
                        (
                            self.backup_mnemonic
                            if not Settings().security.hide_mnemonic
                            else None
                        ),
                    ),
                    (shtn_reboot_label, self.shutdown),
                ],
                back_label=None,
            ),
        )

    def backup_mnemonic(self):
        """Handler for the 'Backup Mnemonic' menu item"""
        from krux.pages.home_pages.mnemonic_backup import MnemonicsView

        mnemonics_viewer = MnemonicsView(self.ctx)
        return mnemonics_viewer.mnemonic()

    def public_key(self):
        """Handler for the 'xpub' menu item"""
        from krux.pages.home_pages.pub_key_view import PubkeyView

        pubkey_viewer = PubkeyView(self.ctx)
        return pubkey_viewer.public_key()

    def wallet_descriptor(self):
        """Handler for the 'wallet descriptor' menu item"""
        from krux.pages.home_pages.wallet_descriptor import WalletDescriptor

        wallet_descriptor = WalletDescriptor(self.ctx)
        return wallet_descriptor.wallet()

    def passphrase(self):
        """Add or replace wallet's passphrase"""
        if not self.prompt(
            t("Add or change wallet passphrase?"), self.ctx.display.height() // 2
        ):
            return MENU_CONTINUE

        from krux.pages.wallet_settings import PassphraseEditor
        from krux.key import Key
        from krux.wallet import Wallet

        passphrase_editor = PassphraseEditor(self.ctx)
        passphrase = passphrase_editor.load_passphrase_menu(
            self.ctx.wallet.key.mnemonic
        )
        if passphrase is None:
            return MENU_CONTINUE

        self.ctx.wallet = Wallet(
            Key(
                self.ctx.wallet.key.mnemonic,
                self.ctx.wallet.key.policy_type,
                self.ctx.wallet.key.network,
                passphrase,
                self.ctx.wallet.key.account_index,
                self.ctx.wallet.key.script_type,
            )
        )
        return MENU_CONTINUE

    def customize(self):
        """Handler for the 'Customize' Wallet menu item"""
        self.ctx.display.clear()
        self.ctx.display.draw_centered_text(
            t(
                "Customizing your wallet will generate a new Key and unload the Descriptor."
            )
            + " "
            + t("Mnemonic and passphrase will be kept.")
        )
        if not self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE):
            return MENU_CONTINUE

        from krux.pages.wallet_settings import WalletSettings
        from krux.key import Key
        from krux.wallet import Wallet

        prev_key = self.ctx.wallet.key

        wallet_settings = WalletSettings(self.ctx)
        network, policy_type, script_type, account, derivation_path = (
            wallet_settings.customize_wallet(self.ctx.wallet.key)
        )
        new_key = Key(
            prev_key.mnemonic,
            policy_type,
            network,
            prev_key.passphrase,
            account,
            script_type,
            derivation_path,
        )
        if prev_key != new_key:
            self.ctx.wallet = Wallet(new_key)
        return MENU_CONTINUE

    def bip85(self):
        """Handler for the 'BIP85' menu item"""
        if not self.prompt(t("Derive BIP85 entropy?"), self.ctx.display.height() // 2):
            return MENU_CONTINUE

        from krux.pages.home_pages.bip85 import Bip85

        bip85 = Bip85(self.ctx)
        bip85.export()
        return MENU_CONTINUE

    def mnemonic_xor(self):
        """Handler for the 'Mnemonic XOR' menu item"""
        if not self.prompt(
            t(
                "XOR current mnemonic with another one? "
                "(passphrase and descriptor will be discarded)"
            ),
            self.ctx.display.height() // 2,
        ):
            return MENU_CONTINUE

        from krux.pages.home_pages.mnemonic_xor import MnemonicXOR

        mnemonic_xor = MnemonicXOR(self.ctx)
        mnemonic_xor.load_key()

        return MENU_CONTINUE

    def wallet(self):
        """Handler for the 'wallet' menu item"""

        submenu = Menu(
            self.ctx,
            [
                (t("Wallet Descriptor"), self.wallet_descriptor),
                (t("Passphrase"), self.passphrase),
                (t("Customize"), self.customize),
                ("BIP85", self.bip85),
                (t("Mnemonic XOR"), self.mnemonic_xor),
            ],
        )
        submenu.run_loop()
        return MENU_CONTINUE

    def addresses_menu(self):
        """Handler for the 'address' menu item"""
        from krux.pages.home_pages.addresses import Addresses

        adresses = Addresses(self.ctx)
        return adresses.addresses_menu()

    def scan(self):
        """Handler for the 'scan' menu item: loads data from the camera or SD
        card, detects what it is and runs the matching flow (PSBT signing,
        wallet descriptor load or address check), else asks what to do"""
        load_method = self.load_method()
        if load_method == LOAD_FROM_CAMERA:
            from krux.pages.qr_capture import QRCodeCapture

            data, qr_format = QRCodeCapture(self.ctx).qr_capture_loop()
            if data is None:
                return MENU_CONTINUE
            if _is_psbt_data(data):
                return self.sign_psbt(data, qr_format, "")
            return self._scan_dispatch(data, qr_format, "")
        if load_method == LOAD_FROM_SD:
            return self._scan_from_sd()
        return MENU_CONTINUE

    def _scan_from_sd(self):
        """Picks an SD file and signs it if it is a PSBT, else dispatches it.
        PSBT files are not read here, the signer streams them from the card"""
        from krux.pages.utils import Utils
        from krux.sd_card import SDHandler

        filename, _ = Utils(self.ctx).load_file(prompt=False, only_get_filename=True)
        if not filename:
            return MENU_CONTINUE
        if _is_psbt_file(filename):
            return self.sign_psbt(None, FORMAT_NONE, filename)
        try:
            with SDHandler() as sd:
                data = sd.read_binary(filename)
        except (OSError, MemoryError):
            # MemoryError: any file can be picked, the file may not fit in RAM
            gc.collect()
            self.flash_error(t("Failed to load"))
            return MENU_CONTINUE
        return self._scan_dispatch(data, FORMAT_NONE, filename)

    def _scan_dispatch(self, data, qr_format, filename):
        """Sends non-PSBT scanned data to the flow it says it is for: a wallet
        descriptor, an address or a signmessage request. Anything else could
        be a message, a hash, or encoded or encrypted data, and only the user
        knows which, so they pick what to do with it"""
        from uUR import UR
        from krux.wallet import parse_wallet, parse_address

        persisted = bool(filename)
        if isinstance(data, UR):
            if data.type in DESCRIPTOR_UR_TYPES or _parses(parse_wallet, data):
                return self._scan_descriptor(data, qr_format, persisted)
            self.flash_error(t("Failed to load"))
            return MENU_CONTINUE

        text = _decode_text(data)
        if text is not None:
            if _is_descriptor_text(text) or _parses(parse_wallet, text):
                return self._scan_descriptor(text, qr_format, persisted)
            # strip inside _parses: a large message may not fit a copy in RAM
            if _parses(lambda data: parse_address(data.strip()), text):
                from krux.pages.home_pages.addresses import Addresses

                Addresses(self.ctx).verify_address(text.strip())
                return MENU_CONTINUE
            if text.startswith("signmessage "):
                from krux.pages.home_pages.sign_message_ui import SignMessage

                return SignMessage(self.ctx).sign_message(data, qr_format, filename)
        del text  # a full copy of data for SD files, free it before signing
        if not filename and _is_seed_qr(data):
            # a seed is never a message, and signing a CompactSeedQR as a raw
            # hash would show the seed. SD files are picked on purpose
            self.flash_error(t("Failed to load"))
            return MENU_CONTINUE
        return self._scan_unknown(data, qr_format, filename)

    def _scan_unknown(self, data, qr_format, filename):
        """Asks what to do with data that does not say what it is"""
        submenu = Menu(
            self.ctx,
            [(t("Sign"), lambda: None), (t("Datum Tool"), lambda: None)],
            back_status=lambda: None,
        )
        index, _ = submenu.run_loop()
        if index == 0:
            from krux.pages.home_pages.sign_message_ui import SignMessage

            return SignMessage(self.ctx).sign_message(data, qr_format, filename)
        if index == 1:
            from krux.pages.datum_tool import DatumTool

            contents = _decode_text(data)
            if contents is None:
                contents = data
            elif filename and contents[-1:] == "\n":
                contents = contents[:-1]
            page = DatumTool(self.ctx)
            page.contents = contents
            page.title = filename.split("/")[-1] if filename else "QR Contents"
            return page.view_contents()
        return MENU_CONTINUE

    def _scan_descriptor(self, wallet_data, qr_format, persisted):
        from krux.pages.home_pages.wallet_descriptor import WalletDescriptor

        return WalletDescriptor(self.ctx).load_wallet(wallet_data, qr_format, persisted)

    def _sign_menu(self, signer, psbt_filename, outputs):
        submenu = Menu(
            self.ctx,
            [
                (t("Review Again"), lambda: None),
                (t("Sign to QR code"), lambda: None),
                (
                    t("Sign to SD card"),
                    None if not self.has_sd_card() else lambda: None,
                ),
            ],
            back_status=lambda: None,
        )
        index, _ = submenu.run_loop()

        while index == 0:  # Review PSBT
            self._display_transaction_for_review(outputs)
            index, _ = submenu.run_loop()

        if index == submenu.back_index:  # Back
            return MENU_CONTINUE

        # memory management
        del outputs
        del submenu
        gc.collect()

        self.ctx.display.clear()
        self.ctx.display.draw_centered_text(t("Signing…"))

        if index == 1:  # Sign to QR code
            signer.sign()
            signed_psbt, qr_format = signer.psbt_qr()

            # memory management
            del signer
            gc.collect()

            from krux.pages.utils import Utils

            utils = Utils(self.ctx)

            while True:
                self.display_qr_codes(signed_psbt, qr_format)
                utils.print_standard_qr(
                    signed_psbt, qr_format, t("Signed PSBT"), width=45
                )
                self.ctx.display.clear()
                if self.prompt(t("Done?"), self.ctx.display.height() // 2):
                    return MENU_CONTINUE

        # index == 2: Sign to SD card
        signer.sign(trim=False)
        psbt_filename = self._format_psbt_file_extension(psbt_filename)
        gc.collect()

        from krux.sd_card import SDHandler

        if psbt_filename and psbt_filename != ESC_KEY:
            try:
                with SDHandler() as sd:
                    if signer.is_b64_file:
                        signed_psbt, _ = signer.psbt_qr()
                        sd.write(psbt_filename, signed_psbt)
                    else:
                        with open(SDHandler.PATH_STR % psbt_filename, "wb") as f:
                            # Write PSBT data directly to the file
                            signer.psbt.write_to(f)
                    self.flash_success(
                        t("Saved to SD card:") + "\n\n%s" % psbt_filename,
                        highlight_prefix=":",
                    )
                    return MENU_CONTINUE
            except OSError:
                self.flash_error(t("SD card not detected."))

        return MENU_CONTINUE

    def _format_psbt_file_extension(self, psbt_filename=""):
        """Formats the PSBT filename"""
        from krux.sd_card import (
            PSBT_FILE_EXTENSION,
            B64_FILE_EXTENSION,
            SIGNED_FILE_SUFFIX,
        )
        from krux.pages.file_operations import SaveFile

        if psbt_filename.endswith(B64_FILE_EXTENSION):
            # Remove chained extensions
            psbt_filename = psbt_filename[: -len(B64_FILE_EXTENSION)]
            if psbt_filename.endswith(PSBT_FILE_EXTENSION):
                psbt_filename = psbt_filename[: -len(PSBT_FILE_EXTENSION)]
            extension = PSBT_FILE_EXTENSION + B64_FILE_EXTENSION
        else:
            extension = PSBT_FILE_EXTENSION

        save_page = SaveFile(self.ctx)
        psbt_filename = save_page.set_filename(
            psbt_filename,
            "QRCode",
            SIGNED_FILE_SUFFIX,
            extension,
        )
        return psbt_filename

    def _pre_load_psbt_warn(self):
        """Warns if descriptor is not loaded and wallet is multisig or miniscript"""
        if (
            not self.ctx.wallet.is_loaded()
            and self.ctx.wallet.key.policy_type != TYPE_SINGLESIG
        ):
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(
                t("Warning:")
                + " "
                + t("Wallet output descriptor not found.")
                + "\n\n"
                + t("Some checks cannot be performed."),
                highlight_prefix=":",
            )
            return self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE)

        return True

    def _post_load_psbt_warn(self, signer):
        """Warns cases of incorrect / missing PSBT info"""
        # Warns in case of path mismatch
        path_mismatch = signer.path_mismatch()
        if path_mismatch:
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(
                t("Warning:")
                + " "
                + t("Path mismatch")
                + "\n"
                + "Wallet: "
                + self.ctx.wallet.key.derivation_str()
                + "\n"
                + "PSBT: "
                + path_mismatch,
                highlight_prefix=":",
            )
            if not self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE):
                return False

        # Show the policy for multisig and miniscript PSBTs
        # in case the wallet descriptor is not loaded
        if (
            not self.ctx.wallet.is_loaded()
            and not self.ctx.wallet.key.policy_type == TYPE_SINGLESIG
        ):
            policy_str = signer.psbt_policy_string()
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(policy_str)
            if not self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE):
                return False

        # Fix zero fingerprint, it is necessary for the signing process on embit in a few cases
        if (
            self.ctx.wallet.key.fingerprint != b"\x00\x00\x00\x00"
            and signer.fill_zero_fingerprint()
        ):
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(t("Fingerprint unset in PSBT"))
            if not self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE):
                return False

        return True

    def _unverified_amounts_psbt_warn(self, signer):
        """Warn when input amounts are not backed by their previous transactions"""
        if signer.unverified_input_amounts():
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(
                t("Warning:")
                + " "
                + t("Unverified input amounts!")
                + "\n"
                + t("The fee shown may be lower than the real fee."),
                highlight_prefix=":",
            )

            return self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE)

        return True

    def _distant_index_psbt_warn(self, signer):
        """Warn when own outputs go to an address index far above the inputs"""
        if signer.distant_paths:
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(
                t("Warning:")
                + " "
                + t("Distant address!")
                + "\n"
                + ", ".join(signer.distant_paths)
                + "\n"
                + t("Your wallet may not find it."),
                highlight_prefix=":",
            )

            return self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE)

        return True

    def _fees_psbt_warn(self, fee_percent):
        """Warn if fees greater than 10% of what is spent"""
        if fee_percent >= 10.0:
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(
                t("Warning:")
                + " "
                + t("High fees!")
                + "\n"
                + replace_decimal_separator(("%.1f" % fee_percent))
                + t("% of the amount."),
                highlight_prefix=":",
            )

            return self.prompt(t("Proceed?"), BOTTOM_PROMPT_LINE)

        return True

    def _display_transaction_for_review(self, outputs):
        """Display all transaction info on screen for verification"""
        from krux.pages.utils import Utils

        utils = Utils(self.ctx)

        # display summary (doesn't have addresses)
        self.ctx.display.clear()
        self.ctx.display.draw_centered_text(outputs[0], highlight_prefix=":")
        self.ctx.input.wait_for_button()

        # display Inputs, Self-transfer and Change (have addresses)
        for message in outputs[1:]:
            self.ctx.display.clear()
            self.ctx.display.draw_centered_text(message, highlight_prefix=":")

            # highlight addresses
            lines = self.ctx.display.to_lines(message)
            y_offset = self.ctx.display.get_center_offset_y(len(lines))
            highlight = True
            count_empty = 0
            for i, line in enumerate(lines):
                if len(line) > 0:
                    if count_empty == 1:
                        x_offset = self.ctx.display.get_center_offset_x(line)
                        highlight = utils.display_addr_highlighted(
                            y_offset, x_offset, line, i, highlight
                        )
                else:
                    count_empty += 1

            self.ctx.input.wait_for_button()

    def sign_psbt(self, data, qr_format, psbt_filename):
        """Signs a PSBT already loaded from camera (data) or SD (psbt_filename)"""

        # pre load warns
        if not self._pre_load_psbt_warn():
            return MENU_CONTINUE

        # DISABLED to avoid false "Decrypt?" on normal PSBTs as KEF
        # try:
        #     from ..encryption_ui import decrypt_kef
        #
        #     data = decrypt_kef(self.ctx, data)
        # except KeyError:
        #     self.flash_error(t("Failed to decrypt"))
        #     return MENU_CONTINUE
        # except ValueError:
        #     # ValueError=not KEF or declined to decrypt
        #     pass

        # PSBT read OK! Will try to sign
        self.ctx.display.clear()
        self.ctx.display.draw_centered_text(t("Loading…"))

        qr_format = FORMAT_PMOFN if qr_format == FORMAT_NONE else qr_format
        from krux.psbt import PSBTSigner

        signer = PSBTSigner(self.ctx.wallet, data, qr_format, psbt_filename)

        # memory management
        del data
        gc.collect()

        # post load warns
        if not self._post_load_psbt_warn(signer):
            return MENU_CONTINUE

        self.ctx.display.clear()
        self.ctx.display.draw_centered_text(t("Processing…"))
        outputs, fee_percent = signer.outputs()

        if not self._unverified_amounts_psbt_warn(signer):
            return MENU_CONTINUE

        if not self._distant_index_psbt_warn(signer):
            return MENU_CONTINUE

        if not self._fees_psbt_warn(fee_percent):
            return MENU_CONTINUE

        self._display_transaction_for_review(outputs)

        # sign menu
        return self._sign_menu(signer, psbt_filename, outputs)
