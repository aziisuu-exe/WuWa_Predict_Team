import pickle
import matplotlib.pyplot as plt
from sklearn.tree import plot_tree

# 1. Load Model
model_path = 'model_wuwa_fixed.pkl'

try:
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    print("✅ Model berhasil dimuat!")
except FileNotFoundError:
    print("❌ File model tidak ditemukan.")
    exit()

# 2. Definisi Nama Fitur dan Kelas (Agar gambar bisa dibaca)
# Urutan ini HARUS SAMA dengan saat training di train_data.ipynb
feature_names = [
    'Total_ATK', 
    'Total_DEF', 
    'Total_HP', 
    'Total_Crit_Rate', 
    'Total_Crit_DMG', 
    'Total_Energy_Regen'
]

# Ambil nama kelas (D, C, B, A, S, SSS) langsung dari model
class_names = model.classes_.tolist()

# 3. Visualisasi Pohon Keputusan
plt.figure(figsize=(25, 15)) # Ukuran gambar besar
plot_tree(model, 
          feature_names=feature_names,  
          class_names=class_names,
          filled=True,      # Beri warna agar cantik
          rounded=True,     # Sudut kotak tumpul
          fontsize=10,      # Ukuran font
          max_depth=3)      # Tampilkan hanya 3 level teratas (biar tidak pusing)

plt.title("Visualisasi Otak AI (3 Level Teratas)")
plt.show()