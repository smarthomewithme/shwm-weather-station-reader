#!/usr/bin/env python3
"""Package a real ESP32 factory image; hashes are integrity, not a signature."""
import argparse, base64, datetime, hashlib, json, pathlib, re, struct

def sha(b): return hashlib.sha256(b).hexdigest()
def image_length(b):
    if len(b)<64 or b[0]!=0xe9 or b[2:4]!=b'\x02\x20' or b[12:14]!=b'\x00\x00' or b[23]!=1 or not 1<=b[1]<=16:
        raise ValueError("ESP32 DIO/40MHz/4MB hashed image required")
    cursor=24
    check=0xef
    for _ in range(b[1]):
        if cursor+8>len(b): raise ValueError("Truncated segment")
        n=struct.unpack_from("<I",b,cursor+4)[0]
        cursor+=8
        if n<1 or cursor+n+33>len(b): raise ValueError("Invalid segment")
        for value in b[cursor:cursor+n]: check ^= value
        cursor+=n
    pos=cursor|15
    end=pos+33
    if end>len(b) or b[pos]!=check or hashlib.sha256(b[:pos+1]).digest()!=b[pos+1:end]:
        raise ValueError("ESP image checksum mismatch")
    return end

def main():
    p=argparse.ArgumentParser()
    p.add_argument("factory",type=pathlib.Path)
    p.add_argument("--commit",required=True)
    p.add_argument("--esphome",required=True)
    p.add_argument("--framework",required=True)
    p.add_argument("--toolchain",required=True)
    p.add_argument("--compiled-at",required=True)
    p.add_argument("--version",default="1.0.0")
    p.add_argument("--output",type=pathlib.Path,default=pathlib.Path("shwm-weather-firmware-bundle.json"))
    a=p.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}",a.commit): p.error("Supply actual committed source SHA")
    for v in [a.version,a.esphome]:
        if not re.fullmatch(r"\d{1,4}\.\d{1,4}\.\d{1,4}(?:-[a-zA-Z0-9]+(?:[.-][a-zA-Z0-9]+)*)?",v): p.error("Invalid version")
    if not re.fullmatch(r"ESP-IDF \d+\.\d+\.\d+",a.framework): p.error("Supply actual ESP-IDF version")
    datetime.datetime.strptime(a.compiled_at,"%Y-%m-%dT%H:%M:%SZ")
    b=a.factory.read_bytes()
    if not 131072<=len(b)<=4194304 or b[:4096]!=b'\xff'*4096: p.error("Invalid factory image")
    boot=image_length(b[4096:32768])
    if b[4096+boot:32768]!=b'\xff'*(28672-boot): p.error("Unexpected bootloader gap")
    app_len=image_length(b[65536:])
    end=65536+app_len
    if any(v!=255 for v in b[end:]): p.error("Unexpected trailing data")
    b=b[:end]
    app=b[65536:]
    if b"shwm.weather_station_reader" not in app or b"SHWM2 TRACE " in app: p.error("Wrong firmware application")
    flash={"mb":4,"mode":"dio","frequency_mhz":40,"offsets":{"factory":0,"bootloader":4096,"partitions":32768,"ota_data":36864,"application":65536}}
    r={"schema":1,"project":"weather-station-reader","role":"reader","board":"esp32dev","version":a.version,"chip":"ESP32",
       "flash":flash,"repository":"smarthomewithme/shwm-weather-station-reader","commit":a.commit,"esphome":a.esphome,
       "framework":a.framework,"toolchain":a.toolchain,"compiled_at":a.compiled_at,"usb_protocol":None,"usb_id":None,"report_schema":None,
       "image_sha256":sha(b),"bytes":len(b),"synthetic":False}
    m={"schema":1,"chip":"ESP32","board":"esp32dev","version":a.version,"parts":[{"file":"firmware.bin","offset":0,"sha256":sha(b)}]}
    receipt={k:r[k] for k in ["schema","repository","commit","esphome","framework","toolchain","compiled_at","image_sha256"]}
    receipt.update(boot_bytes=boot,app_bytes=app_len,application_sha256=sha(app))
    parts={name:json.dumps(x,separators=(",",":")) for name,x in [("release",r),("manifest",m),("receipt",receipt)]}
    bundle={"format":"shwm-firmware-bundle-v1",**{k+"_json":v for k,v in parts.items()},"image_b64":base64.b64encode(b).decode(),
        "sha256":{**{k:sha(v.encode()) for k,v in parts.items()},"image":sha(b)}}
    a.output.write_text(json.dumps(bundle,separators=(",",":")))
    print(f"{a.output}: {len(b)} bytes, SHA256 {sha(b)}; import and test privately before public approval")
if __name__=="__main__": main()
