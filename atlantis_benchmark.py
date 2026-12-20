"""Numerical acceptance checks for the pinned Atlantis grid and reductions.

No raster files or real flood records are read. The original NumPy modules
are supplied from an isolated source directory, not bundled here.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def strict_window(grid, y, x):
    """Add explicit absolute tolerance and reject empty/malformed axes."""
    y, x = np.asarray(y, float), np.asarray(x, float)
    if any(a.ndim != 1 or not a.size or not np.isfinite(a).all() for a in (y, x)):
        raise ValueError("Expected nonempty finite 1-D latitude/longitude axes")
    w = grid.coords_to_window(y, x)
    if not (np.allclose(y, grid.global_y_coords()[w.row_start:w.row_stop], rtol=0, atol=1e-6)
            and np.allclose(x, grid.global_x_coords()[w.col_start:w.col_stop], rtol=0, atol=1e-6)):
        raise ValueError("Coordinates are not aligned within absolute tolerance")
    return w


def flood_presence(aggregation, stack):
    """Synthetic 0/1/255 category convention; absent observations remain null."""
    values = np.asarray(stack)
    if values.ndim != 3 or not 1 <= len(values) <= 90:
        raise ValueError("Expected one to 90 daily numerical arrays")
    if not np.isin(values, [0, 1, 255]).all():
        raise ValueError("Unknown synthetic flood code")
    values = values.astype(np.uint8)
    valid = values != 255
    ever = aggregation.aggregate_layer(values, "masked_max", nodata=255)
    majority = aggregation.aggregate_layer(np.where(valid, values, 0), "majority", valid_stack=valid)
    known = valid.any(axis=0)
    return {"ever": np.where(known, ever, None).tolist(),
            "majority": np.where(known, majority, None).tolist(),
            "valid_counts": valid.sum(axis=0).tolist()}


def test(root):
    grid = load("atlantis_original_grid", root / "grid.py")
    aggregation = load("atlantis_original_aggregation", root / "aggregation.py")
    checker = load("atlantis_original_checker", root / "checker.py")
    window = grid.bounds_to_window(-89.12, 13.71, -89.09, 13.74)
    assert (window.row_start, window.row_stop, window.col_start, window.col_stop) == (4575, 4578, 5452, 5455)
    y = grid.global_y_coords()[window.row_start:window.row_stop]
    x = grid.global_x_coords()[window.col_start:window.col_stop]
    assert strict_window(grid, y, x) == window
    # The original uses relative + absolute tolerance. Our required absolute
    # tolerance is stricter, so test the distinction without changing upstream.
    offset = 0.0001
    original_accepted_shift = grid.coords_to_window(y, x + offset) == window
    assert original_accepted_shift
    try:
        strict_window(grid, y, x + offset)
    except ValueError:
        pass
    else:
        raise AssertionError("Shifted coordinates accepted by strict guard")
    stack = np.array([[[1, 255, 0, 255]], [[0, 255, 1, 255]], [[255, 255, 1, 0]]])
    reduced = flood_presence(aggregation, stack)
    assert reduced["ever"] == [[1, None, 1, 0]]
    assert reduced["majority"] == [[0, None, 1, 0]]
    assert reduced["valid_counts"] == [[2, 0, 3, 1]]
    # The class is an upstream scaffold. Explicitly audit unavailable checks.
    checks = checker.ArchiveChecker(root)
    unimplemented = []
    for name, args in [
        ("check_spatial_alignment", (None,)), ("check_nan_patterns", (None,)),
        ("check_crs_consistency", (None,)), ("check_value_ranges", (None, "flood_fraction", 0, 1)),
    ]:
        try:
            getattr(checks, name)(*args)
        except NotImplementedError:
            unimplemented.append(name)
    assert len(unimplemented) == 4
    return {"input": "synthetic", "operational": False, "grid_arcminutes": 1,
            "grid_window": {"rows": window.height, "columns": window.width,
                            "cell_count": window.height * window.width},
            "shift_deg": offset, "original_accepted_shift": original_accepted_shift,
            "deltax_strict_guard_rejected_shift": True, "days": 3,
            "test_cells": 4, "cells_observed": 3, "cells_unobserved": 1,
            "ever_flooded_cells": 2, "majority_flooded_cells": 1,
            "reduction": reduced, "unimplemented_original_archive_checks": unimplemented}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("source_dir", type=Path)
    print(json.dumps(test(ap.parse_args().source_dir), indent=2, allow_nan=False))
