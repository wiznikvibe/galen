from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore")

    api_host: str = Field(..., env="API_HOST")
    api_port: int = Field(..., env="API_PORT")
    api_env: str = Field(..., env="API_ENV")

    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_embedding_model: str = Field(default="text-embedding-3-small")
    openai_chat_model: str = Field(default="gpt-4o-mini")

    langsmith_api_key: str = Field(..., env="LANGSMITH_API_KEY")
    langsmith_project: str = Field(..., env="LANGSMITH_PROJECT")
    langchain_tracing_v2: bool = Field(default=True)

    gcp_project_id: str = Field(..., env="GCP_PROJECT_ID")
    gcp_region: str = Field(..., env="GCP_REGION")
    gcs_bucket_name: str = Field(..., env="GCS_BUCKET_NAME")

    db_host: str = Field(..., description="Cloud SQL host IP (local) or socket path (Cloud Run)")
    db_port: int = Field(default=5432, description="PostgreSQL port")
    db_name: str = Field(default="clinical_trial_db", description="PostgreSQL database name")
    db_user: str = Field(..., description="PostgreSQL username")
    db_password: str = Field(..., description="PostgreSQL password")

    clinical_trials_base_url: str = Field(default="https://clinicaltrials.gov/api/v2", description="ClinicalTrials.gov API V2 base url")
    clinical_trials_page_size: int = Field(default=100, description="ClinicalTrials.gov API V2 page size")
    pubmed_base_url: str = Field(default="https://eutils.ncbi.nlm.nih.gov/entrez/eutils", description="PubMed API base url")

    api_host: str = Field(default="0.0.0.0", description="FastAPI host")
    api_port: int = Field(default=8000, description="FastAPI port")
    api_env: str = Field(default="development", description="FastAPI environment")

    @property
    def database_url(self)-> str:
        """
        Builds the full async PostgreSQL connection string from parts.

        We use asyncpg as the async PostgreSQL driver.
        asyncpg requires the connection string to start with:
        postgresql+asyncpg://

        Returns:
            str: Full connection URL ready for asyncpg.create_pool()
            Example: postgresql+asyncpg://mosaic_user:password@35.232.74.203:5432/clinical_trial_db
        """

        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"

        )
    
    @property
    def is_production(self)-> bool:
        """
        Return True if the API environment is production, False otherwise.
        """
        return self.api_env.lower() == "production"
    

settings = Settings()