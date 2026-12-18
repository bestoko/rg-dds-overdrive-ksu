"""Pack a staged Magisk module folder into a flashable zip.

    python3 tools/mkzip.py <staged-folder> <output.zip>

Uses forward-slash paths and Unix line endings whatever the host OS is, which is what the
installer on the device needs.
"""
import os
import sys
import zipfile

TEXT = (".sh", ".prop", ".rule", "update-binary", "updater-script")


def main(src, dst):
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _dirs, files in sorted(os.walk(src)):
            for name in sorted(files):
                path = os.path.join(root, name)
                arc = os.path.relpath(path, src).replace(os.sep, "/")
                data = open(path, "rb").read()
                if name.endswith(TEXT):
                    data = data.replace(b"\r\n", b"\n")
                info = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o755 << 16
                z.writestr(info, data)
    print("wrote", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
