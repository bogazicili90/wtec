#!/usr/bin/env python3
"""Stage exactly versioned Colab reproduction assets, without altering results."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def _copy_verified(source: Path, destination: Path, expected_sha256: str | None = None) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"Missing package file: {source}")
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError(f"Frozen SHA-256 mismatch for {source}: {digest}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
            raise FileExistsError(f"Refusing to overwrite different existing file: {destination}")
        print(f"ALREADY OK: {destination}")
        return
    shutil.copyfile(source, destination)
    print(f"STAGED: {destination}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--drive-root', type=Path,
                        default=Path('/content/drive/MyDrive'),
                        help='Root directory of mounted Google Drive')
    args = parser.parse_args()
    v4 = ROOT / 'code' / 'model_harness_v0_4_5.zip'
    v5 = ROOT / 'code' / 'model_harness_v0_5_1.zip'
    for archive, expected_version in ((v4, '0.4.5'), (v5, '0.5.1')):
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError(f'Invalid ZIP: {archive}')
            if f'version = "{expected_version}"'.encode() not in z.read('pyproject.toml'):
                raise ValueError(f'Unexpected harness version: {archive}')
    legacy = args.drive_root / 'reproduction_harness_v4'
    stage2 = args.drive_root / 'reproduction_harness_v5'
    _copy_verified(v4, legacy / v4.name)
    _copy_verified(v5, stage2 / v5.name)
    for name in ('phi', 'mistral'):
        frozen = json.loads((ROOT / 'configs' / f'{name}_factorial_confirmatory_v1.json').read_text())
        audit = frozen['qualification']['audit_file']
        _copy_verified(ROOT / 'audits' / audit, legacy / audit,
                       expected_sha256=frozen['qualification']['audit_sha256'])
    print('PASS: both harness versions and frozen Phi/Mistral qualification audits staged.')


if __name__ == '__main__':
    main()
