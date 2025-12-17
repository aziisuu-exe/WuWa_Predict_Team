from flask import Flask, render_template, request
import pandas as pd
import pickle
import os

app = Flask(__name__)

# ==========================================
# 1. SETUP & LOAD DATA
# ==========================================
model_path = 'model_wuwa.pkl'
try:
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    print("✅ Model AI berhasil dimuat.")
except FileNotFoundError:
    print("❌ Error: model_wuwa.pkl tidak ditemukan.")
    model = None

try:
    char_df = pd.read_csv('datasets/wuwa_char_dataset.csv', delimiter=';')
    wp_df = pd.read_csv('datasets/wuwa_wp_dataset.csv', delimiter=';')
    sonata_df = pd.read_csv('datasets/wuwa_sonata_dataset.csv', delimiter=';')

    # === [FIX] PERBAIKAN PATH GAMBAR (Windows Backslash -> Slash) ===
    for df in [char_df, wp_df, sonata_df]:
        # Cari kolom yang mengandung kata 'Image'
        img_col = next((col for col in df.columns if 'Image' in col), None)
        if img_col:
            df[img_col] = df[img_col].apply(lambda x: x.replace('\\', '/') if isinstance(x, str) else x)
            # Rename kolom agar seragam jadi 'Image_path' untuk kemudahan di HTML
            df.rename(columns={img_col: 'Image_path'}, inplace=True)

    print("✅ Dataset berhasil dimuat dan path gambar diperbaiki.")
except Exception as e:
    print(f"❌ Error loading datasets: {e}")

# ==========================================
# 2. LOGIKA PERHITUNGAN (CALCULATOR)
# ==========================================
# ... (Fungsi calculate_total_stats SAMA SEPERTI SEBELUMNYA) ...
def calculate_total_stats(char_name, weapon_name, sonata_name, input_stats):
    try:
        char = char_df[char_df['Name'] == char_name].iloc[0]
        weapon = wp_df[wp_df['Nama_Senjata'] == weapon_name].iloc[0]
        sonata = sonata_df[sonata_df['Sonata_Name'] == sonata_name].iloc[0]
    except IndexError: return None

    def get_val(key): 
        try: return float(input_stats.get(key, 0) or 0)
        except: return 0.0
    
    user_atk = get_val('atk'); user_def = get_val('def'); user_hp = get_val('hp')
    user_crit_rate = get_val('crit_rate'); user_crit_dmg = get_val('crit_dmg'); user_energy = get_val('energy')

    total_atk = char['ATK'] + user_atk
    total_def = char['DEF'] + user_def
    total_hp = char['HP'] + user_hp
    total_crit_rate = char['Crit_Rate'] + user_crit_rate
    total_crit_dmg = char['Crit_DMG'] + user_crit_dmg
    total_energy = char['Energy_Regen'] + user_energy
    total_atk += weapon['Base_Attack']

    def add_bonus(stat_type, val):
        nonlocal total_atk, total_def, total_hp, total_crit_rate, total_crit_dmg, total_energy
        stype = str(stat_type).strip()
        try: val = float(val)
        except: return
        if stype == 'ATK': total_atk += (char['ATK'] * (val/100))
        elif stype == 'DEF': total_def += (char['DEF'] * (val/100))
        elif stype == 'HP': total_hp += (char['HP'] * (val/100))
        elif 'Crit' in stype and 'Rate' in stype: total_crit_rate += val
        elif 'Crit' in stype and 'DMG' in stype: total_crit_dmg += val
        elif 'Energy' in stype: total_energy += val

    add_bonus(weapon['Sub_Stat_Type'], weapon['Sub_Stat_Value'])
    for prefix in ['2_pc', '3_pc', '5_pc']:
        type_col, val_col = f"{prefix}_Type", f"{prefix}_Value"
        if type_col in sonata and val_col in sonata and pd.notna(sonata[type_col]) and str(sonata[type_col]) != '-':
            add_bonus(sonata[type_col], sonata[val_col])

    return {
        'Total_ATK': total_atk, 'Total_DEF': total_def, 'Total_HP': total_hp,
        'Total_Crit_Rate': total_crit_rate, 'Total_Crit_DMG': total_crit_dmg, 'Total_Energy_Regen': total_energy,
        'Char_Image': char.get('Image_path', ''), 'Role': char['Role']
    }

# ==========================================
# 3. ROUTES
# ==========================================
@app.route('/', methods=['GET', 'POST'])
def index():
    results = [None, None, None]
    
    # [UPDATE] Kirim data lengkap (dict), bukan cuma nama
    char_list = char_df.sort_values('Name').to_dict('records')
    wp_list = wp_df.sort_values('Nama_Senjata').to_dict('records')
    # Sonata sekarang dikirim sebagai records agar bisa ambil gambarnya, drop duplikat nama
    sonata_list = sonata_df.drop_duplicates(subset=['Sonata_Name']).to_dict('records')

    if request.method == 'POST':
        for i in range(1, 4):
            c_name = request.form.get(f'char_{i}')
            w_name = request.form.get(f'weapon_{i}')
            s_name = request.form.get(f'sonata_{i}')
            
            input_stats = {
                'atk': request.form.get(f'atk_{i}'), 'def': request.form.get(f'def_{i}'), 'hp': request.form.get(f'hp_{i}'),
                'crit_rate': request.form.get(f'crit_rate_{i}'), 'crit_dmg': request.form.get(f'crit_dmg_{i}'), 'energy': request.form.get(f'energy_{i}')
            }

            if c_name and w_name:
                final_stats = calculate_total_stats(c_name, w_name, s_name, input_stats)
                if final_stats:
                    feature_cols = ['Total_ATK', 'Total_DEF', 'Total_HP', 'Total_Crit_Rate', 'Total_Crit_DMG', 'Total_Energy_Regen']
                    input_df = pd.DataFrame([final_stats])[feature_cols]
                    tier = model.predict(input_df)[0] if model else "Error"
                    results[i-1] = {
                        'Tier': tier, 'Stats': final_stats, 'Char_Name': c_name, 'Weapon_Name': w_name, 'Sonata_Name': s_name
                    }
            else:
                results[i-1] = None

    return render_template('index.html', chars=char_list, weapons=wp_list, sonatas=sonata_list, results=results)

if __name__ == '__main__':
    app.run(debug=True)