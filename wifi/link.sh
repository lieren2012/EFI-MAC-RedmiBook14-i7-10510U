#!/bin/bash
set -eu
dest="../$1/AirportItlwm-Tahoe.kext/Contents"
mkdir -p "$dest/MacOS"
k="$dest/MacOS/AirportItlwm"
orig=../../EFI/OC/Kexts/AirportItlwm-Tahoe.kext/Contents
cat >../module.c <<'EOF'
#include <mach/kmod.h>
extern kern_return_t _start(kmod_info_t *,void *), _stop(kmod_info_t *,void *);
KMOD_EXPLICIT_DECL(com.zxystd.AirportItlwm,"2.4.0",_start,_stop)
kmod_start_func_t *_realmain = 0;
kmod_stop_func_t *_antimain = 0;
int _kext_apple_cc = __APPLE_CC__;
EOF
clang -arch x86_64 -mmacosx-version-min=10.15 -mkernel -nostdlibinc -DKERNEL -DKERNEL_PRIVATE -isystem MacKernelSDK/Headers -c ../module.c -o ../module.o
ld -arch x86_64 -kext -platform_version macos 10.15 15.2 -o "$k" ../module.o ../obj/*.o MacKernelSDK/Library/x86_64/libkmod.a
python3 - "$dest" "$orig" <<'PY'
import sys,plistlib,pathlib
d,s=[pathlib.Path(i)/'Info.plist' for i in sys.argv[1:]]
p=plistlib.loads(s.read_bytes()); raw=plistlib.loads(pathlib.Path('AirportItlwm/WCL/Info.plist').read_bytes())
for key in ('OSBundleLibraries','IOKitPersonalities'):
 assert p[key]==raw[key],key
p={k:v for k,v in p.items() if not k.startswith(('DT','BuildMachine'))}
d.write_bytes(plistlib.dumps(p))
PY
plutil -lint "$dest/Info.plist"
file "$k"
nm -uj "$orig/MacOS/AirportItlwm"|sort -u > ../old.sym
nm -uj "$k"|sort -u > "../$1/new.sym"
comm -13 ../old.sym "../$1/new.sym"|head -20
