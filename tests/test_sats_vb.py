def test_get_vbytes_p2sh_p2wsh(m5stickv):
    from krux.sats_vb import SatsVB
    from krux.key import P2SH_P2WSH, P2WSH

    policy = {"type": P2SH_P2WSH, "m": 2, "n": 3}

    # 2-of-3 P2SH-P2WSH input:
    # txid 32 + vout 4 + scriptSig length 1 + scriptSig 35 + sequence 4 = 76
    # witness: dummy 1 + 2 * (1 + 72) + script length 1 + script 105 = 253 WU
    # 76 + 253 / 4 = 139.25 vB
    # overhead: 4 + 1 + 1 + 4 + marker/flag 0.5 + 2 * 0.25 item counts = 11
    # 11 + 2 * 139.25 + P2WSH output 43 = 332.5
    assert SatsVB.get_vbytes(policy, {P2WSH: 1}, 2, 1) == 333

    # Other shapes, with the same witness as the native vectors below
    cases = [
        (2, 2, 316),  # witness 219 WU, 315.5 vB
        (3, 5, 403),  # witness 394 WU, 403 vB
        (4, 7, 474),  # witness 535 WU, 473.5 vB
        (3, 8, 455),  # witness 498 WU, 455 vB
    ]
    for m, n, vbytes in cases:
        policy = {"type": P2SH_P2WSH, "m": m, "n": n}
        assert SatsVB.get_vbytes(policy, {P2WSH: 1}, 2, 1) == vbytes


def test_get_vbytes_p2wsh(m5stickv):
    from krux.sats_vb import SatsVB
    from krux.key import P2WSH

    # Each case spends 2 inputs, both m-of-n native P2WSH, to 1 P2WSH output:
    # script: OP_m + n * (push 1 + pubkey 33) + OP_n + OP_CHECKMULTISIG = 3 + 34n
    # witness: dummy 1 + m * (length 1 + signature 72) + script length + script,
    # in WU. The script length takes 1 byte, or 3 from 253 bytes on
    # input: txid 32 + vout 4 + scriptSig length 1 + sequence 4 + witness / 4 vB
    # overhead: 4 + 1 + 1 + 4 + marker/flag 0.5 + 2 * 0.25 item counts = 11
    # total: 11 + 2 * input + P2WSH output 43 vB (with a round up)
    cases = [
        (2, 3, 263),  # witness 253 WU, 262.5 vB
        (2, 2, 246),  # witness 219 WU, 245.5 vB
        (3, 5, 333),  # witness 394 WU, 333 vB
        (4, 7, 404),  # witness 535 WU, 403.5 vB
        (3, 8, 385),  # script 275 bytes, length 3, witness 498 WU, 385 vB
    ]
    for m, n, vbytes in cases:
        policy = {"type": P2WSH, "m": m, "n": n}
        assert SatsVB.get_vbytes(policy, {P2WSH: 1}, 2, 1) == vbytes


def test_get_size_of_script_length_element(m5stickv):
    from krux.sats_vb import SatsVB

    cases = [
        (1, 1),
        (75, 1),
        (76, 2),
        (0xFF, 2),
        (0x100, 3),
        (0xFFFF, 3),
        (0x10000, 5),
    ]
    for length, size in cases:
        assert SatsVB._get_size_of_script_length_element(length) == size


def test_get_size_of_var_int(m5stickv):
    from krux.sats_vb import SatsVB

    cases = [
        (0, 1),
        (252, 1),
        (253, 3),
        (0xFFFF, 3),
        (0x10000, 5),
        (0xFFFFFFFF, 5),
        (0x100000000, 9),
    ]
    for length, size in cases:
        assert SatsVB._get_size_of_var_int(length) == size
