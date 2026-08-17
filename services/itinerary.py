from services.location import (
    distance_between_activities,
    location_score,
    area_grouping_score,
    estimate_travel_time,
    can_visit_same_day
)


# =========================================================
# TIME SLOTS
# =========================================================

TIME_SLOTS = [
    "Morning",
    "Afternoon",
    "Evening"
]


# =========================================================
# DAILY LIMITS
# =========================================================

MAX_DAILY_TIME_HOURS = 7.0

MAX_ACTIVITIES_PER_DAY = 2


# =========================================================
# SLOT DURATION
# =========================================================

def get_slot_duration_limit(slot):

    limits = {
        "Morning": 4,
        "Afternoon": 4,
        "Evening": 3
    }

    return limits.get(
        slot,
        4
    )


# =========================================================
# SLOT INDEX
# =========================================================

def get_slot_index(slot):

    slot_indexes = {
        "Morning": 0,
        "Afternoon": 1,
        "Evening": 2
    }

    return slot_indexes.get(
        slot,
        0
    )


# =========================================================
# SLOT MATCHING
# =========================================================

def activity_matches_slot(
    activity,
    slot
):
    """
    Check whether an activity can reasonably
    be scheduled in the selected time slot.

    Exact best_time:
        Activity is suitable only for that slot.

    Anytime:
        Activity can be placed in any slot.
    """

    if activity.best_time == "Anytime":
        return True

    return (
        activity.best_time == slot
    )


# =========================================================
# SLOT PREFERENCE SCORE
# =========================================================

def slot_preference_score(
    activity,
    slot
):
    """
    Give a score based on how naturally an activity
    fits into a time slot.
    """

    # -----------------------------------------------------
    # Exact preferred time
    # -----------------------------------------------------

    if activity.best_time == slot:
        return 25


    # -----------------------------------------------------
    # Anytime activities are flexible
    # -----------------------------------------------------

    if activity.best_time == "Anytime":

        anytime_scores = {
            "Morning": 8,
            "Afternoon": 6,
            "Evening": 4
        }

        return anytime_scores.get(
            slot,
            0
        )


    # -----------------------------------------------------
    # Different time slot
    # -----------------------------------------------------

    return -100


# =========================================================
# DAY POSITION SCORE
# =========================================================

def day_position_score(
    slot,
    has_previous_activity
):
    """
    Encourage a natural progression:

        Morning
            ↓
        Afternoon
            ↓
        Evening

    For the first activity, morning gets a small
    preference so the day does not unnecessarily
    begin in the evening.

    For later activities, the caller already restricts
    the available slots to later slots.
    """

    if not has_previous_activity:

        scores = {
            "Morning": 8,
            "Afternoon": 4,
            "Evening": 0
        }

        return scores.get(
            slot,
            0
        )

    return 0


# =========================================================
# BUILD ITINERARY
# =========================================================

def build_itinerary(
    ranked_activities,
    days,
    travel_style,
    daily_activity_budget
):
    """
    Build a balanced day-by-day itinerary.

    Planning considers:

        - Recommendation score
        - Activity best time
        - Morning/Afternoon/Evening progression
        - Activity duration
        - Daily activity budget
        - Geographic proximity
        - Area grouping
        - Travel time
        - Maximum daily time
        - Activity uniqueness

    Planning strategy:

        PASS 1
            Give every requested day one good activity.

        PASS 2
            Add a second activity where appropriate.

    This prevents the planner from consuming all the
    best activities on the first few days.
    """

    itinerary = []


    # =========================================================
    # USED ACTIVITIES
    # =========================================================

    used_activity_ids = set()


    # =========================================================
    # CREATE DAY STATES
    # =========================================================

    day_states = []

    for day_number in range(
        1,
        days + 1
    ):

        day_states.append({

            "day":
                day_number,

            "activities":
                [],

            "activity_hours":
                0,

            "travel_minutes":
                0,

            "cost":
                0,

            "previous_activity":
                None,

            "last_slot_index":
                -1
        })


    # =========================================================
    # FIND BEST CANDIDATE
    # =========================================================

    def find_best_candidate(
        day_state,
        allow_second_activity=False
    ):

        best_candidate = None

        best_candidate_score = float(
            "-inf"
        )

        best_candidate_slot = None

        best_candidate_distance = None

        best_candidate_travel_time = 0


        # -----------------------------------------------------
        # CURRENT DAY INFORMATION
        # -----------------------------------------------------

        day_activity_hours = (
            day_state["activity_hours"]
        )

        day_travel_minutes = (
            day_state["travel_minutes"]
        )

        day_cost = (
            day_state["cost"]
        )

        previous_activity = (
            day_state["previous_activity"]
        )

        last_slot_index = (
            day_state["last_slot_index"]
        )


        # =====================================================
        # SEARCH ALL TIME SLOTS
        # =====================================================

        for slot in TIME_SLOTS:

            current_slot_index = (
                get_slot_index(slot)
            )


            # -------------------------------------------------
            # SECOND ACTIVITY MUST COME LATER
            # -------------------------------------------------
            #
            # Example:
            #
            # Morning → Afternoon     ✅
            # Morning → Evening       ✅
            # Afternoon → Evening     ✅
            #
            # Evening → Morning       ❌
            # Evening → Evening       ❌
            #
            # This is the main fix for the issue we saw
            # in your Agra result.

            if allow_second_activity:

                if (
                    current_slot_index
                    <= last_slot_index
                ):
                    continue


            # -------------------------------------------------
            # SLOT DURATION
            # -------------------------------------------------

            slot_limit = (
                get_slot_duration_limit(
                    slot
                )
            )


            # =================================================
            # SEARCH ACTIVITIES
            # =================================================

            for item in ranked_activities:

                activity = item["activity"]

                base_score = item["score"]


                # ---------------------------------------------
                # ALREADY USED
                # ---------------------------------------------

                if activity.id in used_activity_ids:
                    continue


                # ---------------------------------------------
                # TIME SLOT MATCH
                # ---------------------------------------------

                if not activity_matches_slot(
                    activity,
                    slot
                ):
                    continue


                # ---------------------------------------------
                # ACTIVITY DURATION
                # ---------------------------------------------

                if (
                    activity.duration_hours
                    > slot_limit
                ):
                    continue


                # =================================================
                # DISTANCE / TRAVEL
                # =================================================

                candidate_distance = None

                candidate_travel_minutes = 0


                if previous_activity is not None:

                    # -----------------------------------------
                    # CHECK SAME-DAY POSSIBILITY
                    # -----------------------------------------

                    if not can_visit_same_day(
                        previous_activity,
                        activity
                    ):
                        continue


                    # -----------------------------------------
                    # DISTANCE
                    # -----------------------------------------

                    candidate_distance = (
                        distance_between_activities(
                            previous_activity,
                            activity
                        )
                    )


                    # -----------------------------------------
                    # TRAVEL TIME
                    # -----------------------------------------

                    estimated_time = (
                        estimate_travel_time(
                            candidate_distance,
                            "car"
                        )
                    )


                    if estimated_time is not None:

                        candidate_travel_minutes = (
                            estimated_time
                        )


                # =================================================
                # TOTAL DAILY TIME
                # =================================================

                candidate_activity_hours = (
                    day_activity_hours
                    + activity.duration_hours
                )


                candidate_total_travel_minutes = (
                    day_travel_minutes
                    + candidate_travel_minutes
                )


                candidate_total_time_hours = (
                    candidate_activity_hours
                    + (
                        candidate_total_travel_minutes
                        / 60
                    )
                )


                # ---------------------------------------------
                # MAXIMUM DAILY TIME
                # ---------------------------------------------

                if (
                    candidate_total_time_hours
                    > MAX_DAILY_TIME_HOURS
                ):
                    continue


                # =================================================
                # DAILY ACTIVITY BUDGET
                # =================================================

                candidate_cost = (
                    day_cost
                    + activity.estimated_cost
                )


                # ---------------------------------------------
                # First activity
                # ---------------------------------------------
                #
                # Allow the first activity even if it is
                # individually above the daily target.

                if len(
                    day_state["activities"]
                ) > 0:

                    if (
                        candidate_cost
                        > daily_activity_budget
                    ):
                        continue


                # =================================================
                # FINAL SCORE
                # =================================================

                candidate_score = (
                    base_score
                )


                # ---------------------------------------------
                # BEST TIME SCORE
                # ---------------------------------------------

                candidate_score += (
                    slot_preference_score(
                        activity,
                        slot
                    )
                )


                # ---------------------------------------------
                # NATURAL DAY POSITION
                # ---------------------------------------------

                candidate_score += (
                    day_position_score(
                        slot,
                        previous_activity is not None
                    )
                )


                # ---------------------------------------------
                # BUDGET BONUS
                # ---------------------------------------------

                if (
                    travel_style == "Budget"
                    and activity.estimated_cost == 0
                ):

                    candidate_score += 5


                # ---------------------------------------------
                # LOCATION SCORE
                # ---------------------------------------------

                candidate_score += (
                    location_score(
                        previous_activity,
                        activity
                    )
                )


                # ---------------------------------------------
                # AREA GROUPING
                # ---------------------------------------------

                candidate_score += (
                    area_grouping_score(
                        previous_activity,
                        activity
                    )
                )


                # ---------------------------------------------
                # TRAVEL TIME PENALTY
                # ---------------------------------------------

                if (
                    candidate_travel_minutes
                    > 0
                ):

                    candidate_score -= (
                        candidate_travel_minutes
                        / 30
                    )


                # ---------------------------------------------
                # SECOND ACTIVITY PENALTY
                # ---------------------------------------------

                if allow_second_activity:

                    candidate_score -= 2


                # =================================================
                # BEST CANDIDATE
                # =================================================

                if (
                    candidate_score
                    > best_candidate_score
                ):

                    best_candidate = (
                        activity
                    )

                    best_candidate_score = (
                        candidate_score
                    )

                    best_candidate_slot = (
                        slot
                    )

                    best_candidate_distance = (
                        candidate_distance
                    )

                    best_candidate_travel_time = (
                        candidate_travel_minutes
                    )


        # =====================================================
        # RETURN RESULT
        # =====================================================

        return {

            "activity":
                best_candidate,

            "slot":
                best_candidate_slot,

            "distance":
                best_candidate_distance,

            "travel_time":
                best_candidate_travel_time,

            "score":
                best_candidate_score
        }


    # =========================================================
    # PASS 1
    #
    # ONE ACTIVITY PER DAY
    # =========================================================

    for day_state in day_states:

        result = find_best_candidate(
            day_state,
            allow_second_activity=False
        )


        activity = (
            result["activity"]
        )


        if activity is None:
            continue


        # ---------------------------------------------
        # ADD ACTIVITY
        # ---------------------------------------------

        day_state["activities"].append({

            "activity":
                activity,

            "slot":
                result["slot"],

            "distance_from_previous":
                result["distance"],

            "travel_time_from_previous":
                result["travel_time"]
        })


        # ---------------------------------------------
        # MARK USED
        # ---------------------------------------------

        used_activity_ids.add(
            activity.id
        )


        # ---------------------------------------------
        # UPDATE HOURS
        # ---------------------------------------------

        day_state["activity_hours"] += (
            activity.duration_hours
        )


        # ---------------------------------------------
        # UPDATE TRAVEL
        # ---------------------------------------------

        day_state["travel_minutes"] += (
            result["travel_time"]
            or 0
        )


        # ---------------------------------------------
        # UPDATE COST
        # ---------------------------------------------

        day_state["cost"] += (
            activity.estimated_cost
        )


        # ---------------------------------------------
        # UPDATE PREVIOUS ACTIVITY
        # ---------------------------------------------

        day_state["previous_activity"] = (
            activity
        )


        # ---------------------------------------------
        # UPDATE LAST SLOT
        # ---------------------------------------------

        day_state["last_slot_index"] = (
            get_slot_index(
                result["slot"]
            )
        )


    # =========================================================
    # PASS 2
    #
    # SECOND ACTIVITY
    # =========================================================

    for day_state in day_states:

        # ---------------------------------------------
        # Maximum two activities
        # ---------------------------------------------

        if (
            len(
                day_state["activities"]
            )
            >= MAX_ACTIVITIES_PER_DAY
        ):
            continue


        # ---------------------------------------------
        # If first activity is Evening,
        # don't force another activity.
        # ---------------------------------------------

        if (
            day_state["last_slot_index"]
            >= get_slot_index("Evening")
        ):
            continue


        result = find_best_candidate(
            day_state,
            allow_second_activity=True
        )


        activity = (
            result["activity"]
        )


        if activity is None:
            continue


        # ---------------------------------------------
        # ADD SECOND ACTIVITY
        # ---------------------------------------------

        day_state["activities"].append({

            "activity":
                activity,

            "slot":
                result["slot"],

            "distance_from_previous":
                result["distance"],

            "travel_time_from_previous":
                result["travel_time"]
        })


        # ---------------------------------------------
        # MARK USED
        # ---------------------------------------------

        used_activity_ids.add(
            activity.id
        )


        # ---------------------------------------------
        # UPDATE HOURS
        # ---------------------------------------------

        day_state["activity_hours"] += (
            activity.duration_hours
        )


        # ---------------------------------------------
        # UPDATE TRAVEL
        # ---------------------------------------------

        day_state["travel_minutes"] += (
            result["travel_time"]
            or 0
        )


        # ---------------------------------------------
        # UPDATE COST
        # ---------------------------------------------

        day_state["cost"] += (
            activity.estimated_cost
        )


        # ---------------------------------------------
        # UPDATE PREVIOUS ACTIVITY
        # ---------------------------------------------

        day_state["previous_activity"] = (
            activity
        )


        # ---------------------------------------------
        # UPDATE LAST SLOT
        # ---------------------------------------------

        day_state["last_slot_index"] = (
            get_slot_index(
                result["slot"]
            )
        )


    # =========================================================
    # PASS 3
    #
    # BUILD FINAL ITINERARY
    # =========================================================

    for day_state in day_states:

        day_activities = (
            day_state["activities"]
        )

        day_activity_hours = (
            day_state["activity_hours"]
        )

        day_travel_minutes = (
            day_state["travel_minutes"]
        )

        day_cost = (
            day_state["cost"]
        )


        # =====================================================
        # FREE DAY
        # =====================================================

        if not day_activities:

            day_activities.append({

                "activity": {

                    "name":
                        "Free Time / Explore at Your Own Pace",

                    "category":
                        "Free",

                    "description":
                        (
                            "Relax, explore the local area, "
                            "or spend the day at your own pace."
                        ),

                    "estimated_cost":
                        0,

                    "duration_hours":
                        0,

                    "best_time":
                        "Anytime"
                },

                "slot":
                    "Anytime",

                "distance_from_previous":
                    None,

                "travel_time_from_previous":
                    None
            })


        # =====================================================
        # TOTAL PLANNED TIME
        # =====================================================

        total_planned_hours = (
            day_activity_hours
            + (
                day_travel_minutes
                / 60
            )
        )


        # =====================================================
        # SAVE DAY
        # =====================================================

        itinerary.append({

            "day":
                day_state["day"],

            "activities":
                day_activities,

            "total_hours":
                day_activity_hours,

            "travel_minutes":
                day_travel_minutes,

            "total_planned_hours":
                total_planned_hours,

            "activity_cost":
                day_cost
        })


    # =========================================================
    # RETURN
    # =========================================================

    return itinerary