import random
import streamlit as st

MODAL = 4_000
CUACA = {"Hujan": 500, "Cerah": 400, "Panas terik": 300}
# nama, syarat uang, syarat reputasi, biaya naik, tambahan pembeli, sewa
TAHAP = [
    ("Warung Kopi", 0, 0, 0, 0, 0),
    ("Kedai Kopi", 1_000_000, 60, 500_000, 15, 50_000),
    ("Kafe", 2_500_000, 70, 1_500_000, 35, 150_000),
]


def permainan_baru():
    st.session_state.g = {
        "uang": 200_000, "stok": 0, "hari": 1, "reputasi": 50, "tahap": 0,
        "level": 1, "xp": 0, "barista": 0, "ramah": 0, "poin": 0,
        "cuaca": random.choice(list(CUACA)),
        "riwayat": [], "pesan": [], "selesai": "",
    }


def tambah_xp(g, terjual):
    g["xp"] += terjual * 2
    while g["xp"] >= g["level"] * 100:
        g["xp"] -= g["level"] * 100
        g["level"] += 1
        g["poin"] += 1


def jalani_hari(g, beli, harga, modal):
    _, _, _, _, tambahan, sewa = TAHAP[g["tahap"]]
    cuaca = g["cuaca"]
    g["uang"] -= beli * modal
    g["stok"] += beli

    bonus = (g["reputasi"] - 50) / 5 + g["ramah"] * 3 + tambahan
    permintaan = max(0, int(40 - harga / CUACA[cuaca] + bonus + random.randint(-5, 5)))
    terjual = min(g["stok"], permintaan)
    g["stok"] -= terjual
    g["uang"] += terjual * harga
    pesan = [f"Hari {g['hari']}: peminat {permintaan}, terjual {terjual}."]
    g["riwayat"].append({"hari": g["hari"], "cuaca": cuaca, "harga": harga,
                         "terjual": terjual, "laba": terjual * (harga - modal)})

    if harga > CUACA[cuaca] * 30:
        g["reputasi"] -= 5
        pesan.append("Pembeli mengeluh kemahalan.")
    elif permintaan > terjual:
        g["reputasi"] -= 3
        pesan.append("Ada pembeli kecewa karena kopi habis.")
    else:
        g["reputasi"] += 3
        pesan.append("Pembeli puas!")
    g["reputasi"] = max(0, min(100, g["reputasi"]))
    tambah_xp(g, terjual)

    if sewa:
        g["uang"] = max(0, g["uang"] - sewa)
        pesan.append(f"Bayar sewa Rp{sewa:,}.")

    baru, syarat_uang, syarat_rep, biaya, _, _ = TAHAP[g["tahap"] + 1]
    if g["uang"] >= syarat_uang and g["reputasi"] >= syarat_rep:
        g["uang"] -= biaya
        g["tahap"] += 1
        pesan.append(f"Selamat! Usaha Anda naik jadi {baru}!")
        if g["tahap"] == len(TAHAP) - 1:
            g["selesai"] = "Anda menang!"

    if not g["selesai"]:
        if g["uang"] < modal and g["stok"] == 0:
            g["selesai"] = "Bangkrut!"
        elif g["hari"] >= 30:
            g["selesai"] = "Waktu habis."
        else:
            g["hari"] += 1
            g["cuaca"] = random.choice(list(CUACA))
    g["pesan"] = pesan


st.set_page_config(page_title="Warung Kopi", page_icon="☕")
if "g" not in st.session_state:
    permainan_baru()
g = st.session_state.g

st.title(f"☕ {TAHAP[g['tahap']][0]}")
st.write(f"**Hari {g['hari']}** | Cuaca: {g['cuaca']} | Level {g['level']}")
a, b, c = st.columns(3)
a.metric("Uang", f"Rp{g['uang']:,}")
b.metric("Stok", g["stok"])
c.metric("Reputasi", g["reputasi"])

for p in g["pesan"]:
    st.info(p)

if g["selesai"]:
    st.subheader(g["selesai"])
elif g["poin"]:
    st.write("Naik level! Pilih satu:")
    for kunci, label in (("barista", "Barista (modal lebih murah)"),
                         ("ramah", "Ramah (pembeli bertambah)")):
        if st.button(label):
            g[kunci] += 1
            g["poin"] -= 1
            st.rerun()
else:
    modal = max(1_000, MODAL - g["barista"] * 200)
    with st.form("hari"):
        beli = st.number_input(
            f"Beli berapa cangkir? (maks {g['uang'] // modal})", min_value=0, step=1)
        harga = st.number_input(
            f"Harga jual per cangkir (min Rp{modal:,})",
            min_value=modal, value=5_000, step=500)
        jual = st.form_submit_button("Jual")
    if jual:
        if beli * modal > g["uang"]:
            st.error("Uang tidak cukup. Kurangi jumlah cangkir.")
        else:
            jalani_hari(g, beli, harga, modal)
            st.rerun()

if g["riwayat"]:
    st.subheader("Riwayat")
    st.dataframe(g["riwayat"], hide_index=True)

st.button("Mulai ulang", on_click=permainan_baru)
