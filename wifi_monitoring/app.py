from flask import Flask, render_template, request, redirect
from database import db, UserWifi
from scanner import scan_wifi
from datetime import datetime


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///wifi.db"

db.init_app(app)


@app.route("/")
def dashboard():

    # ==========================================
    # SCAN PERANGKAT
    # ==========================================

    hasil_scan = scan_wifi()

    perangkat = []

    mac_router = "a8:29:48:be:6d:46"

    mac_terdeteksi = []

    for device in hasil_scan:

        mac = device["mac"].lower()
        mac_terdeteksi.append(mac)


    # ==========================================
    # TAMPILKAN PERANGKAT TERDETEKSI
    # ==========================================

    for device in hasil_scan:

        mac = device["mac"].lower()

        if mac == mac_router:

            perangkat.append({
                "ip": device["ip"],
                "mac": device["mac"],
                "nama": "TP-Link Router",
                "paket": "-",
                "status": "ROUTER"
            })

            continue

        pelanggan = UserWifi.query.filter_by(mac=mac).first()

        if pelanggan:

            perangkat.append({
                "ip": device["ip"],
                "mac": device["mac"],
                "nama": pelanggan.nama,
                "paket": pelanggan.paket,
                "status": "ONLINE"
            })

        else:

            perangkat.append({
                "ip": device["ip"],
                "mac": device["mac"],
                "nama": "Tidak Terdaftar",
                "paket": "-",
                "status": "PERANGKAT ASING"
            })


    # ==========================================
    # CEK PELANGGAN OFFLINE
    # ==========================================

    pelanggan = UserWifi.query.all()

    for p in pelanggan:

        mac_pelanggan = p.mac.lower()

        if mac_pelanggan not in mac_terdeteksi:

            perangkat.append({
                "ip": p.ip,
                "mac": p.mac,
                "nama": p.nama,
                "paket": p.paket,
                "status": "OFFLINE"
            })


    # ==========================================
    # CEK MASA AKTIF
    # ==========================================

    hari_ini = datetime.now().date()

    for p in pelanggan:

        if p.berakhir:

            try:

                tanggal_berakhir = datetime.strptime(
                    p.berakhir,
                    "%Y-%m-%d"
                ).date()

                if hari_ini > tanggal_berakhir:
                    p.status = "Expired"
                else:
                    p.status = "Aktif"

            except ValueError:
                pass

    db.session.commit()


    # ==========================================
    # HITUNG PELANGGAN ONLINE
    # ==========================================

    pelanggan_online = 0

    for device in perangkat:

        if device["status"] == "ONLINE":
            pelanggan_online += 1


    # ==========================================
    # TAMPILKAN DASHBOARD
    # ==========================================

    return render_template(
        "dashboard.html",
        perangkat=perangkat,
        pelanggan=pelanggan,
        pelanggan_online=pelanggan_online
    )


# ==============================================
# TAMBAH PELANGGAN
# ==============================================

@app.route("/tambah-pelanggan", methods=["GET", "POST"])
def tambah_pelanggan():

    if request.method == "POST":

        pelanggan = UserWifi(
            nama=request.form["nama"],
            ip=request.form["ip"],
            mac=request.form["mac"].lower(),
            paket=request.form["paket"],
            harga=int(request.form["harga"]),
            mulai=request.form["mulai"],
            berakhir=request.form["berakhir"],
            status="Aktif"
        )

        db.session.add(pelanggan)
        db.session.commit()

        return redirect("/")

    return """

    <!DOCTYPE html>
    <html lang="id">

    <head>
        <meta charset="UTF-8">
        <title>Tambah Pelanggan</title>
    </head>

    <body>

        <h1>Tambah Pelanggan WiFi</h1>

        <form method="POST">

            <label>Nama Pelanggan</label><br>
            <input type="text" name="nama" required>

            <br><br>

            <label>IP Address</label><br>
            <input type="text" name="ip" required>

            <br><br>

            <label>MAC Address</label><br>
            <input type="text" name="mac" required>

            <br><br>

            <label>Paket</label><br>
            <input type="text" name="paket" placeholder="Contoh: 10 Mbps">

            <br><br>

            <label>Harga</label><br>
            <input type="number" name="harga" placeholder="100000">

            <br><br>

            <label>Mulai</label><br>
            <input type="date" name="mulai">

            <br><br>

            <label>Berakhir</label><br>
            <input type="date" name="berakhir">

            <br><br>

            <button type="submit">
                Simpan Pelanggan
            </button>

        </form>

        <br>

        <a href="/">Kembali ke Dashboard</a>

    </body>
    </html>

    """


# ==============================================
# HAPUS PELANGGAN
# ==============================================

@app.route("/hapus-pelanggan/<int:id>", methods=["POST"])
def hapus_pelanggan(id):

    pelanggan = db.session.get(UserWifi, id)

    if pelanggan is None:
        return "Pelanggan tidak ditemukan", 404

    db.session.delete(pelanggan)
    db.session.commit()

    return redirect("/")


# ==============================================
# MENJALANKAN FLASK
# ==============================================

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )