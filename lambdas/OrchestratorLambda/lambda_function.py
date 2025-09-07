import json, os
import boto3

sf = boto3.client("stepfunctions")
STATE_MACHINE_ARN = os.environ.get("INGEST_SM_ARN")

def lambda_handler(event, context):
    try:
        for record in event.get("Records", []):
            body = json.loads(record["body"])
            s3_event = json.loads(body.get("Message", body))

            for rec in s3_event.get("Records", []):
                bucket = rec["s3"]["bucket"]["name"]
                key = rec["s3"]["object"]["key"]

                sf.start_execution(
                    stateMachineArn=STATE_MACHINE_ARN,
                    input=json.dumps({"bucket": bucket, "key": key})
                )
        return {"statusCode": 200}
    except Exception as e:
        raise e
