from . import create_ctx


def mock_plate(mocker, rect, rotation=0):
    """Plate blob with a bounding rect and the angle of its long side"""
    plate = mocker.MagicMock()
    plate.rect.return_value = rect
    plate.rotation.return_value = rotation
    return plate


def roi_cell(scanner, roi):
    """Plate cell whose center is the closest to the center of roi"""
    roi_x, roi_y = roi[0] + roi[2] / 2, roi[1] + roi[3] / 2

    def distance(cell):
        x, y, w, h = scanner._cell_rect(*cell)
        return abs(x + w / 2 - roi_x) + abs(y + h / 2 - roi_y)

    return min(((col, row) for col in range(16) for row in range(12)), key=distance)


TEST_12_WORDS_NUMBERS = [1] * 11 + [4]
TEST_12_WORDS = (
    "abandon abandon abandon abandon abandon abandon "
    "abandon abandon abandon abandon abandon about"
)


def test_detect_plate(m5stickv, mocker):
    """Picks the brightest blob matching the 1248 plate aspect ratio"""
    import lcd
    from krux.pages.stack_1248_scanner import StackbitScanner

    PLATE_RECT = (10, 10, 157, 100)  # aspect ~1.57

    def mock_blob(rect):
        blob = mocker.MagicMock()
        blob.rect.return_value = rect
        return blob

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    img = mocker.MagicMock()
    img.width.return_value = 320
    img.height.return_value = 240
    img.get_histogram.return_value.get_threshold.return_value.value.return_value = 0x80
    img.find_blobs.return_value = [
        mock_blob((10, 10, 50, 0)),  # zero height
        mock_blob((10, 10, 100, 100)),  # square, wrong aspect
        mock_blob((200, 10, 157, 100)),  # out of image bounds
        mock_blob(PLATE_RECT),
    ]

    plate = scanner._detect_plate(img)

    assert plate.rect() == PLATE_RECT
    img.draw_rectangle.assert_called_once_with(PLATE_RECT, lcd.WHITE, thickness=2)


def test_detect_plate_not_found(m5stickv, mocker):
    """Returns None when no blob matches the plate aspect ratio"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    img = mocker.MagicMock()
    img.width.return_value = 320
    img.height.return_value = 240
    img.get_histogram.return_value.get_threshold.side_effect = Exception
    img.find_blobs.return_value = []

    assert scanner._detect_plate(img) is None
    img.draw_rectangle.assert_not_called()


def test_detect_punches(m5stickv, mocker):
    """Decodes 12 word numbers, telling punches from the digits engraved under them"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    PLATE = 0xC0
    DIGIT = 0x80  # Engraved digit, 0x40 darker than the plate
    PUNCH = 0x10
    # abandon (0001) x11 + about (0004): units digit on column 6 (left half)
    # and column 14 (right half), bit 1 on the upper row, bit 4 on the lower
    PUNCHED_CELLS = {(6, 2 * word) for word in range(6)}
    PUNCHED_CELLS |= {(14, 2 * word) for word in range(5)}
    PUNCHED_CELLS.add((14, 11))

    def mock_statistics(roi):
        stats = mocker.MagicMock()
        col, row = roi_cell(scanner, roi)
        stats.median.return_value = PLATE
        # Engraved index numbers on columns 0 and 8 are as dark as punches
        dark = (col, row) in PUNCHED_CELLS or col in (0, 8)
        stats.min.return_value = PUNCH if dark else DIGIT
        return stats

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    scanner._map_punches_region(mock_plate(mocker, (0, 0, 160, 120)))
    img = mocker.MagicMock()
    img.get_statistics.side_effect = mock_statistics

    assert scanner._detect_punches(img) == TEST_12_WORDS_NUMBERS
    assert img.draw_rectangle.call_count == len(PUNCHED_CELLS)


def test_detect_punches_blank_plate(m5stickv, mocker):
    """Small differences between cells of a blank plate are not punches"""
    from krux.pages.stack_1248_scanner import StackbitScanner, MIN_PUNCH_CONTRAST

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    scanner._map_punches_region(mock_plate(mocker, (0, 0, 160, 120)))
    img = mocker.MagicMock()
    stats = img.get_statistics.return_value
    stats.median.return_value = 0xC0
    # Half the cells slightly darker, but never MIN_PUNCH_CONTRAST darker
    stats.min.side_effect = [0xC0, 0xC0 - MIN_PUNCH_CONTRAST] * 1000

    assert scanner._detect_punches(img) == [0] * 12
    img.draw_rectangle.assert_not_called()


def test_split_level(m5stickv):
    """Finds the value between the low and the high group"""
    from krux.pages.stack_1248_scanner import split_level

    assert split_level([10, 12, 11, 80, 90, 85]) == 46
    assert split_level([5, 5, 5, 5, 200]) == 102.5
    # A single group: no value is above the level
    assert split_level([7, 7, 7]) == 7


def test_cell_rect(m5stickv, mocker):
    """Border cells are wider than inner cells, as on the plate template"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    scanner._map_punches_region(mock_plate(mocker, (10, 20, 1000, 1000)))

    assert scanner._cell_rect(0, 0) == (10, 20, 70, 95)
    assert scanner._cell_rect(15, 11) == (940, 925, 70, 95)
    # Inner cells
    assert scanner._cell_rect(1, 1)[2:] == (61, 81)
    # Central 60% of an inner cell
    assert scanner._eval_rect(1, 1) == (92, 131, 37, 49)


def test_eval_rect_border_margin(m5stickv, mocker):
    """Evaluated areas keep a margin from the plate's dark borders and corners"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    scanner._map_punches_region(mock_plate(mocker, (0, 0, 1000, 1000)))

    # Top row: central 60% of the cell would start at 19, kept 30 from the top
    assert scanner._eval_rect(1, 0) == (82, 30, 37, 46)
    # Bottom right corner: central 60% would end at 986 and 981, kept 20
    # from the side and 30 from the bottom
    assert scanner._eval_rect(15, 11) == (944, 924, 36, 46)


def test_cell_rect_rotated_plate(m5stickv, mocker):
    """The grid follows a rotated plate, measured inside its bounding box"""
    import math
    import pytest
    from krux.pages.stack_1248_scanner import StackbitScanner

    ANGLE = math.radians(10)
    PLATE_W, PLATE_H = 1000, 600
    BOX_W = PLATE_W * math.cos(ANGLE) + PLATE_H * math.sin(ANGLE)
    BOX_H = PLATE_W * math.sin(ANGLE) + PLATE_H * math.cos(ANGLE)
    RECT = (0, 0, BOX_W, BOX_H)

    def center(cell):
        x, y, w, h = scanner._cell_rect(*cell)
        return x + w / 2, y + h / 2

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    for rotation, right_side in ((ANGLE, "lower"), (math.pi - ANGLE, "higher")):
        scanner._map_punches_region(mock_plate(mocker, RECT, rotation))
        assert scanner.plate_size == pytest.approx((PLATE_W, PLATE_H))
        assert scanner._cell_rect(15, 0)[2:] == (70, 57)
        # Top row cells shift down (or up) along the plate's long side
        left_x, left_y = center((1, 0))
        right_x, right_y = center((15, 0))
        drop = (right_y - left_y) / (right_x - left_x)
        expected = math.tan(ANGLE) if right_side == "lower" else -math.tan(ANGLE)
        assert drop == pytest.approx(expected, abs=0.01)
        # And a column leans the other way along the plate's short side
        bottom_x, bottom_y = center((1, 11))
        lean = (bottom_x - left_x) / (bottom_y - left_y)
        assert lean == pytest.approx(-expected, abs=0.01)


def test_cell_darkness(m5stickv, mocker):
    """Compares the darkest spot of the cell's central part with the whole cell"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)
    scanner._map_punches_region(mock_plate(mocker, (0, 0, 1000, 1000)))
    img = mocker.MagicMock()
    stats = img.get_statistics.return_value
    stats.median.return_value = 0x60  # Shadowed cell
    stats.min.return_value = 0x20

    # Whole cell (70, 0, 61, 95) for the plate level, its central part for
    # the darkest spot
    assert scanner._cell_darkness(img, 1, 0) == (0x40, (82, 30, 37, 46))
    assert img.get_statistics.call_args_list == [
        mocker.call(roi=(70, 0, 61, 95)),
        mocker.call(roi=(82, 30, 37, 46)),
    ]


def test_vote(m5stickv, mocker):
    """Each word takes the value read in most of the recent frames"""
    from krux.pages.stack_1248_scanner import StackbitScanner, VOTE_FRAMES

    A = [1, 2, 3]
    B = [1, 9, 3]  # Second word flickers

    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)

    # A word needs the same value in most of VOTE_FRAMES frames, else it is 0
    assert scanner._vote(A) == [0, 0, 0]
    assert scanner._vote(B) == [0, 0, 0]
    assert scanner._vote(A) == [1, 0, 3]
    assert scanner._vote(A) == A
    # Flickering frames in the minority do not change the vote
    assert scanner._vote(B) == A
    # The oldest frame leaves the window, so B becomes the majority
    assert scanner._vote(B) == B
    assert len(scanner.recent_numbers) == VOTE_FRAMES
    # A frame without plate restarts the votes
    assert scanner._vote(None) is None
    assert scanner._vote(A) == [0, 0, 0]


def test_decode_word_invalid_punches(m5stickv, mocker):
    """Invalid punch combinations decode to 0"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    cases = [
        # (label, punched cells, expected number)
        ("Valid 2048", {(1, 1), (4, 1), (7, 1)}, 2048),
        ("Both thousands rows", {(1, 0), (1, 1)}, 0),
        ("Digit above 9", {(3, 0), (3, 1)}, 0),  # 2 + 8 = 10
    ]
    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)

    for i, (label, punched_cells, expected) in enumerate(cases):
        print("Case %d: %s" % (i, label))
        assert scanner._decode_word(punched_cells, 0, 0) == expected


def test_checksum_ok(m5stickv, mocker):
    """Checksum uses the 4 (12 words) or 8 (24 words) low bits of the last word"""
    from embit.wordlists.bip39 import WORDLIST
    from krux.pages.stack_1248_scanner import StackbitScanner

    # The last word of both mnemonics has its highest checksum bit set
    WORDS_1_11 = (
        "high culture ostrich wrist exist ignore interest hybrid exclude width more"
    )
    WORDS_13_24 = (
        "kiss sponsor pride echo bubble evoke always pizza swarm senior honey inform"
    )
    cases = [
        # (label, mnemonic, valid)
        ("12 words", WORDS_1_11 + " puppy", True),
        ("12 words, wrong checksum", WORDS_1_11 + " pupil", False),
        ("24 words", WORDS_1_11 + " purse " + WORDS_13_24, True),
    ]
    ctx = create_ctx(mocker, [])
    scanner = StackbitScanner(ctx)

    for i, (label, mnemonic, valid) in enumerate(cases):
        print("Case %d: %s" % (i, label))
        numbers = [WORDLIST.index(word) + 1 for word in mnemonic.split()]
        assert scanner._checksum_ok(numbers) == valid


def test_scanner_12w(multiple_devices, mocker):
    """Skips invalid readings and returns the mnemonic once it is stable"""
    from krux.pages.stack_1248_scanner import (
        StackbitScanner,
        STABLE_READINGS,
        VOTE_FRAMES,
    )
    from krux.input import BUTTON_ENTER

    BTN_SEQUENCE = [BUTTON_ENTER]  # Review scanned data message
    PLATE_RECT = (10, 10, 157, 100)
    NUMBERS_SEQUENCE = [
        [0] * 12,  # Out of range reading
        [1] * 11 + [5],  # Wrong checksum reading
    ] + [TEST_12_WORDS_NUMBERS] * (VOTE_FRAMES + STABLE_READINGS)

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    mocker.patch.object(ctx.input, "enter_event", new=lambda: False)
    mocker.patch.object(
        ctx.input, "touch_event", new=lambda validate_position=False: False
    )
    mocker.patch.object(ctx.input, "page_event", new=lambda: False)
    mocker.patch.object(ctx.input, "page_prev_event", new=lambda: False)
    scanner = StackbitScanner(ctx)
    mocker.patch.object(
        scanner, "_detect_plate", new=lambda img: mock_plate(mocker, PLATE_RECT)
    )
    scanner._detect_punches = mocker.MagicMock(side_effect=NUMBERS_SEQUENCE)

    words = scanner.scanner()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert " ".join(words) == TEST_12_WORDS


def test_scanner_12w_tolerates_flicker(m5stickv, mocker):
    """A reading flickering in a minority of frames is still accepted"""
    from embit.wordlists.bip39 import WORDLIST
    from krux.pages.stack_1248_scanner import StackbitScanner, STABLE_READINGS
    from krux.input import BUTTON_ENTER

    OTHER_12_WORDS = (
        "legal winner thank year wave sausage worth useful legal winner thank yellow"
    )
    OTHER_NUMBERS = [WORDLIST.index(word) + 1 for word in OTHER_12_WORDS.split()]
    PLATE_RECT = (10, 10, 157, 100)

    ctx = create_ctx(mocker, [BUTTON_ENTER])  # Review scanned data message
    mocker.patch.object(ctx.input, "enter_event", new=lambda: False)
    mocker.patch.object(
        ctx.input, "touch_event", new=lambda validate_position=False: False
    )
    mocker.patch.object(ctx.input, "page_event", new=lambda: False)
    mocker.patch.object(ctx.input, "page_prev_event", new=lambda: False)
    scanner = StackbitScanner(ctx)
    # Frames without a plate do not count as stable readings
    scanner._detect_plate = mocker.MagicMock(
        side_effect=[None] * STABLE_READINGS + [mock_plate(mocker, PLATE_RECT)] * 12
    )
    scanner._detect_punches = mocker.MagicMock(
        side_effect=[TEST_12_WORDS_NUMBERS, TEST_12_WORDS_NUMBERS, OTHER_NUMBERS] * 4
    )

    words = scanner.scanner()

    assert " ".join(words) == TEST_12_WORDS


def test_scanner_12w_needs_majority(m5stickv, mocker):
    """Two readings alternating frame by frame are never accepted"""
    from embit.wordlists.bip39 import WORDLIST
    from krux.pages.stack_1248_scanner import StackbitScanner

    OTHER_12_WORDS = (
        "legal winner thank year wave sausage worth useful legal winner thank yellow"
    )
    OTHER_NUMBERS = [WORDLIST.index(word) + 1 for word in OTHER_12_WORDS.split()]
    PLATE_RECT = (10, 10, 157, 100)
    FRAMES = 12

    ctx = create_ctx(mocker, [])
    mocker.patch.object(ctx.input, "enter_event", new=lambda: False)
    mocker.patch.object(
        ctx.input, "touch_event", new=lambda validate_position=False: False
    )
    # Leave the scanner on the last frame
    ctx.input.page_event = mocker.MagicMock(side_effect=[False] * (FRAMES - 1) + [True])
    mocker.patch.object(ctx.input, "page_prev_event", new=lambda: False)
    scanner = StackbitScanner(ctx)
    mocker.patch.object(
        scanner, "_detect_plate", new=lambda img: mock_plate(mocker, PLATE_RECT)
    )
    scanner._detect_punches = mocker.MagicMock(
        side_effect=[TEST_12_WORDS_NUMBERS, OTHER_NUMBERS] * (FRAMES // 2)
    )

    assert scanner.scanner() is None
    assert scanner._detect_punches.call_count == FRAMES


def test_scanner_12w_rejects_numbers_above_2048(m5stickv, mocker):
    """Digits can reach 2999, so a stable reading above 2048 is never accepted"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    # Passes the 12 words checksum, but 2049 is not a BIP39 word number
    NUMBERS = [1947, 736, 1152, 181, 543, 1704, 568, 1814, 1065, 638, 1690, 2049]
    PLATE_RECT = (10, 10, 157, 100)
    FRAMES = 12

    ctx = create_ctx(mocker, [])
    mocker.patch.object(ctx.input, "enter_event", new=lambda: False)
    mocker.patch.object(
        ctx.input, "touch_event", new=lambda validate_position=False: False
    )
    # Leave the scanner on the last frame
    ctx.input.page_event = mocker.MagicMock(side_effect=[False] * (FRAMES - 1) + [True])
    mocker.patch.object(ctx.input, "page_prev_event", new=lambda: False)
    scanner = StackbitScanner(ctx)
    assert scanner._checksum_ok(NUMBERS)
    mocker.patch.object(
        scanner, "_detect_plate", new=lambda img: mock_plate(mocker, PLATE_RECT)
    )
    scanner._detect_punches = mocker.MagicMock(return_value=NUMBERS)

    assert scanner.scanner() is None
    assert scanner._detect_punches.call_count == FRAMES


def test_scanner_24w(multiple_devices, mocker):
    """Captures the first face once stable, the second by the 24w checksum"""
    from krux.pages.stack_1248_scanner import (
        StackbitScanner,
        STABLE_READINGS,
        VOTE_FRAMES,
    )
    from krux.input import BUTTON_ENTER

    BTN_SEQUENCE = [BUTTON_ENTER]  # Review scanned data message
    PLATE_RECT = (10, 10, 157, 100)
    # Repeating the first face also passes the 24 words checksum
    WORDS_NUMBERS_1_12 = [1137, 701, 1799, 1234, 1831, 1015]
    WORDS_NUMBERS_1_12 += [1435, 1208, 1867, 628, 1905, 1026]
    WORDS_NUMBERS_13_24 = [1727, 217, 2033, 993, 1822, 695]
    WORDS_NUMBERS_13_24 += [1061, 818, 3, 1475, 1675, 128]
    # Frames to accept a face: votes reach a majority, then stay stable
    FACE_FRAMES = VOTE_FRAMES // 2 + STABLE_READINGS
    NUMBERS_SEQUENCE = (
        [WORDS_NUMBERS_1_12] * FACE_FRAMES
        # Plate not turned yet: the first face is ignored as second face
        + [WORDS_NUMBERS_1_12] * FACE_FRAMES
        + [WORDS_NUMBERS_13_24] * FACE_FRAMES
    )
    TEST_24_WORDS = (
        "mix fiscal this olive tooth learn rebuild notice true example unlock lens "
        "style brand wrap lab together fine loyal great able reunion spend avocado"
    )

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    mocker.patch.object(ctx.input, "enter_event", new=lambda: False)
    mocker.patch.object(
        ctx.input, "touch_event", new=lambda validate_position=False: False
    )
    mocker.patch.object(ctx.input, "page_event", new=lambda: False)
    mocker.patch.object(ctx.input, "page_prev_event", new=lambda: False)
    scanner = StackbitScanner(ctx)
    mocker.patch.object(
        scanner, "_detect_plate", new=lambda img: mock_plate(mocker, PLATE_RECT)
    )
    scanner._detect_punches = mocker.MagicMock(side_effect=NUMBERS_SEQUENCE)
    mocker.spy(scanner, "flash_text")

    words = scanner.scanner(w24=True)

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert " ".join(words) == TEST_24_WORDS
    assert scanner._detect_punches.call_count == len(NUMBERS_SEQUENCE)
    # A screen between faces asks for the second one, words 13-24
    scanner.flash_text.assert_called_once()


def test_scanner_canceled(m5stickv, mocker):
    """Returns None when the user presses a button to leave the scanner"""
    from krux.pages.stack_1248_scanner import StackbitScanner

    cases = [
        # (label, enter_event, page_event)
        ("Canceled with ENTER", True, False),
        ("Canceled with PAGE", False, True),
    ]

    for i, (label, enter_event, page_event) in enumerate(cases):
        print("Case %d: %s" % (i, label))
        ctx = create_ctx(mocker, [])
        mocker.patch.object(ctx.input, "enter_event", new=lambda e=enter_event: e)
        mocker.patch.object(
            ctx.input, "touch_event", new=lambda validate_position=False: False
        )
        mocker.patch.object(ctx.input, "page_event", new=lambda e=page_event: e)
        mocker.patch.object(ctx.input, "page_prev_event", new=lambda: False)
        scanner = StackbitScanner(ctx)
        mocker.patch.object(scanner, "_detect_plate", new=lambda img: None)

        assert scanner.scanner() is None


def test_load_key_from_1248_scan(m5stickv, mocker):
    """Scanned words are loaded, leaving the scanner returns to the menu"""
    from krux.pages.mnemonic_loader import MnemonicLoader
    from krux.pages import MENU_CONTINUE
    from krux.input import BUTTON_ENTER, BUTTON_PAGE

    TEST_WORDS = TEST_12_WORDS.split()
    cases = [
        # (label, btn_sequence, w24, scanned words, load calls)
        ("12 words scanned", [BUTTON_ENTER, BUTTON_ENTER], False, TEST_WORDS, 1),
        (
            "24 words scan left",
            [BUTTON_PAGE, BUTTON_ENTER, BUTTON_ENTER],
            True,
            None,
            0,
        ),
    ]

    for i, (label, btn_sequence, w24, scanned_words, load_calls) in enumerate(cases):
        print("Case %d: %s" % (i, label))
        ctx = create_ctx(mocker, btn_sequence)
        loader = MnemonicLoader(ctx)
        scanner_mock = mocker.patch(
            "krux.pages.stack_1248_scanner.StackbitScanner.scanner",
            return_value=scanned_words,
        )
        mocker.patch.object(loader, "_load_key_from_words", return_value=MENU_CONTINUE)
        mocker.spy(loader, "flash_error")

        result = loader.load_key_from_1248_scan()

        scanner_mock.assert_called_once_with(w24)
        assert loader._load_key_from_words.call_count == load_calls
        if load_calls:
            loader._load_key_from_words.assert_called_once_with(TEST_WORDS)
        loader.flash_error.assert_not_called()
        assert result == MENU_CONTINUE
        assert ctx.input.wait_for_button.call_count == len(btn_sequence)


def test_load_key_from_1248_scan_declined(m5stickv, mocker):
    """Declining the length choice or the intro returns without scanning"""
    from krux.pages.mnemonic_loader import MnemonicLoader
    from krux.pages import MENU_CONTINUE
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    cases = [
        # (label, btn_sequence)
        ("Declined length choice", [BUTTON_PAGE_PREV, BUTTON_ENTER]),
        ("Declined scan intro", [BUTTON_ENTER, BUTTON_PAGE]),
    ]

    for i, (label, btn_sequence) in enumerate(cases):
        print("Case %d: %s" % (i, label))
        ctx = create_ctx(mocker, btn_sequence)
        loader = MnemonicLoader(ctx)
        scanner_mock = mocker.patch(
            "krux.pages.stack_1248_scanner.StackbitScanner.scanner"
        )

        result = loader.load_key_from_1248_scan()

        scanner_mock.assert_not_called()
        assert result == MENU_CONTINUE
        assert ctx.input.wait_for_button.call_count == len(btn_sequence)
