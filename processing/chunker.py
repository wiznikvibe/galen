from dataclasses import dataclass
from this import d
from typing import Any

from typing_extensions import Text
from ingestion.document_parser import ParsedStudy, ParsedPaper
from config.logging_config import setup_logging

logger = setup_logging(__name__)


CHUNK_SIZE = 500

OVERLAP_SIZE = 50

@dataclass
class TextChunk:
    """Chunk Definition"""
    chunk_id: str
    nct_id: str
    chunk_text: str
    chunk_index: int 
    source: str
    word_count: int



class Chunker:
    def chunk_study(self, study: ParsedStudy) -> list[TextChunk]:
        """
        Takes ParsedStudy splits into list of TextChunk
        """
        full_text = self._build_study_text(study)

        chunks = self._split_into_chunks(
            text=full_text,
            nct_id=study.nct_id,
            source="study"
        )

        logger.info(
            "Chunk Study | "
            f"nct_id: {study.nct_id} | "
            f"chunks_produces: {len(chunks)}"
        )

        return chunks


    def chunk_paper(self, paper: ParsedPaper) -> list[TextChunk]:
        """Takes one ParsedPaper and produces a list of TextChunks"""
        full_text = self._build_paper_text(paper)
        chunks = self._split_into_chunks(text=full_text, nct_id=paper.pmid, source="paper")

        logger.info(f"Chunked Paper | pmid: {paper.pmid} | chunks_produced: {len(chunks)}")

        return chunks
        

    def chunk_studies(self, studies: list[ParsedStudy]) -> list[TextChunk]:
        """Chunks a whole list of studies in one call"""
        all_chunks: list[TextChunk] = []
       
        for study in studies:
            chunks = self.chunk_study(study)
            all_chunks.extend(chunks)

        logger.info(f"Chunked all studies | studies={len(studies)} | total_chunks={len(all_chunks)}")
        return all_chunks


    def chunk_papers(self, papers: list[ParsedPaper]) -> list[TextChunk]:
        """Chunks a whole list of papers in one call."""
        all_chunks: list[TextChunk] = []
        for paper in papers:
            chunks = self.chunk_paper(paper)
            all_chunks.extend(chunks)

        logger.info(f"Chunked all papers | papers={len(papers)} | total_chunks={len(all_chunks)}")
        return all_chunks


    def _build_study_text(self, study: ParsedStudy) -> str:
        """Combines all a study's fields into one labelled text block."""
        sections = []
        sections.append(f"NCT ID: {study.nct_id}")
        sections.append(f"TITLE: {study.title}")
        sections.append(f"SPONSOR: {study.sponsor}")
        sections.append(f"PHASE: {study.phase}")
        sections.append(f"STATUS: {study.status}")

        if study.conditions:
            sections.append(f"CONDITIONS: {', '.join(study.conditions)}")
        if study.interventions:
            sections.append(f"INTERVENTIONS: {', '.join(study.interventions)}")
        if study.primary_outcome:
            sections.append(f"PRIMARY OUTCOME: {study.primary_outcome}")
        if study.secondary_outcome:
            sections.append(f"SECONDARY OUTCOMES: {'; '.join(study.secondary_outcome)}")
        if study.start_date:
            sections.append(f"START DATE: {study.start_date}")
        if study.completion_date:
            sections.append(f"COMPLETION DATE: {study.completion_date}")

        sections.append(f"RESULTS POSTED: {'YES' if study.result_posted else 'NO'}")

        if study.enrollment:
            sections.append(f"ENROLLMENT: {study.enrollment} participants")
        if study.protocol_amendments:
            sections.append(f"PROTOCOL AMENDMENTS: {len(study.protocol_amendments)} amendment(s) filed")
        return "\n".join(sections)

    def _build_paper_text(self, paper: ParsedPaper) -> str:
        """Combines all the fields in paper into a labelled text block"""
        sections = []

        sections.append(f"PMID: {paper.pmid}")
        sections.append(f"Title: {paper.title}")

        if paper.journal:
            sections.append(f"JOURNAL: {paper.journal}")
        if paper.pub_date:
            sections.append(f"PUBLICATION DATE: {paper.pub_date}")
        if paper.authors:
            sections.append(f"AUTHORS: {', '.join(paper.authors[:5])}")
        if paper.nct_ids_referenced:
            sections.append(f"CLINICAL TRIALS REFERENCED: {', '.join(paper.nct_ids_referenced)}")
        if paper.abstract:
            sections.append(f"ABSTRACT: {paper.abstract}")

        return "\n".join(sections)


    def _split_into_chunks(self, text: str, nct_id: str, source: str,) -> list[TextChunk]:
        words = text.split()
        if not words:
            logger.warning(
                f"Empty text -- no chunks produced | nct_id:{nct_id} | source:{source}"
            )
            return []

        chunks: list[TextChunk] = []
        chunk_index = 0

        step = CHUNK_SIZE - OVERLAP_SIZE

        for start in range(0, len(words), step):
            end = start + CHUNK_SIZE
            chunk_words = words[start:end]

            if not chunk_words:
                break

            chunk_text = " ".join(chunk_words)
            chunk = TextChunk(
                chunk_id=f"{nct_id}_chunk_{chunk_index}",
                nct_id=nct_id,
                chunk_text=chunk_text,
                chunk_index=chunk_index,
                source=source,
                word_count=len(chunk_words)
                
            )
            chunks.append(chunk)
            chunk_index += 1

        logger.info(
            f"Split Complete | nct_id={nct_id} | total_words={len(words)} | chunks={len(chunks)} | chunk_size={CHUNK_SIZE} | overlap={OVERLAP_SIZE}"
        )

        return chunks
            

