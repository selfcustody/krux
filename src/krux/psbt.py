# The MIT License (MIT)

# Copyright (c) 2021-2024 Krux contributors

# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:

# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.

# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
import gc
from embit.bip32 import HARDENED_INDEX
from embit.psbt import PSBT, CompressMode
from uUR import UR, Types
from krux.baseconv import base_decode
from krux.krux_settings import t
from krux.settings import THIN_SPACE, ELLIPSIS
from krux.qr import FORMAT_PMOFN, FORMAT_BBQR
from krux.key import Key, P2SH, P2SH_P2WPKH, P2SH_P2WSH, P2WPKH, P2WSH, P2TR
from krux.sats_vb import SatsVB

# PSBT Output Types:
CHANGE = 0
SELF_TRANSFER = 1
SPEND = 2

# We always uses thin spaces after the ₿ in this file
BTC_SYMBOL = "₿"

MAX_POLICY_COSIGNERS_DISPLAYED = 5

# nLockTime below this is a block height, from it on a Unix timestamp
LOCKTIME_THRESHOLD = 500000000

# BIP68 relative locks, encoded in each input's nSequence
SEQUENCE_FINAL = 0xFFFFFFFF
SEQUENCE_LOCK_DISABLED = 1 << 31
SEQUENCE_LOCK_IS_TIME = 1 << 22
SEQUENCE_LOCK_MASK = 0xFFFF

OWN_INDEX_WINDOW = 1000


class Counter(dict):
    """Helper class for dict"""

    def __getitem__(self, key):
        """Avoids error when key is missing"""
        return self.get(key, 0)


class PSBTSigner:
    """Responsible for validating and signing PSBTs"""

    def __init__(self, wallet, psbt_data, qr_format, psbt_filename=None):
        self.wallet = wallet
        self.base_encoding = None
        self.ur_type = None
        self.qr_format = qr_format
        self.policy = None
        self.is_b64_file = False
        self.distant_paths = []

        # Parse the PSBT
        if psbt_filename:
            gc.collect()
            from krux.settings import SD_PATH

            file_path = "/%s/%s" % (SD_PATH, psbt_filename)
            try:
                with open(file_path, "rb") as file:
                    self.psbt = PSBT.read_from(file)
                self.validate()
            except:
                try:
                    self.policy = None  # Reset policy
                    self.is_b64_file = self.file_is_base64_encoded(file_path)
                    if self.is_b64_file:
                        # BlueWallet exports PSBTs as base64 encoded files
                        # So it will be decoded and loaded uncompressed
                        with open(file_path, "r") as file:
                            psbt_data = file.read()
                        self.psbt = PSBT.parse(base_decode(psbt_data, 64))
                    else:
                        # Try to load the PSBT in compressed mode
                        with open(file_path, "rb") as file:
                            file.seek(0)  # Reset the file pointer to the beginning
                            self.psbt = PSBT.read_from(
                                file, compress=CompressMode.CLEAR_ALL
                            )
                except Exception as e:
                    raise ValueError("Error loading PSBT file: %s" % e)
            self.base_encoding = 64  # In case it is exported as QR code
        elif isinstance(psbt_data, UR):
            try:
                raw = Types.psbt_from_cbor(psbt_data.cbor)
                self.ur_type = Types.CRYPTO_PSBT_TYPE
                self.psbt = PSBT.parse(raw)
                del raw
                gc.collect()
                # self.base_encoding = 64
            except:
                raise ValueError("invalid PSBT")
        else:
            try:
                self.psbt = PSBT.parse(psbt_data)
                if self.qr_format == FORMAT_PMOFN:
                    # We can't return the PSBT as a multi-part sequence of bytes, so convert to
                    # base64 first
                    self.base_encoding = 64
            except:
                try:
                    self.psbt = PSBT.parse(base_decode(psbt_data, 64))
                    self.base_encoding = 64
                except:
                    try:
                        self.psbt = PSBT.parse(base_decode(psbt_data, 58))
                        self.base_encoding = 58
                    except:
                        try:
                            import base43

                            self.psbt = PSBT.parse(base43.decode(psbt_data))
                            self.base_encoding = 43
                        except:
                            raise ValueError("invalid PSBT")
        if self.policy is None:
            # If not yet validated (e.g. from file and compressed), validate now
            try:
                self.validate()
            except Exception as e:
                raise ValueError("Invalid PSBT: %s" % e)

    def file_is_base64_encoded(self, file_path, chunk_size=64):
        """Checks if a file is base64 encoded"""
        with open(file_path, "rb") as file:
            chunk = file.read(chunk_size)
            if not chunk:
                raise ValueError("Empty file")
            # Check if chunk length is divisible by 4
            if len(chunk) % 4 != 0:
                return False
            try:
                # Try to decode the chunk as base64
                base_decode(chunk.decode(), 64)
                return True
            except Exception:
                return False

    def validate(self):
        """Validates the PSBT"""
        # Embit parses a PSBT without inputs, but there is nothing to sign in it
        if not self.psbt.inputs:
            raise ValueError("no inputs")
        # Any non_witness_utxo present must really hash to the prevout txid.
        self.psbt.verify(ignore_missing=True)
        # From: https://github.com/diybitcoinhardware/embit/blob/master/examples/change.py#L110
        xpubs = []
        origin_less_xpub = None
        try:
            xpubs, origin_less_xpub = self.xpubs()
        except:
            # Expected to fail to get xpubs from Miniscript PSBT
            pass
        for inp in self.psbt.inputs:
            # Legacy sighashes do not commit to the input amount, so the full
            # previous transaction is mandatory for non-segwit inputs.
            if not inp.is_verified and not is_segwit_input(inp):
                raise ValueError("missing non_witness_utxo on a legacy input")
            # get policy of the input
            try:
                inp_policy = self.get_policy_from_psbt_input(
                    inp, xpubs, origin_less_xpub
                )
            except:
                raise ValueError("Unable to get policy")
            # if policy is None - assign current
            if self.policy is None:
                self.policy = inp_policy
            # otherwise check that everything in the policy is the same
            else:
                # check policy is the same
                if self.policy != inp_policy:
                    raise ValueError("mixed inputs in the tx")

        # A transaction spending more than it funds is invalid and would render
        # as a negative fee, which reads like a cheap transaction on screen
        if sum(out.value for out in self.psbt.outputs) > sum(
            inp.utxo.value for inp in self.psbt.inputs
        ):
            raise ValueError("outputs exceed inputs")

        if any(out.script_pubkey.data[:1] == b"\x6a" for out in self.psbt.tx.vout):
            raise ValueError("OP_RETURN outputs are not supported")

        if self.wallet.is_miniscript():
            if not is_miniscript(self.policy):
                raise ValueError("Not a miniscript PSBT")
        elif self.wallet.is_multisig():
            if not is_multisig(self.policy):
                raise ValueError("Not a multisig PSBT")
        elif is_multisig(self.policy) or is_miniscript(self.policy):
            raise ValueError("Not a single-sig PSBT")

        # If a wallet descriptor has been loaded, verify that the wallet
        # policy matches the PSBT policy
        if self.wallet.is_loaded():
            if self.wallet.policy != self.policy:
                raise ValueError("policy mismatch")

    def unverified_input_amounts(self):
        """True if an input amount could be understated without breaking its signature.

        BIP143 commits only to the amount of the input being signed, so with more
        than one input a coordinator can declare a different amount truthfully in
        each of two signing sessions and combine one valid signature per input.
        BIP341 hashes every input amount, so taproot is immune, and with a single
        input the lie goes into its own sighash and invalidates it.
        """
        if len(self.psbt.inputs) < 2 or self.policy["type"] == P2TR:
            return False
        return any(not inp.is_verified for inp in self.psbt.inputs)

    def get_policy_from_psbt_input(self, tx_input, xpubs, origin_less_xpub=None):
        """Extracts the scriptPubKey from an input's UTXO and determines the policy."""
        # Same UTXO object the signer commits to, so policy, displayed amount
        # and sighash can never be read from different fields
        utxo = tx_input.utxo
        if utxo is None:
            raise ValueError("No UTXO information available in the input.")

        return get_policy(tx_input, utxo.script_pubkey, xpubs, origin_less_xpub)

    def path_mismatch(self):
        """Verifies if the PSBT key path matches loaded keys's derivation path"""
        mismatched_paths = []
        der_path_nodes = len(self.wallet.key.derivation.split("/")) - 1
        for _input in self.psbt.inputs:
            if self.policy["type"] == P2TR:
                derivations = _input.taproot_bip32_derivations
            else:
                derivations = _input.bip32_derivations
            for pubkey in derivations:
                # Checks if fingerprint belongs to loaded key
                if self.policy["type"] == P2TR:
                    fingerprint = derivations[pubkey][1].fingerprint
                else:
                    fingerprint = derivations[pubkey].fingerprint
                if fingerprint != self.wallet.key.fingerprint:
                    # Not our key, won't check derivation path mismatch
                    continue
                if self.policy["type"] == P2TR:
                    derivation_path = derivations[pubkey][1].derivation
                else:
                    derivation_path = derivations[pubkey].derivation
                textual_path = "m"
                for index in derivation_path[:der_path_nodes]:
                    if index >= 2**31:
                        textual_path += "/{}h".format(index - 2**31)
                    else:
                        textual_path += "/{}".format(index)
                if textual_path != self.wallet.key.derivation:
                    if textual_path not in mismatched_paths:
                        mismatched_paths.append(textual_path)
        if mismatched_paths:
            return Key.format_derivation(", ".join(mismatched_paths))
        return ""

    def address_belongs_to_descriptor(self, psbt_output):
        """Check if the output is from our wallet descriptor"""

        if self.wallet.descriptor:
            return self.wallet.descriptor.owns(psbt_output)
        return False

    def _classify_output(self, out_policy, out):
        """Classify the output based on its properties and policy"""

        # if policy is the same - probably change
        # double-check that it's change
        # we already checked in get_cosigners and parse_multisig
        # that pubkeys are generated from cosigners,
        # and witness script is corresponding multisig
        # so we only need to check that scriptpubkey is generated from
        # witness script
        if out_policy == self.policy and self.address_belongs_to_descriptor(out):
            # Branch of the entry the descriptor derived the script from
            _, branch = self._own_indexes(out)[0]
            return CHANGE if branch == 1 else SELF_TRANSFER
        return SPEND

    def _btc_render(self, amount, prefix=" "):
        from krux.format import format_btc

        return prefix + BTC_SYMBOL + THIN_SPACE + "%s" % format_btc(amount)

    def _fee_percent(self, fee, base):
        # fee percent with 1 decimal precision using math.ceil (minimum of 0.1)
        if base > 0:
            return max(0.1, (((fee * 10000 // base) + 9) // 10) / 10)
        return 100.0

    def _get_resume_fee(self, inp_amount, out_amount, output_policy_count):
        from krux.format import replace_decimal_separator

        fee = inp_amount - out_amount
        fee_percent = self._fee_percent(fee, out_amount)

        resume_fee_str = (
            t("Fee:")
            + self._btc_render(fee)
            + " ("
            + replace_decimal_separator("%.1f" % fee_percent)
            + "%)"
        )
        if not self.wallet.is_miniscript():
            satvb = fee / SatsVB.get_vbytes(
                self.policy,
                output_policy_count,
                len(self.psbt.inputs),
                len(self.psbt.outputs),
            )
            resume_fee_str += (" ~%.1f" % satvb) + " sat/vB"

        return resume_fee_str, fee_percent

    def _own_indexes(self, scope):
        """(index, branch) of each derivation of a PSBT input or output that
        matches the loaded descriptor, branch 1 being change"""
        if not self.wallet.descriptor:
            return []
        check = self.wallet.descriptor.check_derivation
        ders = list(scope.bip32_derivations.values())
        ders += [der for _, der in scope.taproot_bip32_derivations.values()]
        return [res for res in map(check, ders) if res is not None]

    def _timelocks_render(self):
        """Describes the timelocks consensus will enforce, empty if there are none.

        There is no clock or chain tip here to tell if a lock already expired, and
        many wallets set nLockTime to the current height to discourage fee sniping,
        so locks are shown as information and not as a warning.
        """
        tx = self.psbt.tx
        sequences = [vin.sequence for vin in tx.vin]
        text = ""

        # nLockTime is ignored when every input is final
        if tx.locktime and any(seq != SEQUENCE_FINAL for seq in sequences):
            if tx.locktime < LOCKTIME_THRESHOLD:
                lock = t("Block %d") % tx.locktime
            else:
                from krux.format import format_date

                lock = format_date(tx.locktime)
            text += "\n\n" + t("Locked until:") + " " + lock

        # Relative locks only exist from version 2 on and count from when each
        # input confirmed, which is unknown here, so show the longest of each kind
        if tx.version >= 2:
            blocks = 0
            seconds = 0
            for seq in sequences:
                if seq & SEQUENCE_LOCK_DISABLED:
                    continue
                value = seq & SEQUENCE_LOCK_MASK
                if seq & SEQUENCE_LOCK_IS_TIME:
                    seconds = max(seconds, value * 512)
                else:
                    blocks = max(blocks, value)
            if blocks:
                text += "\n\n" + t("Relative lock:") + " " + t("%d blocks") % blocks
            if seconds:
                # Round up, to never show a lock shorter than it is
                text += "\n\n" + t("Relative lock:") + " "
                if seconds > 2 * 86400:
                    text += t("%d days") % ((seconds + 86399) // 86400)
                else:
                    text += t("%d hours") % ((seconds + 3599) // 3600)
        return text

    def _sequence_render(self, title, elements):
        from krux.format import format_address

        message_seq = []
        for i, out in enumerate(elements):
            message_seq.append(
                ("%d. %s %s\n\n%s\n\n" % (i + 1, title, out[2], format_address(out[0])))
                + self._btc_render(out[1], prefix="")
            )
        return message_seq

    def outputs(self):  # pylint: disable=too-many-locals
        """Returns a list of messages describing where amounts are going"""

        inp_amount = 0
        for inp in self.psbt.inputs:
            # Use exactly the same UTXO object the signer commits to
            inp_amount += inp.utxo.value
        resume_inputs_str = (
            (t("Inputs (%d):") % len(self.psbt.inputs))
            + self._btc_render(inp_amount)
            + "\n\n"
        )

        self_transfer_list = []
        change_list = []
        spend_list = []

        self_amount = 0
        change_amount = 0
        spend_amount = 0
        resume_spend_str = ""
        resume_self_or_change_str = ""

        output_policy_count = Counter()

        # Lowest own index across all matching entries of all inputs, so an entry
        # with a fake high index can't widen the window
        lowest = None
        for inp in self.psbt.inputs:
            for idx, _ in self._own_indexes(inp):
                if idx < HARDENED_INDEX and (lowest is None or idx < lowest):
                    lowest = idx
        lowest = lowest or 0
        self.distant_paths = []

        xpubs = []
        origin_less_xpub = None
        try:
            xpubs, origin_less_xpub = self.xpubs()
        except:
            # Expected to fail to get xpubs from Miniscript PSBT
            pass
        for i, out in enumerate(self.psbt.outputs):
            out_policy = get_policy(
                out, self.psbt.tx.vout[i].script_pubkey, xpubs, origin_less_xpub
            )
            output_policy_count[out_policy["type"]] += 1
            output_type = self._classify_output(out_policy, out)

            path = ""
            if output_type != SPEND:
                idx, branch = self._own_indexes(out)[0]
                path = "%d/%d" % (branch, idx)
                if idx > lowest + OWN_INDEX_WINDOW:
                    self.distant_paths.append(path)

            if output_type == CHANGE:
                change_list.append(
                    (
                        self.psbt.tx.vout[i].script_pubkey.address(
                            network=self.wallet.key.network
                        ),
                        self.psbt.tx.vout[i].value,
                        path,
                    )
                )
                change_amount += self.psbt.tx.vout[i].value
            elif output_type == SELF_TRANSFER:
                self_transfer_list.append(
                    (
                        self.psbt.tx.vout[i].script_pubkey.address(
                            network=self.wallet.key.network
                        ),
                        self.psbt.tx.vout[i].value,
                        path,
                    )
                )
                self_amount += self.psbt.tx.vout[i].value
            else:  # Address is from other wallet
                spend_list.append(
                    (
                        self.psbt.tx.vout[i].script_pubkey.address(
                            network=self.wallet.key.network
                        ),
                        self.psbt.tx.vout[i].value,
                        "",
                    )
                )
                spend_amount += self.psbt.tx.vout[i].value

        if len(spend_list) > 0:
            resume_spend_str = (
                (t("Spend (%d):") % len(spend_list))
                + self._btc_render(spend_amount)
                + "\n\n"
            )

        if len(self_transfer_list) + len(change_list) > 0:
            resume_self_or_change_str = (
                (
                    t("Self-transfer or Change (%d):")
                    % (len(self_transfer_list) + len(change_list))
                )
                + self._btc_render(self_amount + change_amount)
                + "\n\n"
            )

        out_amount = self_amount + change_amount + spend_amount
        resume_fee_str, _ = self._get_resume_fee(
            inp_amount, out_amount, output_policy_count
        )

        messages = []
        # first screen - resume
        messages.append(
            resume_inputs_str
            + resume_spend_str
            + resume_self_or_change_str
            + resume_fee_str
            + self._timelocks_render()
        )

        # sequence of spend
        messages.extend(self._sequence_render(t("Spend:"), spend_list))

        # sequence of self_transfer
        messages.extend(self._sequence_render(t("Self-transfer:"), self_transfer_list))

        # sequence of change
        messages.extend(self._sequence_render(t("Change:"), change_list))

        # The summary shows the fee against all outputs, as coordinators like
        # Sparrow do. The high fee warning measures it against what is sent,
        # spends and self transfers, so a large change output can't hide a
        # high fee. Change is the base only when nothing else is sent.
        warn_percent = self._fee_percent(
            inp_amount - out_amount, (spend_amount + self_amount) or change_amount
        )
        return messages, warn_percent

    def check_sighash(self):
        """Check that all inputs use SIGHASH_ALL (or DEFAULT for taproot).

        Refuse to sign if any input requests a non-standard sighash type
        (SIGHASH_NONE, SIGHASH_SINGLE, ANYONECANPAY), as these can allow
        an attacker to redirect funds after signing.
        """
        from embit.transaction import SIGHASH

        safe_sighash = {None, SIGHASH.DEFAULT, SIGHASH.ALL}
        for i, inp in enumerate(self.psbt.inputs):
            if inp.sighash_type not in safe_sighash:
                sighash_val = inp.sighash_type
                raise ValueError(
                    "Input %d has non-standard sighash type: 0x%02x" % (i, sighash_val)
                )

    def add_signatures(self):
        """Add signatures to PSBT"""
        self.check_sighash()
        sigs_added = self.psbt.sign_with(self.wallet.key.root)
        if sigs_added == 0:
            raise ValueError("cannot sign")

    def fill_zero_fingerprint(self):
        """Fix for zeroes in fingerprint that happen when user imports the wallet
        with XPUB only (without derivation path)
        """
        filled = 0

        for inp in self.psbt.inputs:
            filled += self._fill_zero_fingerprint_scope(inp)

        for out in self.psbt.outputs:
            filled += self._fill_zero_fingerprint_scope(out)

        return filled

    def _fill_zero_fingerprint_scope(self, scope):
        """Helper function to fill a scope (input/output)"""
        filled = 0
        if self.policy["type"] == P2TR:
            derivations = scope.taproot_bip32_derivations
        else:
            derivations = scope.bip32_derivations
        for pub in derivations:
            if self.policy["type"] == P2TR:
                derivation = derivations[pub][1]  # ignore taproot leaf
            else:
                derivation = derivations[pub]
            if derivation.fingerprint == b"\x00\x00\x00\x00":
                # check if pubkey matches
                if self.wallet.key.get_xpub(derivation.derivation).key == pub:
                    derivation.fingerprint = self.wallet.key.fingerprint
                    filled += 1
        return filled

    def sign(self, trim=True):
        """Signs the PSBT and preserves necessary fields for the final transaction"""
        self.add_signatures()

        if not trim:
            return

        trimmed_psbt = PSBT(self.psbt.tx, version=self.psbt.version)
        if self.psbt.version == 2:
            # Keep the fallback locktime and the TX_MODIFIABLE flags updated
            # by the signer, so the coordinator gets back a matching PSBTv2
            trimmed_psbt.locktime = self.psbt.locktime
            trimmed_psbt.tx_modifiable_flags = self.psbt.tx_modifiable_flags
        for i, inp in enumerate(self.psbt.inputs):
            # PSBTv2 input locktimes, which together with the fallback locktime
            # derive the locktime that was signed
            trimmed_psbt.inputs[i].required_time_locktime = inp.required_time_locktime
            trimmed_psbt.inputs[i].required_height_locktime = (
                inp.required_height_locktime
            )

            # Copy the final_scriptwitness if present
            if inp.final_scriptwitness:
                trimmed_psbt.inputs[i].final_scriptwitness = inp.final_scriptwitness

            # Copy any partial signatures
            if inp.partial_sigs:
                trimmed_psbt.inputs[i].partial_sigs = inp.partial_sigs

            # Preserve witness UTXO if present
            if inp.witness_utxo:
                trimmed_psbt.inputs[i].witness_utxo = inp.witness_utxo

            # Preserve non-witness UTXO for legacy inputs only. On segwit inputs
            # the previous transaction is used here to verify the amount, and
            # witness_utxo is all the signed PSBT needs to carry back.
            if inp.non_witness_utxo and not (inp.witness_utxo and is_segwit_input(inp)):
                trimmed_psbt.inputs[i].non_witness_utxo = inp.non_witness_utxo

            # Preserve redeem_script for P2SH or nested SegWit
            if inp.redeem_script:
                trimmed_psbt.inputs[i].redeem_script = inp.redeem_script

            # Preserve witness_script for P2WSH multisig
            if inp.witness_script:
                trimmed_psbt.inputs[i].witness_script = inp.witness_script

            # Preserve taproot_key_sig for Taproot inputs
            if inp.taproot_key_sig:
                trimmed_psbt.inputs[i].taproot_key_sig = inp.taproot_key_sig

            # Preserve taproot script path sigs
            if inp.taproot_sigs:
                trimmed_psbt.inputs[i].taproot_sigs = inp.taproot_sigs

        self.psbt = trimmed_psbt

    def psbt_qr(self):
        """Returns the psbt in the same form it was read as a QR code"""
        psbt_data = self.psbt.serialize()

        self.psbt = None  # Remove PSBT free RAM
        gc.collect()

        if self.qr_format == FORMAT_BBQR:
            from krux.bbqr import encode_bbqr

            psbt_data = encode_bbqr(psbt_data, file_type="P")
            return psbt_data, self.qr_format

        if self.base_encoding is not None:
            from krux.baseconv import base_encode

            psbt_data = base_encode(psbt_data, self.base_encoding)

        if self.ur_type == Types.CRYPTO_PSBT_TYPE:
            cbor = Types.psbt_to_cbor(psbt_data)
            del psbt_data
            gc.collect()
            return UR(Types.CRYPTO_PSBT_TYPE, cbor), self.qr_format
        return psbt_data, self.qr_format

    def xpubs(self):
        """Returns the xpubs in the PSBT mapped to their derivations, falling back to
        the wallet descriptor xpubs if not found
        """
        from embit.psbt import DerivationPath

        if self.psbt.xpubs:
            # Global xpubs only cover keys with origin. A taptree only descriptor's
            # origin-less internal key (e.g. NUMS) still comes from the descriptor
            origin_less_xpub = None
            descriptor = self.wallet.descriptor
            if descriptor and descriptor.taptree and not descriptor.key.origin:
                origin_less_xpub = descriptor.key.key
            return self.psbt.xpubs, origin_less_xpub

        if not self.wallet.descriptor:
            raise ValueError("missing xpubs")

        descriptor_keys = (
            self.wallet.descriptor.keys
            if self.wallet.descriptor.keys
            else [self.wallet.descriptor.key]
        )
        xpubs = {}
        origin_less_xpub = None
        for descriptor_key in descriptor_keys:
            if descriptor_key.origin:
                # Pure xpub descriptors (Blue Wallet) don't have origin data
                xpubs[descriptor_key.key] = DerivationPath(
                    descriptor_key.origin.fingerprint, descriptor_key.origin.derivation
                )
            elif len(descriptor_keys) > 1:
                # Allow one descriptor key without origin data for taproot
                # Pure taptree descriptors won't have origin data for internal key.
                # Reject more than one origin-less key in a multi-key descriptor:
                # otherwise unverifiable cosigners would be silently accepted.
                if origin_less_xpub is not None:
                    raise ValueError(
                        "multiple xpubs without origin in multi-key descriptor"
                    )
                origin_less_xpub = descriptor_key.key

        return xpubs, origin_less_xpub

    def psbt_policy_string(self):
        """Returns the policy string containing script type and cosigners' fingerprints"""

        policy_str = "PSBT policy:\n"
        policy_str += self.policy["type"] + "\n"
        if is_multisig(self.policy):
            policy_str += str(self.policy["m"]) + " of " + str(self.policy["n"]) + "\n"
        fingerprints = []
        for inp in self.psbt.inputs:
            # Do we need to loop through all the inputs or just one?
            if self.policy["type"] in (P2SH, P2SH_P2WSH, P2WSH):
                for pub in inp.bip32_derivations:
                    fingerprint_srt = Key.format_fingerprint(
                        inp.bip32_derivations[pub].fingerprint, True
                    )
                    if fingerprint_srt not in fingerprints:
                        if len(fingerprints) > MAX_POLICY_COSIGNERS_DISPLAYED:
                            fingerprints[-1] = ELLIPSIS
                            break
                        fingerprints.append(fingerprint_srt)
            elif self.policy["type"] == P2TR:
                for pub in inp.taproot_bip32_derivations:
                    _, derivation_path = inp.taproot_bip32_derivations[pub]
                    fingerprint_srt = Key.format_fingerprint(
                        derivation_path.fingerprint, True
                    )
                    if fingerprint_srt not in fingerprints:
                        if len(fingerprints) > MAX_POLICY_COSIGNERS_DISPLAYED:
                            fingerprints[-1] = ELLIPSIS
                            break
                        fingerprints.append(fingerprint_srt)

        policy_str += "\n".join(fingerprints)
        return policy_str


def is_multisig(policy):
    """Returns a boolean indicating if the policy is a multisig"""
    return (
        "type" in policy
        and policy["type"] in (P2SH, P2SH_P2WSH, P2WSH)
        and "m" in policy
        and "n" in policy
        # and "cosigners" in policy
    )


def is_miniscript(policy):
    """Returns a boolean indicating if the policy is a miniscript"""
    # m and n will not be present in miniscript policies
    return (
        "type" in policy
        and policy["type"] in (P2WSH, P2TR)
        and "miniscript" in policy
        and "m" not in policy
        and "n" not in policy
    )


# From: https://github.com/diybitcoinhardware/embit/blob/master/examples/change.py#L41
def get_cosigners(pubkeys, derivations, xpubs):
    """Returns xpubs used to derive pubkeys using global xpub field from psbt"""
    cosigners = []
    for _, pubkey in enumerate(pubkeys):
        if pubkey not in derivations:
            raise ValueError("missing derivation")
        der = derivations[pubkey]
        for xpub in xpubs:
            origin_der = xpubs[xpub]
            # check fingerprint
            if origin_der.fingerprint == der.fingerprint:
                # check derivation - last two indexes give pub from xpub
                if origin_der.derivation == der.derivation[:-2]:
                    # check that it derives to pubkey actually
                    if xpub.derive(der.derivation[-2:]).key == pubkey:
                        # append strings so they can be sorted and compared
                        cosigners.append(xpub.to_base58())
                        break
    if len(cosigners) != len(pubkeys):
        raise ValueError("cannot get all cosigners")
    return sorted(cosigners)


def get_cosigners_miniscript(derivations, xpubs):
    """Compares the derivations with the xpubs to check and get the cosigners"""
    cosigners = []
    for pubkey, der in derivations.items():
        for xpub in xpubs:
            origin_der = xpubs[xpub]
            # Check that the fingerprint matches
            if origin_der.fingerprint == der.fingerprint:
                # Check that the derivation path matches except for the last two indices
                if origin_der.derivation == der.derivation[:-2]:
                    # Verify that the xpub derives the pubkey
                    if xpub.derive(der.derivation[-2:]).key == pubkey:
                        # Append the xpub as a base58 string
                        cosigners.append(xpub.to_base58())
                        break
    # Ensure all pubkeys have a matching xpub
    if len(cosigners) != len(derivations):
        raise ValueError("cannot get all cosigners")
    return sorted(cosigners)


def get_cosigners_taproot_miniscript(taproot_derivations, xpubs, origin_less_xpub=None):
    """
    Compares the taproot derivations with the xpubs to check get the cosigners
    """

    cosigners = []
    for xonly_pubkey, der_info in taproot_derivations.items():
        _, der = der_info  # tap_leaf_hashes are not used
        fp = der.fingerprint
        full_path = der.derivation

        for xpub in xpubs:
            origin_der = xpubs[xpub]
            # Check that the fingerprint matches
            if origin_der.fingerprint == fp:
                # Check that the origin derivation is a prefix of the full derivation path
                if full_path[: len(origin_der.derivation)] == origin_der.derivation:
                    # Derive the remainder of the path
                    remainder = full_path[len(origin_der.derivation) :]
                    # Verify that the xpub derives to the given xonly_pubkey
                    derived_key = xpub.derive(remainder).key
                    if derived_key.xonly() == xonly_pubkey.xonly():
                        # Append the xpub as a base58 string
                        cosigners.append(xpub.to_base58())
                        break
        else:
            # Policies which don't cover internal key spending (e.g. taptree only)
            # can have an origin-less xpub for internal key derivation
            if origin_less_xpub:
                # With the xpub's own fingerprint the path starts at the xpub.
                # Any other fingerprint means an origin unknown to the
                # descriptor comes first, so only the last two steps are used
                remainder = full_path
                if fp != origin_less_xpub.my_fingerprint:
                    remainder = full_path[-2:]
                derived_key = origin_less_xpub.derive(remainder).key
                if derived_key.xonly() == xonly_pubkey.xonly():
                    cosigners.append(origin_less_xpub.to_base58())

    # Ensure all pubkeys have a matching xpub
    if len(cosigners) != len(taproot_derivations):
        raise ValueError("cannot get all cosigners")

    return sorted(cosigners)


# Modified from: https://github.com/diybitcoinhardware/embit/blob/master/examples/change.py#L64
# and https://github.com/SeedSigner/seedsigner/blob/dev/src/seedsigner/models/psbt_parser.py
def get_policy(scope, scriptpubkey, xpubs, origin_less_xpub=None):
    """Parse scope and get policy"""
    from embit.finalizer import parse_multisig

    # we don't know the policy yet, let's parse it
    script_type = scriptpubkey.script_type()

    # p2sh can be either:
    # - legacy multisig (p2sh);
    # - nested segwit singlesig (p2sh-p2wpkh);
    # - nested segwit multisig (p2sh-p2wsh).
    if script_type == P2SH:
        if scope.witness_script is not None:
            script_type = P2SH_P2WSH
        elif (
            scope.redeem_script is not None
            and scope.redeem_script.script_type() == P2WPKH
        ):
            script_type = P2SH_P2WPKH

    policy = {"type": script_type}

    if P2SH == script_type:
        try:
            # Try to parse as multisig
            if scope.redeem_script is None:
                raise ValueError("Missing redeem script")
            m, pubkeys = parse_multisig(scope.redeem_script)
            policy.update({"m": m, "n": len(pubkeys)})

            # check pubkeys are derived from cosigners
            cosigners = get_cosigners(pubkeys, scope.bip32_derivations, xpubs)
            policy.update({"cosigners": cosigners})
        except:
            pass

    if P2WSH in script_type:
        try:
            # Try to parse as multisig
            if scope.witness_script is None:
                raise ValueError("Missing witness script")

            m, pubkeys = parse_multisig(scope.witness_script)
            policy.update({"m": m, "n": len(pubkeys)})

            # check pubkeys are derived from cosigners
            cosigners = get_cosigners(pubkeys, scope.bip32_derivations, xpubs)
            policy.update({"cosigners": cosigners})
        except:
            try:
                # Try to parse as miniscript
                policy.update({"miniscript": P2WSH})

                # Will succeed to verify cosigners only if the descriptor is loaded
                cosigners = get_cosigners_miniscript(scope.bip32_derivations, xpubs)
                policy.update({"cosigners": cosigners})
            except:
                pass

    if script_type == P2TR:
        try:
            # Try to parse as taproot miniscript
            if len(scope.taproot_bip32_derivations) > 1:

                # Assume is miniscript if there are multiple cosigners
                policy.update({"miniscript": P2TR})

            # Will succeed to verify cosigners only if the descriptor is loaded
            cosigners = get_cosigners_taproot_miniscript(
                scope.taproot_bip32_derivations, xpubs, origin_less_xpub
            )
            # Only add cosigners if is miniscript (multiple cosigners),
            # otherwise it probably is single-sig taproot
            if len(cosigners) > 1:
                policy.update({"cosigners": cosigners})
        except:
            pass

    return policy


def is_segwit_input(inp):
    """True if the input's sighash commits to the input amount (BIP143/BIP341).

    Only the scriptPubKey and the redeem script are consulted. A declared
    witness_script is not enough on its own, otherwise attaching one to a
    legacy input would be enough to skip the previous transaction requirement.
    """
    if inp.utxo is not None and inp.utxo.script_pubkey.script_type() in (
        P2WPKH,
        P2WSH,
        P2TR,
    ):
        return True
    return inp.redeem_script is not None and inp.redeem_script.script_type() in (
        P2WPKH,
        P2WSH,
    )
