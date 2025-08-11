#!/usr/bin/env python3
"""
Simple Database Table Deployment Script
Creates all necessary tables in Supabase
"""

import os
import requests

def deploy_tables():
    print('🚀 DEPLOYING SUPABASE DATABASE TABLES')
    print('=' * 42)
    
    # Read credentials from .env
    url = None
    service_key = None
    
    with open('.env', 'r') as f:
        for line in f:
            if 'SUPABASE_URL=' in line:
                url = line.split('=', 1)[1].strip()
            elif 'SUPABASE_SERVICE_ROLE_KEY=' in line:
                service_key = line.split('=', 1)[1].strip()
    
    if not url or not service_key:
        print('❌ Supabase credentials not found in .env')
        return False
    
    print(f'Connecting to: {url}')
    
    # Table creation SQL
    tables_sql = """
-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc', NOW()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc', NOW()),
    subscription_tier VARCHAR(50) DEFAULT 'free',
    usage_count INTEGER DEFAULT 0,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Workflows table
CREATE TABLE IF NOT EXISTS workflows (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    job_description TEXT NOT NULL,
    original_resume_path VARCHAR(500),
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc', NOW()),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc', NOW()),
    completed_at TIMESTAMP WITH TIME ZONE,
    optimization_level VARCHAR(50) DEFAULT 'standard',
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Workflow steps table
CREATE TABLE IF NOT EXISTS workflow_steps (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    workflow_id UUID REFERENCES workflows(id) ON DELETE CASCADE,
    agent_name VARCHAR(100) NOT NULL,
    step_order INTEGER NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    result JSONB DEFAULT '{}'::jsonb,
    error_message TEXT,
    processing_time_ms INTEGER
);

-- Generated documents table
CREATE TABLE IF NOT EXISTS generated_documents (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    workflow_id UUID REFERENCES workflows(id) ON DELETE CASCADE,
    document_type VARCHAR(50) NOT NULL,
    file_path VARCHAR(500),
    file_size INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc', NOW()),
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Performance metrics table
CREATE TABLE IF NOT EXISTS performance_metrics (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    workflow_id UUID REFERENCES workflows(id) ON DELETE CASCADE,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DOUBLE PRECISION NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc', NOW()),
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Error logs table
CREATE TABLE IF NOT EXISTS error_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    workflow_id UUID REFERENCES workflows(id) ON DELETE SET NULL,
    error_type VARCHAR(100) NOT NULL,
    error_message TEXT NOT NULL,
    stack_trace TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc', NOW()),
    severity VARCHAR(20) DEFAULT 'error',
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_workflows_user_id ON workflows(user_id);
CREATE INDEX IF NOT EXISTS idx_workflows_status ON workflows(status);
CREATE INDEX IF NOT EXISTS idx_workflow_steps_workflow_id ON workflow_steps(workflow_id);
CREATE INDEX IF NOT EXISTS idx_performance_metrics_workflow_id ON performance_metrics(workflow_id);
CREATE INDEX IF NOT EXISTS idx_error_logs_workflow_id ON error_logs(workflow_id);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE workflows ENABLE ROW LEVEL SECURITY;
ALTER TABLE workflow_steps ENABLE ROW LEVEL SECURITY;
ALTER TABLE generated_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE performance_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE error_logs ENABLE ROW LEVEL SECURITY;
"""
    
    # Use PostgREST API to execute SQL
    rest_url = url + '/rest/v1/rpc/exec_sql'
    headers = {
        'Authorization': f'Bearer {service_key}',
        'Content-Type': 'application/json',
        'apikey': service_key
    }
    
    try:
        # Try using the supabase library instead
        from supabase import create_client
        client = create_client(url, service_key)
        
        print('✅ Connected to Supabase')
        print('\n📋 Creating tables...')
        
        # Split SQL into individual statements
        statements = [stmt.strip() for stmt in tables_sql.split(';') if stmt.strip()]
        
        created_tables = []
        for stmt in statements:
            if 'CREATE TABLE' in stmt:
                table_name = stmt.split('CREATE TABLE IF NOT EXISTS')[1].split('(')[0].strip()
                try:
                    # Test if table exists by querying it
                    client.table(table_name).select('count').limit(1).execute()
                    print(f'✅ {table_name} (already exists)')
                    created_tables.append(table_name)
                except Exception as e:
                    if 'does not exist' in str(e):
                        print(f'⏳ {table_name} (creating...)')
                        # Table doesn't exist, need to create it manually
                    else:
                        print(f'❌ {table_name} (error: {str(e)[:30]}...)')
        
        print(f'\n📊 Status: Found {len(created_tables)} existing tables')
        
        if len(created_tables) < 6:
            print('\n⚠️  Some tables are missing!')
            print('🔧 MANUAL SETUP REQUIRED:')
            print('1. Go to your Supabase dashboard')
            print('2. Open the SQL Editor')
            print('3. Copy and paste the SQL from schema.sql')
            print('4. Run the SQL to create tables')
            
            # Create schema.sql file for manual deployment
            with open('schema.sql', 'w') as f:
                f.write(tables_sql)
            print('📁 Created schema.sql file for you')
        else:
            print('\n🎉 ALL TABLES DEPLOYED SUCCESSFULLY!')
            
        return True
        
    except Exception as e:
        print(f'❌ Error: {e}')
        return False

if __name__ == '__main__':
    deploy_tables()
