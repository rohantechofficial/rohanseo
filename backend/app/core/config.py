from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    database_url: str = "sqlite:///./rohan_seo.db"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "dev-secret-change-me"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    frontend_url: str = "http://localhost:5173"
    backlink_provider: str = ""
    backlink_api_key: str = ""
    majestic_api_key: str = ""
    ahrefs_api_key: str = ""
    moz_access_id: str = ""
    moz_secret_key: str = ""
    serpapi_api_key: str = ""
    valueserp_api_key: str = ""
    pagespeed_api_key: str = ""
    crawl_max_depth: int = 2
    crawl_max_pages: int = 50
    crawl_timeout_seconds: int = 15
    free_daily_analyses: int = 10
    free_bulk_urls: int = 100
    class Config: env_file = ".env"
settings = Settings()
