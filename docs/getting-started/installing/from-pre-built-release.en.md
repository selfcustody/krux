This page explains how to download and install Krux firmware from our official, pre-built latest release.

[<img src="../../../img/badge_github.png" width="186">](https://github.com/selfcustody/krux/releases)

### Verify the files
Before installing the release, it's a good idea to check that:

1. The *SHA256 hash* of `{{latest_krux}}.zip` matches the hash in `SHA256SUMS`:
    ```bash
    sha256sum --check SHA256SUMS
    ```

    On Mac you may need to install `coreutils` to be able to use `sha256sum`:
    ```
    brew install coreutils
    ```

    This check is done to ensure the integrity and completeness of files downloaded.  Seeing "OK" per file entry proves that your downloaded file is an exact copy of the file intended for download, that it is complete, and that it has not been modified along the way.

2. The *DER signature file* `SHA256SUMS.sig` can be verified with the [`selfcustody.pem` public key](https://github.com/selfcustody/krux/blob/main/selfcustody.pem) found in the root of the krux repository.

    You can either do this manually or with the `krux` shell script, which contains helper commands for this:
    ```bash
    ### Using krux script ###
    ./krux verify SHA256SUMS selfcustody.pem

    ### Manually using openssl ###
    openssl sha256 <SHA256SUMS -binary | openssl pkeyutl -verify -pubin -inkey selfcustody.pem -sigfile SHA256SUMS.sig
    ```
    *expect "Signature Verified Successfully" for the *selfcustody* firmware signing key.*

    Alternatively, the *GPG signature file* `SHA256SUMS.asc` can be verified for Krux contributors -- if they have also signed a pre-built release:
    ```bash
    gpg --verify SHA256SUMS.asc SHA256SUMS
    ```
    *expect "GOOD SIGNATURE" from the maintainer -- and/or other contributors that you trust.*

    These checks are done to ensure that the repository maintainer -- or other contributors, have provably attested to the exact SHA256SUMS file checked above, and that it truly represents the binary release files.  Without this check, we have no idea who has authored or signed-off on the release.

    Fun fact: Each new Krux release is signed with Krux!


### Flash the firmware onto the device
Extract the latest version of Krux you downloaded and enter the folder:
```bash
unzip {{latest_krux}}.zip && cd {{latest_krux}}
```

Connect the device to your computer via USB (for Maix Amigo, make sure you’re using bottom port), power it on, and run the following, replacing `DEVICE` with either `m5stickv`, `amigo`, `cube` or `yahboom` (to Yahboom you may need to manually specify the port, for example `/dev/ttyUSB0` on Linux or `COM6` on Windows):
```bash
./ktool -B goE -b 1500000 maixpy_DEVICE/kboot.kfpkg
```

For `dock`, `wonder_mv` or `tzt` use the `-B dan` parameter:
```bash
./ktool -B dan -b 1500000 maixpy_DEVICE/kboot.kfpkg
```

For `embed_fire` use the `-B dan` parameter and `-b 400000` (maximum supported baud rate):
```bash
./ktool -B dan -b 400000 maixpy_embed_fire/kboot.kfpkg
```

----8<----
flash-krux-logo.en.txt
----8<----

----8<----
amigo-more-info-faq.en.txt
----8<----

#### Troubleshooting
If `ktool` fails to run, you may need to give it executable permissions with `chmod +x ./ktool`, or you might need to use "sudo" if your user don't have access to serial port. In Windows or Mac you may need to explicitly allow the tool to run by adding an exception for it.

If the flashing process fails midway through, check the connection, restart the device, and try the command again.

Two serial ports are created when `Amigo` are connected to a PC. Sometimes Ktool will pick the wrong port and flashing will fail. Manually specify the serial port to overcome this issue using `-p` argument:

##### Linux
See the correct port using `ls /dev/ttyUSB*`, in the example below we use `/dev/ttyUSB0`:
```bash
./ktool-linux -B goE -b 1500000 maixpy_amigo/kboot.kfpkg -p /dev/ttyUSB1
```

##### Windows
See the correct port at **Device Manager -> Ports (COM & LPT)**, in the example below we use `COM6`:
```pwsh
.\ktool-win.exe -B goE -b 1500000 maixpy_amigo\kboot.kfpkg -p COM6
```

##### Mac
Remove the Gatekeeper quarantine extended attribute from ktool-mac:
```bash
xattr -d com.apple.quarantine ktool-mac
```

See the correct port using the command line: `ls /dev/cu.usb*`, in the example below we use `/dev/cu.usbserial-10` (If the output isn't what you expect try a different cable, preferably a smartphone usb-c charger cable):
```bash
./ktool-mac -B goE -b 1500000 maixpy_amigo/kboot.kfpkg -p /dev/cu.usbserial-10
```

Different OS versions may have different port names, and the absence of ports may indicate a connection, driver or hardware related issue. See [Troubleshooting](../../troubleshooting.md/#device-not-charging-or-being-recognized) for more info.

----8<----
tips-after-install.en.txt
----8<----
