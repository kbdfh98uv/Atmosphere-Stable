"""Audit the unpinned historical Tencent release; do not install or execute it."""
import hashlib
import io
import json
from pathlib import Path
import stat
import urllib.request
import zipfile
from stable_build import safe_path

URL = "https://github.com/CaiMiao/Tencent-switcher-GUI/releases/download/0.1.2/tencent-switcher-gui.zip"
SIZE = 2920213

def download():
    with urllib.request.urlopen(URL, timeout=90) as response:
        data = response.read(SIZE+1)
    if len(data)!=SIZE:
        raise ValueError("Historical asset size mismatch")
    return data

def main():
    first,second=download(),download()
    digest=hashlib.sha256(first).hexdigest()
    if hashlib.sha256(second).hexdigest()!=digest:
        raise ValueError("Repeated download mismatch")
    result={"repository":"CaiMiao/Tencent-switcher-GUI","tag":"0.1.2",
            "asset_id":75315057,"url":URL,"size":SIZE,
            "sha256":digest,"digest_source":"computed-two-downloads-https-not-publisher",
            "files":[]}
    with zipfile.ZipFile(io.BytesIO(first)) as z:
        seen=set()
        for item in z.infolist():
            p=safe_path(item.filename)
            key=p.as_posix().casefold()
            if item.is_dir(): continue
            if key in seen or stat.S_ISLNK(item.external_attr>>16) or item.file_size>64*1024*1024:
                raise ValueError("Unexpected ZIP entry")
            seen.add(key)
            data=z.read(item)
            result["files"].append({"path":p.as_posix(),"size":len(data),
                                   "sha256":hashlib.sha256(data).hexdigest(),
                                   "nro":data[16:20]==b"NRO0"})
    if sum(x["nro"] for x in result["files"])!=1:
        raise ValueError("Expected exactly one NRO")
    output=Path("tencent-audit.json")
    output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(output.read_text(encoding="utf-8"))

if __name__=="__main__":
    main()
