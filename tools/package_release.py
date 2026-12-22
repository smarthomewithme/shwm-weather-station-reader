#!/usr/bin/env python3
"""Package verified native ESPHome ESP32 family factory candidates for Suite."""
import argparse, base64, datetime, hashlib, json, pathlib, re, struct, os, subprocess
P={
'esp32dev':('ESP32',0,4),
'esp32c3-supermini':('ESP32-C3',5,4),
'xiao-esp32s3':('ESP32-S3',9,8),
'esp32s3-devkitc-1-n8':('ESP32-S3',9,8),
'xiao-esp32c6':('ESP32-C6',13,4),
}
def sha(b): return hashlib.sha256(b).hexdigest()
def image_length(b,chip,mb):
    if len(b)<64 or b[0]!=0xe9 or b[2]!=2 or b[3]!=({4:0x20,8:0x30}[mb]) or struct.unpack_from('<H',b,12)[0]!=chip or b[23]!=1 or not 1<=b[1]<=16:
        raise ValueError(f"ESP image header mismatch: {b[:24].hex()}")
    cursor=24;check=0xef
    for _ in range(b[1]):
        if cursor+8>len(b): raise ValueError("Truncated segment")
        n=struct.unpack_from("<I",b,cursor+4)[0];cursor+=8
        if n<1 or cursor+n+33>len(b): raise ValueError("Invalid segment")
        for value in b[cursor:cursor+n]: check ^= value
        cursor+=n
    pos=cursor|15;end=pos+33
    if end>len(b) or b[pos]!=check or hashlib.sha256(b[:pos+1]).digest()!=b[pos+1:end]:
        raise ValueError("ESP image checksum mismatch")
    return end

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--board",choices=P,required=True)
    p.add_argument("--project",default="weather-station-reader")
    p.add_argument("--version",default="1.0.0")
    p.add_argument("--repository",default="smarthomewithme/shwm-weather-station-reader")
    a=p.parse_args()
    root=pathlib.Path(__file__).resolve().parents[1]
    out=root/"build-output"; log=(out/"build.log").read_text(errors="replace")
    log=re.sub(r"\x1b\[[0-9;]*m","",log)
    images=list((root/"variants/.esphome/build").rglob("firmware.factory.bin")) + list((root/".esphome/build").rglob("firmware.factory.bin"))
    if len(images)!=1: raise ValueError(f"Expected one factory image, got {len(images)}")
    raw=images[0].read_bytes();(out/"firmware.factory.bin").write_bytes(raw)
    fw=re.search(r"INFO Checking ESP-IDF (\d+\.\d+\.\d+) framework",log)
    tc=re.search(r"/idf/tools/((?:xtensa|riscv32)-esp-elf)/([A-Za-z0-9_.+-]+)/",log)
    version=re.search(r"INFO ESPHome (\d+\.\d+\.\d+)",log)
    built=re.search(r"Build Info:.*build_time_str=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) \+0000",log)
    if not (fw and tc and version and built and "Successfully compiled program." in log):
        raise ValueError("Missing actual build metadata")
    commit=subprocess.check_output(["git","rev-parse","HEAD"], cwd=root,text=True).strip()
    if os.environ.get('GITHUB_REPOSITORY')!=a.repository: raise ValueError("Repository identity mismatch")
    repo=re.fullmatch(r"smarthomewithme/([a-z0-9][a-z0-9-]{1,39})",a.repository)
    if not repo or repo[1].removeprefix('shwm-')!=a.project: raise ValueError("Project mismatch")
    chip,chipid,mb=P[a.board]
    if not 131072<=len(raw)<=4194304: raise ValueError("Factory image size")
    boot_start=4096 if a.board=="esp32dev" else 0
    if raw[:boot_start]!=b"\xff"*boot_start: raise ValueError("Unexpected leading bootloader gap")
    boot=image_length(raw[boot_start:32768],chipid,mb)
    if raw[boot_start+boot:32768]!=b'\xff'*(32768-boot_start-boot): raise ValueError("Unexpected bootloader gap")
    app_len=image_length(raw[65536:],chipid,mb);end=65536+app_len
    if any(v!=255 for v in raw[end:]): raise ValueError("Unexpected trailing data")
    b=raw[:end];app=b[65536:]
    # A managed OTA update must retain the exact partition map and the same app bytes.
    expected_partition={4:"f325abdf110d1d8d92948911a0a0f332009a07684ceede870d9972514cdc4b6a",8:"b5497613a534fc7dc709dc8c1f8e15f56ed6dd6cb34ad22909e70cd53a33bbfa"}[mb]
    if sha(b[32768:36864])!=expected_partition: raise ValueError("OTA partition map changed; requires a new USB installation")
    if len(app)>(1835008 if mb==4 else 3932160): raise ValueError("OTA app exceeds slot")
    ota_path=images[0].with_name("firmware.ota.bin")
    ota=ota_path.read_bytes()
    if ota!=app: raise ValueError("OTA differs from verified factory application")
    if b"SHWM MANAGED OTA V1\0" not in app: raise ValueError("Missing managed OTA marker")
    if ("manifest-"+a.board+".json").encode() not in app: raise ValueError("Wrong board OTA feed")
    (out/"firmware.ota.bin").write_bytes(ota)
    (out/"ota-index.json").write_text(json.dumps({"board":a.board,"version":a.version,"commit":commit,"chip":chip,"bytes":len(ota),"sha256":sha(ota),"md5":hashlib.md5(ota).hexdigest(),"partition_sha256":expected_partition},separators=(",",":")))

    marker=("shwm."+a.project.replace("-","_")).encode()
    if marker not in app or ("SHWM BOARD "+a.board).encode()+b"\0" not in app or (a.version+"\0").encode() not in app or b"SHWM2 TRACE " in app: raise ValueError("Wrong firmware application")
    flash={"mb":mb,"mode":"dio","frequency_mhz":40,"offsets":{"factory":0,"bootloader":boot_start,"partitions":32768,"ota_data":36864,"application":65536}}
    r={"schema":1,"project":a.project,"role":"reader","board":a.board,"version":a.version,"chip":chip,"flash":flash,"repository":a.repository,"commit":commit,
        "esphome":version[1],"framework":"ESP-IDF "+fw[1],"toolchain":tc[1]+" "+tc[2],
        "compiled_at":datetime.datetime.strptime(built[1],"%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "usb_protocol":None,"usb_id":None,"report_schema":None,"image_sha256":sha(b),"bytes":len(b),"synthetic":False}
    m={"schema":1,"chip":chip,"board":a.board,"version":a.version,"parts":[{"file":"firmware.bin","offset":0,"sha256":sha(b)}]}
    receipt={k:r[k] for k in ["schema","repository","commit","esphome","framework","toolchain","compiled_at","image_sha256"]}
    receipt.update(boot_bytes=boot,app_bytes=app_len,application_sha256=sha(app))
    parts={name:json.dumps(x,separators=(",",":")) for name,x in [("release",r),("manifest",m),("receipt",receipt)]}
    bundle={"format":"shwm-firmware-bundle-v1",**{k+"_json":v for k,v in parts.items()},"image_b64":base64.b64encode(b).decode(),
        "sha256":{**{k:sha(v.encode()) for k,v in parts.items()},"image":sha(b)}}
    f=out/f"shwm-firmware-{a.project}-bundle.json"
    f.write_text(json.dumps(bundle,separators=(",",":")))
    idx={"schema":1,"project":a.project,"role":"reader","board":a.board,"version":a.version,"commit":commit,"repository":a.repository,
         "minimum_suite":"1.9.20.36.65.15","factory_sha256":sha(b),"compiled_at":r["compiled_at"],
         "bundle":{"name":f.name,"bytes":f.stat().st_size,"sha256":sha(f.read_bytes())},"ota":None,
         "notes":"Factory candidate; separate physical board acceptance required."}
    (out/"shwm-release.json").write_text(json.dumps(idx,separators=(",",":")))
    print(f"{a.board}: {len(b)} bytes, SHA256 {sha(b)}, chip={chip}, flash={mb}MB")
if __name__=="__main__": main()
