import pytest
from tests.pages import create_ctx


@pytest.fixture
def mock_sd_handler(mocker):
    """Mock SDHandler for all file operations tests"""
    mock_sd = mocker.MagicMock()
    mocker.patch("krux.pages.file_operations.SDHandler", return_value=mock_sd)
    mocker.patch("krux.pages.file_operations.SDHandler.__enter__", return_value=mock_sd)
    mocker.patch("krux.pages.file_operations.SDHandler.__exit__", return_value=None)
    return mock_sd


def test_save_file_decline_save(m5stickv, mocker, mock_sd_handler):
    """User declines to save to SD card"""
    from krux.input import BUTTON_PAGE
    from krux.pages.file_operations import SaveFile

    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Any non-ENTER key cancels
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    save_file = SaveFile(ctx)
    result = save_file.save_file(b"test_data", "default_name", prompt=True)

    assert result == False
    mock_sd_handler.write_binary.assert_not_called()


def test_save_file_cancel_filename(m5stickv, mocker, mock_sd_handler):
    """User accepts save but cancels during filename entry"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV
    from krux.pages.file_operations import SaveFile

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Accept save prompt
        BUTTON_ENTER,  # Type 'a' (already at index 0)
        *([BUTTON_PAGE_PREV] * 11),
        BUTTON_ENTER,  # Move to to 't'
        *([BUTTON_PAGE] * 15),
        BUTTON_ENTER,  # Move to 'e'
        *([BUTTON_PAGE_PREV] * 6),
        BUTTON_ENTER,  # Move to ESC
        BUTTON_ENTER,  # Press ENTER to cancel
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    save_file = SaveFile(ctx)
    result = save_file.save_file(b"test_data", "default_name", prompt=True)

    assert result == False
    mock_sd_handler.write_binary.assert_not_called()
    ctx.display.clear.assert_called()


def test_save_file_empty_filename_retry(m5stickv, mocker, mock_sd_handler):
    """User enters empty filename, system continues, then cancels"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV
    from krux.pages.file_operations import SaveFile

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Accept save prompt
        # Delete all 4 characters of default name
        *([BUTTON_PAGE_PREV] * 3),
        BUTTON_ENTER,  # Move to Delete key
        *([BUTTON_ENTER] * 4),  # Delete all 4 characters
        *([BUTTON_PAGE_PREV] * 1),
        BUTTON_ENTER,  # Move to Go and press
        # System rejects empty filename and shows keypad again
        *([BUTTON_PAGE_PREV] * 2),
        BUTTON_ENTER,  # Move to ESC and press
        BUTTON_ENTER,  # Press ENTER to cancel
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    save_file = SaveFile(ctx)
    result = save_file.save_file(b"test_data", "xpub", prompt=True)

    assert result == False
    mock_sd_handler.write_binary.assert_not_called()
    ctx.display.clear.assert_called()


def test_save_file_dots_filename_retry(m5stickv, mocker, mock_sd_handler):
    """User enters dots-only filename, system continues, then cancels"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV, BUTTON_PAGE
    from krux.pages.file_operations import SaveFile

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Accept save prompt
        *([BUTTON_PAGE_PREV] * 4),
        BUTTON_ENTER,  # Move to ABC and press
        *([BUTTON_PAGE_PREV] * 4),
        BUTTON_ENTER,  # Move to abc and press
        # Delete default text
        *([BUTTON_PAGE_PREV] * 3),
        BUTTON_ENTER,  # Move to Delete
        *([BUTTON_ENTER] * 4),  # Delete all 4 characters of "xpub"
        *([BUTTON_PAGE_PREV] * 6),
        BUTTON_ENTER,  # Move to '.' and type
        *([BUTTON_ENTER] * 2),  # Type '.' two more times
        *([BUTTON_PAGE] * 8),
        BUTTON_ENTER,  # Move to Go and press
        # System rejects and returns to original text
        *([BUTTON_PAGE_PREV] * 2),
        BUTTON_ENTER,  # Move to ESC and press
        BUTTON_ENTER,  # Press ENTER to cancel
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    save_file = SaveFile(ctx)
    result = save_file.save_file(b"test_data", "xpub", prompt=True)

    assert result == False
    mock_sd_handler.write_binary.assert_not_called()
    ctx.display.clear.assert_called()


def test_save_file_decline_overwrite(m5stickv, mocker, mock_sd_handler):
    """File exists, user declines overwrite - 100% real test"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV
    from krux.pages.file_operations import SaveFile

    mocker.patch(
        "krux.pages.file_operations.SDHandler.file_exists", side_effect=[False, True]
    )
    # The second save finds the file, so the card lists it
    mocker.patch("krux.pages.file_operations.os.listdir", return_value=["xpub"])

    # First save
    BTN_SEQUENCE_SAVE = [
        BUTTON_ENTER,  # Accept save prompt
        BUTTON_PAGE_PREV,
        BUTTON_ENTER,  # Move to Go and press
    ]

    # Second save
    BTN_SEQUENCE_DECLINE = [
        BUTTON_ENTER,  # Accept save prompt
        BUTTON_PAGE_PREV,
        BUTTON_ENTER,  # Move to Go and press
        # File exists prompt - decline overwrite
        BUTTON_PAGE,
        BUTTON_ENTER,  # Move down and press
        # Keypad shown again
        *([BUTTON_PAGE_PREV] * 2),
        BUTTON_ENTER,  # Move to ESC and press
        BUTTON_ENTER,  # Press ENTER to cancel
    ]

    ctx1 = create_ctx(mocker, BTN_SEQUENCE_SAVE)
    save_file1 = SaveFile(ctx1)
    result1 = save_file1.save_file(b"test_data", "xpub", prompt=True)
    assert result1 == True

    ctx2 = create_ctx(mocker, BTN_SEQUENCE_DECLINE)
    save_file2 = SaveFile(ctx2)
    result2 = save_file2.save_file(b"test_data", "xpub", prompt=True)
    assert result2 == False
    ctx2.display.draw_centered_text.assert_any_call("Filename xpub exists on SD card.")
    assert ctx2.input.wait_for_button.call_count == len(BTN_SEQUENCE_DECLINE)
    # Only the first save wrote
    mock_sd_handler.__enter__.return_value.write_binary.assert_called_once()


@pytest.mark.parametrize(
    "filename, allowed",
    [
        ("settings.json", False),
        ("seeds.json", False),
        ("SETTINGS.JSON", False),  # FAT ignores case
        ("Seeds.Json", False),
        ("settings.json.", False),  # FAT drops trailing dots and spaces
        ("settings.json ", False),
        ("/settings.json", False),  # still the card's root
        ("./seeds.json", False),
        ("docs/../settings.json", False),
        ("..\\settings.json", False),
        ("settings.json\x00.txt", False),  # FAT ends the name at a control char
        ("settings.json\x1f", False),
        ("notes\nmore", False),
        ("docs/settings.json", True),  # a file in a folder is not read
        (" settings.json", True),  # FAT keeps leading spaces
        ("my_settings.json", True),
        ("settings.json.txt", True),
        ("seeds", True),
        ("xpub", True),
    ],
)
def test_is_allowed_filename(filename, allowed):
    """Names FAT would store as settings.json or seeds.json in the root, or
    cut short at a control character, are refused"""
    from krux.pages.file_operations import is_allowed_filename

    assert is_allowed_filename(filename) == allowed


DATUM = '{"settings": {"security": {"boot_flash_hash": false}}}'


def save_datum_as(mocker, title, btn_sequence):
    """Saves a Datum Tool text to SD, accepting its title as the file name"""
    from krux.pages.datum_tool import DatumTool

    ctx = create_ctx(mocker, btn_sequence)
    page = DatumTool(ctx)
    page.contents = DATUM
    page.title = title  # after a KEF decryption, the envelope's label
    page.save_sd()
    assert ctx.input.wait_for_button.call_count == len(btn_sequence)
    return ctx


@pytest.mark.parametrize(
    "title", ["settings.json", "SEEDS.JSON", "./settings.json.", "settings.json\x01x"]
)
def test_datum_tool_save_refuses_reserved_name(
    mocker, m5stickv, mock_sd_handler, title
):
    """A Datum Tool title cannot save over settings.json or seeds.json, even
    when the card has no such file"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    file_exists = mocker.patch(
        "krux.pages.file_operations.SDHandler.file_exists", return_value=False
    )
    save_datum_as(
        mocker,
        title,
        [
            BUTTON_PAGE_PREV,
            BUTTON_ENTER,  # Move to Go and accept the suggested name
            # Name refused, keypad shown again
            *([BUTTON_PAGE_PREV] * 2),
            BUTTON_ENTER,  # Move to ESC and press
            BUTTON_ENTER,  # Press ENTER to cancel
        ],
    )

    file_exists.assert_not_called()
    writer = mock_sd_handler.__enter__.return_value
    writer.write.assert_not_called()
    writer.write_binary.assert_not_called()


def test_datum_tool_save_writes_allowed_name(mocker, m5stickv, mock_sd_handler):
    """An ordinary title is saved under that name"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    mocker.patch("krux.pages.file_operations.SDHandler.file_exists", return_value=False)
    save_datum_as(
        mocker,
        "notes",
        [
            BUTTON_PAGE_PREV,
            BUTTON_ENTER,  # Move to Go and accept the suggested name
        ],
    )

    writer = mock_sd_handler.__enter__.return_value
    writer.write.assert_called_once_with("notes", DATUM)


@pytest.mark.parametrize(
    "title", ["SETTIN~1.JSO", "./SETTIN~1.JSO", "docs/../SEEDS~1.JSO"]
)
def test_datum_tool_save_refuses_short_name(mocker, m5stickv, mock_sd_handler, title):
    """An existing file reached by a short 8.3 name, which is not listed,
    is not offered for overwrite"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV
    from krux.pages import Page

    mocker.patch("krux.pages.file_operations.SDHandler.file_exists", return_value=True)
    mocker.patch(
        "krux.pages.file_operations.os.listdir",
        return_value=["settings.json", "seeds.json"],
    )
    prompt = mocker.spy(Page, "prompt")
    save_datum_as(
        mocker,
        title,
        [
            BUTTON_PAGE_PREV,
            BUTTON_ENTER,  # Move to Go and accept the suggested name
            # Name refused before any Overwrite? prompt, keypad shown again
            *([BUTTON_PAGE_PREV] * 2),
            BUTTON_ENTER,  # Move to ESC and press
            BUTTON_ENTER,  # Press ENTER to cancel
        ],
    )

    # Refused before the Overwrite? prompt; the only prompt is the ESC one
    assert [call.args[1] for call in prompt.call_args_list] == ["Are you sure?"]

    writer = mock_sd_handler.__enter__.return_value
    writer.write.assert_not_called()
    writer.write_binary.assert_not_called()


def test_datum_tool_save_overwrites_listed_name(mocker, m5stickv, mock_sd_handler):
    """An existing file named as listed, in any case, can still be replaced"""
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    mocker.patch("krux.pages.file_operations.SDHandler.PATH_STR", "/sd/%s")
    file_exists = mocker.patch(
        "krux.pages.file_operations.SDHandler.file_exists", return_value=True
    )
    listdir = mocker.patch(
        "krux.pages.file_operations.os.listdir", return_value=["Notes"]
    )
    save_datum_as(
        mocker,
        "NOTES",
        [
            BUTTON_PAGE_PREV,
            BUTTON_ENTER,  # Move to Go and accept the suggested name
            BUTTON_ENTER,  # Accept Overwrite?
        ],
    )

    file_exists.assert_called_once_with("/sd/NOTES")
    listdir.assert_called_once_with("/sd/.")
    writer = mock_sd_handler.__enter__.return_value
    writer.write.assert_called_once_with("NOTES", DATUM)


def test_is_listed_filename_unreadable_folder(mocker):
    """A folder that cannot be listed allows no overwrite"""
    from krux.pages.file_operations import is_listed_filename

    mocker.patch("krux.pages.file_operations.os.listdir", side_effect=OSError)
    assert is_listed_filename("notes") is False


def test_is_listed_filename_in_folder(mocker):
    """Names in a folder are not checked against a listing"""
    from krux.pages.file_operations import is_listed_filename

    listdir = mocker.patch("krux.pages.file_operations.os.listdir")
    assert is_listed_filename("docs/NOTES~1.TXT") is True
    listdir.assert_not_called()


def test_is_listed_filename_ignores_trailing_dots_on_card(mocker):
    """A listed name is compared as stored: FAT trims trailing dots and
    spaces from the requested name only, so "SETTIN~1.JSO." on the card
    does not vouch for the short name of settings.json"""
    from krux.pages.file_operations import is_listed_filename

    mocker.patch(
        "krux.pages.file_operations.os.listdir",
        return_value=["settings.json", "SETTIN~1.JSO.", "SEEDS~1.JSO "],
    )
    assert is_listed_filename("SETTIN~1.JSO") is False
    assert is_listed_filename("seeds~1.jso") is False
