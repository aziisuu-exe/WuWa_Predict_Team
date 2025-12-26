import pandas as pd
import os

try:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, 'datasets')
    
    char_df = pd.read_csv(os.path.join(data_dir, 'wuwa_char_dataset.csv'), delimiter=';')
    wp_df = pd.read_csv(os.path.join(data_dir, 'wuwa_wp_dataset.csv'), delimiter=';')
    sonata_df = pd.read_csv(os.path.join(data_dir, 'wuwa_sonata_dataset.csv'), delimiter=';')

    for df in [char_df, wp_df, sonata_df]:
        img_col = next((col for col in df.columns if 'Image' in col), None)
        if img_col:
            df[img_col] = df[img_col].apply(lambda x: x.replace('\\', '/') if isinstance(x, str) else x)
            df.rename(columns={img_col: 'Image_path'}, inplace=True)
except Exception:
    char_df, wp_df, sonata_df = pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

def fuzzify_value(value, category):
    try: val = float(value)
    except: return 0

    if category == 'Total_ATK':
        if val < 1000: return 0
        elif val < 1600: return 1
        elif val < 2200: return 2
        elif val < 2800: return 3
        else: return 4
        
    elif category == 'Total_DEF':
        if val < 800: return 0
        elif val < 1100: return 1
        elif val < 1400: return 2
        elif val < 1800: return 3
        else: return 4
        
    elif category == 'Total_HP':
        if val < 10000: return 0
        elif val < 15000: return 1
        elif val < 20000: return 2
        elif val < 25000: return 3
        else: return 4
        
    elif category == 'Total_Crit_Rate':
        if val < 15: return 0
        elif val < 30: return 1
        elif val < 50: return 2
        elif val < 70: return 3
        else: return 4

    elif category == 'Total_Crit_DMG':
        if val < 150: return 0
        elif val < 180: return 1
        elif val < 220: return 2
        elif val < 260: return 3
        else: return 4

    elif category == 'Total_Energy_Regen':
        if val < 100: return 0
        elif val < 120: return 1
        elif val < 140: return 2
        elif val < 160: return 3
        else: return 4
        
    return 0

def calculate_total_stats(char_name, weapon_name, sonata_name, input_stats):
    try:
        char = char_df[char_df['Name'] == char_name].iloc[0]
        weapon = wp_df[wp_df['Nama_Senjata'] == weapon_name].iloc[0]
        sonata = sonata_df[sonata_df['Sonata_Name'] == sonata_name].iloc[0]
    except (IndexError, KeyError): 
        return None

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
        
        if 'ATK' in stype: total_atk += (char['ATK'] * (val/100))
        elif 'DEF' in stype: total_def += (char['DEF'] * (val/100))
        elif 'HP' in stype: total_hp += (char['HP'] * (val/100))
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