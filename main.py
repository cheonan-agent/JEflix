import os
from html import escape
from pathlib import Path

import boto3
from botocore.config import Config
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

load_dotenv(Path(__file__).with_name(".env"))

BUCKET = os.environ["S3_BUCKET"]
OBJECT_KEY = os.environ["S3_OBJECT_KEY"]
REGION = os.getenv("AWS_DEFAULT_REGION", "ap-northeast-2")

s3 = boto3.client(
    "s3",
    region_name=REGION,
    config=Config(signature_version="s3v4"),
)

app = FastAPI()
app.mount(
    "/imgs",
    StaticFiles(directory=Path(__file__).with_name("imgs")),
    name="imgs",
)


@app.get("/", response_class=HTMLResponse)
def player():
    print(f"[S3] Region: {REGION}")
    print(f"[S3] Bucket: {BUCKET}")
    print(f"[S3] Object: {OBJECT_KEY}")

    metadata = s3.head_object(
        Bucket=BUCKET,
        Key=OBJECT_KEY,
    )

    print(f"[S3] Content-Type: {metadata['ContentType']}")
    print(f"[S3] Content-Length: {metadata['ContentLength']}")

    video_url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET, "Key": OBJECT_KEY},
        ExpiresIn=3600,
    )

    print("[S3] Presigned URL 생성 완료")

    return HTMLResponse(
        content=f"""<!doctype html>
<html lang="ko">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>JEflix 영상 Demo</title>
    <style>
        body {{ background: #10151c; color: #f4f6fa; font: 16px system-ui; }}
        main {{ width: min(94%, 920px); margin: 7vh auto; }}
        .logo {{ display: block; width: min(180px, 40vw); margin: 0 auto 1.5rem; }}
        video {{ width: 100%; max-height: 75vh; background: black; }}
    </style>
</head>
<body>
    <main>
        <img class="logo" src="/imgs/jeflix.svg" alt="JEflix">
        <h1>스트리밍 Demo</h1>
        <video controls playsinline preload="metadata">
            <source src="{escape(video_url, quote=True)}" type="video/mp4">
        </video>
    </main>
</body>
</html>""",
        headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"},
    )
