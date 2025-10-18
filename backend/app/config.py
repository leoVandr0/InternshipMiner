from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    POSTGRES_USER: str = "internship_user"
    POSTGRES_PASSWORD: str = "internship_pass"
    POSTGRES_DB: str = "internship_db"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432

    MONGO_HOST: str = "mongo"
    MONGO_PORT: int = 27017
    MONGO_DB: str = "internship_raw"
    MONGO_USER: str = "mongo_user"
    MONGO_PASSWORD: str = "mongo_pass"

    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # Celery
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/0"

    # API
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000

    # Scraper
    SCRAPER_USER_AGENT: str = "InternshipMiner/1.0 (Educational Research Project)"
    SCRAPER_REQUEST_TIMEOUT: int = 30
    SCRAPER_MAX_RETRIES: int = 3
    SCRAPER_RATE_LIMIT_DELAY: int = 2

    # Twitter
    TWITTER_SEARCH_QUERY: str = "internship (zimbabwe OR harare) lang:en"
    TWITTER_MAX_RESULTS: int = 100

    # Internshala
    INTERNSHALA_BASE_URL: str = "https://internshala.com/internships"
    INTERNSHALA_LOCATION: str = "zimbabwe"

    # University
    UNIVERSITY_PAGES: str = "https://www.uz.ac.zw/careers,https://www.nust.ac.zw/careers"

    # NLP
    SPACY_MODEL: str = "en_core_web_sm"
    ENABLE_NLP_CACHE: bool = True

    # Logging
    LOG_LEVEL: str = "INFO"

    @property
    def postgres_url(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def postgres_async_url(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def mongo_url(self) -> str:
        return f"mongodb://{self.MONGO_USER}:{self.MONGO_PASSWORD}@{self.MONGO_HOST}:{self.MONGO_PORT}"

    @property
    def university_pages_list(self) -> list:
        return [p.strip() for p in self.UNIVERSITY_PAGES.split(",") if p.strip()]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
