# Active Context: Mini-RAG Project

## Project Status
- **Current Objective**: Implement automated OCR and metadata extraction for LightRAG ingestion.
- **Phase**: Implementation & Verification Completed.
- **Last Action**: Successfully verified `IngestionService` and `OcrService` after implementing multi-stage status tracking (`ocr_parsing`, `metadata_extraction`) and improved OCR reliability.

## Implementation Details
- **Tech Stack**: NestJS, PostgreSQL + `pgvector`, LangChain.js, LangGraph.js, Gemini API, GLM-OCR.
- **Core Components**:
  - `LightRAGModule`: Orchestrates all RAG services.
  - `Storage`: KV (Postgres), Vector (pgvector), Graph (Relational Nodes/Edges).
  - `Processing`: `ChunkingService`, `EntityExtractionService`, `IngestionService`.
  - `Query Engine`: `QueryService` using LangGraph.js for hybrid graph-vector search.
  - **OCR Integration**: Enhanced `OcrService` to support binary/URL document parsing to Markdown via Zhipu AI GLM-OCR.
  - **Metadata Engine**: `AutoMetadataEngineService` (LangGraph) for automated e-commerce metadata extraction.
- **Critical Fixes & Improvements**:
  - Added granular status tracking to `rag_doc_status`: `ocr_parsing`, `metadata_extraction`, `processing`, `completed`.
  - Enhanced `IngestDocumentDto` with `ocrOptions` for future extensibility (e.g., language hints).
  - Improved `OcrService` reliability with input validation and better error handling.

## Next Steps
- [ ] Implement deeper graph traversal logic for `hybrid` mode.
- [ ] Optimize LangGraph state transitions for `AutoMetadataEngine`.
- [ ] Integration with existing WebSocket chat flow for real-time ingestion updates.

## Key Decisions
- Use `pgvector` for both entity and chunk embeddings.
- Implement Query logic as a stateful graph to handle iterative context assembly.
- Use a state-based ingestion flow (OCR -> Metadata Extraction -> Indexing) to improve transparency for users.

