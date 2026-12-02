from io import BytesIO

import nibabel as nib
import numpy as np
from PIL import Image

from app.volume_mpr import render_mpr


def test_candidate_region_tints_only_mask_voxels_near_the_measured_stretch(tmp_path):
    affine = np.diag([1.0, 1.0, 1.0, 1.0])
    source = np.full((20, 20, 5), 100, dtype=np.int16)
    mask = np.zeros((20, 20, 5), dtype=np.uint8)
    mask[2:18, 10, 2] = 1  # a vessel running along x
    nib.save(nib.Nifti1Image(source, affine), tmp_path / "source.nii.gz")
    nib.save(nib.Nifti1Image(mask, affine), tmp_path / "mask.nii.gz")
    stretch = np.array([[x, 10.0, 2.0] for x in range(8, 13)])  # world == voxel here
    args = dict(axis=2, index=2, window=800, level=300, opacity=1.0)
    plain = np.asarray(Image.open(BytesIO(render_mpr(tmp_path / "source.nii.gz", tmp_path / "mask.nii.gz", **args))))
    tinted = np.asarray(Image.open(BytesIO(render_mpr(tmp_path / "source.nii.gz", tmp_path / "mask.nii.gz", regions=[((255, 0, 0), stretch)], **args))))
    changed = (plain != tinted).any(axis=2)
    assert changed.sum() > 0
    rows, cols = np.nonzero(changed)
    # pixel columns follow array axis 0 (x): only voxels within 2.5 mm of x 8..12 change
    assert cols.min() >= 8 - 3 and cols.max() <= 12 + 3
    assert (tinted[changed] == [255, 0, 0]).all()
    # no region requested -> identical to the plain render
    assert (plain == np.asarray(Image.open(BytesIO(render_mpr(tmp_path / "source.nii.gz", tmp_path / "mask.nii.gz", regions=None, **args))))).all()
