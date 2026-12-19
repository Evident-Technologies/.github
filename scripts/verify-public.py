from pathlib import Path
import hashlib, json, re, xml.etree.ElementTree as ET
root = Path(__file__).resolve().parents[1]
assets = root / "profile/assets"
manifest = json.loads((assets / "manifest.json").read_text())
assert set(manifest) == {str(p.relative_to(root)) for p in assets.rglob("*") if p.is_file() and p.name != "manifest.json"}
for name, digest in manifest.items():
    p = root / name
    assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, name
    if p.suffix == ".svg":
        raw = p.read_text()
        assert not re.search(r"<!DOCTYPE|<!ENTITY", raw, re.I)
        for e in ET.fromstring(raw).iter():
            assert e.tag.split("}")[-1] not in {"script", "foreignObject", "image", "a", "style"}
            for k,v in e.attrib.items():
                assert not k.lower().startswith("on") and not k.endswith("href")
                assert not re.search(r"url\((?!#)", v)
for p in [root / "README.md", root / "profile/README.md"]:
    for src in re.findall(r'src="([^"]+)"', p.read_text()):
        assert (p.parent / src).is_file(), src
print("Public asset integrity and local image references passed")
