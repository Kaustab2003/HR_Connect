# HR Connect Pro+ 🚀

A comprehensive, cloud-based HR & Leave Management System built with Streamlit and Supabase. HR Connect Pro+ simplifies HR operations with powerful features for employee management, leave tracking, attendance, document management, and more.

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Supabase](https://img.shields.io/badge/Supabase-181818?style=flat&logo=supabase&logoColor=white)](https://supabase.com/)

## ✨ Features

### 👥 Employee Management
- Centralized employee database
- Department and role management
- Employee profiles with personal and professional details
- Organizational chart visualization

### 📅 Leave Management
- Intuitive leave request system
- Multiple leave types (sick, vacation, personal, etc.)
- Leave balance tracking
- Manager approval workflow
- Calendar view of team leaves

### 📊 Attendance & Time Tracking
- Punch in/out with geolocation
- Timesheet management
- Overtime calculation
- Attendance reports and analytics

### 📂 Document Management
- Secure document storage
- Expiry tracking with notifications
- Version control
- Role-based access control

### 💰 Payroll Processing
- Automated salary calculations
- Tax and deduction management
- Payslip generation
- Direct deposit setup

### 📊 Reports & Analytics
- Custom report generation
- HR metrics and KPIs
- Export to Excel/PDF
- Data visualization dashboards

### 🔐 Security & Compliance
- Role-based access control
- Audit logging
- Data encryption at rest and in transit
- GDPR/CCPA compliance tools

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Supabase account (for the backend)
- Node.js (for local development)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/hr-connect-pro.git
   cd HR_Connect
   ```

2. **Set up a virtual environment**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Create .env file from example
   cp .env.example .env
   # Or create .env manually and copy from .env.example
   ```
   Update the `.env` file with your configuration:
   - **SUPABASE_URL**: Your Supabase project URL
   - **SUPABASE_KEY**: Your Supabase anon/public key
   - **JWT_SECRET_KEY**: A secret key for JWT tokens
   - Email server settings (optional)
   - Application settings

5. **Set up Supabase database**
   - Go to your Supabase Dashboard
   - Navigate to SQL Editor
   - Run the SQL from `database_schema.sql` file
   - Create a storage bucket named `documents` (optional, for file uploads)

6. **Validate configuration**
   ```bash
   python -m utils.startup_check
   ```

7. **Create admin user** (optional, will be created automatically on first run)
   ```bash
   python -c "from utils.db_init import create_admin_user; create_admin_user()"
   ```

## 🏃 Running the Application

### Development Mode
```bash
streamlit run app.py
```

Access the application at [http://localhost:8501](http://localhost:8501)

### Validate Setup
Before running, validate your configuration:
```bash
python -m utils.startup_check
```

This will check:
- Environment variables are set correctly
- Supabase connection is working
- Database tables exist
- Storage buckets are configured

### Production Deployment
For production deployment, consider using:
- Docker & Docker Compose
- Gunicorn with Nginx
- Kubernetes (for scaling)

## 👥 Default Users

### Admin User
- **Email**: admin@hrconnect.com
- **Password**: Admin@123

### HR User
- **Email**: hr@hrconnect.com
- **Password**: Hr@12345

### Employee User
- **Email**: employee@hrconnect.com
- **Password**: Employee@123

## 📍 Free Geolocation Feature

The application now includes **100% free geolocation** for attendance tracking:

- **IP-based Location**: Automatic location detection (free, no API key)
- **OpenStreetMap**: Free reverse geocoding (address from coordinates)
- **Manual Entry**: Option to enter location manually or GPS coordinates
- **Office Radius**: Optional verification if employee is within office radius

**No paid APIs required!** See `GEOLOCATION_GUIDE.md` for details.

## 📂 Project Structure

```
HR_Connect/
├── .github/              # GitHub workflows and templates
├── assets/               # Static assets (images, CSS, JS)
│   ├── css/              # Custom styles
│   ├── img/              # Images and icons
│   └── js/               # JavaScript files
├── config/               # Configuration files
│   ├── __init__.py
│   ├── settings.py       # Application settings
│   └── logging.conf      # Logging configuration
├── docs/                 # Documentation
│   ├── api/              # API documentation
│   └── user_guide/       # User guides
├── migrations/           # Database migrations
├── pages/                # Streamlit pages
│   ├── 1_Dashboard.py
│   ├── 2_Employees.py
│   ├── 3_Leave.py
│   ├── 4_Attendance.py
│   ├── 5_Documents.py
│   └── 6_Payroll.py
├── scripts/              # Utility scripts
│   ├── backup.py         # Database backup
│   └── setup.py          # Setup scripts
├── tests/                # Test files
│   ├── unit/
│   └── integration/
├── utils/                # Utility modules
│   ├── __init__.py
│   ├── auth.py           # Authentication
│   ├── db.py             # Database operations
│   ├── email.py          # Email utilities
│   └── validators.py     # Data validation
├── .dockerignore
├── .env.example          # Example environment variables
├── .gitignore
├── .pre-commit-config.yaml
├── app.py                # Main application
├── config.py             # Configuration settings
├── docker-compose.yml    # Docker Compose configuration
├── Dockerfile            # Docker configuration
├── LICENSE
├── main.py               # Entry point for WSGI servers
├── MANIFEST.in
├── poetry.lock           # Poetry lock file
├── pyproject.toml        # Project metadata
├── README.md
├── requirements.txt      # Python dependencies
└── setup.py              # Package setup
```

## 🛠 Development

### Code Style
This project uses:
- Black for code formatting
- isort for import sorting
- flake8 for linting
- mypy for type checking

### Pre-commit Hooks
Set up pre-commit hooks:
```bash
pip install pre-commit
pre-commit install
```

### Running Tests
```bash
pytest
```

### Building Documentation
```bash
cd docs
make html
```

## 🌐 Deployment

### Docker
```bash
docker-compose up -d
```

### Kubernetes
```bash
kubectl apply -f k8s/
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guidelines](CONTRIBUTING.md) for details.

## 📧 Support

For support, email support@hrconnect.com or open an issue in the issue tracker.

## 📚 Documentation

- [API Documentation](https://docs.hrconnect.com/api)
- [User Guide](https://docs.hrconnect.com/guide)
- [Developer Guide](https://docs.hrconnect.com/developers)

---

<div align="center">
  Made with ❤️ by the HR Connect Pro+ Team
</div>

## License

This project is licensed under the MIT License.

## Support

For support, please open an issue in the repository or contact the development team.
