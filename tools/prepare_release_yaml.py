#!/usr/bin/env python3
"""Materialize only release version and exact board identity in selected factory YAML."""
import pathlib, re, sys
p=pathlib.Path(sys.argv[1])
board, version=sys.argv[2:]
if not re.fullmatch(r'\d+\.\d+\.\d+',version): raise ValueError('Invalid release version')
if board not in ('esp32dev','esp32c3-supermini','xiao-esp32s3','esp32s3-devkitc-1-n8','xiao-esp32c6'): raise ValueError('Invalid board')
text=p.read_text()
match=re.search(r'^    version: "(\d+\.\d+\.\d+)"$',text,re.M)
if not match: raise ValueError('Missing source project version')
old=match.group(1)
text=text.replace('version: "'+old+'"','version: "'+version+'"').replace('v'+old,'v'+version)
marker='ESP_LOGI("SHWM", "SHWM BOARD '+board+'");'
if marker not in text:
    if board!='esp32dev' or text.count('ESP_LOGI("EM3390", "BOOT v'+version)!=1: raise ValueError('Missing board marker')
    text=text.replace('ESP_LOGI("EM3390", "BOOT v'+version,marker+'\n          ESP_LOGI("EM3390", "BOOT v'+version)
p.write_text(text)
