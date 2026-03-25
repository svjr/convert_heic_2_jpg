#!/usr/bin/env python3
"""Create release ZIP file for ConvertHEIC2JPG"""

import zipfile
import sys
from pathlib import Path

def main():
    dist_dir = Path(r'C:\CodigoFonte\ConvertHEIC2JPG\dist\ConvertHEIC2JPG')
    zip_path = Path(r'C:\CodigoFonte\ConvertHEIC2JPG\ConvertHEIC2JPG_release.zip')
    
    print("[STEP 5] Creating release ZIP file...")
    print(f"  Source: {dist_dir}")
    print(f"  Target: {zip_path}")
    
    if not dist_dir.exists():
        print(f"[ERROR] dist folder not found: {dist_dir}")
        return False
    
    files_added = 0
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for file_path in sorted(dist_dir.rglob('*')):
                if file_path.is_file():
                    arcname = file_path.relative_to(dist_dir.parent)
                    zf.write(file_path, arcname)
                    files_added += 1
        
        if zip_path.exists():
            zip_size_mb = zip_path.stat().st_size / 1024 / 1024
            print(f"\n[SUCCESS] ZIP created successfully!")
            print(f"  Files added: {files_added}")
            print(f"  ZIP size: {zip_size_mb:.2f} MB")
            print(f"  Location: {zip_path}")
            return True
        else:
            print("[ERROR] ZIP file was not created")
            return False
    except Exception as e:
        print(f"[ERROR] Failed to create ZIP: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
