"""Writes icon.png and source.json for the AltStore source, next to TestApp.ipa."""
import datetime
import json
import os
import struct
import zlib

repo = os.environ["REPO"]            # e.g. user/altstore-testapp
version = os.environ["VERSION"]      # e.g. 1.0.3
build = os.environ["BUILD"]          # e.g. 3
base = f"https://github.com/{repo}/releases/latest/download"


def write_icon(path, size=256, rgb=(0, 122, 255)):
    row = b"\x00" + bytes(rgb) * size
    raw = row * size

    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


write_icon("icon.png")

source = {
    "name": "Test Source",
    "identifier": "com.altstoretest.source",
    "sourceURL": f"{base}/source.json",
    "iconURL": f"{base}/icon.png",
    "apps": [
        {
            "name": "Test",
            "bundleIdentifier": "com.altstoretest.testapp",
            "developerName": "Test",
            "subtitle": "Eine Test-App",
            "localizedDescription": "Eine einfache Test-App, die nur \"Test\" anzeigt.",
            "iconURL": f"{base}/icon.png",
            "tintColor": "#007AFF",
            "versions": [
                {
                    "version": version,
                    "buildVersion": build,
                    "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "size": os.path.getsize("TestApp.ipa"),
                    "downloadURL": f"https://github.com/{repo}/releases/download/v{version}/TestApp.ipa",
                    "minOSVersion": "15.0",
                }
            ],
            "appPermissions": {"entitlements": [], "privacy": {}},
        }
    ],
    "news": [],
}

with open("source.json", "w", encoding="utf-8") as f:
    json.dump(source, f, indent=2, ensure_ascii=False)
print(json.dumps(source, indent=2, ensure_ascii=False))
