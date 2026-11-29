## Is Krux a hardware wallet?
The term "hardware wallet" typically refers to devices dedicated to storing private keys and signing transactions. These devices often feature specific security components like secure element chips.

Krux was initially developed as a signer, operating exclusively in amnesic mode, which requires users to load their keys each time the device is powered on. However, Krux has evolved and now offers the option to store mnemonics, similar to traditional hardware wallets. These mnemonics can be stored in the device's internal memory or on SD cards.

Krux does not include hardware secure elements. The security of stored data relies on encryption. Read more about [Krux Encryption - Regarding BIP39 Mnemonics](getting-started/features/encryption/encryption.md/#regarding-bip39-mnemonics).

**Note**: Due to the inherent fragility of electronic components, never use your Krux device or SD card encrypted storage as your sole backup method. Always maintain a physical backup for added security.

## What is the test (beta) version?

> ⚠️  The [test (beta) repository](https://github.com/odudex/krux_binaries) is archived and no longer maintained. No further beta releases, bug fixes or security updates will be made. The text below is kept for reference; use the official, signed releases instead.

The test (beta) version included the latest and most experimental features, which we occasionally shared on our social media. The firmware was published exclusively in the [test (beta) repository](https://github.com/odudex/krux_binaries). It was meant for users who were curious about new features or wanted to participate in the development process by hunting bugs, providing feedback, and sharing ideas in our Telegram groups or other social media platforms.

Just remember that for regular use, use the official versions, which are the signed and documented ones.

## What is Krux Mobile Android app?

> ⚠️  [KruxMobileApp](https://github.com/selfcustody/KruxMobileApp) is archived and no longer maintained. Existing APKs will not receive bug fixes or security updates. The text below is kept for reference; use the app for learning purposes only.

### How can I find it?
The Krux Mobile Android app was a test (beta) project and is no longer developed. Its last APKs remain available at [KruxMobileApp](https://github.com/selfcustody/KruxMobileApp). They require Android 6.0 or above.

### How can I install it?
The APK is not available on the Play Store. You can download the APK directly or transfer it to your Android device via SD card or USB cable. To install it, you may need to configure your Android device to allow installations from unknown sources.

### Is it safe to use?
The Krux Mobile Android app was designed for learning about Krux and Bitcoin air-gapped transactions. Due to the numerous potential vulnerabilities inherent in smartphones, such as the lack of control over the operating system, libraries, and hardware peripherals, the Krux app **should NOT be used** to manage wallets containing savings or **important keys and mnemonics**. For secure management of your keys, **a dedicated device** is recommended.
