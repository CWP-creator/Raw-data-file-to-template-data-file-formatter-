# Data File Formatter - Web Interface

A beautiful web interface for the AI-powered data file formatting tool that automatically maps columns between raw data and template files using Google's Gemini AI.

## Features

- 🎨 **Modern Web Interface**: Beautiful, responsive design with drag-and-drop file upload
- 🤖 **AI-Powered Mapping**: Uses Google Gemini AI to intelligently map columns between files
- 📁 **Multi-Format Support**: Supports CSV, XLS, and XLSX files
- 📊 **Interactive Editing**: Edit data directly in the web interface
- ↩️ **Undo/Redo**: Full undo/redo functionality for all edits
- 💾 **Download Results**: Direct download of formatted CSV files
- 🔍 **Mapping Preview**: View the AI-generated column mapping before processing
- 🔒 **Secure**: API keys stored in environment variables

## How It Works

1. **Upload Files**: Select your raw data file and template file (CSV/Excel)
2. **AI Analysis**: The system uses Google Gemini AI to analyze column names and create intelligent mappings
3. **Interactive Editing**: Edit data directly in the web interface with undo/redo support
4. **Download**: Get your formatted CSV file with columns mapped according to the template

## Installation

1. Install Python dependencies:
```bash
pip install flask pandas google-generativeai openpyxl
```

2. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Add your API key to the `.env` file:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

3. Run the Flask application:
```bash
python app.py
```

4. Open your browser and go to: `http://localhost:5000`

## Usage

1. **Upload Files**: Select your raw data file and template file (CSV/Excel)
2. **AI Processing**: The system analyzes and maps columns automatically
3. **Interactive Editing**: Edit data directly with undo/redo support
4. **Download Results**: Get your formatted CSV file

## File Structure

```
├── app.py                 # Flask backend application
├── templates/
│   └── index.html        # Frontend web interface
├── .env.example          # Environment variables template
├── .gitignore           # Git ignore rules for security
└── README.md            # This file
```

## API Endpoints

- `GET /` - Main web interface
- `POST /upload` - Process files and generate mapping
- `POST /update_cell` - Update individual cell values
- `POST /undo` - Undo last change
- `POST /redo` - Redo last undone change
- `POST /get_history_status` - Get undo/redo status
- `GET /download/<filename>` - Download formatted CSV file

## Requirements

- Python 3.7+
- Google Gemini API key
- Flask, pandas, google-generativeai, openpyxl libraries

## Security Features

✅ **Secure Configuration**:
- API keys stored in environment variables only
- `.gitignore` prevents accidental key commits
- Placeholder values in code for GitHub safety
- File size limits (16MB max)
- Secure filename handling

