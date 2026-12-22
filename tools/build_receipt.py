#!/usr/bin/env python3
"""Read toolchain info from the actual ESPHome build log; fail closed if absent."""
import datetime, pathlib, re, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[1]
out=root/"build-output"
log=(out/"build.log").read_text(errors="replace")
log=re.sub(r"\x1b\[[0-9;]*m","",log)
candidates=list((root/".esphome/build").rglob("firmware.factory.bin"))
if len(candidates)!=1:
    sys.exit(f"Expected one factory image, got {len(candidates)}")
# Retain the real compiled image even if a receipt/layout verification fails.
image=out/"firmware.factory.bin"
image.write_bytes(candidates[0].read_bytes())
fw=re.search(r"INFO Checking ESP-IDF (\d+\.\d+\.\d+) framework",log)
tc=re.search(r"/idf/tools/(xtensa-esp-elf)/([A-Za-z0-9_.+-]+)/xtensa-esp-elf/bin/xtensa-esp32-elf-gcc",log)
version=re.search(r"INFO ESPHome (\d+\.\d+\.\d+)",log)
built=re.search(r"Build Info:.*build_time_str=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) \+0000",log)
if not (fw and tc and version and built and "Successfully compiled program." in log):
    sys.exit("Unable to extract verified ESPHome, ESP-IDF, toolchain or build UTC time; inspect retained build log.")
now=datetime.datetime.strptime(built[1],"%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%dT%H:%M:%SZ")
commit=subprocess.check_output(["git","rev-parse","HEAD"], cwd=root,text=True).strip()
subprocess.run([sys.executable,str(root/"tools/package_bundle.py"),str(image),"--commit",commit,
                "--esphome",version[1],"--framework",f"ESP-IDF {fw[1]}","--toolchain",f"{tc[1]} {tc[2]}",
                "--compiled-at",now,"--output",str(out/"shwm-weather-firmware-bundle.json")],check=True)
