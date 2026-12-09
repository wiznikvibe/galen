import json
import asyncio 
from typing import Any
from google.cloud import storage
from config.settings import settings
from config.logging_config import setup_logging
from ingestion.document_parser import ParsedPaper, ParsedStudy

logger = setup_logging(__name__)

PREFIX_RAW_STUDIES = 'raw/studies'
PREFIX_RAW_PAPERS = 'raw/papers'

PREFIX_PROCESSED_STUDIES = 'processed/studies'
PREFIX_PROCESSED_PAPERS = 'processed/papers'

class GCSStore:
    """
    Handles the saving to and loading from Google Cloud Storage
    """
    def __init__(self) :
        self._client = storage.Client(project=settings.gcp_project_id)
        self._bucket = self._client.bucket(settings.gcs_bucket_name)
        logger.info(
            "GCS Bucket initialised | "
            f"bucket: {settings.gcs_bucket_name}"
            f"project: {settings.gcp_project_id}"
        )

    async def save_raw_study(self, nct_id: str, data: dict[str,Any]) -> str:
       """
       Saves the exact, untouched API response for One study.
       Call this the moment you recieve data from API-- before any cleaning or parsing happens
       """
       gcs_path = f"{PREFIX_RAW_STUDIES}/{nct_id}.json" 
       await self._upload_json(path=gcs_path, data=data)
       logger.info(f"Saved raw study | nct_id: {nct_id} | path: {gcs_path}")
       return gcs_path

    async def save_raw_papers(self, pmid: str, data: dict[str, Any]) -> str:
        """
        Saves the EXACT, untouched data for one PubMed paper.
        Same idea as save_raw_study — but for papers.
        """
        gcs_path = f"{PREFIX_RAW_PAPERS}/{pmid}.json"
        await self._upload_json(path=gcs_path, data=data)

        logger.info(f"Saved raw paper | pmid: {pmid} | path: {gcs_path}")
        return gcs_path

    async def save_parsed_study(self, study: ParsedStudy) -> str:
        """Saves the Cleaned Version of the study"""
        gcs_path = f"{PREFIX_PROCESSED_STUDIES}/{study.nct_id}.json"

        await self._upload_json(
            path=gcs_path, data=study.model_dump()
        )
        logger.info(f"Saved parsed study | nct_id:{study.nct_id} | path: {gcs_path}")
        return gcs_path

    async def save_parsed_papers(self, paper: ParsedPaper) -> str:
        """Saves the Cleaned version of the paper"""
        gcs_path = f"{PREFIX_PROCESSED_PAPERS}/{paper.pmid}.json"
        await self._upload_json(
            path=gcs_path,
            data=paper.model_dump(),
        )

        logger.info(
            f"Saved parsed paper | pmid: {paper.pmid} | path: {gcs_path}"
        )
        return gcs_path

    async def load_parsed_study(self, nct_id: str) -> ParsedStudy | None:
        """Loads previously saved, cleaned study back from GCS"""
        gcs_path = f"{PREFIX_PROCESSED_STUDIES}/{nct_id}.json"
        data = await self._download_json(gcs_path=gcs_path)

        if not data:
            return None
        return ParsedStudy(**data)
        

    async def list_processed_studies(self) -> list[str]:
        """Returns the list of every study NCT ID currently saced in the processed folder"""
        blobs = await asyncio.to_thread(
            self._bucket.list_blobs,
            prefix=PREFIX_PROCESSED_STUDIES,
        )

        nct_ids = []
        for blob in blobs:
            filename = blob.name.split("/")[-1]
            nct_id = filename.replace(".json", "")
            if nct_id:
                nct_ids.append(nct_id)
        logger.info(f"Listed processed studies | count={len(nct_ids)}")
        return nct_ids

    async def _upload_json(self, path: str, data: dict[str, Any]) -> None:
        """Shared internal method that ACTUALLY does the uploading Every Save method calls this method"""
        json_bytes = json.dumps(data, indent=2, default=str).encode('utf-8')
        blob = self._bucket.blob(path)

        await asyncio.to_thread(
            blob.upload_from_string,
            json_bytes,
            content_type='application/json'
        )

    async def _download_json(self, path: str) -> dict[str, Any] | None:
        """Shared internal method that downloads a file from GCS converts it back into Python dicitionary"""
        try:
            blob = self._bucket.blob(path)
            json_bytes = await asyncio.to_thread(blob.download_as_bytes)

            return json.loads(json_bytes.decode('utf-8'))
        except Exception as e:
            if "404" in str(e) or "Not Found" in str(e):
                logger.warning(f"File not found in GCS | path: {path}")
            else:
                logger.error(f"Failed to download from GCS | path={path} | error: {e}")
            return None