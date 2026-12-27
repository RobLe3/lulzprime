"""Check the original revision 2 rank corpus without extracting it into Git."""

import csv
import gzip
import hashlib
import io
import sys
import zipfile

from lulzprime import CoverageError, PrimeIndex

SHA = "a917a33b0fd55f5436d163a41b88ada2b8751f0c50de4200e16297dac4126357"


def main() -> None:
    with zipfile.ZipFile(sys.argv[1]) as archive:
        raw = archive.read("LULZprime-Plan/compressed/requests.csv.gz")
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Unexpected regression corpus")
    with PrimeIndex.open(path=sys.argv[2], profile=sys.argv[3]) as index:
        hits = misses = 0
        for line in csv.DictReader(io.StringIO(gzip.decompress(raw).decode())):
            rank = int(line["n"])
            if rank <= index.max_rank:
                if index.resolve(rank) != int(line["prime"]):
                    raise ValueError(f"Bad answer at {rank}")
                hits += 1
            else:
                try:
                    index.resolve(rank)
                except CoverageError:
                    misses += 1
                else:
                    raise ValueError(f"Unexpected hit at {rank}")
        if hits + misses != 131_072:
            raise ValueError("Incomplete corpus")
        print(index.profile, hits, "exact hits;", misses, "strict rejections")


if __name__ == "__main__":
    main()
