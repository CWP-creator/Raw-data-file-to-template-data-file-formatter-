from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import google.generativeai as genai
import os
import tempfile
import json
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# In-memory storage for sessions and undo/redo history
SESSION_STORE = {}

# Configure Gemini API key from environment variable
# Get your API key from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'your-gemini-api-key-here')
if GEMINI_API_KEY == 'your-gemini-api-key-here':
    raise ValueError("Please set your GEMINI_API_KEY environment variable or update the placeholder")
genai.configure(api_key=GEMINI_API_KEY)

ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')

def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    try:
        if 'raw_file' not in request.files or 'template_file' not in request.files:
            return jsonify({'error': 'Both raw and template files are required'}), 400
        
        raw_file = request.files['raw_file']
        template_file = request.files['template_file']
        
        if raw_file.filename == '' or template_file.filename == '':
            return jsonify({'error': 'No files selected'}), 400
        
        if not (allowed_file(raw_file.filename) and allowed_file(template_file.filename)):
            return jsonify({'error': 'Only CSV, XLS, and XLSX files are allowed'}), 400
        
        # Read files (CSV or Excel)
        raw_filename = raw_file.filename.lower()
        template_filename = template_file.filename.lower()
        
        if raw_filename.endswith('.csv'):
            raw_df = pd.read_csv(raw_file)
        elif raw_filename.endswith(('.xlsx', '.xls')):
            raw_df = pd.read_excel(raw_file)
        else:
            return jsonify({'error': 'Unsupported file format for raw file'}), 400
            
        if template_filename.endswith('.csv'):
            template_df = pd.read_csv(template_file)
        elif template_filename.endswith(('.xlsx', '.xls')):
            template_df = pd.read_excel(template_file)
        else:
            return jsonify({'error': 'Unsupported file format for template file'}), 400
        
        # Get column names
        template_cols = list(template_df.columns)
        raw_cols = list(raw_df.columns)
        
        # Create prompt for OpenAI
        prompt = f"""
        I have two lists of column names.
        Template columns: {template_cols}
        Raw columns: {raw_cols}

        Please give me a Python dictionary that maps template columns to the best matching raw columns.
        If a template column does not exist in raw, map it to None.
        Respond ONLY with the Python dictionary.
        """
        
        # Call Gemini API
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        mapping_text = response.text
        
        # Clean and parse the mapping
        import re
        # Extract dictionary from response (in case there's extra text)
        dict_match = re.search(r'\{.*\}', mapping_text, re.DOTALL)
        if dict_match:
            mapping_text = dict_match.group()
        
        # Parse the mapping
        try:
            column_mapping = eval(mapping_text)
        except:
            # If eval fails, try to create a simple mapping
            column_mapping = {}
            for temp_col in template_cols:
                # Simple fuzzy matching
                best_match = None
                best_score = 0
                for raw_col in raw_cols:
                    # Simple similarity check
                    if temp_col.lower() in raw_col.lower() or raw_col.lower() in temp_col.lower():
                        score = len(set(temp_col.lower().split()) & set(raw_col.lower().split()))
                        if score > best_score:
                            best_score = score
                            best_match = raw_col
                column_mapping[temp_col] = best_match
        
        # Create formatted DataFrame
        formatted = pd.DataFrame()
        for temp_col in template_cols:
            raw_col = column_mapping.get(temp_col)
            if raw_col and raw_col in raw_df.columns:
                formatted[temp_col] = raw_df[raw_col]
            else:
                formatted[temp_col] = ""
        
        # Save to temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.csv')
        formatted.to_csv(temp_file.name, index=False)
        
        # Convert DataFrames to dictionaries, handling NaN values
        def clean_dataframe_for_json(df):
            return df.fillna('').to_dict('records')
        
        # Create session for undo/redo functionality
        session_id = str(uuid.uuid4())
        formatted_data = clean_dataframe_for_json(formatted)
        
        # Initialize session with history
        SESSION_STORE[session_id] = {
            'formatted_data': formatted_data,
            'raw_data': clean_dataframe_for_json(raw_df),
            'template_columns': template_cols,
            'raw_columns': raw_cols,
            'mapped_columns': column_mapping,
            'history': [formatted_data],  # Start with initial state
            'history_index': 0,
            'temp_file': temp_file.name
        }
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'mapping': mapping_text,
            'download_url': f'/download/{os.path.basename(temp_file.name)}',
            'template_columns': template_cols,
            'raw_columns': raw_cols,
            'mapped_columns': column_mapping,
            'formatted_data': formatted_data,
            'raw_data': clean_dataframe_for_json(raw_df)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/update_cell', methods=['POST'])
def update_cell():
    """Update a cell value and save to history for undo/redo"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        row = int(data.get('row'))
        col = data.get('col')
        value = data.get('value')
        
        if not session_id or session_id not in SESSION_STORE:
            return jsonify({'error': 'Invalid session'}), 400
        
        session = SESSION_STORE[session_id]
        
        # Update the cell
        if row < len(session['formatted_data']) and col in session['formatted_data'][row]:
            session['formatted_data'][row][col] = value
            
            # Save to history (only if different from current state)
            current_state = session['formatted_data'].copy()
            if current_state != session['history'][session['history_index']]:
                # Remove any future history if we're not at the end
                session['history'] = session['history'][:session['history_index'] + 1]
                session['history'].append([row.copy() for row in current_state])
                session['history_index'] += 1
                
                # Limit history to 50 states to prevent memory issues
                if len(session['history']) > 50:
                    session['history'] = session['history'][-50:]
                    session['history_index'] = len(session['history']) - 1
            
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Invalid row or column'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/undo', methods=['POST'])
def undo():
    """Undo the last change"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id or session_id not in SESSION_STORE:
            return jsonify({'error': 'Invalid session'}), 400
        
        session = SESSION_STORE[session_id]
        
        if session['history_index'] > 0:
            session['history_index'] -= 1
            session['formatted_data'] = [row.copy() for row in session['history'][session['history_index']]]
            return jsonify({
                'success': True,
                'data': session['formatted_data'],
                'can_undo': session['history_index'] > 0,
                'can_redo': session['history_index'] < len(session['history']) - 1
            })
        else:
            return jsonify({'error': 'Nothing to undo'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/redo', methods=['POST'])
def redo():
    """Redo the last undone change"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id or session_id not in SESSION_STORE:
            return jsonify({'error': 'Invalid session'}), 400
        
        session = SESSION_STORE[session_id]
        
        if session['history_index'] < len(session['history']) - 1:
            session['history_index'] += 1
            session['formatted_data'] = [row.copy() for row in session['history'][session['history_index']]]
            return jsonify({
                'success': True,
                'data': session['formatted_data'],
                'can_undo': session['history_index'] > 0,
                'can_redo': session['history_index'] < len(session['history']) - 1
            })
        else:
            return jsonify({'error': 'Nothing to redo'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_history_status', methods=['POST'])
def get_history_status():
    """Get the current undo/redo status"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id or session_id not in SESSION_STORE:
            return jsonify({'error': 'Invalid session'}), 400
        
        session = SESSION_STORE[session_id]
        
        return jsonify({
            'success': True,
            'can_undo': session['history_index'] > 0,
            'can_redo': session['history_index'] < len(session['history']) - 1,
            'history_length': len(session['history']),
            'current_index': session['history_index']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    try:
        # In a real application, you'd want to store these files in a proper directory
        # and implement proper cleanup
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        if os.path.exists(temp_path):
            return send_file(temp_path, as_attachment=True, download_name='formatted_output.csv')
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
