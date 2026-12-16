from scapy.all import ARP, Ether, srp, conf, get_if_addr, get_if_hwaddr


def cari_interface_wifi():

    # Cari interface Scapy yang memiliki IP 192.168.0.100
    for interface in conf.ifaces.values():

        try:

            ip = get_if_addr(interface)

            if ip == "192.168.0.100":

                return interface

        except Exception:

            continue

    return None


def scan_wifi():

    # Cari interface WiFi
    interface = cari_interface_wifi()

    if interface is None:

        print("Interface WiFi dengan IP 192.168.0.100 tidak ditemukan.")

        return []


    # Ambil IP dan MAC laptop
    ip_lokal = get_if_addr(interface)

    mac_lokal = get_if_hwaddr(interface)


    # Karena jaringan kita adalah 192.168.0.x
    jaringan = "192.168.0.0/24"


    print("Interface :", interface)

    print("IP Laptop :", ip_lokal)

    print("MAC Laptop:", mac_lokal)

    print("Jaringan  :", jaringan)

    print()


    # Membuat ARP request
    arp = ARP(
        pdst=jaringan
    )


    # Broadcast
    ether = Ether(
        dst="ff:ff:ff:ff:ff:ff"
    )


    # Gabungkan paket
    paket = ether / arp


    # Scan jaringan menggunakan interface WiFi
    hasil = srp(
        paket,
        timeout=3,
        verbose=False,
        iface=interface
    )[0]


    perangkat = []


    # Simpan hasil scan
    for kirim, terima in hasil:

        perangkat.append({

            "ip": terima.psrc,

            "mac": terima.hwsrc.lower()

        })


    # ==========================================
    # TAMBAHKAN LAPTOP SENDIRI
    # ==========================================

    laptop_ada = False


    for device in perangkat:

        if device["ip"] == ip_lokal:

            laptop_ada = True

            break


    if not laptop_ada:

        perangkat.append({

            "ip": ip_lokal,

            "mac": mac_lokal.lower()

        })


    # ==========================================
    # HAPUS DUPLIKAT
    # ==========================================

    perangkat_unik = []

    ip_sudah_ada = set()


    for device in perangkat:

        if device["ip"] not in ip_sudah_ada:

            perangkat_unik.append(device)

            ip_sudah_ada.add(device["ip"])


    return perangkat_unik


# ==========================================
# MENJALANKAN SCANNER
# ==========================================

if __name__ == "__main__":

    print("================================")
    print("   SCANNER JARINGAN WIFI")
    print("================================")
    print()

    print("Sedang melakukan scan...")
    print("Mohon tunggu...")
    print()


    perangkat = scan_wifi()


    print("Perangkat yang terdeteksi:")

    print("--------------------------------")


    for device in perangkat:

        print(
            "IP:",
            device["ip"],
            "| MAC:",
            device["mac"]
        )


    print("--------------------------------")

    print(
        "Total perangkat:",
        len(perangkat)
    )