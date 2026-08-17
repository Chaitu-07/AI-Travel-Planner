from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


db = SQLAlchemy()


class Destination(db.Model):

    __tablename__ = "destinations"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    # Average accommodation cost
    # per room per night
    accommodation_per_room = db.Column(
        db.Float,
        nullable=False
    )

    # Food cost per person per day
    food_per_person = db.Column(
        db.Float,
        nullable=False
    )

    # Transportation cost for
    # the entire group per day
    transport_per_day = db.Column(
        db.Float,
        nullable=False
    )

    image_url = db.Column(
        db.String(500),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    activities = db.relationship(
        "Activity",
        backref="destination",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):

        return f"<Destination {self.name}>"


class Activity(db.Model):

    __tablename__ = "activities"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(200),
        nullable=False
    )

    category = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    # Cost per person
    estimated_cost = db.Column(
        db.Float,
        default=0
    )

    # Approximate duration in hours
    duration_hours = db.Column(
        db.Float,
        default=2
    )

    # Morning / Afternoon / Evening / Anytime
    best_time = db.Column(
        db.String(50),
        default="Anytime"
    )

    # Importance of attraction
    # 1 = low
    # 5 = must visit
    priority = db.Column(
        db.Integer,
        default=3
    )

    # =====================================================
    # LOCATION
    # =====================================================

    area = db.Column(
        db.String(150),
        nullable=True
    )

    latitude = db.Column(
        db.Float,
        nullable=True
    )

    longitude = db.Column(
        db.Float,
        nullable=True
    )

    # =====================================================
    # DESTINATION
    # =====================================================

    destination_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "destinations.id"
        ),
        nullable=False
    )

    def __repr__(self):

        return f"<Activity {self.name}>"