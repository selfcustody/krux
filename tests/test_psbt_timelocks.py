"""Timelocks of a transaction have to be shown before signing it"""

import pytest

MNEMONIC = "abandon " * 11 + "about"
RBF = 0xFFFFFFFD
FINAL = 0xFFFFFFFF
TIME = 1 << 22
DISABLED = 1 << 31


def build_psbt(locktime, sequences, tx_version=2, psbt_version=None):
    """Returns a single-sig PSBT that differs only in its timelocks"""
    from embit import bip32, bip39, script
    from embit.networks import NETWORKS
    from embit.psbt import PSBT, DerivationPath
    from embit.transaction import Transaction, TransactionInput, TransactionOutput

    root = bip32.HDKey.from_seed(
        bip39.mnemonic_to_seed(MNEMONIC), version=NETWORKS["test"]["xprv"]
    )
    path = bip32.parse_path("m/84h/1h/0h/0/0")
    pubkey = root.derive(path).to_public()
    prev_tx = Transaction(
        2,
        [TransactionInput(b"\x11" * 32, 0)],
        [TransactionOutput(1000000, script.p2wpkh(pubkey)) for _ in sequences],
    )
    tx = Transaction(
        tx_version,
        [
            TransactionInput(prev_tx.txid(), i, sequence=seq)
            for i, seq in enumerate(sequences)
        ],
        [TransactionOutput(900000, script.p2wpkh(root.derive("m/84h/1h/9h/0/0")))],
        locktime,
    )
    psbt = PSBT(tx)
    for i, inp in enumerate(psbt.inputs):
        inp.witness_utxo = prev_tx.vout[i]
        inp.non_witness_utxo = prev_tx
        inp.bip32_derivations[pubkey.key] = DerivationPath(root.my_fingerprint, path)
    if psbt_version == 2:
        psbt.version = 2
        psbt.locktime = locktime
    return psbt.serialize()


def summary(psbt_data):
    """Returns the first review screen of a PSBT"""
    from embit.networks import NETWORKS
    from krux.key import Key, TYPE_SINGLESIG
    from krux.psbt import PSBTSigner
    from krux.qr import FORMAT_NONE
    from krux.wallet import Wallet

    wallet = Wallet(Key(MNEMONIC, TYPE_SINGLESIG, NETWORKS["test"]))
    outputs, _ = PSBTSigner(wallet, psbt_data, FORMAT_NONE).outputs()
    return outputs[0]


@pytest.mark.parametrize(
    "locktime, sequences, tx_version, expected",
    [
        # Absolute locks, below and from the height / timestamp threshold
        (930000, [RBF], 2, "Locked until: Block 930000"),
        (499999999, [RBF], 2, "Locked until: Block 499999999"),
        (500000000, [RBF], 2, "Locked until: 1985-11-05"),
        (0xFFFFFFFF, [RBF], 2, "Locked until: 2106-02-07"),
        # Enforced for version 1 too, and if a single input is not final
        (930000, [RBF], 1, "Locked until: Block 930000"),
        (930000, [FINAL, RBF], 2, "Locked until: Block 930000"),
        # Relative locks: the longest one of each kind
        (0, [144], 2, "Relative lock: 144 blocks"),
        (0, [10, 65535, 144], 2, "Relative lock: 65535 blocks"),
        (0, [TIME | 1], 2, "Relative lock: 1 hours"),
        (0, [TIME | 65535], 2, "Relative lock: 389 days"),
        (
            0,
            [144, TIME | 65535],
            2,
            "Relative lock: 144 blocks\n\nRelative lock: 389 days",
        ),
        # Both at once
        (
            930000,
            [144],
            2,
            "Locked until: Block 930000\n\nRelative lock: 144 blocks",
        ),
    ],
)
def test_active_timelocks_are_shown(
    m5stickv, locktime, sequences, tx_version, expected
):
    text = summary(build_psbt(locktime, sequences, tx_version))
    assert text.endswith(" sat/vB\n\n" + expected)


@pytest.mark.parametrize(
    "locktime, sequences, tx_version",
    [
        (0, [RBF], 2),
        (0, [FINAL], 2),
        (0, [0], 2),
        # nLockTime is not enforced if all inputs are final
        (930000, [FINAL, FINAL], 2),
        # No relative locks before version 2, nor with the disable flag
        (0, [144], 1),
        (0, [DISABLED | 144], 2),
        # Bits without consensus meaning
        (0, [1 << 16], 2),
    ],
)
def test_inactive_timelocks_are_not_shown(m5stickv, locktime, sequences, tx_version):
    text = summary(build_psbt(locktime, sequences, tx_version))
    assert text.endswith(" sat/vB")


def test_psbt_v2_timelocks_are_shown(m5stickv):
    text = summary(build_psbt(930000, [144], psbt_version=2))
    assert text.endswith("Locked until: Block 930000\n\nRelative lock: 144 blocks")


@pytest.mark.parametrize(
    "field, locktime, expected",
    [
        ("required_height_locktime", 930000, "Locked until: Block 930000"),
        ("required_time_locktime", 0xFFFFFFFF, "Locked until: 2106-02-07"),
    ],
)
def test_psbt_v2_input_locktimes_are_shown(m5stickv, field, locktime, expected):
    """Locktimes required by an input take precedence over the fallback one"""
    from embit.psbt import PSBT

    psbt = PSBT.parse(build_psbt(800000, [RBF, RBF], psbt_version=2))
    setattr(psbt.inputs[1], field, locktime)
    text = summary(psbt.serialize())
    assert text.endswith(" sat/vB\n\n" + expected)


@pytest.mark.parametrize(
    "locale",
    [
        "en-US",
        "de-DE",
        "es-MX",
        "fr-FR",
        "it-IT",
        "ja-JP",
        "ko-KR",
        "nl-NL",
        "pt-BR",
        "ru-RU",
        "tr-TR",
        "vi-VN",
        "zh-CN",
    ],
)
def test_timelocks_are_never_cropped(mocker, multiple_devices, locale):
    """Every section of the summary is drawn whole, on as many screens as needed"""
    import lcd
    from krux.display import Display, TOTAL_LINES
    from krux.krux_settings import Settings, locale_control, t
    from krux.pages.home_pages.home import Home
    from krux.settings import ELLIPSIS

    Settings().i18n.locale = locale
    locale_control.load_locale(locale)
    lcd.string_width_px = lambda text: len(text) * 8
    lcd.string_has_wide_glyph = lambda text: any(ord(c) >= 0x3000 for c in text)

    display = Display()
    ctx = mocker.MagicMock(display=display)
    text = summary(build_psbt(0xFFFFFFFF, [144, TIME | 65535]))
    assert t("Locked until:") in text
    if locale != "en-US":
        assert "Locked until:" not in text
    change = t("Self-transfer or Change (%d):") % 10 + " ₿ 0.00 001 000"
    text = text.replace("\n\n" + t("Fee:"), "\n\n" + change + "\n\n" + t("Fee:"))
    pages = Home(ctx)._summary_pages(text)

    assert "\n\n".join(pages) == text
    for page in pages:
        lines, end = display.to_lines_endpos(page)
        assert end == len(page)
        assert len(lines) <= TOTAL_LINES
        assert not any(ELLIPSIS in line for line in lines)
