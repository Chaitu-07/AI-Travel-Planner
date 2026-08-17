from math import ceil


def calculate_trip_cost(
    destination,
    itinerary,
    days,
    travelers,
    travel_style
):

    # =====================================================
    # ROOMS
    # =====================================================

    rooms = ceil(

        travelers / 2

    )


    # =====================================================
    # TRAVEL STYLE MULTIPLIER
    # =====================================================

    style_multiplier = {

        "Budget":
            0.80,

        "Moderate":
            1.00,

        "Luxury":
            1.60

    }


    multiplier = style_multiplier.get(

        travel_style,

        1.00

    )


    # =====================================================
    # ACCOMMODATION
    # =====================================================

    accommodation_cost = (

        destination.accommodation_per_room

        * rooms

        * days

        * multiplier

    )


    # =====================================================
    # FOOD
    # =====================================================

    food_cost = (

        destination.food_per_person

        * travelers

        * days

        * multiplier

    )


    # =====================================================
    # TRANSPORTATION
    # =====================================================

    transport_cost = (

        destination.transport_per_day

        * days

        * multiplier

    )


    # =====================================================
    # ACTIVITIES
    # =====================================================

    activity_cost_per_person = 0


    for day in itinerary:

        for item in day["activities"]:

            # Normal activity structure

            if (

                isinstance(item, dict)

                and "activity" in item

            ):

                activity = item["activity"]


                if hasattr(

                    activity,

                    "estimated_cost"

                ):

                    activity_cost_per_person += (

                        activity.estimated_cost

                    )


                elif isinstance(

                    activity,

                    dict

                ):

                    activity_cost_per_person += (

                        activity.get(

                            "estimated_cost",

                            0

                        )

                    )


            # Backward compatibility

            elif hasattr(

                item,

                "estimated_cost"

            ):

                activity_cost_per_person += (

                    item.estimated_cost

                )


    activity_cost = (

        activity_cost_per_person

        * travelers

        * multiplier

    )


    # =====================================================
    # TOTAL
    # =====================================================

    total_cost = (

        accommodation_cost

        + food_cost

        + transport_cost

        + activity_cost

    )


    return {

        "accommodation":
            accommodation_cost,

        "food":
            food_cost,

        "transport":
            transport_cost,

        "activities":
            activity_cost,

        "total":
            total_cost,

        "rooms":
            rooms

    }