import sys
from tests.pages import create_ctx
from tests.pages.home_pages.test_home import tdata
from tests.shared_mocks import DeviceRandom


def use_device_random(monkeypatch, values=None, seed=0):
    device_random = DeviceRandom(values, seed)
    monkeypatch.setitem(sys.modules, "urandom", device_random)
    return device_random


# With positions scripted as 5, 0, 10 and later randrange calls returning 0,
# TEST_12_WORD_MNEMONIC asks for words 1, 6 and 11. The other choices are the
# first distinct words of the mnemonic, so the menus are:
# Word 1:  sorted [olympic, route, term, tissue]    -> olympic is index 0
# Word 6:  sorted [olympic, program, term, tissue]  -> program is index 1
# Word 11: sorted [olympic, term, tissue, velvet]   -> velvet is index 3
SCRIPT_12 = [5, 0, 10] + [0] * 30


def drawn_texts(ctx):
    return [call.args[0] for call in ctx.display.draw_hcentered_text.call_args_list]


def test_skip_loads_without_asking_words(m5stickv, mocker, monkeypatch, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE

    use_device_random(monkeypatch)
    from krux.pages.new_mnemonic.backup_check import BackupCheck

    BTN_SEQUENCE = [BUTTON_PAGE, BUTTON_ENTER]  # Verify backup? No
    ctx = create_ctx(mocker, BTN_SEQUENCE)

    assert BackupCheck(ctx).verify(tdata.TEST_12_WORD_MNEMONIC) is True
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert "Verify backup?" in drawn_texts(ctx)
    assert not any(text.startswith("Word ") for text in drawn_texts(ctx))
    ctx.display.flash_text.assert_not_called()


def test_right_words_pass(m5stickv, mocker, monkeypatch, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.themes import theme

    device_random = use_device_random(monkeypatch, SCRIPT_12)
    from krux.pages.new_mnemonic.backup_check import BackupCheck

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Verify backup? Yes
        BUTTON_ENTER,  # Word 1: olympic
        BUTTON_PAGE,  # Word 6: move to program
        BUTTON_ENTER,
        BUTTON_PAGE,  # Word 11: move to velvet
        BUTTON_PAGE,
        BUTTON_PAGE,
        BUTTON_ENTER,
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE)

    assert BackupCheck(ctx).verify(tdata.TEST_12_WORD_MNEMONIC) is True
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert device_random.seeds == [1]  # seeded from time.ticks_ms()
    texts = drawn_texts(ctx)
    assert [text for text in texts if text.startswith("Word ")] == [
        "Word 1",
        "Word 6",
        "Word 11",
    ]
    ctx.display.flash_text.assert_called_once_with(
        "Backup verified", theme.go_color, mocker.ANY, highlight_prefix=""
    )


def test_wrong_word_shows_words_again(m5stickv, mocker, monkeypatch, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.themes import theme

    use_device_random(monkeypatch, SCRIPT_12)
    from krux.pages.new_mnemonic.backup_check import BackupCheck

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Verify backup? Yes
        BUTTON_PAGE,  # Word 1: move to route, which is wrong
        BUTTON_ENTER,
        BUTTON_ENTER,  # read the error
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE)

    assert BackupCheck(ctx).verify(tdata.TEST_12_WORD_MNEMONIC) is False
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    # the position is named, the right word is not
    ctx.display.draw_centered_text.assert_called_once_with(
        "Word 1\n\nWrong word", theme.error_color
    )
    titles = [text for text in drawn_texts(ctx) if text.startswith("Word ")]
    assert titles == ["Word 1"]
    ctx.display.flash_text.assert_not_called()


def test_back_shows_words_again(m5stickv, mocker, monkeypatch, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    use_device_random(monkeypatch, SCRIPT_12)
    from krux.pages.new_mnemonic.backup_check import BackupCheck

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Verify backup? Yes
        BUTTON_ENTER,  # Word 1: olympic
        BUTTON_PAGE_PREV,  # Word 6: move to < Back
        BUTTON_ENTER,
    ]
    ctx = create_ctx(mocker, BTN_SEQUENCE)

    assert BackupCheck(ctx).verify(tdata.TEST_12_WORD_MNEMONIC) is False
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    ctx.display.flash_text.assert_not_called()


def test_touch_pass(amigo, mocker, monkeypatch, tdata):
    from krux.input import BUTTON_TOUCH

    use_device_random(monkeypatch, SCRIPT_12)
    from krux.pages.new_mnemonic.backup_check import BackupCheck

    TOUCH_SEQUENCE = [
        0,  # Verify backup? Yes
        0,  # Word 1: olympic
        1,  # Word 6: program
        3,  # Word 11: velvet
    ]
    BTN_SEQUENCE = [BUTTON_TOUCH] * len(TOUCH_SEQUENCE)
    ctx = create_ctx(mocker, BTN_SEQUENCE, touch_seq=TOUCH_SEQUENCE)

    assert BackupCheck(ctx).verify(tdata.TEST_12_WORD_MNEMONIC) is True
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert ctx.input.touch.current_index.call_count == len(TOUCH_SEQUENCE)


def test_touch_skip(amigo, mocker, monkeypatch, tdata):
    from krux.input import BUTTON_TOUCH

    use_device_random(monkeypatch)
    from krux.pages.new_mnemonic.backup_check import BackupCheck

    ctx = create_ctx(mocker, [BUTTON_TOUCH], touch_seq=[1])  # No

    assert BackupCheck(ctx).verify(tdata.TEST_12_WORD_MNEMONIC) is True
    assert not any(text.startswith("Word ") for text in drawn_texts(ctx))


def test_positions_are_distinct_and_ascending(m5stickv, mocker, monkeypatch):
    for word_count in (12, 24):
        for seed in range(100):
            use_device_random(monkeypatch, seed=seed)
            from krux.pages.new_mnemonic.backup_check import BackupCheck

            positions = BackupCheck(create_ctx(mocker, []))._pick_positions(word_count)
            assert len(positions) == 3
            assert positions == sorted(set(positions))
            assert all(0 <= position < word_count for position in positions)
            sys.modules.pop("krux.pages.new_mnemonic.backup_check")


def test_choices(m5stickv, mocker, monkeypatch, tdata):
    from embit.wordlists.bip39 import WORDLIST

    for mnemonic in (
        tdata.TEST_12_WORD_MNEMONIC,
        tdata.TEST_24_WORD_MNEMONIC,
        tdata.SIGNING_MNEMONIC,  # only 2 distinct words
    ):
        words = mnemonic.split(" ")
        for seed in range(30):
            use_device_random(monkeypatch, seed=seed)
            from krux.pages.new_mnemonic.backup_check import BackupCheck

            backup_check = BackupCheck(create_ctx(mocker, []))
            for position, answer in enumerate(words):
                choices = backup_check._choices(words, position)
                assert len(choices) == 4
                assert len(set(choices)) == 4
                assert choices == sorted(choices)
                assert answer in choices
                distinct_others = set(words) - {answer}
                if len(distinct_others) >= 3:
                    # the other choices all come from the same mnemonic
                    assert set(choices) <= set(words)
                else:
                    assert distinct_others <= set(choices)
                    assert all(choice in WORDLIST for choice in choices)
            sys.modules.pop("krux.pages.new_mnemonic.backup_check")
