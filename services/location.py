from math import radians, sin, cos, sqrt, atan2


# =========================================================
# EARTH RADIUS
# =========================================================

EARTH_RADIUS_KM = 6371.0


# =========================================================
# HAVERSINE DISTANCE
# =========================================================

def calculate_distance(
    latitude1,
    longitude1,
    latitude2,
    longitude2
):
    """
    Calculate straight-line distance between
    two geographic coordinates.

    Returns:
        Distance in kilometers.
    """

    if (
        latitude1 is None
        or longitude1 is None
        or latitude2 is None
        or longitude2 is None
    ):
        return None


    lat1 = radians(latitude1)
    lon1 = radians(longitude1)

    lat2 = radians(latitude2)
    lon2 = radians(longitude2)


    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1


    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1)
        * cos(lat2)
        * sin(delta_lon / 2) ** 2
    )


    c = 2 * atan2(
        sqrt(a),
        sqrt(1 - a)
    )


    return EARTH_RADIUS_KM * c


# =========================================================
# ACTIVITY DISTANCE
# =========================================================

def distance_between_activities(
    activity1,
    activity2
):
    """
    Calculate distance between two Activity objects.
    """

    if (
        activity1 is None
        or activity2 is None
    ):
        return None


    return calculate_distance(
        activity1.latitude,
        activity1.longitude,
        activity2.latitude,
        activity2.longitude
    )


# =========================================================
# LOCATION SCORE
# =========================================================

def location_score(
    previous_activity,
    candidate_activity
):
    """
    Convert geographic distance into a
    recommendation score.

    Smaller distance = higher score.
    """

    if previous_activity is None:
        return 0


    distance = distance_between_activities(
        previous_activity,
        candidate_activity
    )


    if distance is None:
        return 0


    if distance <= 1:

        return 20


    elif distance <= 3:

        return 15


    elif distance <= 5:

        return 8


    elif distance <= 10:

        return 2


    else:

        return -10


# =========================================================
# AREA GROUPING SCORE
# =========================================================

def area_grouping_score(
    previous_activity,
    candidate_activity
):
    """
    Encourage the planner to keep activities
    in the same area together.

    Same area:
        Strong bonus

    Different area:
        Small penalty

    Missing area:
        No effect
    """

    if (
        previous_activity is None
        or candidate_activity is None
    ):
        return 0


    previous_area = getattr(
        previous_activity,
        "area",
        None
    )


    candidate_area = getattr(
        candidate_activity,
        "area",
        None
    )


    # No area information

    if (
        not previous_area
        or not candidate_area
    ):
        return 0


    # Same area

    if (
        previous_area.strip().lower()
        == candidate_area.strip().lower()
    ):

        return 20


    # Different area

    return -5


# =========================================================
# TRAVEL TIME ESTIMATION
# =========================================================

def estimate_travel_time(
    distance_km,
    travel_mode="car"
):
    """
    Estimate travel time from geographic distance.

    This is a prototype estimate, NOT real road
    navigation data.

    Returns:
        Travel time in minutes.
    """

    if distance_km is None:
        return None


    speeds = {

        "walk": 5,

        "bike": 18,

        "car": 30

    }


    speed = speeds.get(
        travel_mode,
        speeds["car"]
    )


    travel_time_hours = (
        distance_km / speed
    )


    travel_time_minutes = (
        travel_time_hours * 60
    )


    return round(
        travel_time_minutes
    )


# =========================================================
# FORMAT TRAVEL TIME
# =========================================================

def format_travel_time(
    minutes
):
    """
    Convert minutes into readable text.
    """

    if minutes is None:
        return "Unknown"


    if minutes < 1:
        return "< 1 min"


    if minutes < 60:
        return f"{minutes} min"


    hours = minutes // 60

    remaining_minutes = minutes % 60


    if remaining_minutes == 0:

        return f"{hours} hr"


    return (
        f"{hours} hr "
        f"{remaining_minutes} min"
    )


# =========================================================
# FORMAT DISTANCE
# =========================================================

def format_distance(
    distance_km
):
    """
    Convert distance into readable text.
    """

    if distance_km is None:
        return "Unknown"


    if distance_km < 1:

        return f"{distance_km * 1000:.0f} m"


    return f"{distance_km:.1f} km"

# =========================================================
# SAME-DAY ROUTE VALIDATION
# =========================================================

def can_visit_same_day(
    previous_activity,
    candidate_activity
):
    """
    Determine whether two activities make sense
    on the same day.

    This is a prototype geographic rule.

    Very long-distance movements are rejected.
    """

    if (
        previous_activity is None
        or candidate_activity is None
    ):
        return True


    distance = distance_between_activities(

        previous_activity,

        candidate_activity

    )


    if distance is None:

        return True


    # -----------------------------------------------------
    # More than 50 km between activities
    # -----------------------------------------------------
    #
    # We don't want the traveler spending a large part
    # of the day moving between completely different
    # regions.
    #

    if distance > 50:

        return False


    return True