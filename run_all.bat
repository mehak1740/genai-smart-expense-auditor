@echo off
echo ==========================================
echo   Smart Expense Auditor - System Launcher
echo ==========================================
echo.
echo [1/2] Starting API Backend (Port 8001)...
start /b python app/api_server.py
echo [2/2] Starting Streamlit Dashboard (Port 8501)...
timeout /t 3 >nul
start /b streamlit run app/streamlit_app.py
echo.
echo ==========================================
echo   System is ONLINE! 
echo   - Backend: http://localhost:8001
echo   - Frontend: http://localhost:8501
echo ==========================================
echo.
pause
