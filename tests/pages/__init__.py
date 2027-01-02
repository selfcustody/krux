from tests.shared_mocks import mock_context, MockPrinter


def create_ctx(mocker, btn_seq, wallet=None, printer=None, touch_seq=None):
    """Helper to create mocked context obj"""
    from krux.krux_settings import Settings, THERMAL_ADAFRUIT_TXT
    from krux.context import Context

    HASHED_IMAGE_BYTES = b"3\x0fr\x7fKY\x15\t\x83\xaab\x92\x0f&\x820\xb4\x14\x87\x19\xee\x95F\x9c\x8f\x0c\xbdo\xbc\x1d\xcbT"

    ctx: Context = mock_context(mocker)
    ctx.power_manager.battery_charge_remaining.return_value = 1
    ctx.input.wait_for_button = mocker.MagicMock(side_effect=btn_seq)
    ctx.input.wait_for_fastnav_button = ctx.input.wait_for_button
    ctx.camera.capture_entropy = mocker.MagicMock(return_value=HASHED_IMAGE_BYTES)
    ctx.display.qr_offset = mocker.MagicMock(return_value=250)
    ctx.is_logged_in.return_value = False

    ctx.wallet = wallet
    if printer is not None:
        mocker.patch(
            "krux.printers.create_printer", new=mocker.MagicMock(spec=MockPrinter)
        )
        Settings().hardware.printer.driver = THERMAL_ADAFRUIT_TXT
    elif Settings().hardware.printer.driver != "none":
        Settings().hardware.printer.driver = "none"

    if touch_seq:
        ctx.input.touch = mocker.MagicMock(
            current_index=mocker.MagicMock(side_effect=touch_seq)
        )
    return ctx


def flashed(ctx, text):
    """True if `text` was flashed on the mocked display"""
    return any(
        call.args and call.args[0] == text
        for call in ctx.display.flash_text.call_args_list
    )


def drawn(ctx, *texts):
    """True if one centered text with all `texts` was drawn on the mocked display"""
    return any(
        all(text in str(call) for text in texts)
        for call in ctx.display.draw_centered_text.call_args_list
    )


def assert_not_flashed(ctx, text):
    """Asserts `text` was never flashed on the mocked display"""
    assert not flashed(ctx, text), "unexpected flash: %s" % text


class MenuCaptured(Exception):
    """Raised by capture_menus once the wanted menu is built"""


def capture_menus(mocker, module, stop_at=1):
    """Patches module.Menu to record each menu's items, and raises
    MenuCaptured when the stop_at-th menu is built"""
    real_menu = module.Menu
    built = []

    def _menu(ctx, items, *args, **kwargs):
        built.append(items)
        if len(built) == stop_at:
            raise MenuCaptured
        return real_menu(ctx, items, *args, **kwargs)

    mocker.patch.object(module, "Menu", side_effect=_menu)
    return built


def menu_labels(items):
    """Labels of a menu's items"""
    return [item[0] for item in items]
