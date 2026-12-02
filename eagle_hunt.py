import os
import json
import urllib.request

USERNAME = "zirzaa"
TOKEN = os.environ.get("GITHUB_TOKEN")

# 1. Ambil data kontribusi asli dari GitHub GraphQL API
query = """
query($userName:String!) {
  user(login: $userName){
    contributionsCollection {
      contributionCalendar {
        weeks {
          contributionDays {
            contributionCount
            date
            weekday
          }
        }
      }
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"userName": USERNAME}}).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
)

with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode("utf-8"))

weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

# 2. Susun koordinat grid & makanan (anak ayam kuning pada hari ada kontribusi)
cell_size = 12
gap = 4
step = cell_size + gap
offset_x = 18
offset_y = 22

grid_elements = []
chicks_data = []

for w_idx, week in enumerate(weeks):
    for day in week["contributionDays"]:
        d_idx = day["weekday"]
        count = day["contributionCount"]
        cx = offset_x + w_idx * step + cell_size / 2
        cy = offset_y + d_idx * step + cell_size / 2

        if count == 0:
            # Kotak kosong gelap
            grid_elements.append(
                f'<rect x="{offset_x + w_idx * step}" y="{offset_y + d_idx * step}" '
                f'width="{cell_size}" height="{cell_size}" rx="2.5" fill="#161b22" stroke="#1f2937" stroke-width="0.5"/>'
            )
        else:
            # Simpan koordinat untuk jalur berburu elang
            chicks_data.append((cx, cy, count))

# Jika kontribusi masih sedikit, tambahkan minimal 1 target default agar animasi tetap jalan
if not chicks_data:
    chicks_data.append((offset_x + 25 * step, offset_y + 3 * step, 1))

# Urutkan perburuan dari kiri ke kanan (minggu ke minggu)
chicks_data.sort(key=lambda item: (item[0], item[1]))

total_targets = len(chicks_data)
# Dipercepat: minimal 6.5 detik atau 0.38 detik per anak ayam
duration = max(6.5, total_targets * 0.38)

# 3. Buat elemen Anak Ayam Kuning yang menghilang saat disambar Elang
prey_elements = []
for idx, (cx, cy, count) in enumerate(chicks_data):
    eat_ratio = (idx + 0.85) / (total_targets + 1)
    eat_ratio = min(0.92, max(0.05, eat_ratio))
    
    # Gradasi warna kuning anak ayam berdasarkan jumlah commit
    body_color = "#facc15" if count == 1 else ("#fde047" if count <= 3 else "#fef08a")
    wing_color = "#eab308"
    
    # Ilustrasi anak ayam kuning mungil menghadap ke kanan
    chick_svg = f'''
    <g transform="translate({cx - 6}, {cy - 6})">
      <animate attributeName="opacity" values="1; 1; 0; 0; 1" 
               keyTimes="0; {max(0.01, eat_ratio - 0.02):.3f}; {eat_ratio:.3f}; 0.96; 1" 
               dur="{duration:.1f}s" repeatCount="indefinite" />
      <!-- Kaki oranye kecil -->
      <path d="M 4.5 10.2 L 4.5 12 M 7.2 10.2 L 7.2 12" stroke="#f97316" stroke-width="0.9" stroke-linecap="round"/>
      <!-- Badan bulat anak ayam -->
      <ellipse cx="5.6" cy="7.6" rx="4.2" ry="3.4" fill="{body_color}"/>
      <!-- Sayap mungil -->
      <path d="M 3.6 7.4 Q 5.5 9.2, 7.2 7.2" fill="none" stroke="{wing_color}" stroke-width="1.1" stroke-linecap="round"/>
      <!-- Kepala bulat -->
      <circle cx="8.2" cy="4.4" r="2.8" fill="{body_color}"/>
      <!-- Jambul halus -->
      <path d="M 7.5 1.8 Q 8.2 0.4, 8.8 1.8" fill="none" stroke="{body_color}" stroke-width="1" stroke-linecap="round"/>
      <!-- Mata hitam kecil -->
      <circle cx="9.1" cy="4.0" r="0.65" fill="#0f172a"/>
      <!-- Paruh segitiga oranye -->
      <polygon points="10.8,4.0 13.0,4.7 10.8,5.4" fill="#f97316"/>
    </g>
    '''
    prey_elements.append(chick_svg)

# 4. Susun jalur terbang Burung Elang menyambar tiap anak ayam kuning
path_coords = [(-30, 50)]
key_times = ["0"]
for idx, (cx, cy, _) in enumerate(chicks_data):
    t = (idx + 0.85) / (total_targets + 1)
    t = min(0.92, max(0.05, t))
    path_coords.append((cx, cy))
    key_times.append(f"{t:.3f}")

# Terbang keluar ke kanan setelah semua anak ayam disambar
path_coords.append((offset_x + len(weeks) * step + 40, 45))
key_times.append("1")

values_str = "; ".join([f"{x:.1f} {y:.1f}" for x, y in path_coords])
key_times_str = "; ".join(key_times)

width = offset_x * 2 + len(weeks) * step
height = offset_y + 7 * step + 18

# 5. Rakit file SVG lengkap dengan Burung Elang mengepakkan sayap lebih lincah
svg_content = f'''<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="eagleBody" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#92400e"/>
      <stop offset="50%" stop-color="#78350f"/>
      <stop offset="100%" stop-color="#451a03"/>
    </linearGradient>
    <linearGradient id="wingGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#b45309"/>
      <stop offset="100%" stop-color="#451a03"/>
    </linearGradient>
  </defs>

  <!-- Grid Kontribusi -->
  <g>
    {"".join(grid_elements)}
  </g>

  <!-- Anak-Anak Ayam Kuning (Makanan Elang) -->
  <g>
    {"".join(prey_elements)}
  </g>

  <!-- Burung Elang Pemburu -->
  <g>
    <animateTransform attributeName="transform" type="translate" 
                      values="{values_str}" keyTimes="{key_times_str}" 
                      dur="{duration:.1f}s" repeatCount="indefinite" />
    
    <!-- Skala & Posisi Pusat Elang -->
    <g transform="translate(-16, -14) scale(1.15)">
      <!-- Sayap Belakang (Kepakan Lincah) -->
      <path d="M 12 11 Q 4 1, -2 6 Q 5 11, 10 13 Z" fill="#451a03">
        <animateTransform attributeName="transform" type="rotate" values="-18 12 12; 22 12 12; -18 12 12" dur="0.32s" repeatCount="indefinite"/>
      </path>

      <!-- Ekor Elang (Putih-Cokelat) -->
      <polygon points="3,13 -4,10 -3,16 4,15" fill="#f8fafc"/>
      <polygon points="4,13 0,11 0,15 5,15" fill="#78350f"/>

      <!-- Badan Elang -->
      <ellipse cx="12" cy="13" rx="8" ry="4.5" fill="url(#eagleBody)" transform="rotate(-8 12 13)"/>

      <!-- Kepala Putih Khas Elang -->
      <circle cx="19.5" cy="10.5" r="3.8" fill="#ffffff"/>
      <path d="M 16.5 9.5 Q 17.5 13, 19.5 13.8 L 16.5 13.5 Z" fill="#ffffff"/>

      <!-- Mata Tajam -->
      <circle cx="20.5" cy="9.8" r="0.7" fill="#0f172a"/>

      <!-- Paruh Kuning Melengkung -->
      <path d="M 22.8 9.8 Q 26.5 10.2, 25.5 12.8 Q 24 11.5, 22.6 11.6 Z" fill="#facc15"/>

      <!-- Cakar Kuning Siap Menyambar -->
      <path d="M 13 17 L 15 20 M 15 20 L 17 19.5 M 15 20 L 15.5 21.5" stroke="#facc15" stroke-width="1.2" stroke-linecap="round"/>

      <!-- Sayap Depan Utama (Kepakan Dinamis) -->
      <path d="M 13 12 Q 6 0, -3 4 Q 3 12, 11 14 Z" fill="url(#wingGrad)" stroke="#d97706" stroke-width="0.4">
        <animateTransform attributeName="transform" type="rotate" values="25 13 12; -28 13 12; 25 13 12" dur="0.32s" repeatCount="indefinite"/>
      </path>
    </g>
  </g>
</svg>
'''

os.makedirs("dist", exist_ok=True)
with open("dist/eagle-hunt.svg", "w", encoding="utf-8") as f:
    f.write(svg_content)

print("Berhasil membuat dist/eagle-hunt.svg versi lebih cepat!")