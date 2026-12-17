import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ==============================================================================
# 1. PARAMETER STUDI KASUS (Ubah di sini jika ada revisi angka)
# ==============================================================================
g = 9.8  # percepatan gravitasi (m/s^2)

skenario = [
    {
        "nama": "Skenario 1 (Datar Licin)",
        "m": 1200, "F": 450, "s": 15, "theta_deg": 0, "mu_k": 0.0,
        "doc_Wg": 0.0, "doc_Wf": 0.0, "doc_dEk": 6750.0, "doc_dEm": 6750.0
    },
    {
        "nama": "Skenario 2 (Miring Gesek)",
        "m": 1200, "F": 450, "s": 15, "theta_deg": 15, "mu_k": 0.30,
        "doc_Wg": 45628.80, "doc_Wf": -51115.35, "doc_dEk": 1263.45, "doc_dEm": -44365.35
    },
    {
        "nama": "Skenario 3A (Mobil A)",
        "m": 1000, "F": 450, "s": 20, "theta_deg": 15, "mu_k": 0.25,
        "doc_Wg": 50724.80, "doc_Wf": -47329.20, "doc_dEk": 12395.60, "doc_dEm": -38329.20
    },
    {
        "nama": "Skenario 3B (Mobil B)",
        "m": 1500, "F": 450, "s": 20, "theta_deg": 15, "mu_k": 0.25,
        "doc_Wg": 76087.20, "doc_Wf": -70993.60, "doc_dEk": 14093.60, "doc_dEm": -61993.60
    },
]

# ==============================================================================
# 2. UJI SILANG: TEOREMA USAHA-ENERGI VS. HUKUM II NEWTON & KINEMATIKA
# ==============================================================================
hasil = []
for sc in skenario:
    m, F, s, theta_deg, mu_k = sc["m"], sc["F"], sc["s"], sc["theta_deg"], sc["mu_k"]
    theta = math.radians(theta_deg)

    # Metode 1: Teorema Usaha-Energi (trigonometri presisi penuh)
    h = s * math.sin(theta)
    N = m * g * math.cos(theta)
    f_k = mu_k * N

    W_dorong = F * s
    W_g = m * g * s * math.sin(theta)
    W_f = -f_k * s
    W_total = W_dorong + W_g + W_f

    dEp = -W_g
    dEk_usaha = W_total
    dEm_usaha = dEk_usaha + dEp  # setara W_dorong + W_f

    # Metode 2: Hukum II Newton & Kinematika GLBB (dari diam, v0 = 0)
    F_net = F + m * g * math.sin(theta) - f_k
    a = F_net / m
    status_gerak = "BERGERAK" if a > 0 else "TIDAK BERGERAK"
    v_f = math.sqrt(2 * a * s) if a >= 0 else 0.0
    dEk_kinematika = 0.5 * m * (v_f ** 2)

    selisih_internal = abs(dEk_usaha - dEk_kinematika)

    hasil.append({
        "Skenario": sc["nama"],
        "h (m)": round(h, 4),
        "N (N)": round(N, 2),
        "f_k (N)": round(f_k, 2),
        "W_dorong (J)": round(W_dorong, 2),
        "W_g Eksak (J)": round(W_g, 2),
        "W_g Doc (J)": sc["doc_Wg"],
        "W_f Eksak (J)": round(W_f, 2),
        "W_f Doc (J)": sc["doc_Wf"],
        "dEk Eksak (J)": round(dEk_usaha, 2),
        "dEk Doc (J)": sc["doc_dEk"],
        "Selisih dEk (J)": round(dEk_usaha - sc["doc_dEk"], 2),
        "dEm Eksak (J)": round(dEm_usaha, 2),
        "dEm Doc (J)": sc["doc_dEm"],
        "a (m/s^2)": round(a, 4),
        "v_f (m/s)": round(v_f, 4),
        "Uji Silang OK?": selisih_internal < 1e-6,
        "Status": status_gerak,
    })

df = pd.DataFrame(hasil)

print("=== TABEL 1: VALIDASI INTERNAL (USAHA-ENERGI VS. KINEMATIKA) ===")
print(df[["Skenario", "h (m)", "f_k (N)", "a (m/s^2)", "v_f (m/s)",
          "dEk Eksak (J)", "Uji Silang OK?", "Status"]].to_string(index=False))

print("\n=== TABEL 2: EKSAK PYTHON VS. ANGKA MAKALAH ===")
print(df[["Skenario", "W_g Eksak (J)", "W_g Doc (J)", "W_f Eksak (J)", "W_f Doc (J)",
          "dEk Eksak (J)", "dEk Doc (J)", "Selisih dEk (J)",
          "dEm Eksak (J)", "dEm Doc (J)"]].to_string(index=False))

# Ekspor hasil ke CSV (bisa langsung dibuka di Excel/Google Sheets)
df.to_csv("validasi_usaha_energi.csv", index=False)
# Jika ingin langsung .xlsx (pastikan openpyxl sudah terpasang):
# df.to_excel("validasi_usaha_energi.xlsx", index=False)

# ==============================================================================
# 3. GRAFIK EVOLUSI ENERGI SEPANJANG LINTASAN
# ==============================================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
fig.suptitle("Evolusi Energi Sepanjang Lintasan (Validasi Python)", fontsize=14, fontweight="bold")

for ax, sc in zip(axes.flatten(), skenario):
    m, F, s_max, theta_deg, mu_k = sc["m"], sc["F"], sc["s"], sc["theta_deg"], sc["mu_k"]
    theta = math.radians(theta_deg)
    s_arr = np.linspace(0, s_max, 100)

    # Titik acuan Ep = 0 di posisi akhir lintasan (s = s_max)
    h_arr = (s_max - s_arr) * math.sin(theta)
    Ep = m * g * h_arr

    N = m * g * math.cos(theta)
    f_k = mu_k * N
    Ek = (F + m * g * math.sin(theta) - f_k) * s_arr
    Em = Ek + Ep
    W_hilang = f_k * s_arr  # energi terdisipasi menjadi panas akibat gesekan

    ax.plot(s_arr, Ek / 1000, label="Ek (Kinetik)", linewidth=2)
    ax.plot(s_arr, Ep / 1000, label="Ep (Potensial)", linewidth=2)
    ax.plot(s_arr, Em / 1000, label="Em (Mekanik)", linestyle="--", linewidth=2)
    if mu_k > 0:
        ax.plot(s_arr, W_hilang / 1000, label="|W_gesek| (Panas)", linestyle=":", linewidth=2)

    ax.set_title(sc["nama"], fontweight="bold")
    ax.set_xlabel("Jarak Tempuh s (m)")
    ax.set_ylabel("Energi (kJ)")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig("grafik_validasi_energi.png", dpi=200)
plt.show()