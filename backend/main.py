
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
import os

app = Flask(__name__, static_folder='../frontend', static_url_path='')

# Data Loading and Preprocessing
DATA_DIR = '../data'
train_files = [
    'Brock_Team_2024.12_December.xlsx',
    'Brock_Team_2025.01_January.xlsx',
    'Brock_Team_2025.02_February.xlsx',
    'Brock_Team_2025.03_March.xlsx',
    'Brock_Team_2025.04_April.xlsx',
    'Brock_Team_2025.05_May.xlsx',
    'Brock_Team_2025.06_June.xlsx'
]
test_files = ['Brock_Team_2025.07_July.xlsx']

def load_data(files):
    all_data = []
    for file in files:
        file_path = os.path.join(DATA_DIR, file)
        if os.path.exists(file_path):
            all_data.append(pd.read_excel(file_path))
    return pd.concat(all_data, ignore_index=True)

train_df = load_data(train_files)
test_df = load_data(test_files)

# --- Prediction Logic ---
def get_suggestions(current_entry):
    filtered_df = train_df.copy()

    # Filter based on current entry
    for key, value in current_entry.items():
        if value and key in filtered_df.columns:
            filtered_df = filtered_df[filtered_df[key] == value]

    suggestions = {}
    for col in ['Project', 'Task Name', 'Category', 'Duration(h)']:
        if col in filtered_df:
            suggestions[col] = filtered_df[col].value_counts().nlargest(10).index.tolist()
        else:
            suggestions[col] = []
            
    # If no suggestions, return top 10 of all
    for col in ['Project', 'Task Name', 'Category', 'Duration(h)']:
        if not suggestions[col]:
            suggestions[col] = train_df[col].value_counts().nlargest(10).index.tolist()


    return suggestions

# --- API Endpoints ---
@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    suggestions = get_suggestions(data)
    return jsonify(suggestions)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    app.run(debug=True)
