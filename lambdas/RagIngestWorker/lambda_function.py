import boto3, json
import logging
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Setup logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client("s3")
sqs_client = boto3.client("sqs")
CHUNK_QUEUE_URL = "https://sqs.us-east-1.amazonaws.com/ACCOUNT_ID/chunk-queue"

def lambda_handler(event, context):
    try:
        for record in event.get("Records", []):
            body = json.loads(record["body"])
            s3_event = json.loads(body.get("Message", body))

            for rec in s3_event.get("Records", []):
                bucket = rec["s3"]["bucket"]["name"]
                key = rec["s3"]["object"]["key"]

                logger.info(f"Processing file {key} from bucket {bucket}")

                local_file = f"/tmp/{key.split('/')[-1]}"
                s3_client.download_file(bucket, key, local_file)

                loader = PyPDFLoader(local_file)
                docs = loader.load()
                splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
                chunks = splitter.split_documents(docs)

                logger.info(f"Splitting PDF {key} into {len(chunks)} chunks")

                for chunk in chunks:
                    sqs_client.send_message(
                        QueueUrl=CHUNK_QUEUE_URL,
                        MessageBody=json.dumps({"text": chunk.page_content, "metadata": {"file": key}})
                    )
        return {"statusCode": 200, "body": f"Sent {len(chunks)} chunks to chunk queue"}

    except Exception as e:
        logger.error(f"Error processing PDF: {str(e)}")
        raise e
