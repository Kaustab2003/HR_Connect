# HR Connect Pro+ - Setup Guide

This guide will help you set up and run the HR Connect Pro+ application.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Supabase account (free tier is sufficient)
- Git (optional, for cloning the repository)

## Step 1: Clone/Download the Repository

If you have the repository URL:
```bash
git clone <repository-url>
cd HR_Connect
```

Or download and extract the project files to a directory.

## Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Set Up Supabase

1. **Create a Supabase Project**
   - Go to [https://supabase.com](https://supabase.com)
   - Sign up or log in
   - Create a new project
   - Wait for the project to be provisioned

2. **Get Your Supabase Credentials**
   - Go to Project Settings > API
   - Copy your `Project URL` (SUPABASE_URL)
   - Copy your `anon public` key (SUPABASE_KEY)

3. **Create Database Tables**
   - Go to SQL Editor in Supabase Dashboard
   - Open the `database_schema.sql` file from this project
   - Copy and paste the SQL into the SQL Editor
   - Click "Run" to execute the SQL
   - Verify that all tables are created (employees, leave_requests, attendance, documents, expenses)

4. **Create Storage Bucket** (Optional, for document uploads)
   - Go to Storage in Supabase Dashboard
   - Click "New bucket"
   - Name: `documents`
   - Make it private (not public)
   - Click "Create bucket"

## Step 5: Configure Environment Variables

1. **Create .env file**
   - Copy `.env.example` to `.env` (or create a new `.env` file)
   - Open `.env` in a text editor

2. **Update Required Variables**
   ```env
   SUPABASE_URL=your_supabase_project_url
   SUPABASE_KEY=your_supabase_anon_key
   JWT_SECRET_KEY=your-secret-key-here-change-this-in-production
   ```

3. **Optional Configuration**
   - Update email settings if you want email notifications
   - Update admin credentials (default: admin@hrconnect.com / Admin@123)
   - **Office Location** (for attendance radius verification):
     ```env
     OFFICE_LATITUDE=28.6139
     OFFICE_LONGITUDE=77.2090
     ATTENDANCE_RADIUS_KM=1.0
     ENABLE_LOCATION_VERIFICATION=false
     ```
     - Get coordinates from https://www.latlong.net/
     - Set `ENABLE_LOCATION_VERIFICATION=true` to enforce radius
   - Adjust other settings as needed

## Step 6: Validate Configuration

Run the startup validation script:
```bash
python -m utils.startup_check
```

This will check:
- Environment variables are set
- Supabase connection works
- Database tables exist
- Storage bucket exists (if configured)

## Step 7: Create Admin User

The admin user will be created automatically when you first run the application, or you can create it manually:

```bash
python -c "from utils.db_init import create_admin_user; create_admin_user()"
```

## Step 8: Run the Application

```bash
streamlit run app.py
```

The application will be available at [http://localhost:8501](http://localhost:8501)

## Step 9: Login

Use the default admin credentials:
- **Email**: admin@hrconnect.com
- **Password**: Admin@123

**⚠️ Important**: Change the admin password after first login!

## Troubleshooting

### Issue: "Missing Supabase URL or Key"
**Solution**: Make sure your `.env` file exists and contains `SUPABASE_URL` and `SUPABASE_KEY`

### Issue: "Table does not exist"
**Solution**: Run the SQL from `database_schema.sql` in Supabase SQL Editor

### Issue: "Connection error"
**Solution**: 
- Verify your Supabase URL and key are correct
- Check your internet connection
- Verify your Supabase project is active

### Issue: "Login fails"
**Solution**:
- Make sure the admin user exists in the employees table
- Check that the email and password match
- Verify the user status is 'active'

### Issue: "Import errors"
**Solution**:
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Verify you're using Python 3.8 or higher
- Check that you're in the virtual environment

## Next Steps

1. **Change Default Passwords**: Update admin, HR, and employee default passwords
2. **Configure Email**: Set up SMTP settings for email notifications
3. **Configure Office Location**: Set office coordinates for attendance radius verification (optional)
4. **Add Employees**: Use the Employee Management page to add employees
5. **Configure Settings**: Adjust leave policies, attendance settings, etc.
6. **Set Up Storage**: Create storage buckets for document uploads
7. **Test Location**: Test the free geolocation feature in the Attendance page

## Free Geolocation Feature

The application includes **100% free geolocation** for attendance tracking:

- **No API Keys Required**: Uses free IP-based location and OpenStreetMap
- **Automatic Detection**: Location is detected automatically
- **Manual Entry**: Option to enter location manually or GPS coordinates
- **Office Radius**: Optional verification if employee is within office radius

See `GEOLOCATION_GUIDE.md` for detailed information.

## Production Deployment

For production deployment:

1. **Update Environment Variables**:
   - Use strong, unique JWT_SECRET_KEY
   - Set DEBUG=False
   - Configure proper SMTP settings
   - Use production Supabase project

2. **Security**:
   - Enable Row Level Security (RLS) in Supabase
   - Set up proper CORS policies
   - Use environment variables for all secrets
   - Enable SSL/TLS

3. **Deployment Options**:
   - Streamlit Cloud
   - Docker container
   - VPS with Nginx reverse proxy
   - Cloud platforms (AWS, GCP, Azure)

## Support

For issues or questions:
- Check the README.md for general information
- Review FIXES_SUMMARY.md for known issues and solutions
- Check the project documentation
- Open an issue in the repository

## Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Streamlit Documentation](https://docs.streamlit.io)
- [Python Documentation](https://docs.python.org)

