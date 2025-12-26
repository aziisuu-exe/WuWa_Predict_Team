from flask import Flask, render_template, request, jsonify
import pandas as pd
import pickle
import os
from utils import calculate_total_stats, fuzzify_value, char_df, wp_df, sonata_df

app = Flask(__name__)

MODEL_PATH = 'model_wuwa_fixed.pkl' 
model = None

try:
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
except Exception:
    pass

@app.route('/', methods=['GET'])
def home():
    return render_template('home.html')

@app.route('/calculator', methods=['GET'])
def calculator():
    if char_df.empty: return "Error: Dataset CSV corrupted/missing."
    
    char_list = char_df.sort_values('Name').to_dict('records')
    wp_list = wp_df.sort_values('Nama_Senjata').to_dict('records')
    sonata_list = sonata_df.drop_duplicates(subset=['Sonata_Name']).to_dict('records')
    
    return render_template('index.html', chars=char_list, weapons=wp_list, sonatas=sonata_list)

@app.route('/result', methods=['POST'])
def result():
    results = [None, None, None]
    
    for i in range(1, 4):
        c_name = request.form.get(f'char_{i}')
        w_name = request.form.get(f'weapon_{i}')
        s_name = request.form.get(f'sonata_{i}')
        
        raw_atk = request.form.get(f'atk_{i}')
        raw_crit = request.form.get(f'crit_rate_{i}')
        
        input_stats = {
            'atk': raw_atk, 'def': request.form.get(f'def_{i}'), 'hp': request.form.get(f'hp_{i}'),
            'crit_rate': raw_crit, 'crit_dmg': request.form.get(f'crit_dmg_{i}'), 'energy': request.form.get(f'energy_{i}')
        }

        if c_name and w_name:
            if not raw_atk and not raw_crit:
                results[i-1] = None
                continue

            final_stats = calculate_total_stats(c_name, w_name, s_name, input_stats)
            
            if final_stats:
                processed_input = {
                    'Total_ATK': fuzzify_value(final_stats['Total_ATK'], 'Total_ATK'),
                    'Total_DEF': fuzzify_value(final_stats['Total_DEF'], 'Total_DEF'),
                    'Total_HP': fuzzify_value(final_stats['Total_HP'], 'Total_HP'),
                    'Total_Crit_Rate': fuzzify_value(final_stats['Total_Crit_Rate'], 'Total_Crit_Rate'),
                    'Total_Crit_DMG': fuzzify_value(final_stats['Total_Crit_DMG'], 'Total_Crit_DMG'),
                    'Total_Energy_Regen': fuzzify_value(final_stats['Total_Energy_Regen'], 'Total_Energy_Regen')
                }
                
                feature_cols = ['Total_ATK', 'Total_DEF', 'Total_HP', 'Total_Crit_Rate', 'Total_Crit_DMG', 'Total_Energy_Regen']
                input_df = pd.DataFrame([processed_input])[feature_cols]
                
                tier = "Unknown"
                if model:
                    try:
                        tier = model.predict(input_df)[0]
                    except Exception:
                        tier = "Error"
                
                results[i-1] = {
                    'Tier': tier, 
                    'Stats': final_stats, 
                    'Char_Name': c_name, 'Weapon_Name': w_name, 'Sonata_Name': s_name
                }
        else:
            results[i-1] = None

    return render_template('hasil.html', results=results)

@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.get_json()
    if not data: return jsonify({'status': 'error', 'message': 'No data'}), 400

    c_name = data.get('char_name')
    w_name = data.get('weapon_name')
    s_name = data.get('sonata_name')
    stats = data.get('stats', {})

    if not c_name or not w_name:
        return jsonify({'status': 'error', 'message': 'Missing fields'}), 400

    final_stats = calculate_total_stats(c_name, w_name, s_name, stats)
    if not final_stats:
         return jsonify({'status': 'error', 'message': 'Calc failed'}), 500

    processed_input = {
        'Total_ATK': fuzzify_value(final_stats['Total_ATK'], 'Total_ATK'),
        'Total_DEF': fuzzify_value(final_stats['Total_DEF'], 'Total_DEF'),
        'Total_HP': fuzzify_value(final_stats['Total_HP'], 'Total_HP'),
        'Total_Crit_Rate': fuzzify_value(final_stats['Total_Crit_Rate'], 'Total_Crit_Rate'),
        'Total_Crit_DMG': fuzzify_value(final_stats['Total_Crit_DMG'], 'Total_Crit_DMG'),
        'Total_Energy_Regen': fuzzify_value(final_stats['Total_Energy_Regen'], 'Total_Energy_Regen')
    }

    feature_cols = ['Total_ATK', 'Total_DEF', 'Total_HP', 'Total_Crit_Rate', 'Total_Crit_DMG', 'Total_Energy_Regen']
    input_df = pd.DataFrame([processed_input])[feature_cols]

    tier = str(model.predict(input_df)[0]) if model else "Model Error"

    return jsonify({
        'status': 'success',
        'character': c_name,
        'prediction_tier': tier,
        'calculated_stats': final_stats
    })

if __name__ == '__main__':
    app.run(debug=True)