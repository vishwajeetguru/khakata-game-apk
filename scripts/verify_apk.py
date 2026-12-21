from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from zipfile import ZipFile, ZIP_STORED
import sys
from android_runtime import android_runtime_bytes

apk, source = map(Path, sys.argv[1:3])
files = check_output(["git", "-C", str(source), "ls-files", "-z", "index.html", "assets", "src"]).split(b"\x00")
files = [name.decode() for name in files if name and not name.startswith(b"src/sections/")]
with ZipFile(apk) as z:
    assert z.testzip() is None
    assert 'classes.dex' in z.namelist()
    packed = {name[11:] for name in z.namelist() if name.startswith("assets/web/")}
    assert packed == set(files), (set(files)-packed, packed-set(files))
    for name in files:
        old=(source/name).read_bytes()
        member=z.getinfo('assets/web/'+name)
        new=z.read(member)
        expected=android_runtime_bytes(name, old)
        assert sha256(new).digest()==sha256(expected).digest(),name
        if Path(name).suffix.lower() in ('.mp3','.ogg','.opus','.wav','.mp4','.webm'):
            assert member.compress_type==ZIP_STORED,name
print(f"PASS: {len(files)} runtime files; all upstream bytes match except the reviewed Android adaptations.")
