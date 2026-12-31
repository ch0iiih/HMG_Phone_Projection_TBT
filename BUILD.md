# Building Phone Projection TBT 1.0.19

Requires JDK 11+ (Java 8 bytecode target), Android API 19 android.jar, Android SDK d8, zip, and the HMG-API source tree. HMG-API is available at https://github.com/Open-HMG/HMG-API. The build expects its core/runtime/java and core/runtime/stubs directories. Release build checked against commit `9b57914818e93cf62887349b60dacbca83396bfe` (1.0.2 runtime).

```sh
export HMG_API=/path/to/HMG-API
export ANDROID_JAR=/path/to/android-19/android.jar
export D8=/path/to/android-sdk/build-tools/VERSION/d8
export SIGNING_KEY=/private/path/to/author.key
./build.sh
```

The standard update ZIP appears under dist/. The author key is not included. A differently signed build cannot replace the maintainer-signed installation without the appropriate uninstall/reinstall procedure. Do not change the installed mod identity to bypass signature checks.

## Native helper

native/prebuilt/libstockgraph.so is the project-owned, tested ARM32 JNI helper, not a stock navigation engine. Full source and link-only libdl stubs are in navigation-api/native. To rebuild with Zig and a JDK:

```sh
export JAVA_HOME=/path/to/jdk
export ZIG=/path/to/zig
sh navigation-api/native/build-helper.sh
```

The output is navigation-api/native/libstockgraph.so. The build uses the tested prebuilt helper because NativePayload pins its exact digest. Rebuilding with a different compiler can change the bytes; review the resulting ABI/imports and update the digest only after verification before replacing the prebuilt file. Never package the link-only libdl stub. The helper expects only dlsym and dladdr from the device libdl.so. Vehicle stock engines and firmware are not redistributed.

## Tests

Java regression tests are under tests/. Compile against the app classes, Android API 19, runtime and source stubs. Run each package-qualified test main; NativePayloadTest takes native/prebuilt/libstockgraph.so as its argument. CompoundLoaderTest expects classes/ and tests/ output directories as siblings. Python tests exercise callback replay and exporter behavior with temporary data. They use build-119/classes, runtime/, stubs/ and android.jar plus the public root scripts, recipes/ and native/prebuilt helper. No private vehicle logs are required for the default test cases.

## Installer

Build the log helper with native/log-copy/build.sh and Zig if needed. The standard ZIP is the signed HMG-API update. A NEMESIS application wrapper includes this intact ZIP and the reviewed install/uninstall scripts from installer/. Build it with `python3 tools/build_application_package.py dist/phone-projection-tbt-1.0.19.zip dist/phone-projection-tbt-1.0.19-nemesis-package.zip`. tools/build_usb_installer.py wraps that application package in a separate type=install USB descriptor. Do not put an application descriptor directly at the USB root.

All release ZIPs use stored entries for compatibility with the target ZIP reader. Verify the HMG-API signature and ZIP CRCs after packaging. Keep signing keys, raw captures and stock binaries out of source archives.

## Lane guard and layout

Build `native/iap2` as described in [native/README.md](native/README.md). The recipe and `src/LaneGuardLayout.java` are generated together; `tests/lane_layout_test.py` compares their group offset, complete bytes and digest. The release uses the generated, reviewed recipe checked into this repository. Rebuilding is optional unless changing its C/assembly source.

Python ARM replay tests use `unicorn` and `pyelftools`. `tests/native/lane_wire_status_replay.py` accepts a private stock Parcel library using `TBT_IAP2ACC_FIXTURE`; no stock fixture is part of the source ZIP. Default Java and Python integration tests do not require private captures.

## Release packaging

The already signed update in `release/1.0.19` is the release payload. `tools/prepare_release_assets.py` verifies its ECDSA signature, pinned signer, file manifest and consistency with public configuration/recipes/prebuilt helper before creating NEMESIS, USB and source archives plus SHA256SUMS. This step needs OpenSSL, Python, Git and zip-compatible standard-library support; it never needs the author's private key.

The version-specific GitHub workflow publishes only these reviewed assets and the release notes. It runs when its signed payload is updated on main, or by manual dispatch, using a repository-scoped `GITHUB_TOKEN` with contents write permission. No signing or vehicle credentials are required in CI.

The optional unit command policy test uses the GPL-3.0 host checker from [Chunwol/gen5w-kr](https://github.com/Chunwol/gen5w-kr/tree/414404ef62cd8b2b5accdab6b0df7897152174ff/tests). Set GEN5W_TESTS to the directory containing gen5w_unit_commands.py and unit/{commands,policy}.txt from that revision.
