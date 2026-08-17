import json

from app import app
from models import db, Destination, Activity


DATA_FILE = "data/destinations.json"


def seed_database():

    with app.app_context():

        print("Loading travel data...")

        # =============================================
        # LOAD JSON DATA
        # =============================================

        with open(
            DATA_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            destinations_data = json.load(file)


        # =============================================
        # RESET DATABASE
        # =============================================

        print("Clearing existing database...")

        db.drop_all()

        db.create_all()


        destination_count = 0
        activity_count = 0


        # =============================================
        # DESTINATIONS
        # =============================================

        for destination_data in destinations_data:

            destination = Destination(

                name=destination_data["name"],

                description=destination_data["description"],

                accommodation_per_room=(
                    destination_data[
                        "accommodation_per_room"
                    ]
                ),

                food_per_person=(
                    destination_data[
                        "food_per_person"
                    ]
                ),

                transport_per_day=(
                    destination_data[
                        "transport_per_day"
                    ]
                )

            )


            db.session.add(destination)

            destination_count += 1


            # =========================================
            # ACTIVITIES
            # =========================================

            for activity_data in destination_data[
                "activities"
            ]:

                activity = Activity(

                    name=activity_data["name"],

                    category=activity_data["category"],

                    description=activity_data["description"],

                    estimated_cost=activity_data["cost"],

                    duration_hours=activity_data["duration"],

                    best_time=activity_data["best_time"],

                    priority=activity_data["priority"],

                    # -------------------------------
                    # LOCATION INFORMATION
                    # -------------------------------

                    area=activity_data.get(
                        "area"
                    ),

                    latitude=activity_data.get(
                        "latitude"
                    ),

                    longitude=activity_data.get(
                        "longitude"
                    ),

                    # -------------------------------
                    # DESTINATION RELATIONSHIP
                    # -------------------------------

                    destination=destination

                )


                db.session.add(activity)

                activity_count += 1


        # =============================================
        # SAVE DATABASE
        # =============================================

        db.session.commit()


        # =============================================
        # SUCCESS MESSAGE
        # =============================================

        print()

        print("====================================")

        print("Database seeded successfully!")

        print("====================================")

        print()

        print(
            f"Destinations: {destination_count}"
        )

        print(
            f"Activities: {activity_count}"
        )

        print()


# =====================================================
# RUN SEEDER
# =====================================================

if __name__ == "__main__":

    seed_database()