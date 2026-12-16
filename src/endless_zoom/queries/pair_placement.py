import cv2
import numpy as np

from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.placement_issue import PlacementIssue

MIN_INLIERS = 20
MAX_ROTATION = 3
RATIO = 0.75


class PairPlacement:
    def call(self, outer, inner, outer_name, inner_name):
        cv2.setRNGSeed(0)
        outer_gray = cv2.cvtColor(np.array(outer), cv2.COLOR_RGB2GRAY)
        inner_gray = cv2.cvtColor(np.array(inner), cv2.COLOR_RGB2GRAY)
        orb = cv2.ORB_create(nfeatures=4000)
        outer_keys, outer_desc = orb.detectAndCompute(outer_gray, None)
        inner_keys, inner_desc = orb.detectAndCompute(inner_gray, None)
        if outer_desc is None or inner_desc is None:
            raise ZoomError(f"{inner_name} does not match enough of {outer_name}")
        matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        pairs = matcher.knnMatch(inner_desc, outer_desc, k=2)
        good = []
        for pair in pairs:
            if len(pair) < 2:
                continue
            first, second = pair
            if first.distance < RATIO * second.distance:
                good.append(first)
        if len(good) < MIN_INLIERS:
            raise ZoomError(f"{inner_name} does not match enough of {outer_name}")
        inner_points = np.float32([inner_keys[match.queryIdx].pt for match in good])
        outer_points = np.float32([outer_keys[match.trainIdx].pt for match in good])
        matrix, inliers = cv2.estimateAffinePartial2D(
            inner_points.reshape(-1, 1, 2),
            outer_points.reshape(-1, 1, 2),
            method=cv2.RANSAC,
            ransacReprojThreshold=3.0,
        )
        inlier_count = 0 if inliers is None else int(inliers.sum())
        if matrix is None or inlier_count < MIN_INLIERS:
            raise ZoomError(f"{inner_name} does not match enough of {outer_name}")
        rotation = np.degrees(np.arctan2(matrix[1, 0], matrix[0, 0]))
        if abs(float(rotation)) > MAX_ROTATION:
            raise ZoomError(f"{inner_name} is rotated inside {outer_name}")
        outer_width, outer_height = outer.size
        inner_width, inner_height = inner.size
        scale = float(np.hypot(matrix[0, 0], matrix[1, 0])) * inner_width / outer_width
        center_px = inner_width / 2
        center_py = inner_height / 2
        mapped_x = matrix[0, 0] * center_px + matrix[0, 1] * center_py + matrix[0, 2]
        mapped_y = matrix[1, 0] * center_px + matrix[1, 1] * center_py + matrix[1, 2]
        center_x = float(mapped_x) / outer_width
        center_y = float(mapped_y) / outer_height
        placement_issue = PlacementIssue()
        problem = placement_issue.call(scale=scale, center_x=center_x, center_y=center_y)
        if problem is not None:
            raise ZoomError(f"{inner_name} does not sit inside {outer_name}")
        return {"scale": scale, "center_x": center_x, "center_y": center_y}
