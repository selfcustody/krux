from tests.pages import create_ctx, assert_not_flashed
from tests.pages.home_pages.test_home import tdata
import pytest


def test_type_passphrase(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor

    TEST_VALUE = "Test value"
    ctx = create_ctx(mocker, TEST_VALUE)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(
        passphrase_editor,
        "capture_from_keypad",
        return_value=TEST_VALUE,
    )
    test_passphrase = passphrase_editor._load_passphrase()

    assert test_passphrase == TEST_VALUE


def test_type_passphrase_esc(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        *([BUTTON_PAGE_PREV] * 2),  # Go to "Esc"
        BUTTON_ENTER,  # Press Esc
        BUTTON_ENTER,  # Confirm Esc
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE)
    passphrase_editor = PassphraseEditor(ctx)
    test_passphrase = passphrase_editor.load_passphrase_menu(ctx.key.mnemonic)

    assert test_passphrase is None
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_qr_passphrase(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages.qr_capture import QRCodeCapture

    TEST_VALUE = "Test value"
    QR_DATA = (TEST_VALUE, None)
    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(QRCodeCapture, "qr_capture_loop", new=lambda self: (QR_DATA))
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    test_passphrase = passphrase_editor._load_qr_passphrase()

    assert test_passphrase == TEST_VALUE
    qr_capturer.assert_called_once()


def test_qr_passphrase_decodes_byte_mode_text(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages.qr_capture import QRCodeCapture

    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (b"https://it-tools.tech", None),
    )
    mocker.patch(
        "krux.pages.encryption_ui.decrypt_kef",
        side_effect=ValueError,
    )

    assert passphrase_editor._load_qr_passphrase() == "https://it-tools.tech"
    ctx.display.flash_text.assert_not_called()


def test_qr_passphrase_rejects_non_text_bytes(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages.qr_capture import QRCodeCapture

    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (b"\x8f", None),
    )
    mocker.patch(
        "krux.pages.encryption_ui.decrypt_kef",
        side_effect=ValueError,
    )

    assert passphrase_editor._load_qr_passphrase() is None
    ctx.display.flash_text.assert_called_once_with(
        "Failed to load", 248, 2000, highlight_prefix=""
    )


def test_qr_passphrase_too_long(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor, PASSPHRASE_MAX_LEN
    from krux.pages.qr_capture import QRCodeCapture

    TEST_VALUE = "Test value" * 25
    QR_DATA = (TEST_VALUE, None)
    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(QRCodeCapture, "qr_capture_loop", new=lambda self: (QR_DATA))
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")

    assert passphrase_editor._load_qr_passphrase() is None
    passphrase_editor.ctx.display.flash_text.assert_called_with(
        "Failed to load", 248, 2000, highlight_prefix=""
    )
    qr_capturer.assert_called_once()


def test_qr_passphrase_camera_back_is_silent(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages.qr_capture import QRCodeCapture

    TEST_VALUE = None
    QR_DATA = (TEST_VALUE, None)
    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(QRCodeCapture, "qr_capture_loop", new=lambda self: (QR_DATA))
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    test_passphrase = passphrase_editor._load_qr_passphrase()

    assert test_passphrase is None
    qr_capturer.assert_called_once()

    # "Back" is not a failure - it must not flash an error
    assert_not_flashed(ctx, "Failed to load")


def test_qr_passphrase_fails_on_decrypt_kef_key_error(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages.qr_capture import QRCodeCapture

    # nonsensical 0x8f byte encrypted w/ key="a" to test decryption failure
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (
            b"\x06binkey\x05\x01\x88WB\xb9\xab\xb6\xe9\x83\x97y\x1ab\xb0F\xe2|\xd3E\x84\x2b\x2c",
            0,
        ),
    )

    btn_seq = [
        BUTTON_ENTER,  # confirm decrypt
        BUTTON_PAGE,  # to "b"
        BUTTON_ENTER,  # enter "b"
        BUTTON_PAGE_PREV,  # back to "a"
        BUTTON_PAGE_PREV,  # back to Go
        BUTTON_ENTER,  # go Go
        BUTTON_ENTER,  # confirm key "b" (while "a" is correct key)
    ]
    ctx = create_ctx(mocker, btn_seq)
    passphrase_editor = PassphraseEditor(ctx)
    assert passphrase_editor._load_qr_passphrase() is None
    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    ctx.display.flash_text.assert_called_with(
        "Failed to decrypt", 248, 2000, highlight_prefix=""
    )


def test_qr_passphrase_fails_on_encrypted_non_ascii_bytes(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages.qr_capture import QRCodeCapture

    # non-ascii 0x8f byte encrypted w/ key="a" to test decoding failure
    # in Cpython: UnicodeDecodeError is raised; in MaixPy: TypeError is raised
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (
            b"\x06binkey\x05\x01\x88WB\xb9\xab\xb6\xe9\x83\x97y\x1ab\xb0F\xe2|\xd3E\x84\x2b\x2c",
            0,
        ),
    )

    btn_seq = [
        BUTTON_ENTER,  # confirm decrypt
        BUTTON_ENTER,  # enter "a"
        BUTTON_PAGE_PREV,  # back to Go
        BUTTON_ENTER,  # go Go
        BUTTON_ENTER,  # confirm key "a"
    ]
    ctx = create_ctx(mocker, btn_seq)
    passphrase_editor = PassphraseEditor(ctx)
    assert passphrase_editor._load_qr_passphrase() is None
    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    ctx.display.flash_text.assert_called_with(
        "Failed to load", 248, 2000, highlight_prefix=""
    )


def test_passphrase_non_ascii_validation(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages import ESC_KEY

    # Test non-ASCII passphrase rejection
    NON_ASCII_PASSPHRASE = "Testá"  # Contains non-ASCII character
    ctx = create_ctx(mocker, [], tdata.SINGLESIG_12_WORD_KEY)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(
        passphrase_editor,
        "_load_passphrase",
        side_effect=[NON_ASCII_PASSPHRASE, ESC_KEY],
    )
    passphrase_editor.prompt = mocker.MagicMock(return_value=False)

    # Mock prompt to track if it was called
    result = passphrase_editor.load_passphrase_menu(
        tdata.SINGLESIG_12_WORD_KEY.mnemonic
    )

    # Verify that it was called
    passphrase_editor.prompt.assert_called()
    # Get the actual call arguments
    call_args = passphrase_editor.prompt.call_args[0][0]
    assert call_args == "Proceed?"

    # Verify that the method returned None (exited without accepting passphrase)
    assert result is None


def test_passphrase_non_decodeable_validation(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages import ESC_KEY

    # Test non-ASCII passphrase rejection
    BINARY_PASSPHRASE = b"\xde\xad\xbe\xef"  # Contains 0xdeadbeef, not decodeable
    ctx = create_ctx(mocker, None, tdata.SINGLESIG_12_WORD_KEY)
    passphrase_editor = PassphraseEditor(ctx)

    mocker.patch.object(
        passphrase_editor,
        "_load_passphrase",
        side_effect=[BINARY_PASSPHRASE, ESC_KEY],
    )

    # Mock flash_error to track if it was called
    flash_error_spy = mocker.spy(passphrase_editor, "flash_error")

    result = passphrase_editor.load_passphrase_menu(
        tdata.SINGLESIG_12_WORD_KEY.mnemonic
    )

    # Verify that flash_error was called with error message
    flash_error_spy.assert_called()
    # Get the actual call arguments
    call_args = flash_error_spy.call_args[0][0]
    assert call_args == "Failed to load"

    # Verify that the method returned None (exited without accepting passphrase)
    assert result is None


def test_change_policy_types(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key, TYPE_SINGLESIG, TYPE_MULTISIG, TYPE_MINISCRIPT
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        BUTTON_PAGE,  # Change to Multisig
        BUTTON_ENTER,  # Confirm Multisig
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave policy type menu
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))

    # assert wallet starts as single-sig, native segwit
    assert ctx.wallet.is_multisig() is False
    assert ctx.wallet.is_miniscript() is False
    assert ctx.wallet.key.policy_type == TYPE_SINGLESIG
    assert ctx.wallet.key.script_type == "p2wpkh"

    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )

    # Assert wallet is now multisig and changed to p2wsh
    assert ctx.wallet.is_multisig() is True
    assert ctx.wallet.is_miniscript() is False
    assert ctx.wallet.key.policy_type == TYPE_MULTISIG
    assert ctx.wallet.key.script_type == "p2wsh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)

    # Change to miniscript
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        *([BUTTON_PAGE] * 2),  # Change to Miniscript
        BUTTON_ENTER,  # Confirm Miniscript
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE, ctx.wallet)
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )

    # Assert wallet is now miniscript and remained p2wsh
    assert ctx.wallet.is_multisig() is False
    assert ctx.wallet.is_miniscript() is True
    assert ctx.wallet.key.policy_type == TYPE_MINISCRIPT
    assert ctx.wallet.key.script_type == "p2wsh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)

    # Change back to singlesig
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Single/Multisig"
        BUTTON_ENTER,  # Enter "Single/Multisig"
        BUTTON_ENTER,  # Confirm Single
        *([BUTTON_PAGE] * 2),  # Choose Native Segwit
        BUTTON_ENTER,  # Confirm Native Segwit
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, ctx.wallet)
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )
    assert ctx.wallet.is_multisig() is False
    assert ctx.wallet.is_miniscript() is False
    assert ctx.wallet.key.policy_type == TYPE_SINGLESIG
    assert ctx.wallet.key.script_type == "p2wpkh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)

    # Going from single-sig to miniscript forces to change to script type
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        *([BUTTON_PAGE] * 2),  # Change to Miniscript
        BUTTON_ENTER,  # Confirm Miniscript
        BUTTON_PAGE,  # Change from Native Segwit to Taproot
        BUTTON_ENTER,  # Confirm Taproot
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, ctx.wallet)
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )
    assert ctx.wallet.is_multisig() is False
    assert ctx.wallet.is_miniscript() is True
    assert ctx.wallet.key.policy_type == TYPE_MINISCRIPT
    assert ctx.wallet.key.script_type == "p2tr"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_change_script_type(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE_1 = [
        *([BUTTON_PAGE] * 2),  # Go to "Script Type"
        BUTTON_ENTER,  # Enter "Script Type"
        *([BUTTON_PAGE] * 3),  # Move to Taproot
        BUTTON_ENTER,  # Confirm Taproot
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE_1, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )

    assert ctx.wallet.key.script_type == "p2tr"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_1)

    # Change back to legacy
    BTN_SEQUENCE_2 = [
        *([BUTTON_PAGE] * 2),  # Go to "Script Type"
        BUTTON_ENTER,  # Enter "Script Type"
        BUTTON_ENTER,  # Confirm Legacy
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE_2, ctx.wallet)
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )
    assert ctx.wallet.key.script_type == "p2pkh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_2)

    # Change to nested segwit single-sig
    BTN_SEQUENCE_3 = [
        *([BUTTON_PAGE] * 2),  # Go to "Script Type"
        BUTTON_ENTER,  # Enter "Script Type"
        BUTTON_PAGE,  # Change from Legacy to Nested Segwit
        BUTTON_ENTER,  # Confirm Nested Segwit
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE_3, ctx.wallet)
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )
    assert ctx.wallet.key.script_type == "p2sh-p2wpkh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_3)

    # Change native segwit single-sig
    BTN_SEQUENCE_4 = [
        *([BUTTON_PAGE] * 2),  # Go to "Script Type"
        BUTTON_ENTER,  # Enter "Script Type"
        *([BUTTON_PAGE] * 2),  # Change from Legacy to Native Segwit
        BUTTON_ENTER,  # Confirm Native Segwit
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE_4, ctx.wallet)
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )
    assert ctx.wallet.key.script_type == "p2wpkh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_4)


def test_change_multisig_script_types(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key, TYPE_MULTISIG
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    # Start with p2sh multisig, move to change to another script type, but back out
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        BUTTON_PAGE,  # Change to Multisig
        BUTTON_ENTER,  # Confirm Multisig
        BUTTON_ENTER,  # Choose Legacy - 45
        *([BUTTON_PAGE] * 2),  # Move to script type
        BUTTON_ENTER,  # Enter "Script Type"
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    wallet_settings = WalletSettings(ctx)
    mnemonic = ctx.wallet.key.mnemonic
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )

    # assert wallet is legacy multisig sh
    assert ctx.wallet.is_multisig() is True
    assert ctx.wallet.is_miniscript() is False
    assert ctx.wallet.key.policy_type == TYPE_MULTISIG
    assert ctx.wallet.key.script_type == "p2sh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)

    # Change to nested segwit multisig
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        BUTTON_PAGE,  # Change to Multisig
        BUTTON_ENTER,  # Confirm Multisig
        BUTTON_PAGE,  # Choose Nested Segwit - 48
        BUTTON_ENTER,  # Choose Nested Segwit - 48
        *([BUTTON_PAGE] * 2),  # Move to script type
        BUTTON_ENTER,  # Enter "Script Type"
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    wallet_settings = WalletSettings(ctx)
    mnemonic = ctx.wallet.key.mnemonic
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )

    # assert wallet is legacy multisig sh
    assert ctx.wallet.is_multisig() is True
    assert ctx.wallet.is_miniscript() is False
    assert ctx.wallet.key.policy_type == TYPE_MULTISIG
    assert ctx.wallet.key.script_type == "p2sh-p2wsh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)

    # Change to native segwit multisig
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        BUTTON_PAGE,  # Change to Multisig
        BUTTON_ENTER,  # Confirm Multisig
        *([BUTTON_PAGE] * 2),  # Choose Native Segwit - 48
        BUTTON_ENTER,  # Choose Native Segwit - 48
        *([BUTTON_PAGE] * 2),  # Move to script type
        BUTTON_ENTER,  # Enter "Script Type"
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    wallet_settings = WalletSettings(ctx)
    mnemonic = ctx.wallet.key.mnemonic
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )

    # assert wallet is legacy multisig sh
    assert ctx.wallet.is_multisig() is True
    assert ctx.wallet.is_miniscript() is False
    assert ctx.wallet.key.policy_type == TYPE_MULTISIG
    assert ctx.wallet.key.script_type == "p2wsh"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_customize_keeps_a_path_longer_than_a_line(m5stickv, mocker, tdata):
    """A derivation path too long for one line of the screen is shown cropped,
    but the path itself must come back whole"""
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key, TYPE_SINGLESIG, P2WPKH
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE_PREV

    mnemonic = tdata.SINGLESIG_12_WORD_KEY.mnemonic
    long_account = 1234567
    key = Key(
        mnemonic,
        TYPE_SINGLESIG,
        tdata.SINGLESIG_12_WORD_KEY.network,
        "",  # passphrase
        long_account,
        P2WPKH,
    )
    assert key.derivation == "m/84h/0h/1234567h"

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(key))
    # one more character than a line of this screen holds
    assert len(key.derivation) == ctx.display.ascii_chars_per_line() + 1
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(key)
    )

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    # shown cropped in the info box
    info_box = ctx.display.draw_hcentered_text.call_args_list[0].args[0]
    assert info_box.endswith("…")
    # returned whole, so the same key can be built from it
    assert derivation_path == "m/84h/0h/1234567h"
    same_key = Key(
        mnemonic, policy_type, network, "", account, script_type, derivation_path
    )
    assert same_key.derivation == key.derivation
    assert same_key.fingerprint == key.fingerprint


def test_change_account(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE_1 = [
        *([BUTTON_PAGE] * 3),  # Go to "Account"
        BUTTON_ENTER,  # Enter "Account"
        BUTTON_PAGE,  # Move to number 2
        BUTTON_ENTER,  # Confirm number 2
        *([BUTTON_PAGE_PREV] * 2),  # Move to "Go"
        BUTTON_ENTER,  # Go
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE_1, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )

    assert ctx.wallet.key.account_index == 2
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_1)

    # Change back to account 0
    BTN_SEQUENCE_2 = [
        *([BUTTON_PAGE] * 3),  # Go to "Account"
        BUTTON_ENTER,  # Enter "Account"
        *([BUTTON_PAGE_PREV] * 3),  # Move to del number
        BUTTON_ENTER,  # Confirm del number
        BUTTON_PAGE_PREV,  # Move to "0"
        BUTTON_ENTER,  # Enter 0
        *([BUTTON_PAGE] * 3),  # Move to "Go"
        BUTTON_ENTER,  # Go
        BUTTON_PAGE_PREV,  # Move to Back
        BUTTON_ENTER,  # Leave
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE_2, ctx.wallet)
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )
    assert ctx.wallet.key.account_index == 0
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_2)


def test_change_account_esc(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE_1 = [
        *([BUTTON_PAGE] * 3),  # Go to "Account"
        BUTTON_ENTER,  # Enter "Account"
        *([BUTTON_PAGE_PREV] * 2),  # Move to Esc
        BUTTON_ENTER,  # Press Esc
        BUTTON_ENTER,  # Confirm Esc
        BUTTON_PAGE_PREV,  # Move to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE_1, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )
    assert ctx.wallet.key.account_index == 0
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_1)


def test_account_out_of_range(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV
    from krux.pages.utils import Utils

    BTN_SEQUENCE_1 = [
        *([BUTTON_PAGE] * 3),  # Go to "Account"
        BUTTON_ENTER,  # Enter "Account"
        BUTTON_PAGE,  # Move to number 2
        *([BUTTON_ENTER] * 11),  # Press number 2 11 times
        *([BUTTON_PAGE_PREV] * 2),  # Move to "Go"
        BUTTON_ENTER,  # Go
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE_1, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    Utils.flash_error = mocker.MagicMock()
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
        )
    )

    Utils.flash_error.assert_called_with(
        "Value 22222222222 out of range: [0, 2147483647]"
    )
    assert ctx.wallet.key.account_index == 0
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE_1)


def test_change_derivation_path(amigo, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        *([BUTTON_PAGE] * 2),  # Change to Miniscript
        BUTTON_ENTER,  # Confirm Miniscript
        BUTTON_PAGE,  # Change from Native Segwit to Taproot
        BUTTON_ENTER,  # Confirm Taproot
        *([BUTTON_PAGE] * 3),  # Go to "Derivation Path"
        BUTTON_ENTER,  # Enter "Derivation Path"
        *([BUTTON_PAGE_PREV] * 3),  # Move to "Del"
        *([BUTTON_ENTER] * 2),  # Del "2h" from the derivation path
        *([BUTTON_PAGE] * 2),  # Move to "Go"
        BUTTON_ENTER,  # Go
        # Get invalid derivation path (m/48h/0h/0h/), we need to delete trailing "/"
        *([BUTTON_PAGE_PREV] * 3),  # Move to "Del" again
        BUTTON_ENTER,  # Del "/"
        *([BUTTON_PAGE] * 2),  # Move to "Go"
        BUTTON_ENTER,  # Go
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )

    assert ctx.wallet.key.derivation_str() == "m/48h/0h/0h"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_change_derivation_path_not_hardened_node(amigo, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import Key
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    # test derivation path with non-hardened node for multisig p2sh
    # should not get warning/prompt as last node is hardened
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        BUTTON_PAGE,  # Change to Multisig
        BUTTON_ENTER,  # Confirm Multisig
        BUTTON_ENTER,  # Choose Legacy - 45
        *([BUTTON_PAGE] * 3),  # Go to "Derivation Path"
        BUTTON_ENTER,  # Enter "Derivation Path"
        *([BUTTON_PAGE_PREV] * 5),  # Move to "/"
        BUTTON_ENTER,  # Add "/"
        BUTTON_PAGE_PREV,  # Move to "0"
        BUTTON_ENTER,  # Add "0"
        *([BUTTON_PAGE] * 5),  # Move to "Go"
        BUTTON_ENTER,  # Go
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    mocker.spy(wallet_settings, "prompt")

    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )

    assert ctx.wallet.key.derivation_str() == "m/45h/0"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    wallet_settings.prompt.assert_not_called()

    # Test derivation path with non-hardened node for miniscript p2wsh
    # should get warning/prompt as last node is not hardened
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        *([BUTTON_PAGE] * 2),  # Change to Miniscript
        BUTTON_ENTER,  # Confirm Miniscript
        BUTTON_ENTER,  # Confirm Native Segwit
        *([BUTTON_PAGE] * 3),  # Go to "Derivation Path"
        BUTTON_ENTER,  # Enter "Derivation Path"
        *([BUTTON_PAGE_PREV] * 3),  # Move to "Del"
        BUTTON_ENTER,  # Del last "h" from the derivation path
        *([BUTTON_PAGE] * 2),  # Move to "Go"
        BUTTON_ENTER,  # Go
        # Get not hardened warning/prompt, but not accept it
        BUTTON_PAGE_PREV,  # Move to "No"
        BUTTON_ENTER,  # Do not accept warning
        BUTTON_PAGE_PREV,  # Move to "Go"
        BUTTON_ENTER,  # Go
        # Get not hardened warning/prompt, accept it this time
        BUTTON_ENTER,  # Accept warning
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    mocker.spy(wallet_settings, "prompt")

    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )

    prompt_calls = [
        *(
            [
                mocker.call(
                    "".join(
                        [
                            "Some nodes are not hardened:",
                            "\n\n",
                            "Node 3: 2",
                            "\n\n",
                            "Proceed?",
                        ]
                    ),
                    ctx.display.height() // 2,
                    highlight_prefix=":",
                )
            ]
            * 2
        )
    ]

    assert ctx.wallet.key.derivation_str() == "m/48h/0h/0h/2"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    wallet_settings.prompt.assert_has_calls(prompt_calls)

    # Test derivation path with non-hardened node for miniscript p2tr
    # should get warning/prompt as last node is not hardened
    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Go to "Policy Type"
        BUTTON_ENTER,  # Enter "Policy Type"
        *([BUTTON_PAGE] * 2),  # Change to Miniscript
        BUTTON_ENTER,  # Confirm Miniscript
        BUTTON_PAGE,  # Change from Native Segwit to Taproot
        BUTTON_ENTER,  # Confirm Taproot
        *([BUTTON_PAGE] * 3),  # Go to "Derivation Path"
        BUTTON_ENTER,  # Enter "Derivation Path"
        *([BUTTON_PAGE_PREV] * 3),  # Move to "Del"
        BUTTON_ENTER,  # Del last "h" from the derivation path
        *([BUTTON_PAGE] * 2),  # Move to "Go"
        BUTTON_ENTER,  # Go
        # Get not hardened warning/prompt, but not accept it
        BUTTON_PAGE_PREV,  # Move to "No"
        BUTTON_ENTER,  # Do not accept warning
        BUTTON_PAGE_PREV,  # Move to "Go"
        BUTTON_ENTER,  # Go
        # Get not hardened warning/prompt, accept it this time
        BUTTON_ENTER,  # Accept warning
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE, Wallet(tdata.SINGLESIG_12_WORD_KEY))
    mnemonic = ctx.wallet.key.mnemonic
    wallet_settings = WalletSettings(ctx)
    mocker.spy(wallet_settings, "prompt")

    network, policy_type, script_type, account, derivation_path = (
        wallet_settings.customize_wallet(ctx.wallet.key)
    )
    ctx.wallet = Wallet(
        Key(
            mnemonic,
            policy_type,
            network,
            "",  # passphrase
            account,
            script_type,
            derivation_path,
        )
    )

    prompt_calls = [
        *(
            [
                mocker.call(
                    "".join(
                        [
                            "Some nodes are not hardened:",
                            "\n\n",
                            "Node 3: 2",
                            "\n\n",
                            "Proceed?",
                        ]
                    ),
                    ctx.display.height() // 2,
                    highlight_prefix=":",
                )
            ]
            * 2
        )
    ]

    assert ctx.wallet.key.derivation_str() == "m/48h/0h/0h/2"
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    wallet_settings.prompt.assert_has_calls(prompt_calls)


def test_change_policy_from_p2sh_multisig(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import WalletSettings
    from krux.wallet import Wallet
    from krux.key import (
        Key,
        TYPE_SINGLESIG,
        TYPE_MULTISIG,
        TYPE_MINISCRIPT,
        P2PKH,
        P2SH_P2WPKH,
        P2WPKH,
        P2TR,
        P2SH_P2WSH,
        P2WSH,
    )
    from krux.pages import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    def pick(index):
        return [BUTTON_PAGE] * index + [BUTTON_ENTER]

    # (policy type, index in its script type menu, script type, derivation)
    cases = [
        (TYPE_SINGLESIG, 0, P2PKH, "m/44h/0h/0h"),
        (TYPE_SINGLESIG, 1, P2SH_P2WPKH, "m/49h/0h/0h"),
        (TYPE_SINGLESIG, 2, P2WPKH, "m/84h/0h/0h"),
        (TYPE_SINGLESIG, 3, P2TR, "m/86h/0h/0h"),
        (TYPE_MULTISIG, 1, P2SH_P2WSH, "m/48h/0h/0h/1h"),
        (TYPE_MULTISIG, 2, P2WSH, "m/48h/0h/0h/2h"),
        (TYPE_MINISCRIPT, 0, P2WSH, "m/48h/0h/0h/2h"),
        (TYPE_MINISCRIPT, 1, P2TR, "m/48h/0h/0h/2h"),
    ]
    for expected_policy, script_index, expected_script, expected_derivation in cases:
        if expected_policy == TYPE_MULTISIG:
            # Already multisig, so open "Script Type" directly
            btn_sequence = pick(2)
        else:
            # Open "Policy Type" and pick it (index is the policy type id),
            # P2SH is not valid there so the script type menu opens after
            btn_sequence = pick(1) + pick(expected_policy)
        btn_sequence += pick(script_index) + [BUTTON_PAGE_PREV, BUTTON_ENTER]

        # P2SH multisig keys carry account_index=None
        ctx = create_ctx(mocker, btn_sequence, Wallet(tdata.LEGACY1_MULTISIG_KEY))
        wallet_settings = WalletSettings(ctx)
        mnemonic = ctx.wallet.key.mnemonic
        network, policy_type, script_type, account, derivation_path = (
            wallet_settings.customize_wallet(ctx.wallet.key)
        )

        assert policy_type == expected_policy
        assert script_type == expected_script
        assert derivation_path == expected_derivation
        assert ctx.input.wait_for_button.call_count == len(btn_sequence)

        # Changing the passphrase rebuilds the key from the account index
        key = Key(mnemonic, policy_type, network, "", account, script_type)
        assert key.derivation == expected_derivation


def test_passphrase_not_confirmed_returns_to_keypad_with_it(m5stickv, mocker, tdata):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages import (
        ESC_KEY,
        LETTERS,
        UPPERCASE_LETTERS,
        NUM_SPECIAL_1,
        NUM_SPECIAL_2,
    )

    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    passphrase_editor.capture_from_keypad = mocker.MagicMock(
        side_effect=["abc", ESC_KEY]
    )
    passphrase_editor.prompt = mocker.MagicMock(return_value=False)

    assert passphrase_editor.load_passphrase_menu(tdata.SIGNING_MNEMONIC) is None
    passphrase_editor.capture_from_keypad.assert_called_with(
        "Passphrase",
        [LETTERS, UPPERCASE_LETTERS, NUM_SPECIAL_1, NUM_SPECIAL_2],
        starting_buffer="abc",
        scan_fn=passphrase_editor._load_qr_passphrase,
    )


def test_passphrase_keypad_offers_qr_scan(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages import LETTERS, UPPERCASE_LETTERS, NUM_SPECIAL_1, NUM_SPECIAL_2

    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    passphrase_editor.capture_from_keypad = mocker.MagicMock(return_value="abc")

    assert passphrase_editor._load_passphrase() == "abc"
    passphrase_editor.capture_from_keypad.assert_called_once_with(
        "Passphrase",
        [LETTERS, UPPERCASE_LETTERS, NUM_SPECIAL_1, NUM_SPECIAL_2],
        starting_buffer="",
        scan_fn=passphrase_editor._load_qr_passphrase,
    )


def test_qr_passphrase_rejects_ur(m5stickv, mocker):
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.pages.qr_capture import QRCodeCapture
    from krux.qr import FORMAT_UR
    from uUR import UR

    ctx = create_ctx(mocker, None)
    passphrase_editor = PassphraseEditor(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (UR("crypto-bip39", bytearray(b"\x00")), FORMAT_UR),
    )

    assert passphrase_editor._load_qr_passphrase() is None
    ctx.display.flash_text.assert_called_once_with(
        "Failed to load", 248, 2000, highlight_prefix=""
    )
