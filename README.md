# AI CSV Column Mapper - Web Interface

A beautiful web interface for the AI-powered CSV column mapping tool that automatically maps columns between raw data and template files using OpenAI's GPT.

## Features

- 🎨 **Modern Web Interface**: Beautiful, responsive design with drag-and-drop file upload
- 🤖 **AI-Powered Mapping**: Uses OpenAI GPT to intelligently map columns between CSV files
- 📁 **File Upload**: Easy file selection with drag-and-drop support
- 📊 **Real-time Processing**: Live feedback during AI processing
- 💾 **Download Results**: Direct download of formatted CSV files
- 🔍 **Mapping Preview**: View the AI-generated column mapping before download

## How It Works

1. **Upload Files**: Select your raw CSV file and template CSV file
2. **AI Analysis**: The system uses OpenAI GPT to analyze column names and create intelligent mappings
3. **Review Mapping**: See exactly how columns are mapped before processing
4. **Download**: Get your formatted CSV file with columns mapped according to the template

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Update the OpenAI API key in `app.py` (line 12):
```python
openai.api_key = "your-openai-api-key-here"
```

3. Run the Flask application:
```bash
python app.py
```

4. Open your browser and go to: `http://localhost:5000`

## Usage

1. **Upload Raw CSV**: Your source data file
2. **Upload Template CSV**: Your target format file
3. **Click "Process with AI"**: The system will analyze and map columns
4. **Review the mapping**: See how columns are mapped
5. **Download**: Get your formatted CSV file

## File Structure

```
├── app.py                 # Flask backend application
├── templates/
│   └── index.html        # Frontend web interface
├── requirements.txt      # Python dependencies
├── formatusgpt.py       # Original Python script
└── README.md            # This file
```

## API Endpoints

- `GET /` - Main web interface
- `POST /upload` - Process CSV files and generate mapping
- `GET /download/<filename>` - Download formatted CSV file

## Requirements

- Python 3.7+
- OpenAI API key
- Flask, pandas, openai libraries

## Security Note

⚠️ **Important**: The OpenAI API key is currently hardcoded in the application. For production use, please:
- Use environment variables for API keys
- Implement proper authentication
- Add rate limiting and file size restrictions
- Use HTTPS for secure file uploads

