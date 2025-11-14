@echo off
echo Installing required Python packages...
pip install -r requirements.txt

echo Setting up the database...
python -c "from utils.db_init import create_tables, create_admin_user; create_tables(); create_admin_user()"

echo Setup complete! You can now start the application with: streamlit run app.py
pause
