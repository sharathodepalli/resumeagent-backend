"""
Supabase Database Configuration and Setup
"""
import os
from supabase import create_client, Client
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class SupabaseConfig:
    """Supabase configuration and client management"""
    
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_ANON_KEY")
        self.service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        self._client: Optional[Client] = None
        self._admin_client: Optional[Client] = None
    
    @property
    def client(self) -> Client:
        """Get Supabase client with anon key"""
        if not self._client:
            if not self.url or not self.key:
                raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set")
            self._client = create_client(self.url, self.key)
        return self._client
    
    @property
    def admin_client(self) -> Client:
        """Get Supabase client with service role key for admin operations"""
        if not self._admin_client:
            if not self.url or not self.service_key:
                raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set")
            self._admin_client = create_client(self.url, self.service_key)
        return self._admin_client


# Global instance
supabase_config = SupabaseConfig()


def get_supabase_client() -> Client:
    """Get the Supabase client instance"""
    return supabase_config.client


def get_admin_client() -> Client:
    """Get the Supabase admin client instance"""
    return supabase_config.admin_client
