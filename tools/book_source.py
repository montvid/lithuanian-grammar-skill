"""Publish complete book extractions and pin all of a reader's files to one run."""

import atexit
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "build" / "book"
PDF = ROOT / "source" / "praktine_lietuviu_kalbos_gramatika.pdf"
PRODUCTS = ("plain.txt", "accented.txt", "plain_layout.txt", "accented_layout.txt", "plain_raw.txt")
REBUILD = "Run tools/extract.sh to rebuild the book text."


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@contextmanager
def book_lock(mode):
    # The public directory stays in place, including during legacy migration.
    fd = os.open(BOOK, os.O_RDONLY)
    try:
        fcntl.flock(fd, mode)
        yield
    finally:
        os.close(fd)


def copy_legacy_products(destination):
    for name in PRODUCTS:
        if (BOOK / name).is_file():
            shutil.copyfile(BOOK / name, destination / name)


def verified_manifest(generation):
    data = (generation / "manifest.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != generation.name.split("-", 1)[0]:
        raise ValueError("manifest.json does not match the generation's SHA-256")
    manifest = json.loads(data)
    source_digest = manifest.get("source_sha256") if isinstance(manifest, dict) else None
    if not isinstance(source_digest, str) or not re.fullmatch(r"[a-f0-9]{64}", source_digest):
        raise ValueError("invalid source SHA-256 in manifest.json")
    files = manifest.get("files")
    if not isinstance(files, dict) or set(files) != set(PRODUCTS):
        raise ValueError("invalid product list in manifest.json")
    for name in PRODUCTS:
        if sha256(generation / name) != files[name]:
            raise ValueError(f"{name} does not match its SHA-256")
    return manifest


def book_directory():
    """Return one generation, readable for the lifetime of this process."""
    if not BOOK.is_dir():
        raise SystemExit(f"No extracted book at {BOOK}. {REBUILD}")
    with book_lock(fcntl.LOCK_SH):
        current = BOOK / "current"
        if current.is_symlink():
            generation = current.resolve()
        else:
            if not (BOOK / "plain.txt").is_file():
                raise SystemExit(f"No extracted plain.txt in {BOOK}. {REBUILD}")
            # A pre-migration reader may still be running when the first publish
            # converts the public paths to links. Keep its original files together.
            snapshot = tempfile.TemporaryDirectory(prefix="legacy-book-")
            atexit.register(snapshot.cleanup)
            generation = Path(snapshot.name)
            copy_legacy_products(generation)
        if not current.is_symlink() or generation.name.startswith("legacy-"):
            if PDF.is_file():
                print(f"Warning: legacy book text has no source provenance. {REBUILD}",
                      file=sys.stderr)
            return generation
    try:
        digest = verified_manifest(generation)["source_sha256"]
    except (OSError, ValueError) as error:
        raise SystemExit(f"Cannot verify book provenance ({error}). {REBUILD}") from None
    if PDF.is_file() and sha256(PDF) != digest:
        raise SystemExit(f"Book text and source PDF have different SHA-256 hashes. {REBUILD}")
    return generation


def book_file(name):
    """Return one product of the current generation, or stop with a rebuild hint."""
    path = book_directory() / name
    if not path.is_file():
        raise SystemExit(f"No {name} in the extracted book. {REBUILD}")
    return path


def publish(work):
    products = work / "products"
    source_digest = sha256(work / "source.pdf")
    metadata = {
        "source_sha256": source_digest,
        "files": {name: sha256(products / name) for name in PRODUCTS},
    }
    manifest = json.dumps(metadata, indent=2, sort_keys=True) + "\n"
    (products / "manifest.json").write_text(manifest, encoding="utf-8")
    for file in products.iterdir():
        file.chmod(file.stat().st_mode & ~0o222)
    generations = BOOK / ".generations"
    key = hashlib.sha256(manifest.encode("utf-8")).hexdigest()

    def switch(name, target):
        # A relative symlink retains its target text when renamed into BOOK.
        link = work / "next-link"
        link.symlink_to(target)
        os.replace(link, BOOK / name)

    with book_lock(fcntl.LOCK_EX):
        if sha256(PDF) != source_digest:
            raise SystemExit(f"The source PDF changed during extraction. {REBUILD}")
        generations.mkdir(exist_ok=True)
        for generation in generations.glob(key + "*"):
            try:
                if verified_manifest(generation) == metadata:
                    break
            except (OSError, ValueError):
                continue
        else:
            generation = generations / key
            if generation.exists():
                # Never replace the directory out from under a pinned reader.
                generation = generations / (key + "-" + work.name)
            products.rename(generation)
        current = BOOK / "current"
        if not current.is_symlink() and any((BOOK / n).is_file() for n in PRODUCTS):
            # Each facade must still deliver its old bytes until the last switch.
            # If interrupted while adding links, the next publish can continue.
            old = work / "legacy"
            old.mkdir()
            copy_legacy_products(old)
            legacy = generations / ("legacy-" + work.name)
            old.rename(legacy)
            switch("current", legacy.relative_to(BOOK))
        for name in PRODUCTS:
            target = Path("current") / name
            public = BOOK / name
            if not public.is_symlink() or os.readlink(public) != str(target):
                switch(name, target)
        switch("current", generation.relative_to(BOOK))


if __name__ == "__main__":
    publish(Path(sys.argv[1]))
