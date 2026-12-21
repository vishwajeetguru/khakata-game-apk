from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from zipfile import ZipFile, ZIP_STORED
import sys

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
        if name=="src/game.js":
            assert old.count(b"[[.66,145000],[.78,176000],[.61,118000]][mode]")==1
            assert new==old.replace(b"[[.66,145000],[.78,176000],[.61,118000]][mode]",
                                    b"[[.66,145000],[.96,270000],[.61,118000]][mode]")
        else:
            assert sha256(old).digest()==sha256(new).digest(),name
        if Path(name).suffix.lower() in ('.mp3','.ogg','.opus','.wav','.mp4','.webm'):
            assert member.compress_type==ZIP_STORED,name
print(f"PASS: {len(files)} runtime files; all upstream bytes match except the one expected resolution adjustment.")
