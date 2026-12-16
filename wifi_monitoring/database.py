from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class UserWifi(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nama = db.Column(
        db.String(50),
        nullable=False
    )

    ip = db.Column(
        db.String(20)
    )

    mac = db.Column(
        db.String(30),
        unique=True
    )

    paket = db.Column(
        db.String(30)
    )

    harga = db.Column(
        db.Integer
    )

    mulai = db.Column(
        db.String(20)
    )

    berakhir = db.Column(
        db.String(20)
    )

    status = db.Column(
        db.String(20),
        default="Aktif"
    )