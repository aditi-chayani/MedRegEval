import argparse
import json
import time
from pathlib import Path

import numpy as np
import psutil
from scipy.ndimage import shift

from medregeval.metrics import (
    overlap_metrics,
    surface_metrics,
)


def create_masks(size: int):
    coordinates = np.ogrid[
        :size,
        :size,
        :size,
    ]

    center = size / 2

    radius = size / 4

    fixed = sum((axis - center) ** 2 for axis in coordinates) <= radius**2

    registered = shift(
        fixed.astype(np.uint8),
        shift=(2, 3, 4),
        order=0,
        mode="constant",
        cval=0,
        prefilter=False,
    ).astype(bool)

    return fixed, registered


def benchmark(
    function,
    *args,
    repeats=3,
):
    process = psutil.Process()

    runtimes = []

    memory_before = process.memory_info().rss

    for _ in range(repeats):
        start = time.perf_counter()

        function(*args)

        runtimes.append(time.perf_counter() - start)

    memory_after = process.memory_info().rss

    return {
        "median_seconds": float(np.median(runtimes)),
        "minimum_seconds": float(np.min(runtimes)),
        "maximum_seconds": float(np.max(runtimes)),
        "rss_before_mib": (memory_before / 1024**2),
        "rss_after_mib": (memory_after / 1024**2),
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=[32, 64, 128],
    )

    parser.add_argument(
        "--output",
        default="outputs/benchmark.json",
    )

    args = parser.parse_args()

    results = []

    for size in args.sizes:
        if not 8 <= size <= 256:
            raise ValueError("Benchmark size must be between 8 and 256.")

        fixed, registered = create_masks(size)

        results.append(
            {
                "volume_size": [
                    size,
                    size,
                    size,
                ],
                "overlap": benchmark(
                    overlap_metrics,
                    fixed,
                    registered,
                ),
                "surface": benchmark(
                    surface_metrics,
                    fixed,
                    registered,
                    (1.0, 1.0, 1.0),
                ),
            }
        )

    output = Path(args.output)

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
