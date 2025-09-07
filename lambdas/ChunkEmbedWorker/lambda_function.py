import boto3, json
import logging
from langchain_aws import BedrockEmbeddings
from opensearchpy import OpenSearch

# Setup logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

sqs_client = boto3.client("sqs")
bedrock_runtime = boto3.client("bedrock-runtime", region_name="us-east-1")
embeddings = BedrockEmbeddings(client=bedrock_runtime, model_id="amazon.titan-embed-text-v1")

os_client = OpenSearch(
    hosts=[{"host": "your-opensearch-domain.us-east-1.es.amazonaws.com", "port": 443}],
    http_auth=("admin", "password"),
    use_ssl=True
)

class OpenSearchVectorStore:
    def __init__(self, client, index_name, embeddings):
        self.client = client
        self.index = index_name
        self.embeddings = embeddings

    def add_texts(self, texts):
        for text in texts:
            vector = self.embeddings.embed_query(text)
            doc = {"content": text, "embedding": vector}
            self.client.index(index=self.index, body=doc)

vectorstore = OpenSearchVectorStore(os_client, "my-rag-index", embeddings)

def lambda_handler(event, context):
    try:
        for record in event.get("Records", []):
            body = json.loads(record["body"])
            text = body["text"]
            vectorstore.add_texts([text])

        logger.info(f"Indexed {len(event.get('Records', []))} chunks")
        return {"statusCode": 200, "body": f"Indexed {len(event.get('Records', []))} chunks"}

    except Exception as e:
        logger.error(f"Error processing chunk: {str(e)}")
        raise e
