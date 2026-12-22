#!/usr/bin/env python3
"""Read toolchain info from the actual ESPHome build log; fail closed if absent."""
import datetime, pathlib, re, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[1]
log=(root/"build-output/build.log").read_text(errors="replace")
log=re.sub(r"\x1b\[[0-9;]*m","",log)
fw=re.search(r"framework-espidf\s+@\s+[^\s]+\s+\((\d+\.\d+\.\d+)\)",log)
tc=re.search(r"(toolchain-xtensa(?:-esp32)?-esp-elf)\s+@\s+([A-Za-z0-9_.+-]+)",log)
version=re.search(r"ESPHome\s+(\d+\.\d+\.\d+)",log)
if not (fw and tc and version):
    sys.exit("Unable to extract verified ESPHome, ESP-IDF or toolchain version; inspect the retained build log.")
candidates=list((root/".esphome/build").rglob("firmware.factory.bin"))
if len(candidates)!=1:
    sys.exit(f"Expected one factory image, got {len(candidates)}")
now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
commit=subprocess.check_output(["git","rev-parse","HEAD"], cwd=root,text=True).strip()
out=root/"build-output"
subprocess.run([sys.executable,str(root/"tools/package_bundle.py"),str(candidates[0]),"--commit",commit,
                "--esphome",version[1],"--framework",f"ESP-IDF {fw[1]}","--toolchain",f"{tc[1]} {tc[2]}",
                "--compiled-at",now,"--output",str(out/"shwm-weather-firmware-bundle.json")],check=True)
(out/"firmware.factory.bin").write_bytes(candidates[0].read_bytes())
