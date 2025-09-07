from fastapi import FastAPI
from pydantic import BaseModel
from mangum import Mangum
import boto3
from langchain_aws import BedrockLLM

bedrock_runtime = boto3.client("bedrock-runtime", region_name="us-east-1")
llm = BedrockLLM(client=bedrock_runtime, model_id="anthropic.claude-v2")

app = FastAPI()

class QueryRequest(BaseModel):
    query: str

@app.post("/ask")
def ask(request: QueryRequest):
    context = "..."  # Retrieve top-K chunks from OpenSearch
    answer = llm(f"{context}\nAnswer the question: {request.query}")
    return {"answer": answer}

handler = Mangum(app)
