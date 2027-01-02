import pytest
from tests.shared_mocks import MockPrinter
from tests.pages import create_ctx, assert_not_flashed, flashed
from tests.test_psbt import tdata as psbt_tdata


@pytest.fixture
def tdata(mocker):
    from collections import namedtuple

    from embit.networks import NETWORKS

    from krux.key import (
        P2PKH,
        P2SH,
        P2SH_P2WPKH,
        P2SH_P2WSH,
        P2WSH,
        P2TR,
        TYPE_MINISCRIPT,
        TYPE_MULTISIG,
        TYPE_SINGLESIG,
        Key,
        P2WPKH,
    )

    TEST_12_WORD_MNEMONIC = (
        "olympic term tissue route sense program under choose bean emerge velvet absurd"
    )
    TEST_24_WORD_MNEMONIC = "brush badge sing still venue panther kitchen please help panel bundle excess sign couch stove increase human once effort candy goat top tiny major"
    SIGNING_MNEMONIC = "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
    ACTION_MNEMONIC = "action action action action action action action action action action action action"

    TEST_XOR_24_WORD_MNEMONIC_1 = "romance wink lottery autumn shop bring dawn tongue range crater truth ability miss spice fitness easy legal release recall obey exchange recycle dragon room"
    TEST_XOR_24_WORD_MNEMONIC_2 = "lion misery divide hurry latin fluid camp advance illegal lab pyramid unaware eager fringe sick camera series noodle toy crowd jeans select depth lounge"
    TEST_XOR_24_WORD_MNEMONIC_INTERMEDIARY_RESULT = "defy island room gas rookie easily blame travel school excess egg unable since milk mother grace rocket case fence photo decorate idle junior cross"
    TEST_XOR_24_WORD_MNEMONIC_3 = "vault nominee cradle silk own frown throw leg cactus recall talent worry gadget surface shy planet purpose coffee drip few seven term squeeze educate"
    TEST_XOR_24_WORD_MNEMONIC_RESULT = "silent toe meat possible chair blossom wait occur this worth option bag nurse find fish scene bench asthma bike wage world quit primary indoor"

    TEST_XOR_12_WORD_MNEMONIC_1 = (
        "romance wink lottery autumn shop bring dawn tongue range crater truth ability"
    )
    TEST_XOR_12_WORD_MNEMONIC_2 = (
        "boat unfair shell violin tree robust open ride visual forest vintage approve"
    )
    TEST_XOR_12_WORD_MNEMONIC_INTERMEDIARY_RESULT = (
        "person bitter door winner candy polar proud fringe early have bulb apple"
    )
    TEST_XOR_12_WORD_MNEMONIC_3 = (
        "lion misery divide hurry latin fluid camp advance illegal lab pyramid unhappy"
    )
    TEST_XOR_12_WORD_MNEMONIC_RESULT = (
        "cannon opinion leader nephew found yard metal galaxy crouch between real trade"
    )

    SINGLESIG_12_WORD_KEY = Key(TEST_12_WORD_MNEMONIC, TYPE_SINGLESIG, NETWORKS["main"])
    SINGLESIG_24_WORD_KEY = Key(TEST_24_WORD_MNEMONIC, TYPE_SINGLESIG, NETWORKS["main"])
    MULTISIG_12_WORD_KEY = Key(
        TEST_12_WORD_MNEMONIC, TYPE_MULTISIG, NETWORKS["main"], "", 0, P2WSH
    )
    SINGLESIG_SIGNING_KEY = Key(SIGNING_MNEMONIC, TYPE_SINGLESIG, NETWORKS["main"])
    MULTISIG_SIGNING_KEY = Key(
        SIGNING_MNEMONIC, TYPE_MULTISIG, NETWORKS["main"], "", 0, P2WSH
    )
    SINGLESIG_ACTION_KEY = Key(ACTION_MNEMONIC, TYPE_SINGLESIG, NETWORKS["main"])
    SINGLESIG_ACTION_KEY_TEST = Key(
        ACTION_MNEMONIC, TYPE_SINGLESIG, NETWORKS["test"], script_type=P2TR
    )
    SINGLESIG_ACTION_KEY_TEST_P2WPKH = Key(
        ACTION_MNEMONIC, TYPE_SINGLESIG, NETWORKS["test"], script_type=P2WPKH
    )
    LEGACY1_KEY = Key(
        TEST_12_WORD_MNEMONIC,
        TYPE_SINGLESIG,
        NETWORKS["main"],
        account_index=1,
        script_type=P2PKH,
    )
    LEGACY1_MULTISIG_KEY = Key(
        TEST_12_WORD_MNEMONIC,
        TYPE_MULTISIG,
        NETWORKS["main"],
        account_index=None,
        script_type=P2SH,
    )
    NESTEDSW1_KEY = Key(
        TEST_12_WORD_MNEMONIC,
        TYPE_SINGLESIG,
        NETWORKS["main"],
        account_index=1,
        script_type=P2SH_P2WPKH,
    )
    NESTEDSW1_MULTISIG_KEY = Key(
        TEST_12_WORD_MNEMONIC,
        TYPE_MULTISIG,
        NETWORKS["main"],
        account_index=1,
        script_type=P2SH_P2WSH,
    )

    NATIVESW1_KEY = Key(
        TEST_12_WORD_MNEMONIC,
        TYPE_SINGLESIG,
        NETWORKS["main"],
        account_index=1,
    )

    TAPROOT1_KEY = Key(
        TEST_12_WORD_MNEMONIC,
        TYPE_SINGLESIG,
        NETWORKS["main"],
        account_index=1,
        script_type=P2TR,
    )

    MINISCRIPT_NATIVESW1_KEY = Key(
        TEST_12_WORD_MNEMONIC, TYPE_MINISCRIPT, NETWORKS["main"]
    )

    MINISCRIPT_TAPROOT1_KEY = Key(
        TEST_12_WORD_MNEMONIC, TYPE_MINISCRIPT, NETWORKS["main"], script_type=P2TR
    )

    VAGUE_LEGACY1_XPUB = "xpub6C1dUaopHgps6X75i61KaJEDm4qkFeqjhm4by1ebvpgAsKDaEhGLgNX88bvuWPm4rSVe7GsYvQLDAXXLnxNsAbd3VwRihgM3q1kEkixBAbE"
    VAGUE_NESTEDSW1_YPUB = "ypub6XQGbwTMQ46bb391kD2QM9APJ9JC8JhxF1J4qAULysM82Knmnp8YEZ6YbTvEUJPWhcdv6xWtwFzM6mvgFFXGWpq7WPsq1LZcsHo9R97uuE4"
    VAGUE_NATIVESW1_ZPUB = "zpub6s3t4jJ6fCirkdeAcGCSWpUCjEoWdSjwr5Nja522s2puPB8riPi8MdVJrDrZ9G8FSUNRBoxebGNuMa9nXrUAUQGAFNTKdm6pWskYrMahu1i"

    SPECTER_SINGLESIG_WALLET_DATA = '{"label": "Specter Singlesig Wallet", "blockheight": 0, "descriptor": "wpkh([55f8fc5d/84h/0h/0h]xpub6DPMTPxGMqdtzMwpqT1dDQaVdyaEppEm2qYSaJ7ANsuES7HkNzrXJst1Ed8D7NAnijUdgSDUFgph1oj5LKKAD5gyxWNhNP2AuDqaKYqzphA)#sfewjq8q"}'
    SPECTER_MULTISIG_WALLET_DATA = '{"label": "Specter Multisig Wallet", "blockheight": 0, "descriptor": "wsh(sortedmulti(2,[55f8fc5d/48h/0h/0h/2h]xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy/<0;1>/*,[3e15470d/48h/0h/0h/2h]xpub6F2P6Pz5KLPgCc6pTBd2xxCunaSYWc8CdkL28W5z15pJrN3aCYY7mCUAkCMtqrgT2wdhAGgRnJxAkCCUpGKoXKxQ57yffEGmPwtYA3DEXwu/<0;1>/*,[d3a80c8b/48h/0h/0h/2h]xpub6FKYY6y3oVi7ihSCszFKRSeZj5SzrfSsUFXhKqjMV4iigrLhxwMX3mrjioNyLTZ5iD3u4wU9S3tyzpJGxhd5geaXoQ68jGz2M6dfh2zJrUv/<0;1>/*))#r0s4du34", "devices": [{"type": "other", "label": "Key1"}, {"type": "other", "label": "Key2"}, {"type": "other", "label": "Key3"}]}'
    SPECTER_MINISCRIPT_SINGLE_INHERITANCE_WALLET_DATA = '{"label": "Specter Miniscript Singles Inheritance Wallet 144 blocks", "blockheight": 0, "descriptor": "wsh(or_d(pk([55f8fc5d/48h/0h/0h/2h]xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy/<0;1>/*),and_v(v:pkh([73c5da0a/48h/0h/0h/2h]xpub6DkFAXWQ2dHxq2vatrt9qyA3bXYU4ToWQwCHbf5XB2mSTexcHZCeKS1VZYcPoBd5X8yVcbXFHJR9R8UCVpt82VX1VhR28mCyxUFL4r6KFrf/<0;1>/*),older(144))))#7zusggcg"}'
    SPECTER_MINISCRIPT_EXPANDING_MULTISIG_WALLET_DATA = '{"label": "Specter Miniscript Expanding Multisig Wallet 144 blocks", "blockheight": 0, "descriptor": "wsh(or_d(multi(2,[55f8fc5d/48h/0h/0h/2h]xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy/<0;1>/*,[3e15470d/48h/0h/0h/2h]xpub6F2P6Pz5KLPgCc6pTBd2xxCunaSYWc8CdkL28W5z15pJrN3aCYY7mCUAkCMtqrgT2wdhAGgRnJxAkCCUpGKoXKxQ57yffEGmPwtYA3DEXwu/<0;1>/*),and_v(v:thresh(2,pkh([55f8fc5d/48h/0h/0h/2h]xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy/<2;3>/*),a:pkh([3e15470d/48h/0h/0h/2h]xpub6F2P6Pz5KLPgCc6pTBd2xxCunaSYWc8CdkL28W5z15pJrN3aCYY7mCUAkCMtqrgT2wdhAGgRnJxAkCCUpGKoXKxQ57yffEGmPwtYA3DEXwu/<2;3>/*),a:pkh([d3a80c8b/48h/0h/0h/2h]xpub6FKYY6y3oVi7ihSCszFKRSeZj5SzrfSsUFXhKqjMV4iigrLhxwMX3mrjioNyLTZ5iD3u4wU9S3tyzpJGxhd5geaXoQ68jGz2M6dfh2zJrUv/<0;1>/*)),older(144))))#3u2lfd8m", "devices": [{"type": "other", "label": "Key1"}, {"type": "other", "label": "Key2"}, {"type": "other", "label": "Key3"}]}'
    SPECTER_MINISCRIPT_3_KEY_JOINT_CUSTODY_WALLET_DATA = '{"label": "Specter Miniscript 3 Key Joint Custody Wallet", "blockheight": 0, "descriptor": "wsh(andor(multi(2,[55f8fc5d/48h/0h/0h/379h]xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy/<0;1>/*,[3e15470d/48h/0h/0h/379h]xpub6F2P6Pz5KLPgCc6pTBd2xxCunaSYWc8CdkL28W5z15pJrN3aCYY7mCUAkCMtqrgT2wdhAGgRnJxAkCCUpGKoXKxQ57yffEGmPwtYA3DEXwu/<0;1>/*,[d3a80c8b/48h/0h/0h/379h]xpub6FKYY6y3oVi7ihSCszFKRSeZj5SzrfSsUFXhKqjMV4iigrLhxwMX3mrjioNyLTZ5iD3u4wU9S3tyzpJGxhd5geaXoQ68jGz2M6dfh2zJrUv/<0;1>/*),or_i(and_v(v:pkh([d3a80c8b/48h/0h/0h/380h]xpub6FKYY6y3oVi7ihSCszFKRSeZj5SzrfSsUFXhKqjMV4iigrLhxwMX3mrjioNyLTZ5iD3u4wU9S3tyzpJGxhd5geaXoQ68jGz2M6dfh2zJrUv/<0;1>/*),after(288)),thresh(2,pk([55f8fc5d/48h/0h/0h/2h]xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy/<0;1>/*),s:pk([3e15470d/48h/0h/0h/2h]xpub6F2P6Pz5KLPgCc6pTBd2xxCunaSYWc8CdkL28W5z15pJrN3aCYY7mCUAkCMtqrgT2wdhAGgRnJxAkCCUpGKoXKxQ57yffEGmPwtYA3DEXwu/<0;1>/*),s:pk([d3a80c8b/48h/0h/0h/2h]xpub6FKYY6y3oVi7ihSCszFKRSeZj5SzrfSsUFXhKqjMV4iigrLhxwMX3mrjioNyLTZ5iD3u4wU9S3tyzpJGxhd5geaXoQ68jGz2M6dfh2zJrUv/<0;1>/*),snl:after(144))),and_v(v:thresh(2,pkh([55f8fc5d/48h/0h/0h/758h]xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy/<0;1>/*),a:pkh([3e15470d/48h/0h/0h/758h]xpub6F2P6Pz5KLPgCc6pTBd2xxCunaSYWc8CdkL28W5z15pJrN3aCYY7mCUAkCMtqrgT2wdhAGgRnJxAkCCUpGKoXKxQ57yffEGmPwtYA3DEXwu/<0;1>/*),a:pkh([d3a80c8b/48h/0h/0h/758h]xpub6FKYY6y3oVi7ihSCszFKRSeZj5SzrfSsUFXhKqjMV4iigrLhxwMX3mrjioNyLTZ5iD3u4wU9S3tyzpJGxhd5geaXoQ68jGz2M6dfh2zJrUv/<0;1>/*)),after(432))))", "devices": [{"type": "other", "label": "PK1"}, {"type": "other", "label": "PK2"}, {"type": "other", "label": "PK3"}, {"type": "other", "label": "PAK1"}, {"type": "other", "label": "PAK2"}, {"type": "other", "label": "PAK3"}, {"type": "other", "label": "SAK"}, {"type": "other", "label": "RK1"}, {"type": "other", "label": "RK2"}, {"type": "other", "label": "RK3"}]}'

    P2WPKH_PSBT = b'psbt\xff\x01\x00q\x02\x00\x00\x00\x01\xcf<X\xc3)\x82\xae P\x88\xd9\xbdI\xeb\x9b\x02\xac\xdfM=\xaev\xa5\x16\xc6\xb3\x06\xb1]\xe3\xa1N\x00\x00\x00\x00\x00\xfd\xff\xff\xff\x02|?]\x05\x00\x00\x00\x00\x16\x00\x14/4\xaa\x1c\xf0\nS\xb0U\xa2\x91\xa0:}E\xf0\xa6\x98\x8bR\x80\x96\x98\x00\x00\x00\x00\x00\x16\x00\x14\xe6j\xfe\xff\xc3\x83\x8eq\xf0\xa2{\x07\xe3\xb0\x0e\xdej\xe8\xe1`\x00\x00\x00\x00\x00\x01\x01\x1f\x00\xe1\xf5\x05\x00\x00\x00\x00\x16\x00\x14\xd0\xc4\xa3\xef\t\xe9\x97\xb6\xe9\x9e9~Q\x8f\xe3\xe4\x1a\x11\x8c\xa1"\x06\x02\xe7\xab%7\xb5\xd4\x9e\x97\x03\t\xaa\xe0n\x9eI\xf3l\xe1\xc9\xfe\xbb\xd4N\xc8\xe0\xd1\xcc\xa0\xb4\xf9\xc3\x19\x18s\xc5\xda\nT\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00"\x02\x03]I\xec\xcdT\xd0\t\x9eCgbw\xc7\xa6\xd4b]a\x1d\xa8\x8a]\xf4\x9b\xf9Qzw\x91\xa7w\xa5\x18s\xc5\xda\nT\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    SIGNED_P2WPKH_PSBT = b'psbt\xff\x01\x00q\x02\x00\x00\x00\x01\xcf<X\xc3)\x82\xae P\x88\xd9\xbdI\xeb\x9b\x02\xac\xdfM=\xaev\xa5\x16\xc6\xb3\x06\xb1]\xe3\xa1N\x00\x00\x00\x00\x00\xfd\xff\xff\xff\x02|?]\x05\x00\x00\x00\x00\x16\x00\x14/4\xaa\x1c\xf0\nS\xb0U\xa2\x91\xa0:}E\xf0\xa6\x98\x8bR\x80\x96\x98\x00\x00\x00\x00\x00\x16\x00\x14\xe6j\xfe\xff\xc3\x83\x8eq\xf0\xa2{\x07\xe3\xb0\x0e\xdej\xe8\xe1`\x00\x00\x00\x00\x00\x01\x01\x1f\x00\xe1\xf5\x05\x00\x00\x00\x00\x16\x00\x14\xd0\xc4\xa3\xef\t\xe9\x97\xb6\xe9\x9e9~Q\x8f\xe3\xe4\x1a\x11\x8c\xa1"\x02\x02\xe7\xab%7\xb5\xd4\x9e\x97\x03\t\xaa\xe0n\x9eI\xf3l\xe1\xc9\xfe\xbb\xd4N\xc8\xe0\xd1\xcc\xa0\xb4\xf9\xc3\x19G0D\x02 >e\xff;L\xd4\x7f\x12\x1f\xa7\xc9\x82(F\x18\xdb\x801G\xb0V\xd3\x93\x94\xd4\xecB\x0e\xfd\xfck\xa1\x02 l\xbd\xd8\x8a\xc5\x18l?.\xfd$%1\xedy\x17uvQ\xac&#t\xf3\xd3\x1d\x85\xd6\x16\xcdj\x81\x01\x00\x00\x00'
    SIGNED_P2WPKH_PSBT_SD = b'psbt\xff\x01\x00q\x02\x00\x00\x00\x01\xcf<X\xc3)\x82\xae P\x88\xd9\xbdI\xeb\x9b\x02\xac\xdfM=\xaev\xa5\x16\xc6\xb3\x06\xb1]\xe3\xa1N\x00\x00\x00\x00\x00\xfd\xff\xff\xff\x02|?]\x05\x00\x00\x00\x00\x16\x00\x14/4\xaa\x1c\xf0\nS\xb0U\xa2\x91\xa0:}E\xf0\xa6\x98\x8bR\x80\x96\x98\x00\x00\x00\x00\x00\x16\x00\x14\xe6j\xfe\xff\xc3\x83\x8eq\xf0\xa2{\x07\xe3\xb0\x0e\xdej\xe8\xe1`\x00\x00\x00\x00\x00\x01\x01\x1f\x00\xe1\xf5\x05\x00\x00\x00\x00\x16\x00\x14\xd0\xc4\xa3\xef\t\xe9\x97\xb6\xe9\x9e9~Q\x8f\xe3\xe4\x1a\x11\x8c\xa1"\x02\x02\xe7\xab%7\xb5\xd4\x9e\x97\x03\t\xaa\xe0n\x9eI\xf3l\xe1\xc9\xfe\xbb\xd4N\xc8\xe0\xd1\xcc\xa0\xb4\xf9\xc3\x19G0D\x02 >e\xff;L\xd4\x7f\x12\x1f\xa7\xc9\x82(F\x18\xdb\x801G\xb0V\xd3\x93\x94\xd4\xecB\x0e\xfd\xfck\xa1\x02 l\xbd\xd8\x8a\xc5\x18l?.\xfd$%1\xedy\x17uvQ\xac&#t\xf3\xd3\x1d\x85\xd6\x16\xcdj\x81\x01"\x06\x02\xe7\xab%7\xb5\xd4\x9e\x97\x03\t\xaa\xe0n\x9eI\xf3l\xe1\xc9\xfe\xbb\xd4N\xc8\xe0\xd1\xcc\xa0\xb4\xf9\xc3\x19\x18s\xc5\xda\nT\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00"\x02\x03]I\xec\xcdT\xd0\t\x9eCgbw\xc7\xa6\xd4b]a\x1d\xa8\x8a]\xf4\x9b\xf9Qzw\x91\xa7w\xa5\x18s\xc5\xda\nT\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    P2WPKH_PSBT_B64 = "cHNidP8BAHECAAAAAc88WMMpgq4gUIjZvUnrmwKs3009rnalFsazBrFd46FOAAAAAAD9////Anw/XQUAAAAAFgAULzSqHPAKU7BVopGgOn1F8KaYi1KAlpgAAAAAABYAFOZq/v/Dg45x8KJ7B+OwDt5q6OFgAAAAAAABAR8A4fUFAAAAABYAFNDEo+8J6Ze26Z45flGP4+QaEYyhIgYC56slN7XUnpcDCargbp5J82zhyf671E7I4NHMoLT5wxkYc8XaClQAAIABAACAAAAAgAAAAAAAAAAAACICA11J7M1U0AmeQ2did8em1GJdYR2oil30m/lReneRp3elGHPF2gpUAACAAQAAgAAAAIABAAAAAAAAAAAA"
    P2WPKH_PSBT_B64_ZEROES_FINGERPRINT = "cHNidP8BAHECAAAAAc88WMMpgq4gUIjZvUnrmwKs3009rnalFsazBrFd46FOAAAAAAD9////Anw/XQUAAAAAFgAULzSqHPAKU7BVopGgOn1F8KaYi1KAlpgAAAAAABYAFOZq/v/Dg45x8KJ7B+OwDt5q6OFgAAAAAAABAR8A4fUFAAAAABYAFNDEo+8J6Ze26Z45flGP4+QaEYyhIgYC56slN7XUnpcDCargbp5J82zhyf671E7I4NHMoLT5wxkYAAAAAFQAAIABAACAAAAAgAAAAAAAAAAAACICA11J7M1U0AmeQ2did8em1GJdYR2oil30m/lReneRp3elGHPF2gpUAACAAQAAgAAAAIABAAAAAAAAAAAA"
    P2TR_PSBT_BIN_ZEROES_FINGERPRINT = b"psbt\xff\x01\x00R\x02\x00\x00\x00\x01\xe6\x02\x02c\xc5\xfdX\xa1\x17[\xf2\xc0Z-\xfd\xa9\x84\xc8H\xf0\x84B)\xa7\x0b\xf6WA\xfaE\xde\xf4\x00\x00\x00\x00\x00\x01\x00\x00\x00\x01-\xe1\x01\x00\x00\x00\x00\x00\x16\x00\x14\xb1P%\xed\xdb8\x87^\xc7h\x8d]6srC\x81)gq\x00\x00\x00\x00O\x01\x045\x87\xcf\x03\xca\xd0\xf4J\x80\x00\x00\x00\x07\x1aOa\x83\xb1T7u\x18\xe8\xbd|\x9e\x0c\x9c\xa0\t\x8cV\x8a:J\x96\xa3\x9eK\xd9\xb4\xff\x9f4\x02\x8c\xc0\x83\xa0\x96^\x8c@A!\xf6\xd7\xa46#?3E\x89p\xb1E\xd3rk2lDL\x84\xfd\xdf\x10\x00\x00\x00\x00V\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x00\x01\x00\x87\x02\x00\x00\x00\x02\xc6\xfcO\x0f\t|9X\x93\xfc\x051\x12\x03(\xe7\xc38\x87\xee\xaf\xf9\x84\x06\xea\xf5\xa6)#\xf7\xa8;\x00\x00\x00\x00\x00\xfd\xff\xff\xff\xe1\xa1U,\x01\n?\x8e:Y1e\xf8\xc7`$\xb0\xa2\xb6V\xa5\x9e\x01\n\xcd0P\xe9%\x18n\xb5\x01\x00\x00\x00\x00\xfd\xff\xff\xff\x01\xe8\xe7\x01\x00\x00\x00\x00\x00\"Q \x0f\xdf\xc7Q\x92}\xd5t\xbe'\\\xd6m\xb4\x84\xc8t.\x8f\xcc\xaa\xff\x04*\xf8\xc5\xe9(\x83\x0fX\xac\xd4\xc1+\x00\x01\x01+\xe8\xe7\x01\x00\x00\x00\x00\x00\"Q \x0f\xdf\xc7Q\x92}\xd5t\xbe'\\\xd6m\xb4\x84\xc8t.\x8f\xcc\xaa\xff\x04*\xf8\xc5\xe9(\x83\x0fX\xac\x01\x03\x04\x00\x00\x00\x00!\x16\x8b4{\xa5\xc1l\n&\xcd3\xfefv\xbbA~\xe8\x1fB\xf1(\x17\xa6\xe4\x11\xee\x8a\xb2\x00\xdf\xe9`\x19\x00\x00\x00\x00\x00V\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x01\x17 \x8b4{\xa5\xc1l\n&\xcd3\xfefv\xbbA~\xe8\x1fB\xf1(\x17\xa6\xe4\x11\xee\x8a\xb2\x00\xdf\xe9`\x00\x00"
    SIGNED_P2WPKH_PSBT_B64 = "cHNidP8BAHECAAAAAc88WMMpgq4gUIjZvUnrmwKs3009rnalFsazBrFd46FOAAAAAAD9////Anw/XQUAAAAAFgAULzSqHPAKU7BVopGgOn1F8KaYi1KAlpgAAAAAABYAFOZq/v/Dg45x8KJ7B+OwDt5q6OFgAAAAAAABAR8A4fUFAAAAABYAFNDEo+8J6Ze26Z45flGP4+QaEYyhIgIC56slN7XUnpcDCargbp5J82zhyf671E7I4NHMoLT5wxlHMEQCID5l/ztM1H8SH6fJgihGGNuAMUewVtOTlNTsQg79/GuhAiBsvdiKxRhsPy79JCUx7XkXdXZRrCYjdPPTHYXWFs1qgQEAAAA="
    SIGNED_P2WPKH_PSBT_B64_SD = "cHNidP8BAHECAAAAAc88WMMpgq4gUIjZvUnrmwKs3009rnalFsazBrFd46FOAAAAAAD9////Anw/XQUAAAAAFgAULzSqHPAKU7BVopGgOn1F8KaYi1KAlpgAAAAAABYAFOZq/v/Dg45x8KJ7B+OwDt5q6OFgAAAAAAABAR8A4fUFAAAAABYAFNDEo+8J6Ze26Z45flGP4+QaEYyhIgIC56slN7XUnpcDCargbp5J82zhyf671E7I4NHMoLT5wxlHMEQCID5l/ztM1H8SH6fJgihGGNuAMUewVtOTlNTsQg79/GuhAiBsvdiKxRhsPy79JCUx7XkXdXZRrCYjdPPTHYXWFs1qgQEiBgLnqyU3tdSelwMJquBunknzbOHJ/rvUTsjg0cygtPnDGRhzxdoKVAAAgAEAAIAAAACAAAAAAAAAAAAAIgIDXUnszVTQCZ5DZ2J3x6bUYl1hHaiKXfSb+VF6d5Gnd6UYc8XaClQAAIABAACAAAAAgAEAAAAAAAAAAAA="
    # signatures made by libsecp256k1 v0.8.0 w/ zero aux
    SIGNED_P2TR_PSBT_BIN = b"psbt\xff\x01\x00R\x02\x00\x00\x00\x01\xe6\x02\x02c\xc5\xfdX\xa1\x17[\xf2\xc0Z-\xfd\xa9\x84\xc8H\xf0\x84B)\xa7\x0b\xf6WA\xfaE\xde\xf4\x00\x00\x00\x00\x00\x01\x00\x00\x00\x01-\xe1\x01\x00\x00\x00\x00\x00\x16\x00\x14\xb1P%\xed\xdb8\x87^\xc7h\x8d]6srC\x81)gq\x00\x00\x00\x00\x00\x01\x01+\xe8\xe7\x01\x00\x00\x00\x00\x00\"Q \x0f\xdf\xc7Q\x92}\xd5t\xbe'\\\xd6m\xb4\x84\xc8t.\x8f\xcc\xaa\xff\x04*\xf8\xc5\xe9(\x83\x0fX\xac\x01\x08B\x01@\xdf\n\x86\x96\x12\xc6:\x9e*72\xfe\xf0\x93`\xb5 &\xe28\xb9\xf6\x9f\xd1\x92\xff5\x81\xbb\x16h'\xdb\xe9c\x983vey\xf5\x8f\x14\\\x9fk!w\xb6\xa5\n\xae\xe8{\xa59<d\xe0\xfc\x95\x0b\xa27\x00\x00"
    SIGNED_P2TR_PSBT_BIN_SD = b"psbt\xff\x01\x00R\x02\x00\x00\x00\x01\xe6\x02\x02c\xc5\xfdX\xa1\x17[\xf2\xc0Z-\xfd\xa9\x84\xc8H\xf0\x84B)\xa7\x0b\xf6WA\xfaE\xde\xf4\x00\x00\x00\x00\x00\x01\x00\x00\x00\x01-\xe1\x01\x00\x00\x00\x00\x00\x16\x00\x14\xb1P%\xed\xdb8\x87^\xc7h\x8d]6srC\x81)gq\x00\x00\x00\x00O\x01\x045\x87\xcf\x03\xca\xd0\xf4J\x80\x00\x00\x00\x07\x1aOa\x83\xb1T7u\x18\xe8\xbd|\x9e\x0c\x9c\xa0\t\x8cV\x8a:J\x96\xa3\x9eK\xd9\xb4\xff\x9f4\x02\x8c\xc0\x83\xa0\x96^\x8c@A!\xf6\xd7\xa46#?3E\x89p\xb1E\xd3rk2lDL\x84\xfd\xdf\x10\x00\x00\x00\x00V\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x00\x01\x00\x87\x02\x00\x00\x00\x02\xc6\xfcO\x0f\t|9X\x93\xfc\x051\x12\x03(\xe7\xc38\x87\xee\xaf\xf9\x84\x06\xea\xf5\xa6)#\xf7\xa8;\x00\x00\x00\x00\x00\xfd\xff\xff\xff\xe1\xa1U,\x01\n?\x8e:Y1e\xf8\xc7`$\xb0\xa2\xb6V\xa5\x9e\x01\n\xcd0P\xe9%\x18n\xb5\x01\x00\x00\x00\x00\xfd\xff\xff\xff\x01\xe8\xe7\x01\x00\x00\x00\x00\x00\"Q \x0f\xdf\xc7Q\x92}\xd5t\xbe'\\\xd6m\xb4\x84\xc8t.\x8f\xcc\xaa\xff\x04*\xf8\xc5\xe9(\x83\x0fX\xac\xd4\xc1+\x00\x01\x01+\xe8\xe7\x01\x00\x00\x00\x00\x00\"Q \x0f\xdf\xc7Q\x92}\xd5t\xbe'\\\xd6m\xb4\x84\xc8t.\x8f\xcc\xaa\xff\x04*\xf8\xc5\xe9(\x83\x0fX\xac\x01\x03\x04\x00\x00\x00\x00\x01\x08B\x01@\xdf\n\x86\x96\x12\xc6:\x9e*72\xfe\xf0\x93`\xb5 &\xe28\xb9\xf6\x9f\xd1\x92\xff5\x81\xbb\x16h'\xdb\xe9c\x983vey\xf5\x8f\x14\\\x9fk!w\xb6\xa5\n\xae\xe8{\xa59<d\xe0\xfc\x95\x0b\xa27\x01\x13@\xdf\n\x86\x96\x12\xc6:\x9e*72\xfe\xf0\x93`\xb5 &\xe28\xb9\xf6\x9f\xd1\x92\xff5\x81\xbb\x16h'\xdb\xe9c\x983vey\xf5\x8f\x14\\\x9fk!w\xb6\xa5\n\xae\xe8{\xa59<d\xe0\xfc\x95\x0b\xa27!\x16\x8b4{\xa5\xc1l\n&\xcd3\xfefv\xbbA~\xe8\x1fB\xf1(\x17\xa6\xe4\x11\xee\x8a\xb2\x00\xdf\xe9`\x19\x00\xe0\xc5\x95\xc5V\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x01\x17 \x8b4{\xa5\xc1l\n&\xcd3\xfefv\xbbA~\xe8\x1fB\xf1(\x17\xa6\xe4\x11\xee\x8a\xb2\x00\xdf\xe9`\x00\x00"
    P2WSH_PSBT = b'psbt\xff\x01\x00\xb2\x02\x00\x00\x00\x02\xadC\x87\x14J\xfae\x07\xe1>\xaeP\xda\x1b\xf1\xb5\x1ag\xb3\x0f\xfb\x8e\x0c[\x8f\x98\xf5\xb3\xb1\xa68Y\x00\x00\x00\x00\x00\xfd\xff\xff\xffig%Y\x0f\xb8\xe4r\xab#N\xeb\xf3\xbf\x04\xd9J\xc0\xba\x94\xf6\xa5\xa4\xf8B\xea\xdb\x9a\xd3c`\xd4\x01\x00\x00\x00\x00\xfd\xff\xff\xff\x02@B\x0f\x00\x00\x00\x00\x00"\x00 \xa9\x903\xc3\x86b3>Y\t\xae<=\x03\xbdq\x8d\xb2\x14Y\xfd\xd5P\x1e\xe8\xa0RaMY\xb4\xe2\xd8\xd2!\x01\x00\x00\x00\x00"\x00 \x8d\x02\x85\r\xab\x88^\xc5y\xbbm\xcb\x05\xd6 ;\x05\xf5\x17\x01\x86\xac\xb8\x90}l\xc1\xb4R\x99\xed\xd2\x00\x00\x00\x00O\x01\x045\x87\xcf\x04>b\xdf~\x80\x00\x00\x02A+I\x84\xd5I\xba^\xef\x1c\xa6\xe8\xf3u]\x9a\xe0\x16\xdam\x16ir\xca\x0eQ@6~\xddP\xda\x025\xb8K1\xdc8*|\xfbC\xba:{\x17K\xe9AaA\xe8\x16\xf6r[\xd1%\x12\xb5\xb2\xc4\xa5\xac\x14\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80O\x01\x045\x87\xcf\x04\x9d\xb1\xd0\x00\x80\x00\x00\x02?\xd8\xd7;\xc7\xb8\x8c\xa4\x93Z\xa57\xbf8\x94\xd5\xe2\x88\x9f\xab4\x1ca\x8fJWo\x8f\x19\x18\xc2u\x02h\xc3\rV\x9d#j}\xccW\x1b+\xb1\xd2\xadO\xa9\xf9\xb3R\xa8\t6\xa2\x89\n\x99\xaa#\xdbx\xec\x14&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80O\x01\x045\x87\xcf\x04\xba\xc1H9\x80\x00\x00\x02\x1dO\xbe\xbd\xd9g\xe1\xafqL\t\x97\xd3\x8f\xcfg\x0b\\\xe9\xd3\x01\xc0D\x0b\xbc\xc3\xb6\xa2\x0e\xb7r\x1c\x03V\x8e\xa1\xf3`Q\x91n\xd1\xb6\x90\xc3\x9e\x12\xa8\xe7\x06\x03\xb2\x80\xbd0\xce_(\x1f)\x18\xa5Sc\xaa\x14s\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x01\x01+\x80\x96\x98\x00\x00\x00\x00\x00"\x00 \x89\x801pn\xdd\x9e\xb1"g\x85G\x15Q\xce\xa3_\x17\t\xa9o\x85\x96.2\xa0k\xf6~\xc7\x11$\x01\x05iR!\x02N\x8d\x08\x0c}}\xba\\G\xfe\xb6\xb1\xc8\x12M\xebbA\x17\xe5\x8d\x8d~\xb1J@\x04Oq\xdd\x97\xf2!\x03\x05a\xd4\x82\xad\xb9=\xf1\xef\x13\xe8ep\x1a\xf2$n\xf0\xa3l\xbc\x8c\xa5\x12=\x8e\xecw\xceN8\xc7!\x03h\x95r\xe2\x8b\x0f\xed\xa9\xd6\x98\x1c\x027\xd9\xe5\xde\xdb\xfe\xc1m\xe7\x14?h\n\x02\xed]\x15\x9fu\x87S\xae"\x06\x02N\x8d\x08\x0c}}\xba\\G\xfe\xb6\xb1\xc8\x12M\xebbA\x17\xe5\x8d\x8d~\xb1J@\x04Oq\xdd\x97\xf2\x1c&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x01\x00\x00\x00"\x06\x03\x05a\xd4\x82\xad\xb9=\xf1\xef\x13\xe8ep\x1a\xf2$n\xf0\xa3l\xbc\x8c\xa5\x12=\x8e\xecw\xceN8\xc7\x1c\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x01\x00\x00\x00"\x06\x03h\x95r\xe2\x8b\x0f\xed\xa9\xd6\x98\x1c\x027\xd9\xe5\xde\xdb\xfe\xc1m\xe7\x14?h\n\x02\xed]\x15\x9fu\x87\x1cs\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x01\x00\x00\x00\x00\x01\x01+\x80\x96\x98\x00\x00\x00\x00\x00"\x00 3w\xad03\xd1\x05\x9c\xf1\xd25\xbb\x12%\xfc\xa2\xa4\xbf&\xc9R\xd5?o\xef\xc3:-UD\x8d\xc5\x01\x05iR!\x02"\x821\x12\xe5\xcc\x88K\x91\x16\xcb!B\x0c\xc7\x92\x98$\xcd/\xe8\xb7#[\xf9\x92\xe8\xae\xde\x14l"!\x02\x83\xcdG\xe5Sm\xcby\xe7\x11\x830\xe8\xe4\x80B\x12\xf6\x96\x19\xf1\xd6\xec\x99\r\xc75\xef\xb9\xce\xc5t!\x03\x0b\x90\xed.\x86\xba\xd7\xf2\xa4\xfe\x97i\xbbA}{\xa9\xca\xa1\x12H\x07\xdb\xfb6-\xfb\xee\xb6^~\x01S\xae"\x06\x02"\x821\x12\xe5\xcc\x88K\x91\x16\xcb!B\x0c\xc7\x92\x98$\xcd/\xe8\xb7#[\xf9\x92\xe8\xae\xde\x14l"\x1c\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00"\x06\x02\x83\xcdG\xe5Sm\xcby\xe7\x11\x830\xe8\xe4\x80B\x12\xf6\x96\x19\xf1\xd6\xec\x99\r\xc75\xef\xb9\xce\xc5t\x1c&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00"\x06\x03\x0b\x90\xed.\x86\xba\xd7\xf2\xa4\xfe\x97i\xbbA}{\xa9\xca\xa1\x12H\x07\xdb\xfb6-\xfb\xee\xb6^~\x01\x1cs\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x01iR!\x02\xad!\xd9\xad(\xab\x99\xac~\xdf\xd9\x1e"!O\x11YS\xab\t\xd1\xd5X\x10\x92\xfbG\xbd\xa5\x92r\xfe!\x03\xa0};\xe0\xba\xd6<\x805\xd2\x1c\x97\xb4\x10\x89\r=:\x19\xd2\xe4\x03\xaf\xb3\xfc\xfch&\xaa&<v!\x03\xa1\xa8C\xfa-A\xd9;\xd6u)a\x91_nD\x8at\x19$J>\x02\xb8\xf4\xcfb\xbc\xc6\xa7\xa2kS\xae"\x02\x02\xad!\xd9\xad(\xab\x99\xac~\xdf\xd9\x1e"!O\x11YS\xab\t\xd1\xd5X\x10\x92\xfbG\xbd\xa5\x92r\xfe\x1c\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00"\x02\x03\xa0};\xe0\xba\xd6<\x805\xd2\x1c\x97\xb4\x10\x89\r=:\x19\xd2\xe4\x03\xaf\xb3\xfc\xfch&\xaa&<v\x1cs\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00"\x02\x03\xa1\xa8C\xfa-A\xd9;\xd6u)a\x91_nD\x8at\x19$J>\x02\xb8\xf4\xcfb\xbc\xc6\xa7\xa2k\x1c&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    SIGNED_P2WSH_PSBT = b'psbt\xff\x01\x00\xb2\x02\x00\x00\x00\x02\xadC\x87\x14J\xfae\x07\xe1>\xaeP\xda\x1b\xf1\xb5\x1ag\xb3\x0f\xfb\x8e\x0c[\x8f\x98\xf5\xb3\xb1\xa68Y\x00\x00\x00\x00\x00\xfd\xff\xff\xffig%Y\x0f\xb8\xe4r\xab#N\xeb\xf3\xbf\x04\xd9J\xc0\xba\x94\xf6\xa5\xa4\xf8B\xea\xdb\x9a\xd3c`\xd4\x01\x00\x00\x00\x00\xfd\xff\xff\xff\x02@B\x0f\x00\x00\x00\x00\x00"\x00 \xa9\x903\xc3\x86b3>Y\t\xae<=\x03\xbdq\x8d\xb2\x14Y\xfd\xd5P\x1e\xe8\xa0RaMY\xb4\xe2\xd8\xd2!\x01\x00\x00\x00\x00"\x00 \x8d\x02\x85\r\xab\x88^\xc5y\xbbm\xcb\x05\xd6 ;\x05\xf5\x17\x01\x86\xac\xb8\x90}l\xc1\xb4R\x99\xed\xd2\x00\x00\x00\x00\x00\x01\x01+\x80\x96\x98\x00\x00\x00\x00\x00"\x00 \x89\x801pn\xdd\x9e\xb1"g\x85G\x15Q\xce\xa3_\x17\t\xa9o\x85\x96.2\xa0k\xf6~\xc7\x11$"\x02\x03h\x95r\xe2\x8b\x0f\xed\xa9\xd6\x98\x1c\x027\xd9\xe5\xde\xdb\xfe\xc1m\xe7\x14?h\n\x02\xed]\x15\x9fu\x87G0D\x02 h?m\x19\x04C\x89\x95\x8b\xba\xed\xbb\xba8)\t\xae^\xe3`\x16G\xc8\x8bq\x9c\x0e\xbc\xc5\xb1j\xa2\x02 \x05\rP(\xe0\x9cc])q\xe5\xe2S\x9f\xaf+\xe4_\xa9\xc6\xf9\r"%\xf4\xa2\x00;\xa2\xaf2W\x01\x01\x05iR!\x02N\x8d\x08\x0c}}\xba\\G\xfe\xb6\xb1\xc8\x12M\xebbA\x17\xe5\x8d\x8d~\xb1J@\x04Oq\xdd\x97\xf2!\x03\x05a\xd4\x82\xad\xb9=\xf1\xef\x13\xe8ep\x1a\xf2$n\xf0\xa3l\xbc\x8c\xa5\x12=\x8e\xecw\xceN8\xc7!\x03h\x95r\xe2\x8b\x0f\xed\xa9\xd6\x98\x1c\x027\xd9\xe5\xde\xdb\xfe\xc1m\xe7\x14?h\n\x02\xed]\x15\x9fu\x87S\xae\x00\x01\x01+\x80\x96\x98\x00\x00\x00\x00\x00"\x00 3w\xad03\xd1\x05\x9c\xf1\xd25\xbb\x12%\xfc\xa2\xa4\xbf&\xc9R\xd5?o\xef\xc3:-UD\x8d\xc5"\x02\x03\x0b\x90\xed.\x86\xba\xd7\xf2\xa4\xfe\x97i\xbbA}{\xa9\xca\xa1\x12H\x07\xdb\xfb6-\xfb\xee\xb6^~\x01G0D\x02 ~O\x1b\x8c\xbb\x87x\xa3\xbb\xff\x04\xd8\x10Cq\xc8Y\x0f;N6\x97\xd8S\xfeti\x80\xb3\x12\xe0>\x02 l\x93=\x02m\xb4<\x90\xf4%\xf9Z${\xb7\xecO\x19\x15\xa3\xa3S\xf2Q\x81\xdcX\xfb\xd5&\x9e\xc5\x01\x01\x05iR!\x02"\x821\x12\xe5\xcc\x88K\x91\x16\xcb!B\x0c\xc7\x92\x98$\xcd/\xe8\xb7#[\xf9\x92\xe8\xae\xde\x14l"!\x02\x83\xcdG\xe5Sm\xcby\xe7\x11\x830\xe8\xe4\x80B\x12\xf6\x96\x19\xf1\xd6\xec\x99\r\xc75\xef\xb9\xce\xc5t!\x03\x0b\x90\xed.\x86\xba\xd7\xf2\xa4\xfe\x97i\xbbA}{\xa9\xca\xa1\x12H\x07\xdb\xfb6-\xfb\xee\xb6^~\x01S\xae\x00\x00\x00'
    SIGNED_P2WSH_PSBT_SD = b'psbt\xff\x01\x00\xb2\x02\x00\x00\x00\x02\xadC\x87\x14J\xfae\x07\xe1>\xaeP\xda\x1b\xf1\xb5\x1ag\xb3\x0f\xfb\x8e\x0c[\x8f\x98\xf5\xb3\xb1\xa68Y\x00\x00\x00\x00\x00\xfd\xff\xff\xffig%Y\x0f\xb8\xe4r\xab#N\xeb\xf3\xbf\x04\xd9J\xc0\xba\x94\xf6\xa5\xa4\xf8B\xea\xdb\x9a\xd3c`\xd4\x01\x00\x00\x00\x00\xfd\xff\xff\xff\x02@B\x0f\x00\x00\x00\x00\x00"\x00 \xa9\x903\xc3\x86b3>Y\t\xae<=\x03\xbdq\x8d\xb2\x14Y\xfd\xd5P\x1e\xe8\xa0RaMY\xb4\xe2\xd8\xd2!\x01\x00\x00\x00\x00"\x00 \x8d\x02\x85\r\xab\x88^\xc5y\xbbm\xcb\x05\xd6 ;\x05\xf5\x17\x01\x86\xac\xb8\x90}l\xc1\xb4R\x99\xed\xd2\x00\x00\x00\x00O\x01\x045\x87\xcf\x04>b\xdf~\x80\x00\x00\x02A+I\x84\xd5I\xba^\xef\x1c\xa6\xe8\xf3u]\x9a\xe0\x16\xdam\x16ir\xca\x0eQ@6~\xddP\xda\x025\xb8K1\xdc8*|\xfbC\xba:{\x17K\xe9AaA\xe8\x16\xf6r[\xd1%\x12\xb5\xb2\xc4\xa5\xac\x14\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80O\x01\x045\x87\xcf\x04\x9d\xb1\xd0\x00\x80\x00\x00\x02?\xd8\xd7;\xc7\xb8\x8c\xa4\x93Z\xa57\xbf8\x94\xd5\xe2\x88\x9f\xab4\x1ca\x8fJWo\x8f\x19\x18\xc2u\x02h\xc3\rV\x9d#j}\xccW\x1b+\xb1\xd2\xadO\xa9\xf9\xb3R\xa8\t6\xa2\x89\n\x99\xaa#\xdbx\xec\x14&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80O\x01\x045\x87\xcf\x04\xba\xc1H9\x80\x00\x00\x02\x1dO\xbe\xbd\xd9g\xe1\xafqL\t\x97\xd3\x8f\xcfg\x0b\\\xe9\xd3\x01\xc0D\x0b\xbc\xc3\xb6\xa2\x0e\xb7r\x1c\x03V\x8e\xa1\xf3`Q\x91n\xd1\xb6\x90\xc3\x9e\x12\xa8\xe7\x06\x03\xb2\x80\xbd0\xce_(\x1f)\x18\xa5Sc\xaa\x14s\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x01\x01+\x80\x96\x98\x00\x00\x00\x00\x00"\x00 \x89\x801pn\xdd\x9e\xb1"g\x85G\x15Q\xce\xa3_\x17\t\xa9o\x85\x96.2\xa0k\xf6~\xc7\x11$"\x02\x03h\x95r\xe2\x8b\x0f\xed\xa9\xd6\x98\x1c\x027\xd9\xe5\xde\xdb\xfe\xc1m\xe7\x14?h\n\x02\xed]\x15\x9fu\x87G0D\x02 h?m\x19\x04C\x89\x95\x8b\xba\xed\xbb\xba8)\t\xae^\xe3`\x16G\xc8\x8bq\x9c\x0e\xbc\xc5\xb1j\xa2\x02 \x05\rP(\xe0\x9cc])q\xe5\xe2S\x9f\xaf+\xe4_\xa9\xc6\xf9\r"%\xf4\xa2\x00;\xa2\xaf2W\x01\x01\x05iR!\x02N\x8d\x08\x0c}}\xba\\G\xfe\xb6\xb1\xc8\x12M\xebbA\x17\xe5\x8d\x8d~\xb1J@\x04Oq\xdd\x97\xf2!\x03\x05a\xd4\x82\xad\xb9=\xf1\xef\x13\xe8ep\x1a\xf2$n\xf0\xa3l\xbc\x8c\xa5\x12=\x8e\xecw\xceN8\xc7!\x03h\x95r\xe2\x8b\x0f\xed\xa9\xd6\x98\x1c\x027\xd9\xe5\xde\xdb\xfe\xc1m\xe7\x14?h\n\x02\xed]\x15\x9fu\x87S\xae"\x06\x02N\x8d\x08\x0c}}\xba\\G\xfe\xb6\xb1\xc8\x12M\xebbA\x17\xe5\x8d\x8d~\xb1J@\x04Oq\xdd\x97\xf2\x1c&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x01\x00\x00\x00"\x06\x03\x05a\xd4\x82\xad\xb9=\xf1\xef\x13\xe8ep\x1a\xf2$n\xf0\xa3l\xbc\x8c\xa5\x12=\x8e\xecw\xceN8\xc7\x1c\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x01\x00\x00\x00"\x06\x03h\x95r\xe2\x8b\x0f\xed\xa9\xd6\x98\x1c\x027\xd9\xe5\xde\xdb\xfe\xc1m\xe7\x14?h\n\x02\xed]\x15\x9fu\x87\x1cs\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x01\x00\x00\x00\x00\x01\x01+\x80\x96\x98\x00\x00\x00\x00\x00"\x00 3w\xad03\xd1\x05\x9c\xf1\xd25\xbb\x12%\xfc\xa2\xa4\xbf&\xc9R\xd5?o\xef\xc3:-UD\x8d\xc5"\x02\x03\x0b\x90\xed.\x86\xba\xd7\xf2\xa4\xfe\x97i\xbbA}{\xa9\xca\xa1\x12H\x07\xdb\xfb6-\xfb\xee\xb6^~\x01G0D\x02 ~O\x1b\x8c\xbb\x87x\xa3\xbb\xff\x04\xd8\x10Cq\xc8Y\x0f;N6\x97\xd8S\xfeti\x80\xb3\x12\xe0>\x02 l\x93=\x02m\xb4<\x90\xf4%\xf9Z${\xb7\xecO\x19\x15\xa3\xa3S\xf2Q\x81\xdcX\xfb\xd5&\x9e\xc5\x01\x01\x05iR!\x02"\x821\x12\xe5\xcc\x88K\x91\x16\xcb!B\x0c\xc7\x92\x98$\xcd/\xe8\xb7#[\xf9\x92\xe8\xae\xde\x14l"!\x02\x83\xcdG\xe5Sm\xcby\xe7\x11\x830\xe8\xe4\x80B\x12\xf6\x96\x19\xf1\xd6\xec\x99\r\xc75\xef\xb9\xce\xc5t!\x03\x0b\x90\xed.\x86\xba\xd7\xf2\xa4\xfe\x97i\xbbA}{\xa9\xca\xa1\x12H\x07\xdb\xfb6-\xfb\xee\xb6^~\x01S\xae"\x06\x02"\x821\x12\xe5\xcc\x88K\x91\x16\xcb!B\x0c\xc7\x92\x98$\xcd/\xe8\xb7#[\xf9\x92\xe8\xae\xde\x14l"\x1c\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00"\x06\x02\x83\xcdG\xe5Sm\xcby\xe7\x11\x830\xe8\xe4\x80B\x12\xf6\x96\x19\xf1\xd6\xec\x99\r\xc75\xef\xb9\xce\xc5t\x1c&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00"\x06\x03\x0b\x90\xed.\x86\xba\xd7\xf2\xa4\xfe\x97i\xbbA}{\xa9\xca\xa1\x12H\x07\xdb\xfb6-\xfb\xee\xb6^~\x01\x1cs\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x01iR!\x02\xad!\xd9\xad(\xab\x99\xac~\xdf\xd9\x1e"!O\x11YS\xab\t\xd1\xd5X\x10\x92\xfbG\xbd\xa5\x92r\xfe!\x03\xa0};\xe0\xba\xd6<\x805\xd2\x1c\x97\xb4\x10\x89\r=:\x19\xd2\xe4\x03\xaf\xb3\xfc\xfch&\xaa&<v!\x03\xa1\xa8C\xfa-A\xd9;\xd6u)a\x91_nD\x8at\x19$J>\x02\xb8\xf4\xcfb\xbc\xc6\xa7\xa2kS\xae"\x02\x02\xad!\xd9\xad(\xab\x99\xac~\xdf\xd9\x1e"!O\x11YS\xab\t\xd1\xd5X\x10\x92\xfbG\xbd\xa5\x92r\xfe\x1c\x02\x08\xcbw0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00"\x02\x03\xa0};\xe0\xba\xd6<\x805\xd2\x1c\x97\xb4\x10\x89\r=:\x19\xd2\xe4\x03\xaf\xb3\xfc\xfch&\xaa&<v\x1cs\xc5\xda\n0\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00"\x02\x03\xa1\xa8C\xfa-A\xd9;\xd6u)a\x91_nD\x8at\x19$J>\x02\xb8\xf4\xcfb\xbc\xc6\xa7\xa2k\x1c&\xbb\x83\xc40\x00\x00\x80\x01\x00\x00\x80\x00\x00\x00\x80\x02\x00\x00\x80\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    P2WSH_PSBT_B64 = "cHNidP8BALICAAAAAq1DhxRK+mUH4T6uUNob8bUaZ7MP+44MW4+Y9bOxpjhZAAAAAAD9////aWclWQ+45HKrI07r878E2UrAupT2paT4QurbmtNjYNQBAAAAAP3///8CQEIPAAAAAAAiACCpkDPDhmIzPlkJrjw9A71xjbIUWf3VUB7ooFJhTVm04tjSIQEAAAAAIgAgjQKFDauIXsV5u23LBdYgOwX1FwGGrLiQfWzBtFKZ7dIAAAAATwEENYfPBD5i336AAAACQStJhNVJul7vHKbo83VdmuAW2m0WaXLKDlFANn7dUNoCNbhLMdw4Knz7Q7o6exdL6UFhQegW9nJb0SUStbLEpawUAgjLdzAAAIABAACAAAAAgAIAAIBPAQQ1h88EnbHQAIAAAAI/2Nc7x7iMpJNapTe/OJTV4oifqzQcYY9KV2+PGRjCdQJoww1WnSNqfcxXGyux0q1PqfmzUqgJNqKJCpmqI9t47BQmu4PEMAAAgAEAAIAAAACAAgAAgE8BBDWHzwS6wUg5gAAAAh1Pvr3ZZ+GvcUwJl9OPz2cLXOnTAcBEC7zDtqIOt3IcA1aOofNgUZFu0baQw54SqOcGA7KAvTDOXygfKRilU2OqFHPF2gowAACAAQAAgAAAAIACAACAAAEBK4CWmAAAAAAAIgAgiYAxcG7dnrEiZ4VHFVHOo18XCalvhZYuMqBr9n7HESQBBWlSIQJOjQgMfX26XEf+trHIEk3rYkEX5Y2NfrFKQARPcd2X8iEDBWHUgq25PfHvE+hlcBryJG7wo2y8jKUSPY7sd85OOMchA2iVcuKLD+2p1pgcAjfZ5d7b/sFt5xQ/aAoC7V0Vn3WHU64iBgJOjQgMfX26XEf+trHIEk3rYkEX5Y2NfrFKQARPcd2X8hwmu4PEMAAAgAEAAIAAAACAAgAAgAAAAAABAAAAIgYDBWHUgq25PfHvE+hlcBryJG7wo2y8jKUSPY7sd85OOMccAgjLdzAAAIABAACAAAAAgAIAAIAAAAAAAQAAACIGA2iVcuKLD+2p1pgcAjfZ5d7b/sFt5xQ/aAoC7V0Vn3WHHHPF2gowAACAAQAAgAAAAIACAACAAAAAAAEAAAAAAQErgJaYAAAAAAAiACAzd60wM9EFnPHSNbsSJfyipL8myVLVP2/vwzotVUSNxQEFaVIhAiKCMRLlzIhLkRbLIUIMx5KYJM0v6LcjW/mS6K7eFGwiIQKDzUflU23LeecRgzDo5IBCEvaWGfHW7JkNxzXvuc7FdCEDC5DtLoa61/Kk/pdpu0F9e6nKoRJIB9v7Ni377rZefgFTriIGAiKCMRLlzIhLkRbLIUIMx5KYJM0v6LcjW/mS6K7eFGwiHAIIy3cwAACAAQAAgAAAAIACAACAAAAAAAAAAAAiBgKDzUflU23LeecRgzDo5IBCEvaWGfHW7JkNxzXvuc7FdBwmu4PEMAAAgAEAAIAAAACAAgAAgAAAAAAAAAAAIgYDC5DtLoa61/Kk/pdpu0F9e6nKoRJIB9v7Ni377rZefgEcc8XaCjAAAIABAACAAAAAgAIAAIAAAAAAAAAAAAABAWlSIQKtIdmtKKuZrH7f2R4iIU8RWVOrCdHVWBCS+0e9pZJy/iEDoH074LrWPIA10hyXtBCJDT06GdLkA6+z/PxoJqomPHYhA6GoQ/otQdk71nUpYZFfbkSKdBkkSj4CuPTPYrzGp6JrU64iAgKtIdmtKKuZrH7f2R4iIU8RWVOrCdHVWBCS+0e9pZJy/hwCCMt3MAAAgAEAAIAAAACAAgAAgAEAAAAAAAAAIgIDoH074LrWPIA10hyXtBCJDT06GdLkA6+z/PxoJqomPHYcc8XaCjAAAIABAACAAAAAgAIAAIABAAAAAAAAACICA6GoQ/otQdk71nUpYZFfbkSKdBkkSj4CuPTPYrzGp6JrHCa7g8QwAACAAQAAgAAAAIACAACAAQAAAAAAAAAAAA=="
    SIGNED_P2WSH_PSBT_B64 = "cHNidP8BALICAAAAAq1DhxRK+mUH4T6uUNob8bUaZ7MP+44MW4+Y9bOxpjhZAAAAAAD9////aWclWQ+45HKrI07r878E2UrAupT2paT4QurbmtNjYNQBAAAAAP3///8CQEIPAAAAAAAiACCpkDPDhmIzPlkJrjw9A71xjbIUWf3VUB7ooFJhTVm04tjSIQEAAAAAIgAgjQKFDauIXsV5u23LBdYgOwX1FwGGrLiQfWzBtFKZ7dIAAAAAAAEBK4CWmAAAAAAAIgAgiYAxcG7dnrEiZ4VHFVHOo18XCalvhZYuMqBr9n7HESQiAgNolXLiiw/tqdaYHAI32eXe2/7BbecUP2gKAu1dFZ91h0cwRAIgaD9tGQRDiZWLuu27ujgpCa5e42AWR8iLcZwOvMWxaqICIAUNUCjgnGNdKXHl4lOfryvkX6nG+Q0iJfSiADuirzJXAQEFaVIhAk6NCAx9fbpcR/62scgSTetiQRfljY1+sUpABE9x3ZfyIQMFYdSCrbk98e8T6GVwGvIkbvCjbLyMpRI9jux3zk44xyEDaJVy4osP7anWmBwCN9nl3tv+wW3nFD9oCgLtXRWfdYdTrgABASuAlpgAAAAAACIAIDN3rTAz0QWc8dI1uxIl/KKkvybJUtU/b+/DOi1VRI3FIgIDC5DtLoa61/Kk/pdpu0F9e6nKoRJIB9v7Ni377rZefgFHMEQCIH5PG4y7h3iju/8E2BBDcchZDztONpfYU/50aYCzEuA+AiBskz0CbbQ8kPQl+Voke7fsTxkVo6NT8lGB3Fj71SaexQEBBWlSIQIigjES5cyIS5EWyyFCDMeSmCTNL+i3I1v5kuiu3hRsIiECg81H5VNty3nnEYMw6OSAQhL2lhnx1uyZDcc177nOxXQhAwuQ7S6GutfypP6XabtBfXupyqESSAfb+zYt++62Xn4BU64AAAA="
    P2WPKH_HIGH_FEE_PSBT = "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"

    # Use https://bip174.org/ to see the contents of the PSBT_B64
    # Use the command below on linux to see the binary PSBT as BASE64
    # base64 binary.psbt | tr -d '\n\r'

    BLUEWALLET_MULTISIG_FILE = """# BlueWallet Multisig setup file
Name: BlueWallet Multisig Wallet
Policy: 2 of 3
Derivation: m/48'/0'/0'/2'
Format: P2WSH

55f8fc5d:
xpub6EKmKYGYc1WY6t9d3d9SksR8keSaPZbFa6tqsGiH4xVxx8d2YyxSX7WG6yXEX3CmG54dPCxaapDw1XsjwCmfoqP7tbsAeqMVfKvqSAu4ndy

3e15470d:
xpub6F2P6Pz5KLPgCc6pTBd2xxCunaSYWc8CdkL28W5z15pJrN3aCYY7mCUAkCMtqrgT2wdhAGgRnJxAkCCUpGKoXKxQ57yffEGmPwtYA3DEXwu

d3a80c8b:
xpub6FKYY6y3oVi7ihSCszFKRSeZj5SzrfSsUFXhKqjMV4iigrLhxwMX3mrjioNyLTZ5iD3u4wU9S3tyzpJGxhd5geaXoQ68jGz2M6dfh2zJrUv
"""

    return namedtuple(
        "TestData",
        [
            "TEST_12_WORD_MNEMONIC",
            "TEST_24_WORD_MNEMONIC",
            "TEST_XOR_12_WORD_MNEMONIC_1",
            "TEST_XOR_12_WORD_MNEMONIC_2",
            "TEST_XOR_12_WORD_MNEMONIC_INTERMEDIARY_RESULT",
            "TEST_XOR_12_WORD_MNEMONIC_3",
            "TEST_XOR_12_WORD_MNEMONIC_RESULT",
            "TEST_XOR_24_WORD_MNEMONIC_1",
            "TEST_XOR_24_WORD_MNEMONIC_2",
            "TEST_XOR_24_WORD_MNEMONIC_INTERMEDIARY_RESULT",
            "TEST_XOR_24_WORD_MNEMONIC_3",
            "TEST_XOR_24_WORD_MNEMONIC_RESULT",
            "SIGNING_MNEMONIC",
            "SINGLESIG_12_WORD_KEY",
            "SINGLESIG_24_WORD_KEY",
            "MULTISIG_12_WORD_KEY",
            "SINGLESIG_SIGNING_KEY",
            "MULTISIG_SIGNING_KEY",
            "SINGLESIG_ACTION_KEY",
            "SINGLESIG_ACTION_KEY_TEST",
            "SINGLESIG_ACTION_KEY_TEST_P2WPKH",
            "LEGACY1_KEY",
            "LEGACY1_MULTISIG_KEY",
            "NESTEDSW1_KEY",
            "NESTEDSW1_MULTISIG_KEY",
            "NATIVESW1_KEY",
            "TAPROOT1_KEY",
            "MINISCRIPT_NATIVESW1_KEY",
            "MINISCRIPT_TAPROOT1_KEY",
            "VAGUE_LEGACY1_XPUB",
            "VAGUE_NESTEDSW1_YPUB",
            "VAGUE_NATIVESW1_ZPUB",
            "SPECTER_SINGLESIG_WALLET_DATA",
            "SPECTER_MULTISIG_WALLET_DATA",
            "SPECTER_MINISCRIPT_SINGLE_INHERITANCE_WALLET_DATA",
            "SPECTER_MINISCRIPT_EXPANDING_MULTISIG_WALLET_DATA",
            "SPECTER_MINISCRIPT_3_KEY_JOINT_CUSTODY_WALLET_DATA",
            "P2WPKH_PSBT",
            "SIGNED_P2WPKH_PSBT",
            "SIGNED_P2WPKH_PSBT_SD",
            "P2WPKH_PSBT_B64",
            "P2WPKH_PSBT_B64_ZEROES_FINGERPRINT",
            "P2TR_PSBT_BIN_ZEROES_FINGERPRINT",
            "SIGNED_P2WPKH_PSBT_B64",
            "SIGNED_P2WPKH_PSBT_B64_SD",
            "SIGNED_P2TR_PSBT_BIN",
            "SIGNED_P2TR_PSBT_BIN_SD",
            "P2WSH_PSBT",
            "SIGNED_P2WSH_PSBT",
            "SIGNED_P2WSH_PSBT_SD",
            "P2WSH_PSBT_B64",
            "SIGNED_P2WSH_PSBT_B64",
            "P2WPKH_HIGH_FEE_PSBT",
            "BLUEWALLET_MULTISIG_FILE",
        ],
    )(
        TEST_12_WORD_MNEMONIC,
        TEST_24_WORD_MNEMONIC,
        TEST_XOR_12_WORD_MNEMONIC_1,
        TEST_XOR_12_WORD_MNEMONIC_2,
        TEST_XOR_12_WORD_MNEMONIC_INTERMEDIARY_RESULT,
        TEST_XOR_12_WORD_MNEMONIC_3,
        TEST_XOR_12_WORD_MNEMONIC_RESULT,
        TEST_XOR_24_WORD_MNEMONIC_1,
        TEST_XOR_24_WORD_MNEMONIC_2,
        TEST_XOR_24_WORD_MNEMONIC_INTERMEDIARY_RESULT,
        TEST_XOR_24_WORD_MNEMONIC_3,
        TEST_XOR_24_WORD_MNEMONIC_RESULT,
        SIGNING_MNEMONIC,
        SINGLESIG_12_WORD_KEY,
        SINGLESIG_24_WORD_KEY,
        MULTISIG_12_WORD_KEY,
        SINGLESIG_SIGNING_KEY,
        MULTISIG_SIGNING_KEY,
        SINGLESIG_ACTION_KEY,
        SINGLESIG_ACTION_KEY_TEST,
        SINGLESIG_ACTION_KEY_TEST_P2WPKH,
        LEGACY1_KEY,
        LEGACY1_MULTISIG_KEY,
        NESTEDSW1_KEY,
        NESTEDSW1_MULTISIG_KEY,
        NATIVESW1_KEY,
        TAPROOT1_KEY,
        MINISCRIPT_NATIVESW1_KEY,
        MINISCRIPT_TAPROOT1_KEY,
        VAGUE_LEGACY1_XPUB,
        VAGUE_NESTEDSW1_YPUB,
        VAGUE_NATIVESW1_ZPUB,
        SPECTER_SINGLESIG_WALLET_DATA,
        SPECTER_MULTISIG_WALLET_DATA,
        SPECTER_MINISCRIPT_SINGLE_INHERITANCE_WALLET_DATA,
        SPECTER_MINISCRIPT_EXPANDING_MULTISIG_WALLET_DATA,
        SPECTER_MINISCRIPT_3_KEY_JOINT_CUSTODY_WALLET_DATA,
        P2WPKH_PSBT,
        SIGNED_P2WPKH_PSBT,
        SIGNED_P2WPKH_PSBT_SD,
        P2WPKH_PSBT_B64,
        P2WPKH_PSBT_B64_ZEROES_FINGERPRINT,
        P2TR_PSBT_BIN_ZEROES_FINGERPRINT,
        SIGNED_P2WPKH_PSBT_B64,
        SIGNED_P2WPKH_PSBT_B64_SD,
        SIGNED_P2TR_PSBT_BIN,
        SIGNED_P2TR_PSBT_BIN_SD,
        P2WSH_PSBT,
        SIGNED_P2WSH_PSBT,
        SIGNED_P2WSH_PSBT_SD,
        P2WSH_PSBT_B64,
        SIGNED_P2WSH_PSBT_B64,
        P2WPKH_HIGH_FEE_PSBT,
        BLUEWALLET_MULTISIG_FILE,
    )


def test_load_mnemonic_view(mocker, amigo):
    from krux.pages.home_pages.home import Home
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Exit
    ]

    ctx = create_ctx(mocker, BTN_SEQUENCE)
    home = Home(ctx)
    home.backup_mnemonic()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_load_pub_key_view(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Exit
    ]

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    assert wallet.has_change_addr()
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)
    home = Home(ctx)
    home.public_key()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_load_wallet_descritor_manager(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_PAGE, BUTTON_ENTER

    BTN_SEQUENCE = [
        BUTTON_PAGE,  # Move to "No"
        BUTTON_ENTER,  # Decline to load
    ]

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)
    home = Home(ctx)
    home.wallet_descriptor()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def test_no_change_passphrase_menu(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    FINGERPRINT_NO_PASSPHRASE = "73c5da0a"

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Move to No
        BUTTON_ENTER,  # Confirm No
    ]

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)

    assert wallet.key.fingerprint == ctx.wallet.key.fingerprint

    home = Home(ctx)
    mocker.spy(home, "prompt")
    home.passphrase()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert wallet.key.fingerprint == ctx.wallet.key.fingerprint
    assert ctx.wallet.key.fingerprint_hex_str() == FINGERPRINT_NO_PASSPHRASE
    home.prompt.assert_called_once_with(
        "Add or change wallet passphrase?", ctx.display.height() // 2
    )


def test_cancel_passphrase_menu(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.pages.wallet_settings import PassphraseEditor
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Proceed on message
        BUTTON_ENTER,  # Type passphrase
        *([BUTTON_PAGE_PREV] * 2),  # Move to esc
        BUTTON_ENTER,  # Press esc
        BUTTON_ENTER,  # Confirm no passphrase
    ]

    FINGERPRINT_NO_PASSPHRASE = "73c5da0a"

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)
    assert wallet.key.fingerprint == ctx.wallet.key.fingerprint

    home = Home(ctx)
    mocker.spy(home, "prompt")
    mocker.spy(PassphraseEditor, "load_passphrase_menu")
    home.passphrase()

    assert ctx.wallet.key.fingerprint_hex_str() == FINGERPRINT_NO_PASSPHRASE
    home.prompt.assert_called_once_with(
        "Add or change wallet passphrase?", ctx.display.height() // 2
    )
    PassphraseEditor.load_passphrase_menu.assert_called_once_with(
        mocker.ANY, ctx.wallet.key.mnemonic
    )


def test_change_passphrase_menu(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    FINGERPRINT_WITH_PASSPHRASE = "a63dbf9c"

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Proceed on message
        BUTTON_ENTER,  # Type passphrase
        BUTTON_ENTER,  # Enter "a"
        BUTTON_PAGE_PREV,  # Move to Go
        BUTTON_ENTER,  # Confirm Go
        BUTTON_ENTER,  # Confirm passphrase "a"
    ]

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)

    assert wallet.key.fingerprint == ctx.wallet.key.fingerprint

    home = Home(ctx)
    home.passphrase()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert wallet.key.fingerprint != ctx.wallet.key.fingerprint
    assert ctx.wallet.key.fingerprint_hex_str() == FINGERPRINT_WITH_PASSPHRASE


def test_cancel_customize_wallet_menu(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Move to No
        BUTTON_ENTER,  # Press No
    ]

    # Wallet before customization
    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    assert wallet.key.network["name"] == "Mainnet"

    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)
    home = Home(ctx)
    home.customize()

    # Wallet after cancel customization
    # should remain the same as before
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert ctx.wallet.key.network["name"] == "Mainnet"


def test_customize_wallet_menu(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # Agree to customize
        BUTTON_ENTER,  # Enter "Network"
        BUTTON_PAGE,  # Change to "Testnet"
        BUTTON_ENTER,  # Confirm "Testnet"
        BUTTON_PAGE_PREV,  # Go to Back
        BUTTON_ENTER,  # Exit
    ]

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)
    assert ctx.wallet.key.network["name"] == "Mainnet"
    home = Home(ctx)
    home.customize()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert ctx.wallet.key.network["name"] == "Testnet"


def test_cancel_load_bip85_menu(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.pages.home_pages.bip85 import Bip85

    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        BUTTON_PAGE_PREV,  # Move to No
        BUTTON_ENTER,  # Confirm No
    ]

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)

    # Wallet before loading BIP85
    assert ctx.wallet.key.fingerprint_hex_str() == wallet.key.fingerprint_hex_str()

    home = Home(ctx)
    mocker.spy(Bip85, "export")
    home.bip85()

    # Wallet after cancel loading BIP85
    # should remain the same as before
    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert ctx.wallet.key.fingerprint_hex_str() == wallet.key.fingerprint_hex_str()

    Bip85.export.assert_not_called()


def test_load_bip85_from_wallet_menu(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    INDEX_1_B85_FINGERPRINT = "af9bc2fe"

    BTN_SEQUENCE = [
        *([BUTTON_PAGE] * 3),  # Go to BIP85
        BUTTON_ENTER,  # Enter BIP85
        BUTTON_ENTER,  # Agree
        BUTTON_ENTER,  # BIP39 Mnemonics
        BUTTON_ENTER,  # 12 words
        BUTTON_ENTER,  # Index 1
        BUTTON_PAGE_PREV,  # Move to "Go"
        BUTTON_ENTER,  # Go
        BUTTON_ENTER,  # Load words
        BUTTON_PAGE_PREV,  # Move to "< Back"
        BUTTON_ENTER,  # Leave BIP85
        *([BUTTON_PAGE] * 2),  # Move to "Back"
        BUTTON_ENTER,  # Exit
    ]

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)
    home = Home(ctx)
    # To also cover the wallet menu
    # Instead of entering directly to bip85, we enter to the wallet menu
    home.wallet()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert ctx.wallet.key.fingerprint_hex_str() == INDEX_1_B85_FINGERPRINT


def test_load_xor_not_derive(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from embit.networks import NETWORKS
    from krux.key import Key, TYPE_SINGLESIG
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BUTTON_SEQUENCE = [
        *([BUTTON_PAGE] * 4),
        BUTTON_ENTER,
        BUTTON_PAGE,
        BUTTON_ENTER,
        BUTTON_PAGE,
        BUTTON_ENTER,
    ]

    key = Key(tdata.TEST_XOR_24_WORD_MNEMONIC_1, TYPE_SINGLESIG, NETWORKS["test"])
    wallet = Wallet(key)
    ctx = create_ctx(mocker, BUTTON_SEQUENCE, wallet)
    home = Home(ctx)
    home.wallet()

    assert ctx.wallet.key.fingerprint.hex() == "e51c20a3"
    assert ctx.input.wait_for_button.call_count == len(BUTTON_SEQUENCE)


def test_load_xor_from_wallet_menu(mocker, amigo, tdata):
    from embit.networks import NETWORKS
    from krux.pages.home_pages.home import Home
    from krux.key import Key, TYPE_SINGLESIG
    from krux.wallet import Wallet
    from krux.qr import FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV

    BTN_SEQUENCE = [
        *([BUTTON_PAGE] * 4),  # Go to Mnemonic XOR
        BUTTON_ENTER,  # Enter Mnemonic XOR
        BUTTON_ENTER,  # Accept Derive
        BUTTON_PAGE_PREV,  # Go to back
        BUTTON_ENTER,  # Press Back
        BUTTON_PAGE,  # Move to Back
        BUTTON_ENTER,  # Press Back
    ]

    key = Key(
        tdata.TEST_XOR_24_WORD_MNEMONIC_1,
        TYPE_SINGLESIG,
        NETWORKS["test"],
    )
    wallet = Wallet(key)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)
    home = Home(ctx)
    home.wallet()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)
    assert ctx.wallet.key.fingerprint_hex_str() == "e51c20a3"


def test_load_address_view(mocker, amigo, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE_PREV, BUTTON_PAGE

    BTN_SEQUENCE = [
        BUTTON_ENTER,  # List receive addr
        BUTTON_ENTER,  # See first receive addr in QR
        BUTTON_ENTER,  # Exit QR display - will go to QR viewer menu options
        BUTTON_PAGE_PREV,  # Go to Back to Menu
        BUTTON_ENTER,  # Exit QR viewer
        BUTTON_PAGE_PREV,  # Go to Back list addr
        BUTTON_ENTER,  # Exit list Addr menu
        BUTTON_PAGE,  # Go to change
        BUTTON_PAGE,  # Go to Back (export hidden without SD card)
        BUTTON_ENTER,  # Exit
    ]

    # To use as display.to_lines
    def _to_lines(text):
        if isinstance(text, list):
            return text
        return text.split("\n")

    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, BTN_SEQUENCE, wallet=wallet)

    # custom display.to_lines instead of mock to increase coverage
    ctx.display.to_lines = _to_lines

    home = Home(ctx)
    home.addresses_menu()

    assert ctx.input.wait_for_button.call_count == len(BTN_SEQUENCE)


def DISABLEDtest_sign_psbt_fails_on_decrypt_kef_key_error(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE, BUTTON_PAGE_PREV
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.pages.qr_capture import QRCodeCapture
    from krux.pages import MENU_CONTINUE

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
        BUTTON_ENTER,  # go load from camera
        BUTTON_ENTER,  # confirm decrypt
        BUTTON_ENTER,  # type key
        BUTTON_PAGE,  # to "b"
        BUTTON_ENTER,  # enter "b"
        BUTTON_PAGE_PREV,  # back to "a"
        BUTTON_PAGE_PREV,  # back to Go
        BUTTON_ENTER,  # go Go
        BUTTON_ENTER,  # confirm key "b" (while "a" is correct key)
    ]
    wallet = Wallet(tdata.SINGLESIG_12_WORD_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home_ui = Home(ctx)
    assert home_ui.scan() == MENU_CONTINUE
    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    ctx.display.flash_text.assert_called_with(
        "Failed to decrypt", 248, 2000, highlight_prefix=""
    )


def test_sign_psbt(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_PMOFN, FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture
    from krux.sd_card import (
        PSBT_FILE_EXTENSION,
        B64_FILE_EXTENSION,
        SIGNED_FILE_SUFFIX,
    )
    from krux.psbt import PSBTSigner
    from tests.shared_mocks import MockFile, mock_open

    cases = [
        # Single-sig, not loaded, NO sign, Path mismatch, No print prompt
        (
            # Case 0
            tdata.SINGLESIG_SIGNING_KEY,  # 0 wallet
            None,  # 1 wallet
            tdata.P2WPKH_PSBT_B64,  # 2 capture_qr_code return 1
            FORMAT_NONE,  # 3 capture_qr_code return 2
            False,  # 4 if was NOT signed
            tdata.SIGNED_P2WPKH_PSBT_B64,  # 5
            None,  # 6 printer
            # 7 btn_seq
            [
                BUTTON_ENTER,  # Load from QR code
                BUTTON_PAGE,  # Path mismatch exit
            ],
            None,  # 8 SD avaiable
        ),
        # Single-sig, not loaded, no format => pmofn, sign, No print prompt
        (
            # Case 1
            tdata.SINGLESIG_SIGNING_KEY,  # 0 wallet
            None,  # 1 wallet
            tdata.P2WPKH_PSBT_B64,  # 2 capture_qr_code return 1
            FORMAT_NONE,  # 3 capture_qr_code return 2
            True,  # 4 if was signed!
            tdata.SIGNED_P2WPKH_PSBT_B64,  # 5
            None,  # 6 printer
            # 7 btn_seq
            [
                BUTTON_ENTER,  # Load from QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_ENTER,  # Sign to QR code
                BUTTON_ENTER,  # Dismiss QR
                BUTTON_ENTER,  # Done?
            ],
            None,  # 8 SD avaiable
        ),
        # Single-sig, not loaded, pmofn, sign, No print prompt
        (
            # Case 2
            tdata.SINGLESIG_SIGNING_KEY,
            None,
            tdata.P2WPKH_PSBT_B64,
            FORMAT_PMOFN,
            True,
            tdata.SIGNED_P2WPKH_PSBT_B64,
            None,
            [
                BUTTON_ENTER,  # Load frm QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_ENTER,  # Sign to QR code
                BUTTON_ENTER,  # Dismiss QR
                BUTTON_ENTER,  # Done?
            ],
            None,
        ),
        # Single-sig, not loaded, pmofn, sign, Print
        (
            # Case 3
            tdata.SINGLESIG_SIGNING_KEY,
            None,
            tdata.P2WPKH_PSBT_B64,
            FORMAT_PMOFN,
            True,
            tdata.SIGNED_P2WPKH_PSBT_B64,
            MockPrinter(),
            [
                BUTTON_ENTER,  # Load frm QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_ENTER,  # Sign to QR code
                BUTTON_ENTER,  # Dismiss QR
                BUTTON_ENTER,  # Print Yes
                BUTTON_ENTER,  # Done?
            ],
            None,
        ),
        # Single-sig, not loaded, pmofn, sign, Decline to print
        (
            # Case 4
            tdata.SINGLESIG_SIGNING_KEY,
            None,
            tdata.P2WPKH_PSBT_B64,
            FORMAT_PMOFN,
            True,
            tdata.SIGNED_P2WPKH_PSBT_B64,
            MockPrinter(),
            [
                BUTTON_ENTER,  # Load frm QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_ENTER,  # Sign to QR code
                BUTTON_ENTER,  # Dismiss QR
                BUTTON_PAGE,  # Print No
                BUTTON_ENTER,  # Done?
            ],
            None,
        ),
        # Single-sig, not loaded, pmofn, decline to sign
        (
            # Case 5
            tdata.SINGLESIG_SIGNING_KEY,
            None,
            tdata.P2WPKH_PSBT_B64,
            FORMAT_PMOFN,
            False,
            None,
            None,
            [
                BUTTON_ENTER,  # Load from QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_PAGE,  # Move to Sign to SD card
                BUTTON_PAGE,  # Move to Back
                BUTTON_ENTER,  # Leave
            ],
            None,
        ),
        # Single-sig, not loaded, failed to capture PSBT QR
        (
            # Case 6
            tdata.SINGLESIG_SIGNING_KEY,
            None,
            None,
            None,
            False,
            None,
            None,
            [BUTTON_ENTER],  # Load from QR code - failed
            None,
        ),
        # Multisig, not loaded, NO sign, Policy decline, No print prompt
        (
            # Case 7
            tdata.MULTISIG_SIGNING_KEY,
            None,
            tdata.P2WSH_PSBT_B64,
            FORMAT_PMOFN,
            False,
            tdata.SIGNED_P2WSH_PSBT_B64,
            None,
            [
                BUTTON_ENTER,  # Wallet not loaded, proceed?
                BUTTON_ENTER,  # Load from QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_PAGE,  # PSBT Policy Exit
            ],
            None,
        ),
        # Multisig, not loaded, decline to proceed after warning
        (
            # Case 8
            tdata.MULTISIG_SIGNING_KEY,
            None,
            tdata.P2WSH_PSBT_B64,
            FORMAT_PMOFN,
            False,
            None,
            None,
            [
                BUTTON_ENTER,  # Load from QR code
                BUTTON_PAGE,  # Wallet not loaded, proceed? No
            ],
            None,
        ),
        # Multisig, not loaded, pmofn, sign, No print prompt
        (
            # Case 9
            tdata.MULTISIG_SIGNING_KEY,
            None,
            tdata.P2WSH_PSBT_B64,
            FORMAT_PMOFN,
            True,
            tdata.SIGNED_P2WSH_PSBT_B64,
            None,
            [
                BUTTON_ENTER,  # Wallet not loaded, proceed?
                BUTTON_ENTER,  # Load from QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT Policy ACK
                BUTTON_ENTER,  # Unverified input amounts ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_ENTER,  # Sign to QR code
                BUTTON_ENTER,  # Dismiss QR
                BUTTON_ENTER,  # Done?
            ],
            None,
        ),
        # Multisig, not loaded, pmofn, sign, Print
        (
            # Case 10
            tdata.MULTISIG_SIGNING_KEY,
            None,
            tdata.P2WSH_PSBT_B64,
            FORMAT_PMOFN,
            True,
            tdata.SIGNED_P2WSH_PSBT_B64,
            MockPrinter(),
            [
                BUTTON_ENTER,  # Wallet not loaded, proceed?
                BUTTON_ENTER,  # Load from QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT Policy ACK
                BUTTON_ENTER,  # Unverified input amounts ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_ENTER,  # Sign to QR code
                BUTTON_ENTER,  # Dismiss QR
                BUTTON_ENTER,  # Print Yes
                BUTTON_ENTER,  # Done?
            ],
            None,
        ),
        # Multisig, not loaded, pmofn, sign, Decline to print
        (
            # Case 11
            tdata.MULTISIG_SIGNING_KEY,
            None,
            tdata.P2WSH_PSBT_B64,
            FORMAT_PMOFN,
            True,
            tdata.SIGNED_P2WSH_PSBT_B64,
            MockPrinter(),
            [
                BUTTON_ENTER,  # Wallet not loaded, proceed?
                BUTTON_ENTER,  # Load from QR code
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT Policy ACK
                BUTTON_ENTER,  # Unverified input amounts ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_ENTER,  # Sign to QR code
                BUTTON_ENTER,  # Dismiss QR
                BUTTON_PAGE,  # Print No
                BUTTON_ENTER,  # Done?
            ],
            None,
        ),
        # Single-sig, not loaded, load from microSD, sign to microSD
        (
            # Case 12
            tdata.SINGLESIG_SIGNING_KEY,  # 0 wallet
            None,
            tdata.P2WPKH_PSBT,
            FORMAT_NONE,
            True,
            None,
            None,  # 6 printer
            [
                BUTTON_PAGE,  # Move to "Load from SD card"
                BUTTON_ENTER,  # Load from SD card
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_PAGE,  # Move to "Sign to SD card"
                BUTTON_ENTER,  # Sign to SD card
            ],
            tdata.SIGNED_P2WPKH_PSBT_SD,  # 8 SD avaiable
        ),
        # Multisig, not loaded, load from microSD, sign, save to microSD, No print prompt
        (
            # Case 13
            tdata.MULTISIG_SIGNING_KEY,
            None,
            tdata.P2WSH_PSBT,
            FORMAT_NONE,
            True,
            None,
            None,
            [
                BUTTON_PAGE,  # Move to "Load from SD card"
                BUTTON_ENTER,  # Load from SD card
                BUTTON_ENTER,  # Wallet not loaded, proceed?
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT Policy ACK
                BUTTON_ENTER,  # Unverified input amounts ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_PAGE,  # Move to "Sign to QR SD card"
                BUTTON_ENTER,  # Sign to SD card
            ],
            tdata.SIGNED_P2WSH_PSBT_SD,  # 8 SD avaiable
        ),
        # Single-sig base64, not loaded, load from microSD, sign to microSD
        (
            # Case 14
            tdata.SINGLESIG_SIGNING_KEY,
            None,
            tdata.P2WPKH_PSBT_B64,
            FORMAT_NONE,
            True,
            None,
            None,
            [
                BUTTON_PAGE,  # Move to "Load from SD card"
                BUTTON_ENTER,  # Load from SD card
                BUTTON_ENTER,  # Path mismatch ACK
                BUTTON_ENTER,  # PSBT resume
                BUTTON_ENTER,  # output 1
                BUTTON_ENTER,  # output 2
                BUTTON_PAGE,  # move to Sign to QR
                BUTTON_PAGE,  # Move to "Sign to QR SD card"
                BUTTON_ENTER,  # Sign to SD card
            ],
            tdata.SIGNED_P2WPKH_PSBT_B64_SD,  # 8 SD avaiable
        ),
    ]
    # Case X
    # [0] Wallet
    # [1] Imported wallet descriptor (not used yet)
    # [2] PSBT Data imported from QR code or SD card
    # [3] QR code format
    # [4] Flag - Was it signed?
    # [5] Signed PSBT Data exported to QR code
    # [6] Printer
    # [7] Button Sequence
    # [8] Signed PSBT Data exported to SD card

    PSBT_FILE_NAME_NO_EXT = "test"
    PSBT_FILE_NAME = PSBT_FILE_NAME_NO_EXT + PSBT_FILE_EXTENSION
    B64_PSBT_FILE_NAME = (
        PSBT_FILE_NAME_NO_EXT + PSBT_FILE_EXTENSION + B64_FILE_EXTENSION
    )
    SIGNED_PSBT_FILE_NAME = PSBT_FILE_NAME_NO_EXT + "-signed" + PSBT_FILE_EXTENSION
    B64_SIGNED_PSBT_FILE_NAME = (
        PSBT_FILE_NAME_NO_EXT + "-signed" + PSBT_FILE_EXTENSION + B64_FILE_EXTENSION
    )

    # To use as display.to_lines
    def _to_lines(text):
        if isinstance(text, list):
            return text
        return text.split("\n")

    # Mock for SDHandler
    mocker.patch(
        "os.listdir",
        return_value=["somefile", "otherfile"],
    )

    psbt_signer_init = mocker.spy(PSBTSigner, "__init__")
    num = 0
    for case in cases:
        print("test_sign_psbt", num)
        wallet = Wallet(case[0])
        if case[1] is not None:
            wallet.load(case[1], FORMAT_PMOFN)
            assert wallet.has_change_addr()

        ctx = create_ctx(mocker, case[7], wallet, case[6])

        # custom display.to_lines to increase coverage
        ctx.display.to_lines = _to_lines
        home = Home(ctx)
        mocker.patch.object(
            QRCodeCapture, "qr_capture_loop", new=lambda self: (case[2], case[3])
        )
        qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
        mocker.patch.object(
            home,
            "display_qr_codes",
            new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
        )
        mocker.spy(home, "display_qr_codes")
        if case[6]:
            mock_send_to_printer = mocker.patch(
                "krux.pages.print_page.PrintPage._send_qr_to_printer"
            )

        # case SD available
        if case[8] is not None:
            mocker.patch.object(home, "has_sd_card", new=lambda: True)
            mock_utils = mocker.patch("krux.pages.utils.Utils")
            mock_file = MockFile(case[2])
            mocker.patch("builtins.open", mock_open(mock_file))
            if num == 12:  # test a B64 .psbt.txt file extension
                mock_utils.return_value.load_file.return_value = (
                    B64_PSBT_FILE_NAME,
                    None,
                )
                mock_set_filename = mocker.patch(
                    "krux.pages.file_operations.SaveFile.set_filename",
                    return_value=B64_SIGNED_PSBT_FILE_NAME,
                )
            else:
                mock_utils.return_value.load_file.return_value = (PSBT_FILE_NAME, None)
                mock_set_filename = mocker.patch(
                    "krux.pages.file_operations.SaveFile.set_filename",
                    return_value=SIGNED_PSBT_FILE_NAME,
                )
        signers_before = psbt_signer_init.call_count
        home.scan()

        assert ctx.input.wait_for_button.call_count == len(case[7])
        if num == 8:  # declined the warning after the scan: never parsed
            assert psbt_signer_init.call_count == signers_before

        loaded_via_sd = (
            len(case[7]) > 1
            and case[7][0] == BUTTON_PAGE
            and case[7][1] == BUTTON_ENTER
        )
        if loaded_via_sd:
            qr_capturer.assert_not_called()

        if case[4] and case[8] is None:  # if signed from/to QR codes
            home.display_qr_codes.assert_called_once_with(case[5], FORMAT_PMOFN)

        if case[8] is not None:  # if signed from/to SD card
            mock_utils.return_value.load_file.assert_called_once_with(
                prompt=False,
                only_get_filename=True,
            )
            if num == 12:  # test a B64 .psbt.txt file extension
                mock_set_filename.assert_called_once_with(
                    PSBT_FILE_NAME_NO_EXT,
                    "QRCode",
                    SIGNED_FILE_SUFFIX,
                    PSBT_FILE_EXTENSION + B64_FILE_EXTENSION,
                )
            else:
                mock_set_filename.assert_called_once_with(
                    PSBT_FILE_NAME,
                    "QRCode",
                    SIGNED_FILE_SUFFIX,
                    PSBT_FILE_EXTENSION,
                )
            assert mock_file.write_data == case[8]
            home.display_qr_codes.assert_not_called()

        if case[6] is not None:  # if has printer
            if case[7][-2] == BUTTON_ENTER:  # if printed
                mock_send_to_printer.assert_called()
            else:  # if declined to print
                mock_send_to_printer.assert_not_called()

        num += 1

    # TODO: Create cross test cases: Load from QR code, sign, save to SD card and vice versa
    # TODO: Import wallet descriptor and test signing


def test_psbt_warnings(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.sd_card import (
        PSBT_FILE_EXTENSION,
        B64_FILE_EXTENSION,
        SIGNED_FILE_SUFFIX,
    )
    from krux.settings import THIN_SPACE
    from krux.key import FINGERPRINT_SYMBOL

    PSBT_FILE_NAME = "test.psbt"
    SIGNED_PSBT_FILE_NAME = "test-signed.psbt"

    wallet = Wallet(tdata.MULTISIG_SIGNING_KEY)

    btn_seq = [
        BUTTON_PAGE,  # Move to "Load from SD card"
        BUTTON_ENTER,  # Load from SD card
        BUTTON_ENTER,  # Wallet not loaded, proceed?
        BUTTON_ENTER,  # Path mismatch ACK
        BUTTON_ENTER,  # PSBT Policy ACK
        BUTTON_ENTER,  # Unverified input amounts ACK
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_ENTER,  # output 2
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_PAGE,  # Move to "Sign to QR SD card"
        BUTTON_ENTER,  # Sign to SD card
    ]

    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)

    mocker.spy(home, "display_qr_codes")
    mocker.spy(ctx.display, "draw_centered_text")

    # SD available
    mocker.patch.object(home, "has_sd_card", new=lambda: True)
    mock_utils = mocker.patch("krux.pages.utils.Utils")
    mock_utils.return_value.load_file.return_value = (PSBT_FILE_NAME, None)
    # Mock for reading from input file
    mock_open_read = mocker.mock_open(read_data=tdata.P2WSH_PSBT)
    # Mock for writing to output file
    mock_open_write = mocker.mock_open()
    # Ensure the write method returns the number of bytes written
    mock_open_write.return_value.write.side_effect = lambda x: len(x)
    mocker.patch(
        "builtins.open",
        side_effect=[mock_open_read.return_value, mock_open_write.return_value],
    )
    mock_set_filename = mocker.patch(
        "krux.pages.file_operations.SaveFile.set_filename",
        return_value=SIGNED_PSBT_FILE_NAME,
    )

    # Wallet output descriptor not loaded
    assert ctx.wallet.is_loaded() == wallet.is_loaded() == False

    # Wallet is multisig
    assert ctx.wallet.is_multisig() == wallet.is_multisig() == True

    home.scan()

    # all inputs were used/consumed
    assert ctx.input.wait_for_button.call_count == len(btn_seq)

    # Multisig with wallet output descriptor not loaded had to show a warning
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Wallet output descriptor not found.\n\nSome checks cannot be performed.",
                highlight_prefix=":",
            )
        ]
    )

    # These two calls must have occured in sequence
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Path mismatch\nWallet: m/48h/0h/0h/2h\nPSBT: m/48h/1h/0h/2h",
                highlight_prefix=":",
            ),
            mocker.call(
                "PSBT policy:\np2wsh\n2 of 3\n"
                + FINGERPRINT_SYMBOL
                + THIN_SPACE
                + "26bb83c4\n"
                + FINGERPRINT_SYMBOL
                + THIN_SPACE
                + "0208cb77\n"
                + FINGERPRINT_SYMBOL
                + THIN_SPACE
                + "73c5da0a"
            ),
        ]
    )

    # signed from/to SD card
    mock_utils.return_value.load_file.assert_called_once_with(
        prompt=False,
        only_get_filename=True,
    )
    mock_set_filename.assert_called_once_with(
        PSBT_FILE_NAME,
        "QRCode",
        SIGNED_FILE_SUFFIX,
        PSBT_FILE_EXTENSION,
    )

    # no qrcode
    home.display_qr_codes.assert_not_called()


def test_psbt_warnings_taproot_miniscript(mocker, m5stickv, psbt_tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.key import Key, NETWORKS, TYPE_MINISCRIPT, P2TR, FINGERPRINT_SYMBOL
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.sd_card import (
        PSBT_FILE_EXTENSION,
        B64_FILE_EXTENSION,
        SIGNED_FILE_SUFFIX,
    )
    from krux.settings import THIN_SPACE

    PSBT_FILE_NAME = "test.psbt"
    SIGNED_PSBT_FILE_NAME = "test-signed.psbt"

    wallet = Wallet(
        # Use mainnet key with testnet psbt to trigger a path mismatch warning
        Key(
            psbt_tdata.TEST_MNEMONIC,
            TYPE_MINISCRIPT,
            NETWORKS["main"],
            script_type=P2TR,
        )
    )

    btn_seq = [
        BUTTON_PAGE,  # Move to "Load from SD card"
        BUTTON_ENTER,  # Load from SD card
        BUTTON_ENTER,  # Wallet not loaded, proceed?
        BUTTON_ENTER,  # Path mismatch ACK
        BUTTON_ENTER,  # PSBT Policy ACK
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_PAGE,  # Move to "Sign to QR SD card"
        BUTTON_ENTER,  # Sign to SD card
    ]

    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)

    mocker.spy(home, "display_qr_codes")
    mocker.spy(ctx.display, "draw_centered_text")

    # SD available
    mocker.patch.object(home, "has_sd_card", new=lambda: True)
    mock_utils = mocker.patch("krux.pages.utils.Utils")
    mock_utils.return_value.load_file.return_value = (PSBT_FILE_NAME, None)
    # Mock for reading from input file
    mock_open_read = mocker.mock_open(read_data=psbt_tdata.RECOV_M_TR_PSBT)
    # Mock for writing to output file
    mock_open_write = mocker.mock_open()
    # Ensure the write method returns the number of bytes written
    mock_open_write.return_value.write.side_effect = lambda x: len(x)
    mocker.patch(
        "builtins.open",
        side_effect=[mock_open_read.return_value, mock_open_write.return_value],
    )
    mock_set_filename = mocker.patch(
        "krux.pages.file_operations.SaveFile.set_filename",
        return_value=SIGNED_PSBT_FILE_NAME,
    )

    # Wallet output descriptor not loaded
    assert ctx.wallet.is_loaded() == wallet.is_loaded() == False

    # Wallet is multisig
    assert ctx.wallet.is_miniscript() == wallet.is_miniscript() == True

    home.scan()

    # all inputs were used/consumed
    print(ctx.input.wait_for_button.call_count, len(btn_seq))
    assert ctx.input.wait_for_button.call_count == len(btn_seq)

    # Wallet output descriptor not loaded had to show a warning
    print(ctx.display.draw_centered_text.mock_calls)
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Wallet output descriptor not found.\n\nSome checks cannot be performed.",
                highlight_prefix=":",
            )
        ]
    )

    # These two calls must have occured in sequence
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Path mismatch\nWallet: m/48h/0h/0h/2h\nPSBT: m/48h/1h/0h/2h",
                highlight_prefix=":",
            ),
            mocker.call(
                "PSBT policy:\np2tr"
                + "\n"
                + FINGERPRINT_SYMBOL
                + THIN_SPACE
                + "02e8bff2"
                + "\n"
                + FINGERPRINT_SYMBOL
                + THIN_SPACE
                + "73c5da0a"
            ),
        ]
    )

    # signed from/to SD card
    mock_utils.return_value.load_file.assert_called_once_with(
        prompt=False,
        only_get_filename=True,
    )
    mock_set_filename.assert_called_once_with(
        PSBT_FILE_NAME,
        "QRCode",
        SIGNED_FILE_SUFFIX,
        PSBT_FILE_EXTENSION,
    )

    # no qrcode
    home.display_qr_codes.assert_not_called()


def test_sign_wrong_key(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    btn_seq = [
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_ENTER,  # output 2
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_ENTER,  # Sign to QR code
    ]
    wallet = Wallet(tdata.SINGLESIG_12_WORD_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (tdata.P2WPKH_PSBT_B64, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )
    mocker.spy(home, "display_qr_codes")

    # Wrong key, will raise error "cannot sign"
    with pytest.raises(ValueError):
        home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    qr_capturer.assert_called_once()

    # ERROR raised: no qrcode
    home.display_qr_codes.assert_not_called()


def test_sign_review_3_times(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    btn_seq = [
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_ENTER,  # output 2
        BUTTON_ENTER,  # REVIEW
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_ENTER,  # output 2
        BUTTON_ENTER,  # REVIEW
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_ENTER,  # output 2
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_ENTER,  # Sign to QR code
    ]
    wallet = Wallet(tdata.SINGLESIG_12_WORD_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (tdata.P2WPKH_PSBT_B64, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )
    mocker.spy(home, "display_qr_codes")

    # Wrong key, will raise error "cannot sign"
    with pytest.raises(ValueError):
        home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    qr_capturer.assert_called_once()

    # ERROR raised: no qrcode
    home.display_qr_codes.assert_not_called()


def test_sign_cancel_zeroes_fingerprint(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_PMOFN, FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    btn_seq = [
        BUTTON_PAGE,  # Cancel fingerprint missing
    ]
    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (tdata.P2WPKH_PSBT_B64_ZEROES_FINGERPRINT, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )
    mocker.spy(home, "display_qr_codes")

    home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)

    qr_capturer.assert_called_once()

    # NOT Signed
    home.display_qr_codes.assert_not_called()


def test_sign_zeroes_fingerprint(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_PMOFN, FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    btn_seq = [
        BUTTON_ENTER,  # Confirm fingerprint missing
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_ENTER,  # output 2
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_ENTER,  # Sign to QR code
        BUTTON_ENTER,  # Dismiss QR
        BUTTON_ENTER,  # Done?
    ]
    wallet = Wallet(tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (tdata.P2WPKH_PSBT_B64_ZEROES_FINGERPRINT, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )
    mocker.spy(home, "display_qr_codes")

    home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)

    qr_capturer.assert_called_once()

    # Signed normally even with zeroes in fingerprint
    home.display_qr_codes.assert_called_once_with(
        tdata.SIGNED_P2WPKH_PSBT_B64, FORMAT_PMOFN
    )


def test_sign_p2tr_zeroes_fingerprint(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.sd_card import (
        PSBT_FILE_EXTENSION,
        B64_FILE_EXTENSION,
        SIGNED_FILE_SUFFIX,
    )

    PSBT_FILE_NAME = "test.psbt"
    SIGNED_PSBT_FILE_NAME = "test-signed.psbt"

    btn_seq = [
        BUTTON_PAGE,  # Move to "Load from SD card"
        BUTTON_ENTER,  # Load from SD card
        BUTTON_ENTER,  # Confirm fingerprint missing
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_PAGE,  # Move to "Sign to QR SD card"
        BUTTON_ENTER,  # Sign to SD card
    ]

    # Mock for SDHandler
    mocker.patch(
        "os.listdir",
        return_value=["somefile", "otherfile"],
    )

    wallet = Wallet(tdata.SINGLESIG_ACTION_KEY_TEST)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)

    mocker.spy(home, "display_qr_codes")
    mocker.spy(ctx.display, "draw_centered_text")

    # SD available
    mocker.patch.object(home, "has_sd_card", new=lambda: True)
    mock_utils = mocker.patch("krux.pages.utils.Utils")
    mock_utils.return_value.load_file.return_value = (PSBT_FILE_NAME, None)
    # Mock for reading from input file
    mock_open_read = mocker.mock_open(read_data=tdata.P2TR_PSBT_BIN_ZEROES_FINGERPRINT)
    # Mock for writing to output file
    mock_open_write = mocker.mock_open()
    # Ensure the write method returns the number of bytes written
    mock_open_write.return_value.write.side_effect = lambda x: len(x)
    mocker.patch(
        "builtins.open",
        side_effect=[mock_open_read.return_value, mock_open_write.return_value],
    )
    mock_set_filename = mocker.patch(
        "krux.pages.file_operations.SaveFile.set_filename",
        return_value=SIGNED_PSBT_FILE_NAME,
    )

    home.scan()

    # all inputs were used/consumed
    assert ctx.input.wait_for_button.call_count == len(btn_seq)

    # signed from/to SD card
    mock_utils.return_value.load_file.assert_called_once_with(
        prompt=False,
        only_get_filename=True,
    )
    mock_set_filename.assert_called_once_with(
        PSBT_FILE_NAME,
        "QRCode",
        SIGNED_FILE_SUFFIX,
        PSBT_FILE_EXTENSION,
    )

    # Get the mock file handle for writing
    handle_write = mock_open_write()
    # # Embit will write the signed PSBT to the output file in chunks. Capture all write calls
    written_data = b"".join(call.args[0] for call in handle_write.write.call_args_list)
    assert written_data == tdata.SIGNED_P2TR_PSBT_BIN_SD


def test_cancel_sign_high_fee(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    btn_seq = [
        BUTTON_ENTER,  # Path mismatch ACK
        BUTTON_PAGE,  # High fees EXIT
    ]
    wallet = Wallet(tdata.SINGLESIG_ACTION_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (tdata.P2WPKH_HIGH_FEE_PSBT, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )

    home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    qr_capturer.assert_called_once()

    # These three calls must have occured in sequence
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Path mismatch\nWallet: m/84h/0h/0h\nPSBT: m/84h/1h/0h",
                highlight_prefix=":",
            ),
            mocker.call("Processing…"),
            mocker.call(
                "Warning: High fees!\n799.7% of the amount.", highlight_prefix=":"
            ),
        ]
    )


def test_sign_high_fee(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    btn_seq = [
        BUTTON_ENTER,  # Path mismatch ACK
        BUTTON_ENTER,  # High fees ACK
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_ENTER,  # Sign to QR code
        BUTTON_ENTER,  # Dismiss QR
        BUTTON_ENTER,  # Done?
    ]
    wallet = Wallet(tdata.SINGLESIG_ACTION_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (tdata.P2WPKH_HIGH_FEE_PSBT, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )

    home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    qr_capturer.assert_called_once()

    # These three calls must have occured in sequence
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Path mismatch\nWallet: m/84h/0h/0h\nPSBT: m/84h/1h/0h",
                highlight_prefix=":",
            ),
            mocker.call("Processing…"),
            mocker.call(
                "Warning: High fees!\n799.7% of the amount.", highlight_prefix=":"
            ),
        ]
    )


def test_sign_self(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    psbt_action_key = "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"

    btn_seq = [
        BUTTON_ENTER,  # Path mismatch ACK
        BUTTON_ENTER,  # High fees ACK
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_ENTER,  # Sign to QR code
        BUTTON_ENTER,  # Dismiss QR
        BUTTON_ENTER,  # Done?
    ]
    wallet = Wallet(tdata.SINGLESIG_ACTION_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (psbt_action_key, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )

    home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    qr_capturer.assert_called_once()

    # These three calls must have occured in sequence
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Path mismatch\nWallet: m/84h/0h/0h\nPSBT: m/84h/1h/0h",
                highlight_prefix=":",
            ),
            mocker.call("Processing…"),
            mocker.call(
                "Warning: High fees!\n799.7% of the amount.", highlight_prefix=":"
            ),
        ]
    )


def test_sign_spent_and_self(mocker, m5stickv, tdata):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE
    from krux.pages.qr_capture import QRCodeCapture

    psbt_action_key = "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"

    btn_seq = [
        BUTTON_ENTER,  # Path mismatch ACK
        BUTTON_ENTER,  # High fees ACK
        BUTTON_ENTER,  # PSBT resume
        BUTTON_ENTER,  # output 1 spend
        BUTTON_ENTER,  # output 2 self
        BUTTON_PAGE,  # move to Sign to QR
        BUTTON_ENTER,  # Sign to QR code
        BUTTON_ENTER,  # Dismiss QR
        BUTTON_ENTER,  # Done?
    ]
    wallet = Wallet(tdata.SINGLESIG_ACTION_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(
        QRCodeCapture,
        "qr_capture_loop",
        new=lambda self: (psbt_action_key, FORMAT_NONE),
    )
    qr_capturer = mocker.spy(QRCodeCapture, "qr_capture_loop")
    mocker.patch.object(
        home,
        "display_qr_codes",
        new=lambda data, qr_format, title=None: ctx.input.wait_for_button(),
    )

    home.scan()

    assert ctx.input.wait_for_button.call_count == len(btn_seq)
    qr_capturer.assert_called_once()

    # These three calls must have occured in sequence
    ctx.display.draw_centered_text.assert_has_calls(
        [
            mocker.call(
                "Warning: Path mismatch\nWallet: m/84h/0h/0h\nPSBT: m/84h/1h/0h",
                highlight_prefix=":",
            ),
            mocker.call("Processing…"),
            mocker.call(
                "Warning: High fees!\n235.9% of the amount.", highlight_prefix=":"
            ),
        ]
    )


def test_unverified_amounts_warning(mocker, m5stickv):
    """The warning must be shown and must abort signing when declined"""
    from krux.pages.home_pages.home import Home
    from krux.input import BUTTON_ENTER, BUTTON_PAGE

    class FakeSigner:
        def __init__(self, unverified):
            self.unverified = unverified

        def unverified_input_amounts(self):
            return self.unverified

    # Declined
    ctx = create_ctx(mocker, [BUTTON_PAGE])
    home = Home(ctx)
    mocker.spy(ctx.display, "draw_centered_text")
    assert home._unverified_amounts_psbt_warn(FakeSigner(True)) is False
    shown = ctx.display.draw_centered_text.call_args[0][0]
    assert "Unverified input amounts!" in shown
    assert "The fee shown may be lower than the real fee." in shown

    # Accepted
    ctx = create_ctx(mocker, [BUTTON_ENTER])
    home = Home(ctx)
    assert home._unverified_amounts_psbt_warn(FakeSigner(True)) is True

    # Nothing to warn about, no prompt consumed
    ctx = create_ctx(mocker, [])
    home = Home(ctx)
    mocker.spy(ctx.display, "draw_centered_text")
    assert home._unverified_amounts_psbt_warn(FakeSigner(False)) is True
    assert ctx.display.draw_centered_text.call_count == 0


def test_distant_index_warning(mocker, m5stickv):
    """The warning lists the paths and must abort signing when declined"""
    from krux.pages.home_pages.home import Home
    from krux.input import BUTTON_ENTER, BUTTON_PAGE

    class FakeSigner:
        def __init__(self, paths):
            self.distant_paths = paths

    # Declined
    ctx = create_ctx(mocker, [BUTTON_PAGE])
    home = Home(ctx)
    mocker.spy(ctx.display, "draw_centered_text")
    assert (
        home._distant_index_psbt_warn(FakeSigner(["1/123456789", "0/99999"])) is False
    )
    shown = ctx.display.draw_centered_text.call_args[0][0]
    assert "Distant address!" in shown
    assert "1/123456789, 0/99999" in shown
    assert "Your wallet may not find it." in shown

    # Accepted
    ctx = create_ctx(mocker, [BUTTON_ENTER])
    home = Home(ctx)
    assert home._distant_index_psbt_warn(FakeSigner(["1/123456789"])) is True

    # Nothing to warn about, no prompt consumed
    ctx = create_ctx(mocker, [])
    home = Home(ctx)
    mocker.spy(ctx.display, "draw_centered_text")
    assert home._distant_index_psbt_warn(FakeSigner([])) is True
    assert ctx.display.draw_centered_text.call_count == 0


def test_is_psbt_data_accepts_psbts(mocker, m5stickv, tdata):
    import base43
    from uUR import UR, Types
    from krux.baseconv import base_encode
    from krux.pages.home_pages.home import _is_psbt_data

    raw = tdata.P2WPKH_PSBT
    assert _is_psbt_data(raw)  # raw / BBQr P
    assert _is_psbt_data(tdata.P2WPKH_PSBT_B64)  # base64 str
    assert _is_psbt_data(tdata.P2WPKH_PSBT_B64.encode())  # base64 bytes
    assert _is_psbt_data(base_encode(raw, 58))  # base58
    assert _is_psbt_data(base43.encode(raw))  # base43 (Electrum)
    assert _is_psbt_data(UR("crypto-psbt", Types.psbt_to_cbor(raw)))
    assert _is_psbt_data(UR("psbt", Types.psbt_to_cbor(raw)))


def test_is_psbt_data_rejects_messages(mocker, m5stickv):
    from uUR import UR
    from krux.pages.home_pages.home import _is_psbt_data

    for msg in [
        "hello world",
        b"hello world",
        "HELLO",  # valid base43, decodes to non-PSBT bytes
        "1af9487b14714080ce5556b4455fd06c4e0a5f719d8c0ea2b5a884e5ebfc6de7",
        # hex hash with no 0: valid base58, decodes to non-PSBT bytes
        "1af9487b14714181ce5556b4455fd16c4e1a5f719d8c1ea2b5a884e5ebfc6de7",
        b"\x1a\xf9" * 16,
        "signmessage m/84h/1h/0h/0/0 ascii:hello",
        "",
    ]:
        assert not _is_psbt_data(msg), msg
    assert not _is_psbt_data(UR("crypto-output", b"\xa0"))
    assert not _is_psbt_data(UR("bytes", b"\xff"))  # not valid CBOR


def test_is_psbt_file(mocker, m5stickv, tdata):
    from unittest.mock import mock_open
    from krux.pages.home_pages.home import _is_psbt_file

    assert _is_psbt_file("tx.psbt")
    assert _is_psbt_file("TX.PSBT.TXT")
    mocker.patch("builtins.open", mock_open(read_data=tdata.P2WPKH_PSBT))
    assert _is_psbt_file("tx.bin")
    mocker.patch("builtins.open", mock_open(read_data=tdata.P2WPKH_PSBT_B64.encode()))
    assert _is_psbt_file("tx.txt")  # base64 PSBT in a plain .txt
    mocker.patch("builtins.open", mock_open(read_data=b"hello world"))
    assert not _is_psbt_file("note.txt")  # .txt alone must not force PSBT
    mocker.patch("builtins.open", side_effect=OSError)
    assert not _is_psbt_file("gone.txt")


def _sign_home(mocker, tdata, btn_seq, sd, key=None):
    from krux.pages.home_pages.home import Home
    from krux.wallet import Wallet

    wallet = Wallet(key or tdata.SINGLESIG_SIGNING_KEY)
    ctx = create_ctx(mocker, btn_seq, wallet)
    home = Home(ctx)
    mocker.patch.object(home, "has_sd_card", return_value=sd)
    sign_message = mocker.patch(
        "krux.pages.home_pages.sign_message_ui.SignMessage.sign_message",
        return_value=0,
    )
    return ctx, home, sign_message


def _patch_camera(mocker, data, qr_format):
    from krux.pages.qr_capture import QRCodeCapture

    mocker.patch.object(
        QRCodeCapture, "qr_capture_loop", new=lambda self: (data, qr_format)
    )


def _scan_home(mocker, tdata, btn_seq=None, sd=False):
    ctx, home, sign_message = _sign_home(mocker, tdata, btn_seq or [], sd)
    mocker.patch.object(home, "sign_psbt", return_value=0)
    load_wallet = mocker.patch(
        "krux.pages.home_pages.wallet_descriptor.WalletDescriptor.load_wallet",
        return_value=0,
    )
    verify_address = mocker.patch(
        "krux.pages.home_pages.addresses.Addresses.verify_address", return_value=0
    )
    return ctx, home, sign_message, load_wallet, verify_address


def _patch_sd(mocker, filename, content=b""):
    """Patches the SD file browser to pick filename, which holds content"""
    from unittest.mock import mock_open

    mocker.patch("os.listdir", return_value=[])
    mocker.patch("builtins.open", mock_open(read_data=content))
    return mocker.patch(
        "krux.pages.utils.Utils.load_file", return_value=(filename, None)
    )


def test_scan_dispatches_psbt_from_camera(mocker, m5stickv, tdata):
    from krux.qr import FORMAT_PMOFN

    ctx, home, sign_message, _, _ = _scan_home(mocker, tdata)
    _patch_camera(mocker, tdata.P2WPKH_PSBT_B64, FORMAT_PMOFN)

    assert home.scan() == 0
    home.sign_psbt.assert_called_once_with(tdata.P2WPKH_PSBT_B64, FORMAT_PMOFN, "")
    sign_message.assert_not_called()


def test_scan_dispatches_message_from_camera(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, _, _ = _scan_home(mocker, tdata, [BUTTON_ENTER])
    _patch_camera(mocker, "hello world", FORMAT_NONE)

    home.scan()
    sign_message.assert_called_once_with("hello world", FORMAT_NONE, "")
    home.sign_psbt.assert_not_called()


def test_scan_rejects_unknown_ur(mocker, m5stickv, tdata):
    from uUR import UR
    from krux.qr import FORMAT_UR

    ctx, home, sign_message, _, _ = _scan_home(mocker, tdata)
    _patch_camera(mocker, UR("crypto-hdkey", b"\xa0"), FORMAT_UR)

    home.scan()
    assert flashed(ctx, "Failed to load")
    home.sign_psbt.assert_not_called()
    sign_message.assert_not_called()


def test_scan_broken_psbt_never_signs_message(mocker, m5stickv, tdata):
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message = _sign_home(mocker, tdata, [], False)
    _patch_camera(mocker, "cHNidP8garbage", FORMAT_NONE)

    with pytest.raises(ValueError):
        home.scan()
    sign_message.assert_not_called()


def test_scan_broken_psbt_file_never_signs_message(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE

    ctx, home, sign_message = _sign_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "bad.psbt", b"garbage")

    with pytest.raises(ValueError):
        home.scan()
    sign_message.assert_not_called()


def test_scan_dispatches_psbt_from_sd(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, _, _ = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    load_file = _patch_sd(mocker, "tx.bin", tdata.P2WPKH_PSBT)

    home.scan()
    load_file.assert_called_once_with(prompt=False, only_get_filename=True)
    home.sign_psbt.assert_called_once_with(None, FORMAT_NONE, "tx.bin")
    sign_message.assert_not_called()


def test_scan_dispatches_message_from_sd(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, _, _ = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "note.txt", b"hello world")

    home.scan()
    sign_message.assert_called_once_with(b"hello world", FORMAT_NONE, "note.txt")
    home.sign_psbt.assert_not_called()


def test_scan_sd_read_oserror(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.pages import MENU_CONTINUE

    ctx, home, sign_message = _sign_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "note.txt")
    mocker.patch("krux.pages.home_pages.home._is_psbt_file", return_value=False)
    mocker.patch("krux.sd_card.SDHandler.read_binary", side_effect=OSError)

    assert home.scan() == MENU_CONTINUE
    assert flashed(ctx, "Failed to load")
    sign_message.assert_not_called()


def test_scan_sd_read_memoryerror(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.pages import MENU_CONTINUE

    ctx, home, sign_message = _sign_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "big.bmp")
    mocker.patch("krux.pages.home_pages.home._is_psbt_file", return_value=False)
    mocker.patch("krux.sd_card.SDHandler.read_binary", side_effect=MemoryError)

    assert home.scan() == MENU_CONTINUE
    assert flashed(ctx, "Failed to load")
    sign_message.assert_not_called()


def test_scan_sd_back_is_silent(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.pages import MENU_CONTINUE

    ctx, home, sign_message = _sign_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "")

    assert home.scan() == MENU_CONTINUE
    assert_not_flashed(ctx, "Failed to load")
    sign_message.assert_not_called()


def test_pre_load_psbt_warn_clears_display(mocker, m5stickv, tdata):
    from krux.input import BUTTON_PAGE

    ctx, home, _ = _sign_home(
        mocker, tdata, [BUTTON_PAGE], False, tdata.MULTISIG_SIGNING_KEY
    )

    assert home._pre_load_psbt_warn() is False
    names = [c[0] for c in ctx.display.method_calls]
    assert "clear" in names
    assert names.index("clear") < names.index("draw_centered_text")


def test_sign_menu_hides_sd_without_card(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.pages import MENU_CONTINUE

    ctx, home, _ = _sign_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_PAGE, BUTTON_ENTER], False
    )
    signer = mocker.MagicMock()

    # Review Again > Sign to QR code > Back (no "Sign to SD card" in between)
    assert home._sign_menu(signer, "", []) == MENU_CONTINUE
    signer.sign.assert_not_called()
    assert ctx.input.wait_for_button.call_count == 3


XPUB_DESC = (
    "wpkh([00000000/84h/0h/0h]xpub6CatWdiZiodmUeTDp8LT5or8nmbKNcuyvz7WyksVFkKB4RHwCD3"
    "XyuvPEbvqAQY3rAPshWcMLoP2fMFMKHPJ4ZeZXYVUhLv1VMrjPC7PW6V/<0;1>/*)"
)
HASH64 = "a" * 63 + "1"


def test_is_descriptor_text_true(m5stickv):
    from krux.pages.home_pages.home import _is_descriptor_text

    for text in (
        XPUB_DESC,
        "wsh(sortedmulti(2,xpubA/0/*,xpubB/0/*))",
        "tr(xpubA/0/*)",
        "sh(wpkh(xpubA/0/*))",
        "pkh(xpubA/0/*)",
        '{"label": "x", "descriptor": "wpkh(xpubA/0/*)"}',
        "  \n" + XPUB_DESC,
        "WPKH(xpubA)",
    ):
        assert _is_descriptor_text(text), text


def test_is_descriptor_text_false(m5stickv):
    from krux.pages.home_pages.home import _is_descriptor_text

    for text in (
        "hello",
        "wsh is fine",
        "signmessage m/84h/0h/0h/0/0 ascii:hi",
        HASH64,
        "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq",
        '{"foo": 1}',
        "",
    ):
        assert not _is_descriptor_text(text), text


BC1_ADDR = "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq"


def test_scan_dispatches_descriptor_from_camera(mocker, m5stickv, tdata):
    from krux.qr import FORMAT_PMOFN

    ctx, home, sign_message, load_wallet, verify_address = _scan_home(mocker, tdata)
    _patch_camera(mocker, XPUB_DESC, FORMAT_PMOFN)

    assert home.scan() == 0
    load_wallet.assert_called_once_with(XPUB_DESC, FORMAT_PMOFN, False)
    sign_message.assert_not_called()
    verify_address.assert_not_called()
    home.sign_psbt.assert_not_called()


def test_scan_dispatches_descriptor_ur_from_camera(mocker, m5stickv, tdata):
    from uUR import UR
    from krux.qr import FORMAT_UR

    for ur_type in ("crypto-output", "crypto-account"):
        ctx, home, sign_message, load_wallet, _ = _scan_home(mocker, tdata)
        ur = UR(ur_type, b"\xa0")
        _patch_camera(mocker, ur, FORMAT_UR)

        home.scan()
        load_wallet.assert_called_once_with(ur, FORMAT_UR, False)
        sign_message.assert_not_called()
        assert_not_flashed(ctx, "Failed to load")


def test_scan_dispatches_address_from_camera(mocker, m5stickv, tdata):
    from krux.qr import FORMAT_NONE

    for text in (
        BC1_ADDR,
        BC1_ADDR.upper(),
        "bitcoin:" + BC1_ADDR + "?amount=1",
        "tb1qw508d6qejxtdg4y5r3zarvary0c5xw7kxpjzsx",
        "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2",
        "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy",
        "mipcBbFg9gMiCh81Kj8tqqdgoZub1ZJRfn",
    ):
        ctx, home, sign_message, load_wallet, verify_address = _scan_home(mocker, tdata)
        _patch_camera(mocker, text, FORMAT_NONE)

        assert home.scan() == 0
        verify_address.assert_called_once_with(text)
        sign_message.assert_not_called()
        load_wallet.assert_not_called()


def test_scan_plain_lookalikes_go_to_message(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER
    from krux.qr import FORMAT_NONE

    for text in (
        "bc1 is cool",
        "wsh is fine",
        HASH64,
        "bc1",
        "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN0",  # bad checksum, e.g. a nonce
        "Policy: be nice",
    ):
        ctx, home, sign_message, load_wallet, verify_address = _scan_home(
            mocker, tdata, [BUTTON_ENTER]
        )
        _patch_camera(mocker, text, FORMAT_NONE)

        home.scan()
        sign_message.assert_called_once_with(text, FORMAT_NONE, "")
        load_wallet.assert_not_called()
        verify_address.assert_not_called()


def test_scan_dispatches_descriptor_from_sd(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, load_wallet, _ = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "w.txt", XPUB_DESC.encode())

    home.scan()
    load_wallet.assert_called_once_with(XPUB_DESC, FORMAT_NONE, True)
    sign_message.assert_not_called()


def test_scan_undecodable_bytes_go_to_message(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, load_wallet, verify_address = _scan_home(
        mocker, tdata, [BUTTON_ENTER]
    )
    _patch_camera(mocker, b"\xff\xfe\x00\x80", FORMAT_NONE)

    home.scan()
    sign_message.assert_called_once_with(b"\xff\xfe\x00\x80", FORMAT_NONE, "")
    load_wallet.assert_not_called()
    verify_address.assert_not_called()


def test_scan_load_method_back(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.pages import MENU_CONTINUE

    # Load from camera > Load from SD card > Back
    ctx, home, sign_message, load_wallet, _ = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_PAGE, BUTTON_ENTER], True
    )
    load_file = _patch_sd(mocker, "note.txt")

    assert home.scan() == MENU_CONTINUE
    load_file.assert_not_called()
    sign_message.assert_not_called()
    load_wallet.assert_not_called()


def test_scan_back_returns_continue_without_flash(mocker, m5stickv, tdata):
    from krux.pages import MENU_CONTINUE

    ctx, home, sign_message, load_wallet, verify_address = _scan_home(mocker, tdata)
    _patch_camera(mocker, None, None)

    assert home.scan() == MENU_CONTINUE
    assert_not_flashed(ctx, "Failed to load")
    sign_message.assert_not_called()
    load_wallet.assert_not_called()
    verify_address.assert_not_called()


def test_scan_address_with_trailing_newline_is_stripped(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, _, verify_address = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "a.txt", (BC1_ADDR + "\n").encode())

    home.scan()
    verify_address.assert_called_once_with(BC1_ADDR)
    sign_message.assert_not_called()


def test_scan_dispatches_key_value_descriptor_file(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, load_wallet, _ = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "w.txt", tdata.BLUEWALLET_MULTISIG_FILE.encode())

    home.scan()
    load_wallet.assert_called_once_with(
        tdata.BLUEWALLET_MULTISIG_FILE, FORMAT_NONE, True
    )
    sign_message.assert_not_called()


def test_scan_descriptor_lookalike_shows_error(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message = _sign_home(mocker, tdata, [BUTTON_ENTER], False)
    _patch_camera(mocker, "tr(y) again", FORMAT_NONE)

    home.scan()
    assert any(
        "Invalid wallet:" in str(call)
        for call in ctx.display.draw_centered_text.call_args_list
    )
    sign_message.assert_not_called()


def test_scan_bad_key_value_file_shows_error(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE

    bad = tdata.BLUEWALLET_MULTISIG_FILE.replace("Format: P2WSH", "Format: P2TR")
    assert bad != tdata.BLUEWALLET_MULTISIG_FILE
    ctx, home, sign_message = _sign_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "w.txt", bad.encode())

    home.scan()
    assert any(
        "Invalid wallet:" in str(call)
        for call in ctx.display.draw_centered_text.call_args_list
    )
    sign_message.assert_not_called()


def test_scan_ur_bytes(mocker, m5stickv, tdata):
    from uUR import UR, Types
    from krux.qr import FORMAT_UR

    ctx, home, sign_message, load_wallet, _ = _scan_home(mocker, tdata)
    ur = UR("bytes", Types.bytes_to_cbor(tdata.P2WPKH_PSBT))
    _patch_camera(mocker, ur, FORMAT_UR)
    home.scan()
    home.sign_psbt.assert_called_once_with(ur, FORMAT_UR, "")
    load_wallet.assert_not_called()

    ctx, home, sign_message, load_wallet, _ = _scan_home(mocker, tdata)
    ur = UR("bytes", Types.bytes_to_cbor(XPUB_DESC.encode()))
    _patch_camera(mocker, ur, FORMAT_UR)
    home.scan()
    load_wallet.assert_called_once_with(ur, FORMAT_UR, False)
    home.sign_psbt.assert_not_called()

    ctx, home, sign_message, load_wallet, _ = _scan_home(mocker, tdata)
    _patch_camera(mocker, UR("bytes", Types.bytes_to_cbor(b"hello")), FORMAT_UR)
    home.scan()
    assert flashed(ctx, "Failed to load")
    sign_message.assert_not_called()
    load_wallet.assert_not_called()


def test_ur_bytes_psbt_is_signable(mocker, m5stickv, tdata):
    from uUR import UR, Types
    from krux.psbt import PSBTSigner
    from krux.qr import FORMAT_UR
    from krux.wallet import Wallet

    ur = UR("bytes", Types.bytes_to_cbor(tdata.P2WPKH_PSBT))
    signer = PSBTSigner(Wallet(tdata.SINGLESIG_SIGNING_KEY), ur, FORMAT_UR)
    assert signer.psbt is not None


def test_scan_unknown_data_back(mocker, m5stickv, tdata):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.pages import MENU_CONTINUE
    from krux.pages.datum_tool import DatumTool
    from krux.qr import FORMAT_NONE

    ctx, home, sign_message, _, _ = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_PAGE, BUTTON_ENTER]
    )
    _patch_camera(mocker, "hello world", FORMAT_NONE)
    view_contents = mocker.patch.object(DatumTool, "view_contents")

    assert home.scan() == MENU_CONTINUE
    sign_message.assert_not_called()
    view_contents.assert_not_called()


@pytest.mark.parametrize(
    "sd, filename, content, contents, title",
    [
        (False, "", b"\xffkef", b"\xffkef", "QR Contents"),
        # SD text loses its trailing newline, as in Tools > Datum Tool
        (True, "dir/c.txt", b"0a1b\n", "0a1b", "c.txt"),
    ],
)
def test_scan_unknown_data_opens_datum_tool(
    mocker, m5stickv, tdata, sd, filename, content, contents, title
):
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.pages.datum_tool import DatumTool
    from krux.qr import FORMAT_NONE

    load_from_sd = [BUTTON_PAGE, BUTTON_ENTER] if sd else []
    ctx, home, sign_message, _, _ = _scan_home(
        mocker, tdata, load_from_sd + [BUTTON_PAGE, BUTTON_ENTER], sd
    )
    if sd:
        _patch_sd(mocker, filename, content)
    else:
        _patch_camera(mocker, content, FORMAT_NONE)
    view_contents = mocker.patch.object(
        DatumTool, "view_contents", autospec=True, return_value=0
    )

    assert home.scan() == 0
    view_contents.assert_called_once()
    page = view_contents.call_args[0][0]
    assert (page.contents, page.title) == (contents, title)
    sign_message.assert_not_called()


def test_scan_signmessage_request_skips_menu(mocker, m5stickv, tdata):
    from krux.qr import FORMAT_NONE

    request = "signmessage m/84h/0h/0h/0/0 ascii:hello"
    ctx, home, sign_message, _, _ = _scan_home(mocker, tdata)
    _patch_camera(mocker, request, FORMAT_NONE)

    home.scan()
    sign_message.assert_called_once_with(request, FORMAT_NONE, "")


def test_scan_seed_qr_is_refused(mocker, m5stickv, tdata):
    from embit.bip39 import mnemonic_to_bytes
    from embit.wordlists.bip39 import WORDLIST
    from krux.input import BUTTON_ENTER, BUTTON_PAGE
    from krux.qr import FORMAT_NONE

    mnemonic = tdata.SINGLESIG_SIGNING_KEY.mnemonic
    compact = mnemonic_to_bytes(mnemonic)
    seed_qr = "".join("%04d" % WORDLIST.index(w) for w in mnemonic.split())
    seed_qr_24 = "".join(
        "%04d" % WORDLIST.index(w) for w in tdata.TEST_24_WORD_MNEMONIC.split()
    )
    # the loaded seed, any other seed, and a binary hash of the same size
    for data in (compact, compact.decode("latin-1"), seed_qr, seed_qr_24, b"\xff" * 32):
        ctx, home, sign_message, _, _ = _scan_home(mocker, tdata)
        _patch_camera(mocker, data, FORMAT_NONE)

        home.scan()
        assert flashed(ctx, "Failed to load")
        sign_message.assert_not_called()

    # text of the same sizes and digits that are not a mnemonic are messages
    for data in ("I own this wallet on 2026-12-05.", "1" * 48, HASH64):
        ctx, home, sign_message, _, _ = _scan_home(mocker, tdata, [BUTTON_ENTER])
        _patch_camera(mocker, data, FORMAT_NONE)

        home.scan()
        assert_not_flashed(ctx, "Failed to load")
        sign_message.assert_called_once_with(data, FORMAT_NONE, "")

    # a file picked on the SD card is still signed
    ctx, home, sign_message, _, _ = _scan_home(
        mocker, tdata, [BUTTON_PAGE, BUTTON_ENTER, BUTTON_ENTER], True
    )
    _patch_sd(mocker, "h.bin", compact)

    home.scan()
    sign_message.assert_called_once_with(compact, FORMAT_NONE, "h.bin")


@pytest.mark.parametrize(
    "data, expected",
    [
        ("1" * 97, False),  # longer than any SeedQR
        ("\U0001f600" * 16, False),  # neither latin-1 nor shift-jis
        ("\u3042" * 16, True),  # shift-jis, 32 bytes of non-text
        # size alone decides CompactSeedQR: non-ASCII text of 16 or 32
        # bytes is refused too, it has no checksum to tell them apart
        ("caf\xe9 caf\xe9 caf\xe9 x", True),  # 16 chars
        ("a" * 48, False),  # not digits
        ("9" * 48, False),  # 9999 is past the 2048 word wordlist
        ("1" * 48, False),  # digits, but a bad checksum
        ("1" * 50, False),  # not a SeedQR size
    ],
)
def test_is_seed_qr(m5stickv, data, expected):
    from krux.pages.home_pages.home import _is_seed_qr

    assert _is_seed_qr(data) == expected
