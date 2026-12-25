import json, os, re, uuid, boto3
from botocore.config import Config

s3 = boto3.client("s3", region_name="ap-south-1",
                  endpoint_url="https://s3.ap-south-1.amazonaws.com",
                  config=Config(signature_version="s3v4"))

TYPES = {"image/jpeg", "image/png"}

def reply(code, body):
    return {"statusCode": code, "body": json.dumps(body)}

def lambda_handler(event, context):
    data = json.loads(event.get("body") or "{}")
    name = data.get("fileName", "")
    ctype = data.get("contentType", "")
    email = data.get("email", "")

    if not name or ctype not in TYPES or "@" not in email:
        return reply(400, {"error": "Send fileName, a JPG/PNG contentType and email"})

    key = f"{uuid.uuid4()}-{re.sub(r'[^A-Za-z0-9._-]', '_', name)}"
    url = s3.generate_presigned_url(
        "put_object",
        Params={"Bucket": os.environ["UPLOAD_BUCKET"], "Key": key,
                "ContentType": ctype, "Metadata": {"email": email, "targetkb": str(int(data.get("targetKB", 200)))}},
        ExpiresIn=300)
    return reply(200, {"uploadUrl": url, "key": key})
