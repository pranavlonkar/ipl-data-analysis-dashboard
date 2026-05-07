#!/bin/bash
echo "Setting up IPL Dashboard..."
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo ""
echo "Downloading IPL dataset from Kaggle..."
python scripts/download_data.py
echo ""
echo "Setup complete!"
echo "Run: streamlit run app.py"
