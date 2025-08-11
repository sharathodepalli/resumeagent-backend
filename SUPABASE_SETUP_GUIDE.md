# 🚀 SmartResume Agent - Supabase Setup Guide

## 📋 Current Status

✅ **System Status**: All components ready for deployment
✅ **Configuration**: Working with environment variables
✅ **Database Integration**: Complete with 6-table schema
✅ **Dependencies**: All packages installed (supabase, asyncpg)
✅ **Core System**: All components loaded successfully

⏳ **Next Step**: Create and configure your Supabase project

## 🔧 Step-by-Step Supabase Setup

### Step 1: Create Supabase Project

1. **Go to Supabase Dashboard**

   ```
   https://supabase.com/dashboard
   ```

2. **Create New Project**

   - Click "New Project"
   - Choose your organization or create one
   - Set project name: `smartresume-agent`
   - Choose a strong database password
   - Select a region close to you
   - Click "Create new project"

3. **Wait for Project Creation**
   - This usually takes 2-3 minutes
   - You'll see a progress indicator

### Step 2: Get Project Credentials

1. **Navigate to Settings**

   - In your project dashboard, click "Settings" (gear icon)
   - Click "API" in the left sidebar

2. **Copy Your Credentials**
   You'll see these important values:
   - **Project URL**: `https://your-project-id.supabase.co`
   - **Anon key**: `eyJhbGciOiJIUzI1NiIsI...` (public key)
   - **Service Role key**: `eyJhbGciOiJIUzI1NiIsI...` (secret key)

### Step 3: Update Environment Variables

1. **Open your .env file**

   ```bash
   cd /Users/sharathchandra/Documents/2025_p-G/SmartResume-Agents/ResumeAgent
   open .env
   ```

2. **Replace the placeholder values**
   ```env
   # Replace these lines in your .env file:
   SUPABASE_URL=https://your-actual-project-id.supabase.co
   SUPABASE_ANON_KEY=your-actual-anon-key-here
   SUPABASE_SERVICE_ROLE_KEY=your-actual-service-role-key-here
   ```

### Step 4: Deploy Database Schema

1. **Run the database deployment script**

   ```bash
   cd /Users/sharathchandra/Documents/2025_p-G/SmartResume-Agents/ResumeAgent
   python database_deploy.py
   ```

   This will:

   - ✅ Create all 6 database tables
   - ✅ Set up Row Level Security policies
   - ✅ Create indexes for performance
   - ✅ Verify the deployment

### Step 5: Test Your Setup

1. **Run the test script**

   ```bash
   python test_database_integration.py
   ```

   This will:

   - ✅ Test database connection
   - ✅ Test basic CRUD operations
   - ✅ Verify all tables are working
   - ✅ Test user management

## 🗄️ Database Schema Overview

Your Supabase project will have these tables:

### Core Tables

- **users**: User profiles and authentication
- **workflows**: Resume optimization workflows
- **workflow_steps**: Individual processing steps
- **generated_documents**: Output documents and metadata

### Analytics & Performance

- **performance_metrics**: System performance tracking
- **error_logs**: Error tracking and debugging

## 🔐 Security Features

- **Row Level Security (RLS)**: Enabled on all tables
- **User Isolation**: Users can only access their own data
- **API Key Management**: Separate keys for different access levels
- **Audit Trail**: All operations are logged

## 🚀 Production Deployment

Once setup is complete, you can run the production server:

```bash
# Start the FastAPI server with database integration
python production_main.py

# Or use uvicorn directly
uvicorn src.production_main:app --host 0.0.0.0 --port 8000 --reload
```

## 📊 Available Endpoints

After setup, your API will include:

### Core Endpoints

- `POST /api/optimize-resume` - Optimize resume for job description
- `GET /api/workflows/{workflow_id}` - Get workflow status
- `GET /api/user/workflows` - Get user's workflows

### Analytics

- `GET /api/analytics/performance` - Performance metrics
- `GET /api/health` - System health check

### User Management

- `POST /api/users` - Create user profile
- `GET /api/users/me` - Get current user info

## 🛠️ Troubleshooting

### Common Issues

1. **Connection Error**

   ```
   ValueError: SUPABASE_URL and SUPABASE_ANON_KEY must be set
   ```

   **Solution**: Check your .env file has the correct Supabase credentials

2. **Permission Denied**

   ```
   permission denied for table users
   ```

   **Solution**: Run `python database_deploy.py` to set up RLS policies

3. **Import Errors**
   ```
   ModuleNotFoundError: No module named 'supabase'
   ```
   **Solution**: Run `pip install supabase asyncpg`

### Get Help

If you encounter issues:

1. Check the error logs in your terminal
2. Verify your .env file has correct values
3. Ensure your Supabase project is active
4. Run the test script to diagnose issues

## 🎉 Next Steps

After successful setup:

1. **Test the system**: Try optimizing a resume
2. **Explore the API**: Use the interactive docs at `http://localhost:8000/docs`
3. **Monitor analytics**: Check the performance metrics
4. **Scale up**: Consider upgrading your Supabase plan for production use

---

**Need help?** All components are ready - just follow these steps to connect to your Supabase project!
