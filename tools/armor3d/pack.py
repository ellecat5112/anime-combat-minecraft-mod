import zipfile, os, sys, re
src, overlay, dst = sys.argv[1:4]
over = {}
for root, _, files in os.walk(overlay):
    for f in files:
        p = os.path.join(root, f); over[os.path.relpath(p, overlay).replace(os.sep, '/')] = p
drop = re.compile(r'^assets/(naruto|jjk|fma)/(looks/rigs/armor/.*_[0-9]\.json|textures/look/armor/.*_[0-9]\.png)$')
n_rep = n_drop = 0
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zo:
    for info in zi.infolist():
        if drop.match(info.filename): n_drop += 1; continue
        if info.filename in over:
            zo.write(over.pop(info.filename), info.filename); n_rep += 1; continue
        zo.writestr(info, zi.read(info.filename), compress_type=info.compress_type)
    for name, p in sorted(over.items()): zo.write(p, name)
print('replaced', n_rep, 'added', len(over), 'dropped', n_drop)
