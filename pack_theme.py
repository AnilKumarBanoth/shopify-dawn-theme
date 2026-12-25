import os
import zipfile

base_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(base_dir, "dawn", "dawn-15.3.0")
dest_zip = os.path.join(base_dir, "dawn-with-variants.zip")

if os.path.exists(dest_zip):
    os.remove(dest_zip)

with zipfile.ZipFile(dest_zip, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(src_dir):
        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, src_dir)
            z.write(full_path, rel_path.replace("\\", "/"))

size_mb = os.path.getsize(dest_zip) / (1024 * 1024)
print(f"Packaged theme zip: {size_mb:.2f} MB ({os.path.getsize(dest_zip)} bytes)")
