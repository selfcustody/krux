import pytest
from tests.shared_mocks import mock_context


def test_init(mocker, m5stickv):
    from krux.pages import Menu, MENU_EXIT

    menu = Menu(
        mock_context(mocker),
        [("Long Option", lambda: MENU_EXIT)],
    )

    assert isinstance(menu, Menu)


def test_run_loop(mocker, m5stickv):
    from krux.pages import Menu, MENU_CONTINUE, MENU_EXIT, MENU_SHUTDOWN
    from krux.input import BUTTON_ENTER, BUTTON_PAGE

    ctx = mock_context(mocker)

    def exception_raiser():
        raise ValueError("oops")

    menu = Menu(
        ctx,
        [
            ("Option", lambda: MENU_CONTINUE),
            ("Long Option", lambda: MENU_EXIT),
            ("Longer Option", lambda: MENU_SHUTDOWN),
            ("The Longest Option", exception_raiser),
        ],
        back_label=None,
    )

    BTN_SEQUENCE = [BUTTON_ENTER, BUTTON_PAGE, BUTTON_ENTER]
    call_count = len(BTN_SEQUENCE)
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    ctx.power_manager.battery_charge_remaining.return_value = 1

    index, status = menu.run_loop()
    assert index == 1
    assert status == MENU_EXIT
    assert ctx.input.wait_for_fastnav_button.call_count == call_count

    BTN_SEQUENCE = [BUTTON_PAGE, BUTTON_PAGE, BUTTON_ENTER]
    call_count += len(BTN_SEQUENCE)
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    ctx.power_manager.battery_charge_remaining.return_value = 1

    index, status = menu.run_loop()
    assert index == 2
    assert status == MENU_SHUTDOWN
    assert ctx.input.wait_for_fastnav_button.call_count == call_count

    BTN_SEQUENCE = [
        BUTTON_PAGE,
        BUTTON_PAGE,
        BUTTON_PAGE,
        BUTTON_ENTER,
        BUTTON_ENTER,
        BUTTON_PAGE,
        BUTTON_PAGE,
        BUTTON_ENTER,
    ]
    call_count += len(BTN_SEQUENCE)
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    ctx.power_manager.battery_charge_remaining.return_value = 1

    index, status = menu.run_loop()
    assert index == 1
    assert status == MENU_EXIT
    assert ctx.input.wait_for_fastnav_button.call_count == call_count


def test_run_loop_on_amigo_tft(mocker, amigo):
    from krux.pages import Menu, MENU_CONTINUE, MENU_EXIT, MENU_SHUTDOWN
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV, BUTTON_TOUCH

    ctx = mock_context(mocker)

    def exception_raiser():
        raise ValueError("oops")

    menu = Menu(
        ctx,
        [
            ("Option", lambda: MENU_CONTINUE),
            ("Long Option", lambda: MENU_EXIT),
            ("Longer Option", lambda: MENU_SHUTDOWN),
            ("The Longest Option", exception_raiser),
        ],
        back_label=None,
    )

    BTN_SEQUENCE = [
        BUTTON_ENTER,
        BUTTON_PAGE,
        BUTTON_PAGE_PREV,
        BUTTON_PAGE,
        BUTTON_ENTER,
    ]
    call_count = len(BTN_SEQUENCE)
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    ctx.power_manager.battery_charge_remaining.return_value = 1

    index, status = menu.run_loop()
    assert index == 1
    assert status == MENU_EXIT
    assert ctx.input.wait_for_fastnav_button.call_count == call_count

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,
        BUTTON_PAGE_PREV,
        BUTTON_ENTER,
    ]
    call_count += len(BTN_SEQUENCE)
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    ctx.power_manager.battery_charge_remaining.return_value = 1

    index, status = menu.run_loop()
    assert index == 2
    assert status == MENU_SHUTDOWN
    assert ctx.input.wait_for_fastnav_button.call_count == call_count

    mocker.patch.object(ctx.input.touch, "current_index", new=lambda: 1)
    mocker.patch.object(ctx.input, "buttons_active", False)

    BTN_SEQUENCE = [BUTTON_TOUCH]
    call_count += len(BTN_SEQUENCE)
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    index, status = menu.run_loop()
    assert index == 1
    assert status == MENU_EXIT
    assert ctx.input.wait_for_fastnav_button.call_count == call_count


def test_two_screens_menu(mocker, amigo):
    from krux.pages import Menu, MENU_CONTINUE, MENU_EXIT, MENU_SHUTDOWN
    from krux.input import (
        BUTTON_ENTER,
        BUTTON_PAGE,
        BUTTON_PAGE_PREV,
        SWIPE_UP,
        SWIPE_DOWN,
    )

    BTN_SEQUENCE = (
        [BUTTON_ENTER]  # click index 0
        + [BUTTON_PAGE]
        + [BUTTON_ENTER]  # click index 1
        + [BUTTON_ENTER]  # click index 1
        + [BUTTON_PAGE]
        + [BUTTON_ENTER]  # click index 2
        + [BUTTON_PAGE] * 2
        + [BUTTON_ENTER]  # click 4
        + [BUTTON_PAGE] * 2
        + [BUTTON_ENTER]  # click 0
        + [BUTTON_PAGE_PREV]  # back
        + [BUTTON_ENTER]  # click back
    )
    ctx = mock_context(mocker)
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    # each menu page has 3 items
    ctx.display.max_menu_lines.return_value = 3
    print(ctx.display.max_menu_lines())

    menu_items = []
    seq_clicked = []

    def _click(i="a", seq=None):
        seq.append(i)
        print("click", i, seq)
        return MENU_CONTINUE

    # 3 items first page, 2 items + back second page
    menu_qtd = 5
    for i in range(menu_qtd):
        menu_items += [(str(i), lambda i=i, seq=seq_clicked: _click(i, seq))]
    menu = Menu(
        ctx,
        menu_items,
    )
    index, status = menu.run_loop()
    first_seq_clicked = [0, 1, 1, 2, 4, 0]
    assert seq_clicked == first_seq_clicked
    assert index == menu.back_index
    assert status == MENU_EXIT
    assert ctx.input.wait_for_fastnav_button.call_count == len(BTN_SEQUENCE)

    BTN_SEQUENCE = (
        [BUTTON_ENTER]  # click index 0
        + [BUTTON_PAGE]
        + [BUTTON_ENTER]  # click index 1
        + [BUTTON_ENTER]  # click index 1
        + [SWIPE_DOWN]  # go to last index on new menu page #5
        + [BUTTON_PAGE_PREV]  # go to one before back
        + [BUTTON_ENTER]  # click index 4
        + [SWIPE_UP]  # go to first index on new menu page
        + [BUTTON_ENTER]  # click 0
        + [None]  # waited sufficient time to start screensaver
        + [BUTTON_ENTER]  # Dismiss screensaver
        + [BUTTON_PAGE_PREV]  # back
        + [BUTTON_ENTER]  # click back
    )

    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    ctx.input.wait_for_fastnav_button.call_count = 0
    ctx.input.wait_for_button = (
        ctx.input.wait_for_fastnav_button
    )  # screensaver will call for wait_for_button
    seq_clicked = []

    menu_items = []
    for i in range(menu_qtd):
        menu_items += [(str(i), lambda i=i, seq=seq_clicked: _click(i, seq))]
    menu = Menu(
        ctx,
        menu_items,
    )
    print(menu_items)
    index, status = menu.run_loop()
    assert seq_clicked == [0, 1, 1, 4, 0]
    assert index == menu.back_index
    assert status == MENU_EXIT
    assert ctx.input.wait_for_fastnav_button.call_count == len(BTN_SEQUENCE)


def test_swipe_up(mocker, amigo):
    from krux.pages import Menu, MENU_EXIT, MENU_CONTINUE
    from krux.input import SWIPE_UP

    ctx = mock_context(mocker)
    menu = Menu(ctx, [])

    def swipe_fnc():
        return (1, MENU_EXIT)

    assert menu._process_swipe_up(0, swipe_up_fnc=swipe_fnc) == (1, MENU_EXIT)
    assert menu._process_swipe_down(0, swipe_down_fnc=swipe_fnc) == (1, MENU_EXIT)

    BTN_SEQUENCE = [
        SWIPE_UP,
    ]
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    index, status = menu.run_loop(swipe_up_fnc=swipe_fnc)
    assert index == 1
    assert status == MENU_EXIT

    def swipe_fnc_continue():
        return (2, MENU_CONTINUE)

    assert menu._process_swipe_up(0, swipe_up_fnc=swipe_fnc_continue) == 0
    assert menu._process_swipe_down(0, swipe_down_fnc=swipe_fnc_continue) == 0


def test_start_from(mocker, m5stickv):
    from krux.pages import Menu, MENU_EXIT, MENU_CONTINUE
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    ctx = mock_context(mocker)

    mock_fnc = mocker.MagicMock(return_value=MENU_CONTINUE)
    menu_items = [
        ("1", mock_fnc),
        ("2", lambda: MENU_EXIT),
    ]
    menu = Menu(ctx, menu_items)
    # test start menu clicking on index 1 that will exit
    index, status = menu.run_loop(start_from_index=1)
    assert index == 1
    assert status == MENU_EXIT

    # test start menu clicking on index 0 that will NOT exit
    BTN_SEQUENCE = [BUTTON_PAGE_PREV] + [BUTTON_ENTER]  # go to back  # click back
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    index, status = menu.run_loop(start_from_index=0)
    assert index == menu.back_index
    assert status == MENU_EXIT
    mock_fnc.assert_called()
    assert ctx.input.wait_for_fastnav_button.call_count == len(BTN_SEQUENCE)


def test_disabled_entry(mocker, m5stickv):
    from krux.pages import Menu, MENU_EXIT
    from krux.input import BUTTON_ENTER, BUTTON_PAGE

    ctx = mock_context(mocker)
    menu_items = [("Disabled", None)]
    BTN_SEQUENCE = (
        [BUTTON_ENTER] + [BUTTON_PAGE] + [BUTTON_ENTER]  # click disabled  # click back
    )
    ctx.input.wait_for_fastnav_button.side_effect = BTN_SEQUENCE
    menu = Menu(ctx, menu_items)
    index, status = menu.run_loop()
    assert index == menu.back_index
    assert status == MENU_EXIT
    assert ctx.input.wait_for_fastnav_button.call_count == len(BTN_SEQUENCE)


def test_run_loop_passes_battery_refresh_when_idle(mocker, m5stickv):
    from krux.pages import Menu, MENU_EXIT
    from krux.input import BUTTON_ENTER
    from krux.kboard import kboard

    mocker.patch.object(kboard, "has_battery", True)  # normally set by Login
    ctx = mock_context(mocker)
    ctx.power_manager.battery_charge_remaining.return_value = 1
    ctx.input.wait_for_fastnav_button.side_effect = [BUTTON_ENTER]
    menu = Menu(ctx, [("Exit", lambda: MENU_EXIT)], back_label=None)
    menu.run_loop()

    # Device has a battery, so the menu asks input to refresh it while idle
    idle_fnc = ctx.input.wait_for_fastnav_button.call_args.args[2]
    assert idle_fnc == menu._refresh_battery_indicator


def test_run_loop_no_battery_refresh_without_battery(mocker, dock):
    from krux.pages import Menu, MENU_EXIT
    from krux.input import BUTTON_ENTER

    ctx = mock_context(mocker)
    ctx.input.wait_for_fastnav_button.side_effect = [BUTTON_ENTER]
    menu = Menu(ctx, [("Exit", lambda: MENU_EXIT)], back_label=None)
    menu.run_loop()

    assert ctx.input.wait_for_fastnav_button.call_args.args[2] is None


def test_refresh_battery_indicator_only_when_changed(mocker, m5stickv):
    import time
    from krux.pages import Menu, MENU_EXIT, BATTERY_CHECK_PERIOD
    from krux.themes import theme

    ctx = mock_context(mocker)
    ctx.power_manager.battery_charge_remaining.return_value = 1
    ctx.power_manager.usb_connected.return_value = False
    menu = Menu(ctx, [("Exit", lambda: MENU_EXIT)], back_label=None)
    menu.draw_battery_indicator()
    menu._next_battery_check = 1000
    ticks = mocker.patch.object(time, "ticks_ms")

    # Before the check period: battery is not even read
    ctx.power_manager.reset_mock()
    ctx.display.reset_mock()
    ticks.return_value = 999
    menu._refresh_battery_indicator()
    ctx.power_manager.battery_charge_remaining.assert_not_called()
    ctx.display.fill_rectangle.assert_not_called()

    # Period elapsed but level unchanged: battery read, nothing drawn
    ticks.return_value = 1000
    menu._refresh_battery_indicator()
    ctx.power_manager.battery_charge_remaining.assert_called_once()
    ctx.display.fill_rectangle.assert_not_called()
    ctx.display.outline.assert_not_called()
    assert menu._next_battery_check == 1000 + BATTERY_CHECK_PERIOD

    # Level changed: only the icon area is cleared and redrawn
    ctx.power_manager.battery_charge_remaining.return_value = 0.5
    ticks.return_value = 1000 + BATTERY_CHECK_PERIOD
    menu._refresh_battery_indicator()
    first_fill = ctx.display.fill_rectangle.call_args_list[0]
    assert first_fill.args[-1] == theme.info_bg_color
    assert first_fill.args[1] < 20  # stays inside the status bar
    ctx.display.outline.assert_called_once()
    ctx.display.clear.assert_not_called()

    # Same level again on the next check: no redraw
    ctx.display.reset_mock()
    ticks.return_value = 1000 + 2 * BATTERY_CHECK_PERIOD
    menu._refresh_battery_indicator()
    ctx.display.fill_rectangle.assert_not_called()

    # USB plugged in changes the icon color: redraw
    ctx.power_manager.usb_connected.return_value = True
    ticks.return_value = 1000 + 3 * BATTERY_CHECK_PERIOD
    menu._refresh_battery_indicator()
    assert ctx.display.outline.call_args.args[-1] == theme.go_color


@pytest.mark.parametrize("failing_read", ["battery_charge_remaining", "usb_connected"])
def test_refresh_battery_indicator_failed_read(mocker, m5stickv, failing_read):
    import time
    from krux.pages import Menu, MENU_EXIT, BATTERY_CHECK_PERIOD

    ctx = mock_context(mocker)
    ctx.power_manager.battery_charge_remaining.return_value = 1
    ctx.power_manager.usb_connected.return_value = False
    menu = Menu(ctx, [("Exit", lambda: MENU_EXIT)], back_label=None)
    menu.draw_battery_indicator()
    drawn_icon = menu._battery_icon
    menu._next_battery_check = 1000
    ticks = mocker.patch.object(time, "ticks_ms", return_value=1000)

    # Level changed, but one of the two reads fails: nothing is drawn,
    # the icon on screen is kept and the next check is still scheduled
    ctx.display.reset_mock()
    ctx.power_manager.battery_charge_remaining.return_value = 0.5
    getattr(ctx.power_manager, failing_read).side_effect = OSError("I2C error")
    menu._refresh_battery_indicator()
    ctx.display.fill_rectangle.assert_not_called()
    ctx.display.outline.assert_not_called()
    assert menu._battery_icon == drawn_icon
    assert menu._next_battery_check == 1000 + BATTERY_CHECK_PERIOD

    # A full status bar draw with a failing read draws no icon either
    menu.draw_battery_indicator()
    ctx.display.fill_rectangle.assert_not_called()
    ctx.display.outline.assert_not_called()

    # Once both reads work again, the new level is drawn
    getattr(ctx.power_manager, failing_read).side_effect = None
    ticks.return_value = 1000 + BATTERY_CHECK_PERIOD
    menu._refresh_battery_indicator()
    ctx.display.outline.assert_called_once()
    assert menu._battery_icon != drawn_icon


@pytest.mark.parametrize("failing_read", ["battery_charge_remaining", "usb_connected"])
def test_battery_icon_redrawn_after_failed_full_draw(mocker, m5stickv, failing_read):
    import time
    from krux.pages import Menu, MENU_EXIT, BATTERY_CHECK_PERIOD

    ctx = mock_context(mocker)
    ctx.power_manager.battery_charge_remaining.return_value = 1
    ctx.power_manager.usb_connected.return_value = False
    menu = Menu(ctx, [("Exit", lambda: MENU_EXIT)], back_label=None)
    menu.draw_battery_indicator()
    assert menu._battery_icon is not None
    mocker.patch.object(time, "ticks_ms", return_value=1000)

    # Full status bar draw (bar cleared) where a read fails: no icon is drawn
    # and the cached icon is forgotten, since the screen no longer shows it
    getattr(ctx.power_manager, failing_read).side_effect = OSError("I2C error")
    menu.draw_battery_indicator()
    assert menu._battery_icon is None

    # The reads come back with the same level as before: the icon is drawn again
    getattr(ctx.power_manager, failing_read).side_effect = None
    ctx.display.reset_mock()
    menu._next_battery_check = 1000
    menu._refresh_battery_indicator()
    ctx.display.outline.assert_called_once()
    assert menu._battery_icon is not None
    assert menu._next_battery_check == 1000 + BATTERY_CHECK_PERIOD
