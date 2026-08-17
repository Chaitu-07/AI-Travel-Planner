from flask import (
    Flask,
    render_template,
    request
)

from config import Config
from models import db, Destination

from services.recommendation import (
    rank_activities
)

from services.itinerary import (
    build_itinerary
)

from services.cost import (
    calculate_trip_cost
)


app = Flask(__name__)

app.config.from_object(
    Config
)

db.init_app(app)


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =========================================================
# PLANNER
# =========================================================

@app.route("/planner")
def planner():

    destinations = (
        Destination.query
        .order_by(
            Destination.name
        )
        .all()
    )

    return render_template(

        "planner.html",

        destinations=destinations

    )


# =========================================================
# GENERATE TRIP
# =========================================================

@app.route(
    "/generate",
    methods=["POST"]
)
def generate_trip():

    destination_id = request.form.get(
        "destination"
    )

    days = request.form.get(
        "days"
    )

    budget = request.form.get(
        "budget"
    )

    travelers = request.form.get(
        "travelers"
    )

    travel_style = request.form.get(
        "travel_style"
    )

    interests = request.form.getlist(
        "interests"
    )


    # =====================================================
    # VALIDATION
    # =====================================================

    if not destination_id:

        return (
            "Please select a destination.",
            400
        )


    if (
        not days
        or not budget
        or not travelers
    ):

        return (
            "Please fill in all required fields.",
            400
        )


    try:

        destination_id = int(
            destination_id
        )

        days = int(
            days
        )

        budget = float(
            budget
        )

        travelers = int(
            travelers
        )

    except ValueError:

        return (
            "Please enter valid numbers.",
            400
        )


    if days <= 0:

        return (
            "Number of days must be greater than zero.",
            400
        )


    if travelers <= 0:

        return (
            "Number of travelers must be greater than zero.",
            400
        )


    if budget <= 0:

        return (
            "Budget must be greater than zero.",
            400
        )


    # =====================================================
    # GET DESTINATION
    # =====================================================

    destination = Destination.query.get(

        destination_id

    )


    if not destination:

        return (

            "Destination not found.",

            404

        )


    # =====================================================
    # DAILY ACTIVITY BUDGET
    # =====================================================

    daily_activity_budget = (

        budget / days

    )


    # =====================================================
    # RANK ACTIVITIES
    # =====================================================

    ranked_activities = rank_activities(

        destination.activities,

        interests,

        travel_style,

        daily_activity_budget

    )


    # =====================================================
    # BUILD ITINERARY
    # =====================================================

    itinerary = build_itinerary(

        ranked_activities,

        days,

        travel_style,

        daily_activity_budget

    )


    # =====================================================
    # CALCULATE COST
    # =====================================================

    cost = calculate_trip_cost(

        destination,

        itinerary,

        days,

        travelers,

        travel_style

    )


    estimated_cost = cost["total"]


    # =====================================================
    # BUDGET STATUS
    # =====================================================

    budget_status = (

        estimated_cost <= budget

    )


    # =====================================================
    # RENDER RESULT
    # =====================================================

    return render_template(

        "result.html",

        destination=destination.name,

        description=destination.description,

        days=days,

        budget=budget,

        travelers=travelers,

        travel_style=travel_style,

        interests=interests,

        estimated_cost=estimated_cost,

        budget_status=budget_status,

        itinerary=itinerary,

        cost_breakdown=cost

    )


# =========================================================
# DATABASE
# =========================================================

with app.app_context():

    db.create_all()


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )