# =========================================================
# RECOMMENDATION ENGINE
# =========================================================


def score_activity(
    activity,
    interests,
    travel_style,
    daily_activity_budget
):

    score = 0


    # =====================================================
    # INTEREST MATCH
    # =====================================================

    if activity.category in interests:

        score += 40


    # Related interests

    if (
        activity.category == "Nature"
        and "Adventure" in interests
    ):

        score += 8


    if (
        activity.category == "Adventure"
        and "Nature" in interests
    ):

        score += 8


    if (
        activity.category == "Food"
        and "Culture" in interests
    ):

        score += 6


    if (
        activity.category == "History"
        and "Culture" in interests
    ):

        score += 6


    # =====================================================
    # ACTIVITY PRIORITY
    # =====================================================

    score += activity.priority * 4


    # =====================================================
    # BUDGET COMPATIBILITY
    # =====================================================

    if activity.estimated_cost == 0:

        score += 8

    elif (
        activity.estimated_cost
        <= daily_activity_budget * 0.25
    ):

        score += 6

    elif (
        activity.estimated_cost
        <= daily_activity_budget * 0.50
    ):

        score += 3

    elif (
        activity.estimated_cost
        > daily_activity_budget
    ):

        score -= 10


    # =====================================================
    # TRAVEL STYLE
    # =====================================================

    if travel_style == "Budget":

        if activity.estimated_cost <= 200:

            score += 6

        elif activity.estimated_cost >= 1000:

            score -= 5


    elif travel_style == "Moderate":

        if (
            100
            <= activity.estimated_cost
            <= 800
        ):

            score += 4


    elif travel_style == "Luxury":

        if activity.estimated_cost >= 500:

            score += 5


    # =====================================================
    # DURATION
    # =====================================================

    if activity.duration_hours <= 2:

        score += 5

    elif activity.duration_hours <= 3:

        score += 3

    elif activity.duration_hours >= 4:

        score -= 2


    return score


def rank_activities(
    activities,
    interests,
    travel_style,
    daily_activity_budget
):

    """
    Score and rank activities from highest
    recommendation score to lowest.
    """

    scored_activities = []


    for activity in activities:

        score = score_activity(

            activity,

            interests,

            travel_style,

            daily_activity_budget

        )


        scored_activities.append({

            "activity":
                activity,

            "score":
                score

        })


    scored_activities.sort(

        key=lambda item: item["score"],

        reverse=True

    )


    return scored_activities