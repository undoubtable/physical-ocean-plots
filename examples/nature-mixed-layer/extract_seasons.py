"""Extract Figure 2e–f from the original Sallée et al. fitted monthly fields."""

import argparse
import hashlib
from pathlib import Path
import warnings

import numpy as np
from scipy.io import loadmat


HERE = Path(__file__).resolve().parent
ARCHIVE_MD5 = "b413769cf98606310b53fb061029ded4"


def monthly_to_seasonal(fitted, profile_count):
    if fitted.shape != (12, 337, 720) or profile_count.shape != fitted.shape:
        raise ValueError("Expected the publication archive's month × latitude × longitude grid.")
    fitted = np.where(profile_count >= 200, fitted, np.nan)
    # A cell may have fewer than three usable monthly estimates.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Mean of empty slice", category=RuntimeWarning)
        jan_mar = np.nanmean(fitted[:3], axis=0)
        aug_oct = np.nanmean(fitted[7:10], axis=0)
    # The authors assign MATLAB rows 1:157 to JFM in summer and 158:end to ASO.
    summer = np.concatenate((jan_mar[:157], aug_oct[157:]))
    winter = np.concatenate((aug_oct[:157], jan_mar[157:]))
    return summer, winter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="MLD_Stratification_1970_2018.mat (v1)")
    parser.add_argument("--output", type=Path, default=HERE / "seasonal_mld.npz")
    args = parser.parse_args()
    digest = hashlib.md5()
    with args.archive.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != ARCHIVE_MD5:
        parser.error("The archive checksum differs from the v1 publication record.")
    data = loadmat(args.archive, squeeze_me=True, struct_as_record=False, variable_names=["out"])["out"]
    lon = np.asarray(data.LONGITUDE).ravel()
    lat = np.asarray(data.LATITUDE).ravel()
    summer, winter = monthly_to_seasonal(data.ML_PRESSURE_WEIGHTED_MEAN, data.ML_NUM_PROFS)
    lon = (lon + 180) % 360 - 180
    order = np.argsort(lon)
    np.savez_compressed(args.output, longitude=lon[order], latitude=lat,
                        summer_m=summer[:, order], winter_m=winter[:, order])


if __name__ == "__main__":
    main()
