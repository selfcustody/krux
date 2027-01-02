import pytest
from unittest.mock import patch
from tests.pages import create_ctx
from tests.pages.home_pages.test_home import tdata

SEEDS_JSON = """{
    "ecbID": {
        "version": 0,
        "key_iterations": 100000,
        "data": "sMCvAUvVpGSCsXsBl7EBNGPZLymZoyB8eAUHb2TMbarhqD4GJga/SW/AstxIvZz6MR1opXLfF7Pyd+IJBe3E0lDQCkvqytSQfVGnVSeYz+sNfd5T1CXS0/C2zYKTKFL7RTpHd0IXHZ+GQuzX1hoJMHkh0sx0VgorVdDj87ykUQIeC95MS98y/ha2q/vWfLyIZU1hc5VcehzmTA1B6ExMGA=="
    },
    "cbcID": {
        "version": 1,
        "key_iterations": 100000,
        "data": "GpNxj9kzdiTuIf1UYC6R0FHoUokBhiNLkxWgSOHBhmBHb0Ew8wk1M+VlsR4v/koCfSGOTkgjFshC36+n7mx0W0PI6NizAoPClO8DUVamd5hS6irS+Lfff0//VJWK1BcdvOJjzYw8TBiVaL1swAEEySjn5GsqF1RaJXzAMMgu03Kq32iDIDy7h/jHJTiIPCoVQAle/C9vXq2HQeVx43c0LhGXTZmIhhkHPMgDzFTsMGM="
    }
}"""

CBC_ONLY_JSON = """{"cbcID": {"version": 1, "key_iterations": 100000, "data": "GpNxj9kzdiTuIf1UYC6R0FHoUokBhiNLkxWgSOHBhmBHb0Ew8wk1M+VlsR4v/koCfSGOTkgjFshC36+n7mx0W0PI6NizAoPClO8DUVamd5hS6irS+Lfff0//VJWK1BcdvOJjzYw8TBiVaL1swAEEySjn5GsqF1RaJXzAMMgu03Kq32iDIDy7h/jHJTiIPCoVQAle/C9vXq2HQeVx43c0LhGXTZmIhhkHPMgDzFTsMGM="}}"""


@pytest.fixture
def mock_file_operations(mocker):
    mocker.patch(
        "os.listdir",
        new=mocker.MagicMock(return_value=["somefile", "otherfile"]),
    )


def test_tools_menu(m5stickv, mocker):
    from krux.pages.tools import Tools
    from krux.pages import MENU_EXIT
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave tools menu
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    while True:
        if Tools(ctx).run() == MENU_EXIT:
            break
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_delete_mnemonic_from_flash(m5stickv, mocker):
    from krux.pages.tools import Tools
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Move to 2th mnemonic
        BUTTON_ENTER,  # Select first mnemonic
        BUTTON_ENTER,  # Confirm deletion
        BUTTON_ENTER,  # Read remove message
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    with patch("krux.encryption.open", new=mocker.mock_open(read_data=SEEDS_JSON)) as m:
        tool = Tools(ctx)
        tool.rm_stored_mnemonic()
    # Second mnemonic in the list (ECB) will be deleted
    # Assert only CBC remains
    m().write.assert_called_once_with(CBC_ONLY_JSON)
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_delete_mnemonic_from_sd(m5stickv, mocker, mock_file_operations):
    from krux.pages.tools import Tools
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    # File reading mock operations will mock 4 mnemonics, 2 from flash, 2 from SD card

    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Move to 4th mnemonic (second listed from SD card)
        BUTTON_PAGE,
        BUTTON_PAGE,
        BUTTON_ENTER,  # Select second mnemonic from SD - ECB
        BUTTON_ENTER,  # Confirm deletion
        BUTTON_ENTER,  # Read remove message
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    with patch("builtins.open", mocker.mock_open(read_data=SEEDS_JSON)):
        with patch(
            "krux.sd_card.open", new=mocker.mock_open(read_data=SEEDS_JSON)
        ) as m:
            ctx = create_ctx(mocker, BTN_SEQUENCE)
            tool = Tools(ctx)
            tool.rm_stored_mnemonic()
            # Fourth mnemonic in the list (ECB from SD) will be deleted
            # Assert only CBC remains
            padding_size = len(SEEDS_JSON) - len(CBC_ONLY_JSON)
            m().write.assert_called_once_with(CBC_ONLY_JSON + " " * padding_size)

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


# def test_create_qr(amigo, mocker):
#    """Test that QR creation tool is called with the correct text"""
#    from krux.pages.media_tool import MediaTool
#    from krux.input import BUTTON_ENTER
#
#    BTN_SEQUENCE = [BUTTON_ENTER]
#
#    with patch("krux.pages.qr_view.SeedQRView") as Mocked_QRView:
#        ctx = create_ctx(mocker, BTN_SEQUENCE)
#
#        test_tools = MediaTool(ctx)
#        test_tools.capture_from_keypad = mocker.MagicMock(return_value="test")
#        test_tools.create_qr()
#
#        Mocked_QRView.assert_called_with(ctx, data="test", title="Text QR Code")
#    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_load_descriptor_adresses(m5stickv, mocker):
    from krux.pages.tools import Tools
    from krux.pages.qr_capture import QRCodeCapture
    from krux.input import BUTTON_ENTER

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Confirm intro
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    # no SD card, so the camera opens directly; user leaves it
    mocker.patch.object(QRCodeCapture, "qr_capture_loop", new=lambda self: (None, None))
    tool = Tools(ctx)
    tool.descriptor_addresses()
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


@pytest.mark.parametrize(
    "name, pages",
    [
        ("SPECTER_SINGLESIG_WALLET_DATA", 0),
        ("SPECTER_MULTISIG_WALLET_DATA", 0),
        ("SPECTER_MINISCRIPT_SINGLE_INHERITANCE_WALLET_DATA", 0),
        ("SPECTER_MINISCRIPT_EXPANDING_MULTISIG_WALLET_DATA", 1),
        ("SPECTER_MINISCRIPT_3_KEY_JOINT_CUSTODY_WALLET_DATA", 4),
    ],
)
def test_load_descriptor_addresses_with_loaded_wallet(
    m5stickv, mocker, tdata, name, pages
):
    from krux.pages.tools import Tools
    from krux.pages import MENU_CONTINUE
    from krux.pages.qr_capture import QRCodeCapture
    from krux.qr import FORMAT_NONE
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    descriptor = getattr(tdata, name)

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Confirm intro
        BUTTON_ENTER,  # Load from camera
        *[BUTTON_ENTER] * pages,  # Extra descriptor pages
        BUTTON_ENTER,  # Load?
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave addresses menu
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    mocker.patch.object(
        QRCodeCapture, "qr_capture_loop", new=lambda self: (descriptor, FORMAT_NONE)
    )
    tool = Tools(ctx)

    assert tool.descriptor_addresses() == MENU_CONTINUE
    assert ctx.wallet.is_loaded()
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_load_datum_tool(m5stickv, mocker):
    import sys
    from krux.pages.tools import Tools
    from krux.pages import MENU_CONTINUE
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave Datum Tool
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    result = Tools(ctx).datum_tool()

    assert result == MENU_CONTINUE
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert "krux.pages.datum_tool" not in sys.modules
    assert not hasattr(sys.modules["krux.pages"], "datum_tool")


def test_load_flash_tools(m5stickv, mocker):
    from krux.pages.tools import Tools
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    tool = Tools(ctx)
    tool.flash_tools()
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_access_to_device_tests(m5stickv, mocker):
    from krux.pages.tools import Tools
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE,  # select device tests
        BUTTON_ENTER,  # Go device tests
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Leave device tests
        BUTTON_PAGE_PREV,
        BUTTON_PAGE_PREV,  # select Back
        BUTTON_ENTER,  # leave
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    tool = Tools(ctx)
    tool.run()
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
