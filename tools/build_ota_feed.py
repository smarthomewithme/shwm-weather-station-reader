#!/usr/bin/env python3
"""Generate board-isolated HTTPS OTA manifests from checked CI artifacts, no WordPress dependency."""
import base64, hashlib, json, pathlib, re, sys, shutil
src,dst=map(pathlib.Path,sys.argv[1:3])
version,commit=sys.argv[3:]
assert re.fullmatch(r'\d+\.\d+\.\d+',version)
assert re.fullmatch(r'[0-9a-f]{40}',commit)
repo="smarthomewithme/shwm-weather-station-reader"
boards={"esp32dev":"ESP32","esp32c3-supermini":"ESP32-C3","xiao-esp32s3":"ESP32-S3","esp32s3-devkitc-1-n8":"ESP32-S3","xiao-esp32c6":"ESP32-C6"}
sha=lambda b:hashlib.sha256(b).hexdigest()
for board,chip in boards.items():
    d=src/("release-"+board)
    index=json.loads((d/"ota-index.json").read_text())
    app=(d/"firmware.ota.bin").read_bytes()
    bundle=json.loads((d/"shwm-firmware-weather-station-reader-bundle.json").read_text())
    factory=base64.b64decode(bundle["image_b64"],validate=True)
    release=json.loads(bundle["release_json"])
    assert index["board"]==board and index["chip"]==chip and index["version"]==version and index["commit"]==commit
    assert release["commit"]==commit and release["version"]==version and release["board"]==board and release["chip"]==chip and release["repository"]==repo
    assert release["image_sha256"]==sha(factory)
    assert app==factory[65536:] and index["bytes"]==len(app) and index["sha256"]==sha(app) and index["md5"]==hashlib.md5(app).hexdigest()
    assert index["partition_sha256"]==sha(factory[32768:36864])
    assert ("SHWM BOARD "+board).encode()+b"\0" in app and b"SHWM MANAGED OTA V1\0" in app
    assert ("manifest-"+board+".json").encode() in app
    binary=pathlib.Path("binaries")/board/version/"firmware.ota.bin"
    target=dst/binary; target.parent.mkdir(parents=True,exist_ok=False); shutil.copyfile(d/"firmware.ota.bin",target)
    manifest={"name":"SHWM Weather Station Reader","version":version,"builds":[{"chipFamily":chip,"ota":{"path":f"https://raw.githubusercontent.com/{repo}/firmware-updates/{binary.as_posix()}","md5":index["md5"],"release_url":f"https://github.com/{repo}/releases/tag/firmware/weather-station-reader/reader/{board}/v{version}","summary":"Managed firmware candidate; physical acceptance may still be pending. Review release notes."}}]}
    (dst/f"manifest-{board}.json").write_text(json.dumps(manifest,separators=(",",":"))+"\n")
    print(board,version,index["sha256"])
