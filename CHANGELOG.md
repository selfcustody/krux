# Changelog XX.XX.X

### QR Scanning from Text Keypads
Passphrases, encryption keys, and Tamper Check Codes can now be scanned from a
QR key on the last symbols keypad. Scanned text returns to the keypad for review
and editing, removing the extra Type or Scan selection screen. Creating or
changing a Tamper Check Code remains manual. Encryption key QR codes that aren't
text are no longer accepted.

### libsecp256k1 v0.8.0
Firmware replaces secp256k1-embedded with bitcoin-core/secp256k1 v0.8.0, and embit's secp256k1-zkp pin moves to upstream v0.8.0 plus later merges. Together with the embit update, firmware is about 73 KB smaller on every device.

Taproot signatures now use an all zero BIP-340 auxiliary value, so they differ from the ones earlier versions produced for the same key and transaction. They remain valid and deterministic. ECDSA signatures are unchanged.

### Improvements
  - on-device Test Suite checks ECDSA and Schnorr signatures.

### DevOps Hardening
  - embit no longer falls back to pure Python secp256k1: tests and the simulator need `uv run poe secp256k1-build`.

# Changelog 26.11.0 - November 2026

### Features
  - add vertical input for Stackbit 1248.
  - now using a "hardened" still-unreleased version of embit.
  - now using latest cUR and k_quirc modules for faster QR exchange.

### Bug Fixes and Hardening
  - screen reset after camera initialization on WonderMV boards.
  - reject empty numeric settings values.
  - keep nested segwit policy when loading single-sig descriptor.
  - keep origin-less taproot internal key when PSBT has global xpubs.
  - reject inconsistent pMofN QR fragments.
  - reject nested miniscript descriptors on wallet load.
  - derivation path corrected when switching from p2sh multisig.
  - tests assuring that PSBT forged ownership outputs are spends.
  - always keep full derivation path in wallet customize.
  - distant receive/change address warning.
  - visibility of informative embit descriptor errors.
  - take only valid final words in new-mnemonic.
  - don't re-arm auto shutdown timer on out-of-range input.
  - offer "from base32" in datum-tool only if Undo can restore.
  - refuse PSBTs with OP_RETURN outputs.
  - match origin-less taproot internal key by its full path.

### DevOps Hardening
  - updates to lock tool dependencies.
  - pin upstream kendryte toolchain to a commit.
  - create "build" dir when building releases.
  - check ktool checksums on every release build.

### Improvements
  - base high-fee warning on spend + self-transfer.
  - QR-view transcription more faithful to right/bottom QR edges.
  - drop previous tx of segwit inputs from signed QR PSBTs.
  - keep current wallet key when descriptor load is declined.
  - correct P2WSH and P2SH-P2WSH input size in sats/vB estimate.
  - loading no-name multisig wallet backup files.
  - keep datum-tool data after wrong KEF key.
  - refuse emptied PBKDF2 iterations when encrypting.
  - require ENTER or TOUCH at firmware upgrade prompts.
  - Stackbit 1248 entry touch, navigation and escape improvements.
  - reject "insufficient" camera entropy at edge of "poor".

### Documentation
  - typo correction to shannon entropy formula.
  - updated to reflect recent krux-installer usage.
  - how-to verify recent releases since jdlcdl is maintainer.
  - general refactor, removing dead calls, clearer imports.
  - KruxMobileApp is no-longer maintained -- old versions remain available in archival mode.

### Changes to `embit`'s Unreleased "hardened" Branch
  Similar to the development cycle leading up to Krux release v25.03.0 supporting WSH and Taproot Miniscript -- where existing Krux devs contributed to embit so that Miniscript COULD be supported, once again an immense amount of work has been contributed to update embit in the spirit of correctness, hardening and PSBTv2-support to enable more exotic features, hopefully to debut in Krux next year.  All of this work exists in a branch named "hardened" which is progressing ahead of embit "master".  While "hardened" is the working branch with frequent new contributions, another twin branch with the same byte-for-byte changes AND a cleaner commit history exists as "hardened_linear"; Krux pins its HEAD for this release.  For clarity and completeness, that commit history is listed below.
  - `28cc84f`: (tag: krux-v26.11.0) fix: taproot remains false for keys processed before tr-descriptor error
  - `85cf0d5`: fix: misused uncompressed key in TapLeaf also remains not-taproot
  - `04bc71c`: fix: misused uncompressed key in tr descriptor remains not-taproot
  - `dff7e43`: psbt: check redeem and witness scripts against the scriptPubKey
  - `5f1fb21`: Ignore taproot key origins on other inputs
  - `390ddb8`: psbt: reject key data and wrong merkle root length in taproot fields
  - `e278325`: Test the witness_utxo check on MicroPython
  - `4b2e15e`: chore: update CODEOWNERS
  - `2da5dac`: descriptor: reject uncompressed keys in tr() (closes #180)
  - `55db253`: descriptor: reject uncompressed keys in wsh() and sh(wsh())
  - `a2ab510`: descriptor: reject uncompressed keys in wpkh() and sh(wpkh())
  - `38c58ed`: Keep descriptor regressions compatible with the MicroPython shim
  - `d8bf327`: Keep unsatisfiable miniscript controls in type-only verification
  - `41c1a50`: Cover wrapped miniscript conditions and document stricter validation
  - `540b659`: Keep unsatisfiable andor controls in bare type verification
  - `fe05fdf`: Require both d and u properties for andor conditions
  - `f15843b`: Document descriptor checksum validation
  - `6dc07c5`: Cover invalid descriptor checksums and correct positive fixtures
  - `e9e1f28`: Validate descriptor checksum suffixes
  - `0f68ca4`: Compile Miniscript verify wrappers once
  - `33a512b`: Use MicroPython-compatible decoding in BIP32 path tests
  - `6d4af25`: fix: validate BIP32 derivation path indices
  - `5b4136a`: tests: drop subTest from the tapscript leaf check
  - `7fc3618`: chore: conflict resolution for PR-169 to "hardened".
  - `8b5e92f`: tests: drop the multi case from the tapscript leaf check
  - `fad85f3`: descriptor: raise DescriptorError for a non-B tapscript leaf
  - `e568177`: descriptor: type-check tapscript leaves
  - `a6ce5ba`: chore: sync tests/tests/__init__.py w/ new test modules
  - `819af98`: test: run the test suite on MicroPython 1.11 in CI
  - `acb1cc0`: Generalize comment
  - `49fb032`: Minor clarification for macOS
  - `9fdea8e`: Record BIP32 seed-length validation in the changelog
  - `7abb22b`: Document the supported BIP32 seed range
  - `62d6ef6`: Test BIP32 seed-length boundaries
  - `45a8a68`: Validate BIP32 seed length before master key generation
  - `3c0e19f`: chore: lint hygiene on `tests/` folder
  - `f9f2bb8`: chore: commit hygiene for example folder
  - `6b7b281`: fix(psbtview): write only new signatures to the signature stream
  - `829fa0a`: test: keep the non-witness UTXO key in the length mismatch fixture
  - `6dfa18c`: fix(psbt): drop a stale non_witness_utxo when update() adopts another cache
  - `a21459a`: fix(pset): accept PSETv2 fee outputs that omit PSBT_OUT_SCRIPT
  - `159e862`: fix: bound nested reads of in-memory PSBT values by the value length
  - `9b33a67`: fix: use exact reads in the Liquid transaction parser and honor segwit=False
  - `611cf51`: changelog: legacy SIGHASH_SINGLE, PSBTv2 parsing and PSETView proof key fixes
  - `bb1dba8`: refactor: stop updating the parsed global counts in add_input and add_output
  - `07a431e`: refactor: reuse the shared signing helpers in PSBTView.sign_input
  - `91e3c10`: fix: match PSET rangeproof keys exactly in PSETView
  - `7f9686f`: fix: check PSBT_GLOBAL_XPUB in PSBTView like PSBT.parse does
  - `6905eb9`: fix: validate each PSBTv2 map right after it is parsed
  - `3c485cd`: fix: reject duplicate keys in input and output maps in every mode
  - `19d7ffb`: fix: reject an output index past the end of non_witness_utxo
  - `ee3807d`: fix: fail compressed PSBTv2 parsing on streams that can't seek
  - `527e34a`: fix: blank legacy SIGHASH_SINGLE outputs the way core does
  - `baf8e8d`: ref(psbt): drop flag updates made redundant by the taproot signers
  - `6ea495a`: fix(psbt): re-verify inputs after update() merges UTXO data
  - `628154d`: fix(psbt): update v2 flags when signing directly with taproot keys
  - `bc09352`: fix(psbt): preserve signed locktime when adding v2 inputs
  - `6bc88c2`: fix(psbt): verify witness UTXOs against authenticated outputs
  - `0e0e914`: fix(psbtview): stream deferred PSBTv2 global values
  - `3937ff0`: fix(psbt): bound the taproot leaf hash count before reading leaves
  - `bdcb788`: fix(psbt): pass the PSBT version through PSBTScope.read_from
  - `52883cc`: changelog: taproot sighash, zero-input PSBT and PSET asset fixes
  - `e5e6996`: fix(psbt): parse PSBTv0 unsigned transactions with no inputs
  - `3cd810c`: fix(transaction): compute BIP-341 sighashes correctly for ANYONECANPAY and SINGLE
  - `d972fc5`: fix(psbt): close gaps found reviewing the hardening series
  - `76bbf90`: chore(psbtview): keep the global-tx bound check and scope walk mypy-clean
  - `1d7166d`: changelog: PSBT hardening follow-ups
  - `4a36c62`: test(psbt): run the BIP-370 vectors through PSBTView and compare signers by bytes
  - `12ce2e0`: perf(psbtview): hash prevouts, sequences and outputs in one pass per view
  - `99b69fc`: test(psbt): hold PSBT_IN_NON_WITNESS_UTXO to its declared length
  - `c2b83c2`: fix(psbt): align PSBT and PSBTView on locktime, key order, key-path sigs and errors
  - `ddadb23`: fix(psbtview): reject trailing data and count/map mismatches when viewing
  - `e92934c`: fix(psbt): report every malformed PSBT as PSBTError
  - `7cc5ce2`: fix(pset): sign PSETv2 with the BIP-370 locktime and keep a zero sequence
  - `8af2113`: fix(psbtview): match PSBTv2 scope fields exactly and validate scopes like PSBT
  - `8a2f626`: changelog: add PSBTv2 support entry
  - `d9828a2`: ref(psbt): extract taproot key-path signature storage into _sign_taproot_keypath
  - `24d4b59`: fix(psbt): correctness, RAM fixes in PSBTv2 parsing paths and revert signed byte helpers
  - `9577f0c`: fix(psbt): close PSBTv2 global-field validation gaps left by upstream rebase
  - `0b81ab3`: fix(psbt): dedupe the BIP-370 TX_MODIFIABLE update between PSBT and PSBTView
  - `31ac982`: feat(BIP-370): PSBTv2 support
  - `2b375a3`: (HEAD -> master) parsing: require empty scriptSigs in the global tx, walk it once in view()
  - `ff98e0f`: parsing: reject short reads and bound PSBT values
  - `eb6104f`: (tag: v0.8.2) bump version and update CHANGELOG.md


# Changelog 26.09.0 - September 2026

### New Maintainer
As of this release: I Jean Do (jdlcdl), am replacing Odudex as maintainer. Github's "selfcustody" account ownership has been exclusively transfered. As well the selfcustody (Krux) firmware signing-key has been securely shared (now known to: myself, Odudex and Jeff).  I will include attestations verifiable with my github/keybase gpg key whenever I use the selfcustody firmware signing key.

### Features
  - Implemented a mandatory disclaimer which must be acknowledged once per firmware version upon first boot, always reviewable in **About**.  Appropriate for this past summer, this version's disclaimer informs of Krux's innovative "Research and Development" focus, with intent to *ground* user expectations, to reinforce *"Don't trust, verify."*, and for users to assume responsibility for their decision to use Krux.
  - The mnemonic recovery flow now prioritizes format selection (QR Code, Words, From Storage, Other Formats) at the start, simplifying common recovery paths and improving user experience.
  - Added units and allowed ranges to numeric editors for Screensaver Time, Shutdown Time, and Buttons Debounce, providing clearer input guidance.

### Bug Fixes and Hardening
  - Corrected the GCM tag buffer size to match the 16 bytes written by the SDK, ensuring proper handling of cryptographic tags and maintaining compatibility with existing KEF envelopes.
  - Fixed issues where pressing 'back' incorrectly triggered "failed to load" errors in the SD card file browser and QR scanner. Error handling is now more robust, distinguishing between user cancellation and actual load failures.
  - Updated Embit to v0.8.2, incorporating hardened PSBT checks.
  - Past verification of *ktool* firmware-flasher binaries since v23.09.0; inclusion of these utilities in standard binary-reproducibility checks.

### Improvements
  - Added a critical privacy warning to the tamper detection documentation, alerting users that camera frames are stored unscrambled and could potentially be reconstructed from a flash dump.
  - Clarified the entropy measurement label display as "Estimated entropy:".

### Documentation
  - Updated the security contact information to include Jean Do.
  - Fixed dependency freezing issues related to `uv` auto-updating libraries.
  - Updated `mkdocs.yml` variables and contributor keys, and emphasized the importance of verifying both authenticity and integrity checks.


# Changelog 26.08.0 - August 2026

### Security Fixes
- Camera entropy: fix a heap buffer overflow in the Shannon entropy module. Only the Maix Bit could trigger it, a device discontinued in 25.09.0 with no known users; every other device feeds the module a frame that fits. The module copied the whole frame into a fixed 320x240 RGB565 (153,600 byte) scratch buffer, so the Maix Bit's larger CIF frames (352x288 RGB565, 202,752 bytes) wrote 49,152 bytes past the end. The scratch copy has been removed entirely, the read length is now capped and rounded to whole pixels, and the CIF path is gone along with the Maix Bit
- PSBT: stricter checks on the calculation of fee shown on screen
- PSBT: warn before signing when the wallet coordinator did not send enough data to confirm those amounts

### Removed Maix Bit Code
All Maix Bit support has been removed from the source tree, including its firmware build project. Support for the device was discontinued in 25.09.0, which at the time kept the build parameters available; those are now gone too. The OV5642 sensor handling, used only by that device, was removed along with it.

### Stackbit 1248 Vertical Layout
- Added vertical layout option for Stackbit 1248 backup display/mnemonic input, allowing users to choose between Standard (horizontal) and Vertical (transposed) grid orientations.

### Migrate UR encoding to uUR C module
Switch from the pure-Python urtypes and foundation-ur-py packages to the new uUR C module, allowing faster UR QR codes decoding with a smaller RAM footprint. Tests and the simulator now build the same module for CPython instead of shimming the pure-Python packages, so host and device run identical UR code.


### Other Bug Fixes and Improvements
- Remove the unused `os.urandom()` from the MaixPy firmware. It was never called by Krux and played no part in generating keys or mnemonics, which draw entropy from the camera or dice. It was backed by a deterministic PRNG, so it has been removed to keep it from being mistaken for a secure source later
- Fix display of negative amounts
- Improve scan TinySeed and other binary visibility by drawing punches only
- Added `flash_success` method to standardize green success flashes across confirmation screens
- Update Embit to latest - fff7ffa
- Replace custom quirc (library to decode QR codes from images) with k_quirc
- Fix default theme contrast failures for Light, CypherPink, network
  indicators, and Amigo info panels
- Simplify generated-mnemonic confirmation with `Continue` and grouped
  `Wallet Options`
- Stored mnemonics: a corrupt `seeds.json` is now reported and kept intact
  instead of being overwritten when storing a new mnemonic
- Reject Base58 addresses whose version byte matches no network, previously
  accepted as valid when verifying an address
- Settings: malformed `settings.json` content is handled without errors, and
  reading a setting no longer writes back to storage
- Hide the QR code title in line and region view modes, where it overlapped
  the part index

# Changelog 26.04.0 - April 2026

### Security Fixes
- Reject PSBT inputs with non-standard sighash types before signing
- Warn user before signing raw hashes in message signing
- Fix ZeroDivisionError in fee calculation for zero-value output PSBTs
- Validate multisig quorum: reject m=0 and m>n in key-value wallet files
- DeflateIO enforces 100KB max decompressed size, preventing zip bomb OOM via BBQR encoding "Z" or KEF decryption
- Enforce part_total limits in pMofN (1–99) and BBQR (≥1) QR parsers, preventing OOM via unbounded part accumulation
- Validate settings.json on load: enforce max file size and reject non-object payloads, preventing OOM and type-confusion via a malicious SD card
- KEF: enforce minimum PBKDF2 iterations on unwrap, preventing malicious envelopes from declaring a trivial work factor and bypassing key stretching
- PSBT: reject multi-key descriptors with more than one origin-less xpub, which would otherwise silently lose cosigner identity (taproot internal-key exception preserved)
- File manager: filter "."/".." and entries containing path separators from SD listings, blocking directory traversal via crafted FAT entries
- KEF decryption: in-session exponential backoff (1s, 2s, 4s … capped at 30s) on failed attempts, slowing interactive brute forcing without persisting lockout state to flash

# Changelog 26.03.0 - March 2026

### New Device Support: Embed Fire
This device shares similarities with the WonderMV but stands out with its larger 2.4" touchscreen.

### New Device Support: WonderK PRO
From the wonderful land of Korea, a new creation arrives: the WonderK PRO. Created by an entrepreneur who loves the Krux project, the WonderK follows in the footsteps of the WonderMV, but boasts a larger 2.8" display! Computer simulator for the WonderK device is also included.

### Loading a Descriptor Sets Wallet Attributes
Loading a descriptor is now a quick way to set wallet attributes, as all necessary information is extracted automatically. This eliminates the need for manual configuration and ensures consistency with your coordinator wallet.

### Changed BIP39 Passphrase Validation
Krux now displays a warning instead of blocking QR-encoded passphrases that contain non-ASCII characters. Users are encouraged to use QR codes containing only ASCII passphrases or non-ASCII that have already been normalized to NFKD.

### Easier to Scan UR QR Codes
Exported Uniform Resource (UR) QR codes, a widely adopted standard for exchanging PSBTs, now use uppercase data to reduce QR density, improving scan reliability without increasing the number of frames.

### Other Bug Fixes and Improvements
- Settings: Reduced default _Buttons Debounce_ value (with an even lower default on _M5StickV_)
- Settings: Expanded value ranges for _Touch Threshold_ and _Buttons Debounce_
- Swipe handling: Detection threshold has been slightly reduced
- Keypad: Added backtick **`**
- Bugfix: Screensaver not activating in menu pages without statusbar
- Embit: Improved BIP39 mnemonic validation
- Bug Fix: Corrected handling of certain binary-encoded QR codes
- Fix fingerprint unset warn message for rare case
- Improved QR code decoding performance and added inverted color QR code detection
- Allow non deterministic chaincodes to be used with Taproot provably unspendable keys

# Changelog 25.10.1 - October 2025

### Bugfix: Krux encrypted mnemonic as a passphrase is invalid, but no error was raised
Instead of displaying an error, the base43 encoded KEF Envelope was displayed and used as the passphrase - deriving the wrong wallet; since version 25.09.0
Solution: better error handling when decrypted data is invalid for the current context; error: "Failed to load".  Stricter validation to ensure passphrases are ASCII-only strings.

# Changelog 25.10.0 - October 2025

### New Device Support: TZT
The TZT CanMV is similar to the WonderMV but includes five buttons and a premium milled aluminum housing. Computer simulator for the TZT device is also included.

### Mnemonic XOR
Krux can now apply XOR operations on entropy bytes between a loaded mnemonic and another chosen one, similar to Coinkite's `SeedXOR` protocol.

### Code Optimization
Reduced firmware size by 25% and lowered RAM usage through code cleanup and optimizations.

### Increased SD Card Compatibility
Krux can now recognize and work with a wider range of SD cards that were previously unsupported.

### Discontinued Support for Maix Bit Device
The Maix Bit device has long been discouraged due to its poor-quality camera. Starting with this release, we are discontinuing support and it will no longer be included in future builds. The support and parameters for building its firmware from source, however, will be kept.

### Other Bug Fixes and Improvements
- Touchscreen test added in Tools for detection check
- wbits for deflate-decompress window set to 10 bits to match KEF spec
- Remove "Reboot" option and status bar, when empty, from Login menu
- Optimized Datum show: total pages are no longer visible, and navigation no longer wraps from the first page to the last or vice versa; better memory management and handling for large (~100K) files
- Enabled swipe up/down gestures on keypads, menus, and QR transcribe
- Fix mnemonic thermal printing when long words span multiple lines
- Tools -> Check SD card is now in Tools -> Device Tests
- All devices scan TinySeed and other binary grids in grayscale mode for better speed.
- Button functionality reestablished on some pages for Yahboom with v1.1 hardware

# Changelog 25.09.0 - September 2025

### Extended Encryption Options
The KEF encryption format now supports additional modes (CTR and the new default, GCM) and can hide strings of arbitrary length. This enables secure handling of passphrases, wallet descriptors, PSBTs, addresses, and other messages.

### Datum Tool
A new advanced utility for working with files, QR codes, and manual text input. It supports:
- Conversion between binary and common string encodings
- Encryption/decryption of KEF envelopes
- Exporting contents to QR or SD

### 2x Faster TC Flash Hash and Key Stretching
SHA-256 and PBKDF2-HMAC now use hardware-accelerated hashing, doubling the speed of TC Flash Hash tampering detection tool, encryption, and decryption.

### SD Card Airgapped Firmware Upgrade Optimizations
- Verifies firmware signature authenticity before prompting for update
- Ensures only compatible firmware can be installed
- Displays the firmware version being installed for confirmation
- Hardware-accelerated SHA-256 hashing and other optimizations speed up checks

### Support for "Old" Multisig Policies and Scripts
We added support for BIP45 (Legacy multisig `P2SH`) and complete BIP48 (Nested-Segwit `P2SH-P2WSH`).

### Button Turbo
Hold the NEXT or PREVIOUS button to move faster through menus and other keypads (Tinyseed, Stackbit, Mnemonic Editor, Show Datum).

### 'New Mnemonic' Menu Disabled with 'Hide Mnemonic'
When 'Hide Mnemonic' setting is enabled, the 'New Mnemonic' menu is automatically disabled.

### Improved Text Highlighting
Wallet fingerprint, network, keypad titles, settings categories, and prefix texts are now highlighted across all screens.

### Enhanced Settings Category Colors
Boolean settings (True/False) are now displayed with color (Green/Red) for improved visibility.

### Enhanced Address Verification 
To facilitate comparison, addresses are displayed in space-separated groups of 4 characters with alternating colors.

### Export Wallet Addresses
Export *receive or change* addresses to a CSV file on the SD card.

### New CNC Printer Support and Fixes (OpenBuilds GRBL 1.1)
- Fixed CNC/FilePrinter compatibility with optimized QR codes from v24.0.3.0
- Introduced CNC/GRBLPrinter for direct serial printing to CNC machines
- Added support to choose between router/laser head engravers

### Export QR Codes as SVG
Exported QR codes can now be saved as SVG images.

### Improved Tests
- Code coverage: 10,000+ lines (96%) with 680+ tests, improving stability and reliability
- Added in-device tests focusing on hardware-accelerated features in Tools

### Other Bug Fixes and Improvements
- Numbers are no longer printed as words in "Backup Mnemonic > Other formats > Numbers"
- Expanded keypad touch area to screen edges
- Tools > Print Test QR now asks for confirmation before printing
- Tools > Check SD Card now allows deleting files
- Load mnemonic > Via Manual Input > Word Numbers now shows the double mnemonic indicator (*) if applicable
- Added fingerprint to mnemonic preview and editor
- Fingerprint preview shown when changing wallet passphrase
- Passphrase and key entry now display length to reduce mistakes
- Saving encrypted mnemonic prompts to use fingerprint as ID
- Optimized board value checks
- Ellipsis now use a single character to save space
- Added QR code to About screen
- Fixed camera zoom mode clearing the QR progress bar
- Fixed camera orientation, when settings changed on Yahboom and WonderMV without requiring reboot
- Theme restart prompt appears only when changes are made
- Wallet Descriptor validation now warns if change addresses cannot be determined
- Wallet customization prompt now warns about descriptor unloading when something is changed
- Fixed long wallet derivation path displaying issues
- Added PSBT Review Again button to sign menu for verifying details muiltiple times without reloading the PSBT
- Added confirmation prompt before exiting after showing signed PSBT QR code
- Sign message now supports all binary file types
- Change Addresses menu hidden when descriptor cannot provide them
- List Addresses now allows swiping up or down to navigate to move between pages
- Hide Mnemonic now skips confirmation when loading via word numbers
- Text improvements for clarity and easier translation
- Fixed mixed ASCII/Asian fonts not using full display width
- Fixed menu entries cut off when translations span two lines
- Fixed entry update bug when switching between PAGE and swipe in large menus
- MaixPy Fix: Increased glyph indexing capacity for Amigo translations
- Fixed issue allowing incompatible script types from policies in Default Wallet settings


# Changelog 25.03.0 - March 2025

### Taproot and WSH Miniscript support

- Provides an indented visualization of Miniscript descriptor for easier inspection.
- Includes policy and cosigner verification.
- Supports custom derivations.
- Detects unspendable internal keys in Taproot.
- Contains several UI and settings modifications.

### Easter Eggs Reveal
Hints were added to unveil hidden features, such as swiping sideways to change the keypad keyset, switching camera modes, and adjusting QR code brightness.

### Rearranged Keypad Keysets 
Keypad keysets were organized to group similar keys and help with visibility. Also the *"ABC"* key now changes to *"123"*, *"<>."* and *"abc"* according to the next keyset.

### More Camera Modes
A zoomed camera mode is available for all cameras, and an anti-glare mode has been added to the GC0328 camera.

### More Intuitive Tamper Check
The Tamper Check Flash Hash now appears immediately after the Tamper Check code is created, clarifying its purpose and expected output.

### Display Customization Options
Display orientation on Yahboom and WonderMV devices can now be flipped.

### SD Card PSBT Signing Preserves All Fields
When signing via SD cards, all fields in a PSBT—including signatures from other keys—are preserved. This facilitates workflows across multiple devices and locations by allowing a single PSBT file to be sequentially signed by different devices.

### Other Bug Fixes and Optimizations
- New encrypted mnemonics show key-strength score during confirmation. If stored, will be sorted alphabetically.
- Flash Map drawing errors have been corrected.
- Address scanning for Blue Wallet has been fixed following its export format change.
- The use of “h” to indicate hardened derivation path nodes has been standardized.
- A faster algorithm for double mnemonic calculation has been introduced.
- PSBT change detection has been made more restrictive.


# Changelog 24.11.1 - November 2024

### Security Fix
This release addresses a vulnerability affecting AES-CBC encrypted mnemonics stored on flash storage, SD cards, and QR codes. Due to an implementation error, the Initialization Vector (IV) in our CBC encryption, which used camera-generated entropy, was not being correctly utilized, which meant it did not provide the intended additional entropy.


# Changelog 24.11.0 - November 2024

### Tamper Check Flash Hash and Tamper Check Code (Experimental)
The *Tamper Check Flash Hash* (TC Flash Hash) feature verifies the integrity of the device's flash memory by generating a unique tamper indicator that relies on hash properties. After setting up a *Tamper Check Code* (TC Code), this check can be performed at every boot or manually via `Tools -> Flash Tools`. The TC Code is a key component, required to execute the verification and detect unauthorized changes to the device's memory. Users can also fill unused memory blocks with camera-generated entropy to further mitigate tampering attempts.

### Flash Map
*Flash Map* is an auxiliary tool that allows users to visualize the regions of the device's memory that are empty. This helps users verify the results of actions such as:

- Wiping the device's memory
- Erasing the user's area
- Saving settings and encrypted mnemonics
- Filling empty blocks with camera-generated entropy

### Japanese Translation
Japanese translation has been added.

### BIP85: Allow Export Base64 Passwords
In  addition to BIP39 Mnemonics, users can now derive Base64 passwords from their keys. These passwords, which can be used in standard logins, can be noted down, saved to an SD card, or exported as a QR code.

### Vulnerability Fix: Block Import of Python Modules from SD Card
A feature of MicroPython, commonly used for general-purpose development, is the ability to run Python code directly from an SD card. However, with the recent implementation of tamper detection tools, this behavior is now considered a vulnerability. It was discovered that MicroPython would prioritize importing `.pyc` (Python frozen modules) from an SD card before checking the internal flash, which could be exploited to run unintended code from the SD card. To address this, a block has been implemented in MicroPython to prevent running any code from the SD card, enhancing the overall security of the device.

### Add Compatibility to Partial Text Mnemonic QR Codes
Partial Text Mnemonic QR Codes, like Coldcard's backups, where mnemonics words are cropped and contain only the first 3 or 4 letters, are now auto-completed and loaded.

### Multi-keypad Position Indicator
An indicator has been added to the bottom of keypads to help users identify the keypad index while swiping between them.

### WonderMV Simulator
Computer simulator for WonderMV device has been added.

### Krux Ethos
Guidelines have been created to assist with decision-making regarding the Krux project's interactions with contributors, users, and businesses that may create products or services related to Krux.

### Minor Bugfixes and Refactors
Several code improvements for better reliability and efficiency.


# Changelog 24.09.1 - September 26, 2024

### Fix Camera Orientation on Cube
Fix for the camera, that was being started upside-down on Maix Cube devices 


# Changelog 24.09.0 - September 25, 2024

### New Device Support: WonderMV
Manufactured by HiWonder, the WonderMV is similar to Yahboom K210 Module, with a few differences, including a metal enclosure, USB-C port, and screen backlight control.

### Added Support for East Asian Languages - Korean and Simplified Chinese
After implementing low-level support for different glyph form factors, we were finally able to introduce the long-awaited Korean language translation. Simplified Chinese support followed shortly thereafter.

### Faster PSBT Scanning
Reduced the time required to scan larger PSBTs by optimizing processing speed.

### Improved QR Code Scanning
Enhanced scan success rates in challenging conditions, such as reduced focus or scanning from greater distances.

### UI Standardization
The positions of "Yes" and "No" in prompts have been inverted to standardize the UI. Affirmative actions, such as "Yes," "Go," and "Proceed," will now be positioned on the right, while "No," "Esc," and "Back" will be on the left.

### Enhanced Scanning Progress Bars
QR code progress bars now provide more detailed information. For UR PSBTs, the progress bar indicates when a valid frame is captured, while for BBQR, it displays the index or position of the last successfully scanned frame.

### Mnemoniocs Editor - Loading Mnemonics
When manually loading an existing mnemonic, you can now correct typos and mistakes during the review stage by simply tapping or navigating to the incorrect words. The checksum word will be highlighted in red if the entered mnemonic is invalid to help detect eventual problems.

### Mnemonics Editor - New Mnemonic
When generating new mnemonics through dice rolls or camera images, you can now modify the entropy by changing some of the mnemonic words. The final word will dynamically adjust to always produce a valid checksum.

### Support for Scanning Various Binary Grid Formats
In addition to TinySeed, the camera can now scan and load mnemonics from equivalent formats, such as OneKey KeyTag, or even generic binary grids, like spreadsheets with colored, squared cells.

### Message Signing Using SD cards
Recently released in Sparrow, the SD card message signing workflow is now supported.

### Generate Double Mnemonics from Camera
When generating a new mnemonic using the camera, users can now choose to create a "Double Mnemonic," in addition to the standard 12 and 24-word options. This feature generates a 24-word mnemonic that, when split in half, forms two valid 12-word mnemonics.

### Increased Valid Touch Surface
To improve touch accuracy, especially on small touchscreens, the touch surface area of buttons has been increased to make better use of the available screen space.

### Add Account Descriptor Type Support 
Krux now accepts urtype.Account type QR code descriptors.

### Enhanced File Exploring
File explorer now better differentiate files from folders.

### Camera Adjustments for Yahboom and WonderMV
Sensitivity and exposure adjustments were made to the GC2145 sensor, enhancing the scanning success rate for Yahboom and WonderMV devices.

### About Shows Board Type
Ensure you flashed the correct firmware for your device consulting the "About" menu item.

### Simplified Translations
Messages and terms were simplified to reduce firmware size and maintenance.

### Bugfix - Signing Messages with ":" Character
Fixed an issue where signing messages containing the ":" character would result in invalid signatures when signing at addresses.

### Bugfix - Import of Base64 Encoded PSBTs from SD Card
Fixed an issue where base64 encoded PSBTs imported from an SD card were not correctly detected and parsed.

### Translation Removed: Polish
Polish translation was removed due to the lack of maintainers and known users.

### Code Refactor and Optimizations
Several optimizations to increase performance and code quality.


# Changelog 24.07.0 - July 15, 2024

### Maix Cube Support
The Maix Cube now has its first official release. This affordable and compact cube-shaped device, equipped with a built-in battery, is an excellent choice for those seeking a discreet option.

### Frozen Code - Speed and Security Improvement
Krux now runs cross-compiled (frozen) Python code instead of real-time compiled code. The Python real-time compiler and REPL have been disabled.

### More Single-sig Script Types Support
Beyond Native Segwit, users can now load Legacy, Nested Segwit, and Taproot script type wallets.

### Accounts Support
Users can now use custom account derivation indexes.

### Wallet Customization Options
New workflow to load wallets, faster for default settings and with more options when custom settings are needed. Wallet's network, script type, single/multisig, and account can be changed during and after loading a wallet.

### BIP85 Support
Generate, export, and load BIP85 child mnemonics.

### Wallet Sans Key
Krux now has a tool to load a trusted wallet descriptor to view addresses without the need for private keys.

### Add BBQr Support
Scan and export PSBTs and wallet descriptors in the compact and efficient BBQr format.

### Update Embit
Embit updated to 0.8.

### Auto Shutdown - Security and Battery Saving Feature
The device will automatically shut down at a configurable time if left on.

### Hide Mnemonics - Security Feature
Disable backup tools and hide private key data when a wallet is loaded.

### PSBT Path Mismatch
Detect and warn the user if the PSBT path differs from the loaded wallet's path. This is useful for users who use multiple script types with the same key, ensuring they use the correct account when sending transactions.

### Show Multisig PSBT Policy When Descriptor is Not Loaded
Ensure you are signing for the correct multisig setup by inspecting PSBT's fingerprints if the wallet descriptor is not loaded. If the descriptor is loaded, verification is done by Krux.

### Status Bar Shows Loaded Fingerprint
The loaded key's fingerprint is now shown in the status bar.

### Fee Percentage of Transaction
Show the transaction's fee as a proportion of the transaction cost, warning if it is greater than 10%.

### Sats/vB
PSBT now displays an accurate estimation of the transaction’s feerate.

### Brightness Control for Maix Cube and M5stickV
Adjust backlight intensity for better viewing and scanning from your Cube or M5stickV.

### Fast Forward for Buttons
Hold the NEXT or PREVIOUS buttons when navigating among letters while typing text to fast forward or backward.

### Add Display Settings for Maix Amigo
Add more display settings for Amigo to allow different display models to work properly.

### Faster Address Scanning and Exploring
The time to scan or display wallet addresses is now less than half compared to the previous version.

### Sign PSBTs Without Fingerprints
Krux will now sign PSBTs even if a fingerprint is not properly set on the coordinator. Krux will still warn the user to set it correctly or use Krux-exported public keys to set their coordinators.

### Dice Rolls Pattern Detection
Krux warns the user if it suspects there are patterns within the actual rolls

### Optimized SD Card Signing
Better suited for large transactions, SD card signing is now more RAM efficient, allowing transactions with +100 inputs to be signed in less than a minute.

### Stand Alone Verifiable Signed PSBTs
As required in BIP174, signed PSBT QR codes and SD card files now contain all the required data to verify the signatures without needing the original, unsigned PSBT.

### Camera Optimizations for Yahboom (ver:1.1) With GC2145 Camera
Recent Yahboom K210 devices (ver:1.1) come with the GC2145 camera instead of the OV2640 (ver:1.0). Optimizations and features, such as anti-glare, have been added for the new camera.

### Yahboom and Cube Devices Added to Simulator
Simulator can now run as M5stickV, Amigo, Dock, Yahboom, and Cube.

### Files sorted in SD file explorer
The SD file explorer now sorts files in ascending order, showing directories first.

### Receive or change address now starts with the index 0
Address explorer now shows receive and change address starting at index 0 instead of number 1.

### Other Small Fixes and Code Optimizations
Bugfixes, optimizations and code refactoring.


# Changelog 24.03.0 - March 12, 2024

## Changes

### Wipe Device
Option on tools to wipe the device, permanently removing settings and stored encrypted mnemonics by erasing every single bit of user's flash space.

### Better Deletion of Mnemonics Stored on SD card
When deleting an encrypted mnemonic from an SD card, Krux will now overwrite the memory area making it impossible to recover the previously stored data.

### Save and Load Wallet Output Descriptor from SD card
Create or load from a wallet output descriptor file on an SD card. The backup file format is compatible with most coordinators.

### Sign Messages at a Derived Bitcoin address
Sign messages from Sparrow and Specter, via QR code, also attesting a Bitcoin address belongs to you.

### Reproducible Builds
To enhance the reproducibility of firmware builds, random variables such as file write timestamps have been removed from the build process. As a result, builds from developers' computers, those built within GitHub Actions from published code, and those you compile locally are more likely to be identical and have the same hash checksum as the official and beta releases. This change ensures greater consistency and traceability across all builds.

### Add Entropy Quality Estimation for Mnemonic Creation.
Entropy quality estimators, like Shannon's entropy, were added to mnemonic generation through dice rolls and camera snapshot.

### IRQ Interfaces
Button and touch presses are now detected by the application through IO interrupts. Meaning inputs events will be registered and handled even if they happened when other tasks were being executed by the processor, resulting in a better UX.

### Restore Default Settings
Option to restore the device's settings to its factory state.

### Optimized Settings Storage
Device's storage is now used more efficiently, data is stored less frequently, only in case a setting is changed from defaults.

### Amigo's Power Manager Enhancements
The power management behavior for the Amigo device has been standardized. Previously, some devices would not wake up from shutdown or sleep mode. Now, these devices will fully shut down when the shutdown option is selected from the menu, and they will always power on when the power button is pressed for 1 second.

### GUI Enhancements
Icons, information text boxes, and rounded shapes are now present at the GUI.

### Mnemonic Numbers
To match the input options, export mnemonics as decimal, hexadecimal, or octal numbers. When loading from numbers, a new numbers confirmation screen was added.

### Optimized QR codes
QR codes rendering is faster and uses less RAM.

### Export QR Codes as Images to SD Card
Some QR codes can be exported as images to SD card.

### Screensaver
Optional screensaver to reduce pixels' burn-in and grab the attention of the user when the device is left powered on.

### Addresses Exploring
More receive and change addresses per page are shown on bigger screens.

### Update Embit to version 0.7
Use the latest Embit release.

### Maix Dock Simulator
Now Krux PC simulator can also run in Maix Dock mode, mimicking appearance and characteristics of the most DIY Krux device.

### New Compatible Device - Yahboom
The Yahboom Aimotion K210 module, a compact touchscreen device, now has its first official firmware release.

### Join Amigo IPS and Amigo TFT firmwares
Users will be able to flash a single firmware and change display settings if their device was shipped with a display different from standard TFT.

### Other Small Fixes and Code Optimizations
Many other small fixes and optimizations under the hood.


# Version 23.09.1 - November 18, 2023
This release contain bugfixes:

Encrypted Mnemonic QR codes would fail to decrypt if PBKDF2 iterations settings was changed to non multiple of 10,000.

QR code transcription helpers that highlight regions could crash on edges of some QR code sizes.

Address navigation "previous" menu option wouldn't show correct number.


# Version 23.09.0 - September 12, 2023
After a long year, new features are finally coming out of beta and making their way into a stable release. Also @jreesun appointed @odudex as the new lead maintainer of the project.

## Changes

### Battery Indicator
Check battery status of M5stickV or Maix Amigo on top right of the screen.

### New Mnemonic From Camera
Use camera as a source of entropy to quickly create a mnemonic.

### Tiny Seed - Export, Print, Punch, Manually Load or Scan
Import and export a binary representation of your mnemonic, in a format popularized by Tiny Seed metal plates. BIP39 mnemonic words number, ranging from 1 to 2048 are punched in binary format on a rectangular grid.
Krux will automatically convert a mnemonic to Tiny Seed format allowing to print or transcript it. You can also load a tiny seed toggling word bits on screen, or make use of machine vision capabilities of K210 chip to directly scan a Tiny Seed mnemonic backup stored on metal or paper.

### Stackbit - Import and Export
Without needing tools, guides or dictionaries, import and export another metal plate backup format, where each of the four digits of the word's number is a sum of marked (punched) numbers 1,2,4 and 8.

### Enter Mnemonic as Word Numbers - Hex and Octal formats
Also available in some metal plate backup formats, you could load your mnemonic words from its decimal BIP39 word number (1-2048), now you can also load from its hexadecimal(0x1-0x800) or octal(01-04000) word number.

### Encryption and Storage
Conveniently store your mnemonics on device's internal flash memory or removable SD card, protecting them with encryption. It is now possible to export encrypted QR codes too.

### Addresses
Beyond verifying your wallet's receive addresses, you can now also list, export and print receive and change addresses.

### SD Card Hot plugging
SD cards can now be inserted and removed at any time, making it easier to use it for signing transactions, messages and storing encrypted mnemonics.

### Transcript Tools for QR codes
Different visualization modes which make it easier to transcript QR codes.

### Transaction Details
When signing a transaction, more information is presented, ensuring that the user sees all details before signing.

### Tools
#### Check SD Card
Check if the SD card is detected and explore its content.

#### Delete Mnemonic
Delete any stored encrypted mnemonic, on device's internal flash memory or SD card.

#### Print Test QR
Quickly print a test QR code to check and optimize your printer setup.

#### Create QR Code
Enter a text input to create, print or transcript a QR code that can be later used as an encryption key or as a passphrase.

### Themes
Choose your color theme according to your preference.

### Thermal Printing and CNC
More mnemonic export formats and tools to create and print generic QR codes to be used as passphrases or encryption keys. You can also export QR codes to gcode files and save them in SD cards, allowing you to machine them GRBL compatible CNCs without the need of computers and CAD tools.

### More Settings
#### Persist
Choose where you want to store your settings, on internal flash memory or SD card.

#### Touchscreen
If your device has touchscreen you can change the touch detection threshold.

### Languages
Dutch translations were added.

### UI Tweaks
Small changes to optimize user experience.

### Under the Hood
Small bugfixes, optimizations and code refactoring, targeting better compatibility with coordinator softwares, faster boot and better RAM management.


# Version 22.08.2 - September 13, 2022

This patch release reverts the zpub QR code format, once again including key origin derivation info which is necessary for BlueWallet to use when preparing PSBTs for signing with single-key wallets.

It is recommended to update to this version if you are using a single-key "Imported Watch-only" wallet with BlueWallet and are seeing a "cannot sign" error message when trying to send an outgoing transaction. If so, please do the following:

1. Upgrade Krux to this new release
2. Delete the affected wallet in BlueWallet (funds are safu as long as you have your mnemonic)
3. Create a new wallet in BlueWallet by importing from the new zpub QR code that Krux now displays.
4. Open the wallet in BlueWallet and pull down to fetch the old wallet's transaction history.
5. Create a new outgoing transaction and scan the QR code with Krux.
6. Krux should display the tx information and allow you to sign.
7. Display the signed QR back to BlueWallet.
8. Broadcast!


# Version 22.08.1 - August 11, 2022

This release is to fix a bug that would have prevented Amigos from performing airgapped upgrades to the next release.


# Version 22.08.0 - August 10, 2022

This latest version of Krux is brought to you by @odudex, who tirelessly worked for months to get Krux working on three new devices: the Maix Amigo, Maix Bit, and Maix Dock. Thank you for all your hard work! 

Many other improvements to Krux were made along the way which will be listed below. 

Enjoy!

## Installing
For instructions on how to install this release, please follow the *Getting Started* guide on [https://selfcustody.github.io/krux/](https://selfcustody.github.io/krux/).

To perform an airgapped upgrade (with a microSD card) from a previous signed release, please follow the directions here: [https://selfcustody.github.io/krux/getting-started/installing/#upgrade-via-microsd-card](https://selfcustody.github.io/krux/getting-started/installing/#upgrade-via-microsd-card)

## Changes
### ¡Three Amigos!
Krux now supports three new devices: Maix Amigo, Maix Bit, and Maix Dock. The Amigo is an all-in-one device with a touchscreen display, while the Dock and Bit are more DIY-focused kits where some assembly is required.
 
### New touchscreen UI + UX enhancements
Along with being usable on multiple devices now, Krux also has native touchscreen support and many refinements to its UI to make better use of the screen space it has. More work has gone into improving UX including the ability to escape out of the mnemonic loading or creation screens at any point.

### Built-in translations + Portuguese
Krux now includes translations in the firmware due to using a more space-efficient font format. With this change, the rendering issues with Vietnamese characters have also been fixed. A new Portuguese translation has been added.

### Amigo support added to Krux Simulator
The Krux Simulator, which lets you simulate on your PC what it would be like to run Krux on a device, was updated to support the Amigo. There is also now a PC option if you want to run Krux "natively" on your PC (**NOTE**: This is a toy for fun and is *not recommended* for real usage).

### CompactSeedQR support
Support for scanning SeedSigner’s newer "CompactSeedQR" QR codes

### BIP39 passphrases
Support has been added for BIP39 passphrases. After loading a mnemonic, you will be asked if you want to "Add a passphrase?" to it.

### Export signed PSBTs to microSD
You can now save a signed PSBT to microSD which should help users having trouble getting their webcams to read the tiny QR codes on the M5StickV. Furthermore, Krux supports loading a PSBT from microSD as well if you want to forgo QR codes entirely.

### Better mnemonic generation
The flow for entering rolls has been streamlined to allow more rapid input, with your string of rolls now being visible along the top of the screen as you go. We also introduced a change to how the D6 roll string is built, no longer including "-" between rolls prior to hashing to have consistency with ColdCard and SeedSigner. 

Note: We continue to use a "-" separator between D20 rolls to avoid reducing state space due to collisions (e.g., rolling 1-17 and 11-7 would result in the same 117 string without a separator, and would thus have the same hash)

### Back button and rotary encoders
All devices, even the M5StickV, support moving backward in the UI now. The left-side power button on the M5StickV no longer does one-press resets and instead acts as a third input button. Note: You can still shutdown the device by holding it down for 5 seconds.

Support for using a rotary encoder as the previous and next buttons has also been added. Check out @odudex’s open source case design with instructions on how to use one with the Dock:
[https://github.com/odudex/DockEncoderCase](https://github.com/odudex/DockEncoderCase)

Just to note, he also has a case design for the Bit:

[https://github.com/odudex/MaixBitCase](https://github.com/odudex/MaixBitCase)

### Updated website + i18n future
The Github Pages site has been updated with new documentation and screenshots for the Amigo.

A new internationalization (i18n) framework has been added by @qlrd that will allow the website to be easily translated to other languages so we can eventually have documentation for every language that Krux supports!

@qlrd is also working on a graphical installer we hope to start making use of in the future when it’s ready. Keep tabs on it here: [https://github.com/qlrd/krux-installer](https://github.com/qlrd/krux-installer)


# Version 22.03.0 - March 31, 2022
Finally, after much TODO, the first official release of Krux is out!

Krux will be following a calendar version release schedule similar to Ubuntu, hence the first release is version (20)22.03.0. If any glaring security issues or important bugfixes come up, they will make their way into point releases such as 22.03.1, 22.03.2, etc. All new work will go toward major releases which will get a new year and month combo.

Thank you to everyone who contributed their time and effort toward this release. It's been very cool to see people take an interest in the project! Also, a special thank you is due to @stepansnigirev for creating the embit library that Krux leans so heavily on.

## Installing
For instructions on how to install this release, please follow the Getting Started guide on [https://selfcustody.github.io/krux/](https://selfcustody.github.io/krux/).
