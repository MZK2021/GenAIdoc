# RAG Pipeline with Amazon Bedrock

## Overview
- Upload PDFs to `s3://my-rag-bucket/pdfs/`
- S3 → SQS → Step Functions Map → RagIngestWorker → ChunkQueue → ChunkEmbedWorker → OpenSearch
- FastAPI Lambda for queries using Bedrock Claude
- Monitoring via CloudWatch metrics

## Deployment
1. Install AWS SAM CLI
2. Build & deploy:
```bash
sam build
sam deploy --guided
