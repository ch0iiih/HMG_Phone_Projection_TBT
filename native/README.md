# Native helpers

## Lane notification guard

`iap2/lane-notify-check.c` and `iap2/lane-guard-entry.S` build the verified LX2 PE 260902 iAP2 recipe. The stock library is used only at runtime and is not distributed.

Requires Clang, Zig and Python `pyelftools`:

```sh
export TBT_ZIG=/path/to/zig
python3 native/iap2/build-guard.py
python3 tests/lane_layout_test.py
```

The build generates `recipes/lane-notify-guard.recipe` and `src/LaneGuardLayout.java` from the same ELF symbols and code bytes. Keep both in the same commit. Never copy the subgroup offset by hand. The fixed slots for notify/destroy/resume/logger/original are asserted during linking; runtime additionally checks guard identity, relative slots, original callback and adjacent dispatch records before writing.

Display packets contain only standard lane fields. Original wire TLVs are bounded hex diagnostics outside the display packet, so they cannot consume space for later lanes. A missing diagnostic logger skips logging and still calls the original receiver.

`tests/native/lane_multi_packet_test.py` requires `unicorn` and `pyelftools` plus the locally built ELF. It executes complete 1–8 lane packets through the ARM converter and final validator. `lane_wire_status_replay.py` additionally requires `TBT_IAP2ACC_FIXTURE` pointing to your privately obtained stock library to test its Parcel stage; that fixture must never be committed or redistributed.

## Stock map JNI helper

`prebuilt/libstockgraph.so` is the project-owned ARM32 JNI library. Its source and portable build are in `navigation-api/native`. It reads only a verified, already loaded engine. No vehicle stock engine is bundled. Rebuilding this helper requires ABI/import validation and a matching `NativePayload` digest before replacing the pinned prebuilt binary.
