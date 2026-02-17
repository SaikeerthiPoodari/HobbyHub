# HobbyHub - Clean Project Structure

## Overview
This is the reorganized, clean version of the HobbyHub project with a flattened folder structure and a single virtual environment.

## Project Structure
```
hobbyhub_clean/
├── .venv/                    # Single virtual environment (Python 3.14)
├── hobbyhub/                 # Django project configuration
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
├── hubapp/                   # Main Django application
│   ├── migrations/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── ...
├── skillswap/                # Skill swap feature (sub-app)
├── static/                   # CSS, JS, images (light theme applied)
│   ├── css/
│   │   └── style.css         # Professional light theme (white + blue)
│   ├── js/
│   └── img/
├── media/                    # User-uploaded media
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── db.sqlite3                # SQLite database
└── run_server.ps1            # Server launch script

## Theme Changes Applied
- **Color Scheme**: Dark theme → Light theme (white background with blue primary color #1d4ed8)
- **Primary Color**: #1d4ed8 (professional blue)
- **Secondary Color**: #0f172a (dark text)
- **Background**: #f8fafc (light gray)
- **Cards/Forms**: White with subtle borders
- **Font Size**: Reduced for compact layout (base 14px)
- **Components**: Tightened spacing, reduced padding (more professional)

## Getting Started

### 1. Open PowerShell and run:
```powershell
cd C:\Users\aksha\OneDrive\Desktop\hobbyhub_clean
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py runserver 127.0.0.1:8000
```

### 2. Or simply run the script:
```powershell
C:\Users\aksha\OneDrive\Desktop\hobbyhub_clean\run_server.ps1
```

### 3. Access the application:
- **Local**: http://127.0.0.1:8000
- **Register/Login**: Create an account to see the full dashboard
- **Dashboard**: View hobbies, skill swaps, chats, and wallet features

## Notes
- **Old Project**: Original deeply nested version at `C:\Users\aksha\OneDrive\Desktop\hobbyhub_capstone_project\`
- **Virtual Environment**: Single `.venv/` at project root (replaces 4 nested venv folders)
- **Database**: Migrated from original location
- **Static Files**: All CSS/JS/images copied and theme updated

## Requirements Installed
- Django 6.0.2
- djangorestframework 3.14.0
- channels 4.0.0
- channels-redis 4.1.0
- python-dotenv 1.0.0
- openai 1.3.0

*(Pillow excluded due to Python 3.14 compatibility; can be added when Python 3.11 environment is available)*

## Development
- **Edit CSS**: `static/css/style.css`
- **Edit Templates**: `hubapp/templates/`
- **Edit Views**: `hubapp/views.py`
- **Edit Models**: `hubapp/models.py`

Happy coding! 🚀
