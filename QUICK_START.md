# Quick Start Guide - HR Connect Pro+

Get up and running in 5 minutes!

## Prerequisites
- Python 3.8+
- Supabase account (free)

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Set Up Supabase

1. Create a Supabase project at https://supabase.com
2. Get your `SUPABASE_URL` and `SUPABASE_KEY` from Project Settings > API
3. Run the SQL from `database_schema.sql` in Supabase SQL Editor

## Step 3: Configure Environment

Create `.env` file:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
JWT_SECRET_KEY=your-secret-key-here
```

## Step 4: Run Application

```bash
streamlit run app.py
```

## Step 5: Login

- **Email**: admin@hrconnect.com
- **Password**: Admin@123

## 🎉 You're Ready!

### Key Features Available:
- ✅ Employee Management
- ✅ Leave Management
- ✅ Attendance Tracking (with free geolocation!)
- ✅ Payroll Management
- ✅ Document Management

### Free Geolocation:
- Automatic IP-based location detection
- Manual GPS coordinates entry
- Office radius verification (optional)
- **No API keys required!**

## Next Steps

1. Change admin password
2. Add employees
3. Configure office location (optional)
4. Set up email notifications (optional)

For detailed setup, see `SETUP_GUIDE.md`

