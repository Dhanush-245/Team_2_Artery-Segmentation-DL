"""Authenticated on-demand MPR rendering from one saved source/mask pair."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import nibabel as nib
import numpy as np
from PIL import Image


@lru_cache(maxsize=1)
def _source_array(path: str, mtime_ns: int, size: int):
    """Decoded source volume, kept for the current study so scrolling does not decompress the CT on every slice."""
    array = np.asarray(nib.load(path).dataobj)
    array.flags.writeable = False
    return array


@lru_cache(maxsize=3)
def _mask_array(path: str, mtime_ns: int, size: int):
    array = np.asarray(nib.load(path).dataobj)
    array.flags.writeable = False
    return array


def _plane(volume, axis, index):
    """One slice as a basic-slicing view; much faster than np.take on the Fortran-ordered arrays NIfTI loads."""
    return volume[(slice(None),) * axis + (index,)]


def _cached(loader, path):
    stat = Path(path).stat()
    return loader(str(path), stat.st_mtime_ns, stat.st_size)


def slice_from_coarse(coarse, coarse_affine, source, axis, index, cropped=False):
    """Trilinearly sample a coarse array on one native slice through the affines (as resample_from_to, order=1)."""
    from scipy.ndimage import map_coordinates
    shape = [n for i, n in enumerate(source.shape[:3]) if i != axis]
    grid = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]), indexing='ij')
    voxels = [None, None, None]
    others = [i for i in range(3) if i != axis]
    voxels[axis] = np.full(grid[0].shape, index, dtype=float)
    voxels[others[0]], voxels[others[1]] = grid[0].astype(float), grid[1].astype(float)
    points = np.stack([v.ravel() for v in voxels] + [np.ones(grid[0].size)])
    coarse_voxels = (np.linalg.inv(coarse_affine) @ source.affine @ points)[:3]
    sampled = map_coordinates(np.asarray(coarse, dtype=np.float32), coarse_voxels, order=1, mode='constant' if cropped else 'nearest', cval=0)
    return np.clip(sampled.reshape(grid[0].shape), 0, 1)


# One colour per candidate, in candidate order. Matches the viewer's candidate colours.
CANDIDATE_COLOURS = ['#ef4444', '#d946ef', '#84cc16', '#8b5cf6', '#22c55e', '#fb7185', '#3b82f6', '#f472b6']
REGION_RADIUS_MM = 2.5


def _hex_rgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


@lru_cache(maxsize=8)
def _candidate_regions(mask_path: str, mtime_ns: int, size: int):
    """For each saved candidate: the stretch of its vessel path that was measured, as world points (mm).

    This is the proximal-reference to distal-reference stretch the narrowing was computed over. It is the
    measured segment, not a validated lesion extent."""
    from .volume_measurements import saved_measurement
    geometry = saved_measurement(mask_path, cached_only=True) or {}
    paths = {path['id']: path for path in geometry.get('paths', [])}
    regions = {}
    for number, candidate in enumerate(geometry.get('candidates', [])):
        path = paths.get(candidate.get('path_id'))
        reference = candidate.get('reference_indices') or {}
        indices = [*reference.get('proximal', []), *reference.get('distal', [])]
        if not path or not indices:
            continue
        points = np.asarray(path['points_ras_mm'], dtype=float)
        low, high = max(0, min(indices)), min(len(points) - 1, max(indices))
        regions[candidate['id']] = (_hex_rgb(CANDIDATE_COLOURS[number % len(CANDIDATE_COLOURS)]), points[low:high + 1])
    return regions


def candidate_regions(mask_path, wanted):
    stat = Path(mask_path).stat()
    found = _candidate_regions(str(mask_path), stat.st_mtime_ns, stat.st_size)
    return [found[item] for item in wanted if item in found]


def render_mpr(source_path, mask_path, *, axis, index, window, level, opacity, physical_aspect=False,
               heat=None, heat_opacity=0.7, regions=None):
    if axis not in (0, 1, 2) or not np.isfinite([window, level, opacity]).all():
        raise ValueError('Invalid MPR controls')
    if window <= 0 or not 0 <= opacity <= 1:
        raise ValueError('Window must be positive and opacity must be within 0..1')
    source, mask_image = nib.load(source_path), nib.load(mask_path)
    if source.shape != mask_image.shape or not np.allclose(source.affine, mask_image.affine, atol=1e-5):
        raise ValueError('Source and mask geometry differ')
    if not 0 <= index < source.shape[axis]:
        raise ValueError('MPR index is outside the source volume')
    values = np.asarray(_plane(_cached(_source_array, source_path), axis, index), dtype=np.float32)
    selected = np.asarray(_plane(_cached(_mask_array, mask_path), axis, index)) > 0
    if not np.isfinite(values).all():
        raise ValueError('Source slice contains non-finite intensities')
    gray = np.uint8(np.clip((values - (level-window/2)) / window, 0, 1) * 255)
    gray = gray.T[::-1]
    selected = selected.T[::-1]
    rgb = np.repeat(gray[..., None], 3, axis=2).astype(np.float32)
    color = np.array([0, 205, 220], dtype=np.float32)
    rgb[selected] = rgb[selected] * (1-opacity) + color * opacity
    if regions and opacity > 0:
        from scipy.spatial import cKDTree
        raw = np.asarray(_plane(_cached(_mask_array, mask_path), axis, index)) > 0
        found = np.argwhere(raw)
        if len(found):
            others = [item for item in range(3) if item != axis]
            voxels = np.zeros((len(found), 3))
            voxels[:, others[0]], voxels[:, others[1]] = found[:, 0], found[:, 1]
            voxels[:, axis] = index
            world = voxels @ source.affine[:3, :3].T + source.affine[:3, 3]
            for tint, points in regions:
                near = cKDTree(points).query(world)[0] <= REGION_RADIUS_MM
                if near.any():
                    layer = np.zeros(raw.shape, dtype=bool)
                    layer[found[near, 0], found[near, 1]] = True
                    layer = layer.T[::-1]
                    rgb[layer] = rgb[layer] * (1-opacity) + np.array(tint, dtype=np.float32) * opacity
    if heat is not None:
        if not 0 <= heat_opacity <= 1:
            raise ValueError('Attribution opacity must be within 0..1')
        values = slice_from_coarse(heat[0], heat[1], source, axis, index, cropped=heat[2] if len(heat) > 2 else False).T[::-1]
        ramp = np.stack((np.minimum(1, values * 2), np.clip(values * 2 - .65, 0, 1), np.clip(values * 3 - 2, 0, 1)), -1) * 255
        alpha = (np.clip(values * 1.4, 0, 1) * heat_opacity)[..., None]
        rgb = rgb * (1 - alpha) + ramp * alpha
    picture = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    if physical_aspect:
        # Rows follow the second remaining array axis and columns the first, after the transpose above.
        column_axis, row_axis = [item for item in range(3) if item != axis]
        zooms = np.linalg.norm(source.affine[:3, :3], axis=0)
        if zooms[column_axis] > 0 and zooms[row_axis] > 0:
            height = max(1, round(picture.height * zooms[row_axis] / zooms[column_axis]))
            if height != picture.height:
                picture = picture.resize((picture.width, height), Image.Resampling.BILINEAR)
    stream = BytesIO()
    picture.save(stream, format='PNG')
    return stream.getvalue()
