class PlacementIssue:
    def call(self, scale, center_x, center_y):
        if scale <= 0 or scale >= 1:
            return "scale must be between 0 and 1"
        half = scale / 2
        if center_x < half or center_x > 1 - half:
            return "center-x leaves the inner image outside the outer image"
        if center_y < half or center_y > 1 - half:
            return "center-y leaves the inner image outside the outer image"
        return None
