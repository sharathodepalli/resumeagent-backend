-- SmartResume Agent System Database Schema
-- Supabase PostgreSQL Tables

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- User profiles table
CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    subscription_tier VARCHAR(50) DEFAULT 'free' CHECK (subscription_tier IN ('free', 'premium', 'enterprise')),
    usage_count INTEGER DEFAULT 0,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Workflow records table
CREATE TABLE workflow_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES user_profiles(id) ON DELETE SET NULL,
    workflow_id VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'in_progress', 'completed', 'failed')),
    job_title VARCHAR(255),
    company_name VARCHAR(255),
    resume_filename VARCHAR(255),
    job_description_hash VARCHAR(64),
    resume_text_hash VARCHAR(64),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time FLOAT,
    error_message TEXT,
    
    -- JSON columns for results
    parsed_resume JSONB,
    job_analysis JSONB,
    skill_analysis JSONB,
    optimized_content JSONB,
    quality_assessment JSONB,
    overall_score FLOAT
);

-- Generated documents table
CREATE TABLE generated_documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workflow_id VARCHAR(255) NOT NULL,
    document_type VARCHAR(50) NOT NULL CHECK (document_type IN ('resume', 'cover_letter', 'linkedin_message')),
    content TEXT NOT NULL,
    filename VARCHAR(255),
    file_path VARCHAR(500),
    personalization_score FLOAT,
    keywords_included JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    FOREIGN KEY (workflow_id) REFERENCES workflow_records(workflow_id) ON DELETE CASCADE
);

-- Performance metrics table
CREATE TABLE performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    metric_name VARCHAR(255) NOT NULL,
    metric_value FLOAT NOT NULL,
    context VARCHAR(500),
    workflow_id VARCHAR(255),
    agent_name VARCHAR(100),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    FOREIGN KEY (workflow_id) REFERENCES workflow_records(workflow_id) ON DELETE SET NULL
);

-- Error logs table
CREATE TABLE error_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workflow_id VARCHAR(255),
    agent_name VARCHAR(100),
    error_type VARCHAR(255) NOT NULL,
    error_message TEXT NOT NULL,
    error_severity VARCHAR(50) NOT NULL CHECK (error_severity IN ('low', 'medium', 'high', 'critical')),
    stack_trace TEXT,
    input_data_hash VARCHAR(64),
    recovery_strategy VARCHAR(255),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    FOREIGN KEY (workflow_id) REFERENCES workflow_records(workflow_id) ON DELETE SET NULL
);

-- Cache entries table
CREATE TABLE cache_entries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cache_key VARCHAR(255) UNIQUE NOT NULL,
    cache_value JSONB NOT NULL,
    ttl INTEGER NOT NULL DEFAULT 3600,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    accessed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    access_count INTEGER DEFAULT 0
);

-- Indexes for better performance
CREATE INDEX idx_workflow_records_user_id ON workflow_records(user_id);
CREATE INDEX idx_workflow_records_status ON workflow_records(status);
CREATE INDEX idx_workflow_records_created_at ON workflow_records(created_at);
CREATE INDEX idx_workflow_records_workflow_id ON workflow_records(workflow_id);

CREATE INDEX idx_generated_documents_workflow_id ON generated_documents(workflow_id);
CREATE INDEX idx_generated_documents_type ON generated_documents(document_type);

CREATE INDEX idx_performance_metrics_timestamp ON performance_metrics(timestamp);
CREATE INDEX idx_performance_metrics_metric_name ON performance_metrics(metric_name);
CREATE INDEX idx_performance_metrics_workflow_id ON performance_metrics(workflow_id);

CREATE INDEX idx_error_logs_timestamp ON error_logs(timestamp);
CREATE INDEX idx_error_logs_severity ON error_logs(error_severity);
CREATE INDEX idx_error_logs_workflow_id ON error_logs(workflow_id);

CREATE INDEX idx_cache_entries_key ON cache_entries(cache_key);
CREATE INDEX idx_cache_entries_created_at ON cache_entries(created_at);

-- Functions for automatic timestamp updates
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for automatic timestamp updates
CREATE TRIGGER update_user_profiles_updated_at 
    BEFORE UPDATE ON user_profiles 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_workflow_records_updated_at 
    BEFORE UPDATE ON workflow_records 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to clean up expired cache entries
CREATE OR REPLACE FUNCTION cleanup_expired_cache()
RETURNS void AS $$
BEGIN
    DELETE FROM cache_entries 
    WHERE created_at + INTERVAL '1 second' * ttl < NOW();
END;
$$ LANGUAGE plpgsql;

-- Row Level Security (RLS) policies
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE workflow_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE generated_documents ENABLE ROW LEVEL SECURITY;

-- Policy for users to see their own data
CREATE POLICY "Users can view own profile" ON user_profiles
    FOR SELECT USING (auth.uid() = id::text);

CREATE POLICY "Users can update own profile" ON user_profiles
    FOR UPDATE USING (auth.uid() = id::text);

CREATE POLICY "Users can view own workflows" ON workflow_records
    FOR SELECT USING (auth.uid() = user_id::text);

CREATE POLICY "Users can view own documents" ON generated_documents
    FOR SELECT USING (
        workflow_id IN (
            SELECT workflow_id FROM workflow_records 
            WHERE user_id::text = auth.uid()
        )
    );

-- Service role can access all data
CREATE POLICY "Service role full access - user_profiles" ON user_profiles
    FOR ALL USING (auth.role() = 'service_role');

CREATE POLICY "Service role full access - workflow_records" ON workflow_records
    FOR ALL USING (auth.role() = 'service_role');

CREATE POLICY "Service role full access - generated_documents" ON generated_documents
    FOR ALL USING (auth.role() = 'service_role');

-- Grant permissions
GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;
GRANT SELECT, INSERT, UPDATE ON user_profiles TO authenticated;
GRANT SELECT, INSERT, UPDATE ON workflow_records TO authenticated;
GRANT SELECT ON generated_documents TO authenticated;
