import json
import os
import logging
import boto3
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client('s3')
cloudwatch = boto3.client('cloudwatch')

PROJECT_NAME = os.environ.get('PROJECT_NAME', 'cicd-pipeline')
ENVIRONMENT = os.environ.get('ENVIRONMENT', 'production')
ARTIFACTS_BUCKET = os.environ.get('ARTIFACTS_BUCKET', '')


def handler(event, context):
    """
    Main Lambda handler — processes API Gateway requests.
    Deployed automatically via GitHub Actions CI/CD pipeline.
    """
    logger.info(f"Event received: {json.dumps(event)}")

    method = event.get('requestContext', {}).get('http', {}).get('method', 'GET')
    path = event.get('requestContext', {}).get('http', {}).get('path', '/')

    try:
        if path == '/health' and method == 'GET':
            return handle_health(context)
        elif path == '/process' and method == 'POST':
            body = json.loads(event.get('body', '{}'))
            return handle_process(body, context)
        else:
            return response(404, {'error': 'Route not found', 'path': path})

    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        put_metric('Errors', 1)
        return response(500, {'error': 'Internal server error', 'message': str(e)})


def handle_health(context):
    """Health check endpoint."""
    put_metric('HealthChecks', 1)
    return response(200, {
        'status': 'healthy',
        'project': PROJECT_NAME,
        'environment': ENVIRONMENT,
        'timestamp': datetime.utcnow().isoformat(),
        'requestId': context.aws_request_id,
        'deployedBy': 'GitHub Actions CI/CD Pipeline',
        'pipeline': 'aws-serverless-cicd-pipeline'
    })


def handle_process(body, context):
    """Process endpoint — stores data to S3."""
    if not body:
        return response(400, {'error': 'Request body required'})

    payload = {
        'requestId': context.aws_request_id,
        'timestamp': datetime.utcnow().isoformat(),
        'environment': ENVIRONMENT,
        'data': body
    }

    if ARTIFACTS_BUCKET:
        key = f"processed/{datetime.utcnow().strftime('%Y/%m/%d')}/{context.aws_request_id}.json"
        s3.put_object(
            Bucket=ARTIFACTS_BUCKET,
            Key=key,
            Body=json.dumps(payload),
            ContentType='application/json',
            ServerSideEncryption='AES256'
        )
        logger.info(f"Stored to S3: s3://{ARTIFACTS_BUCKET}/{key}")
        put_metric('ProcessedRequests', 1)
        return response(200, {
            'status': 'processed',
            'requestId': context.aws_request_id,
            'storedAt': f"s3://{ARTIFACTS_BUCKET}/{key}",
            'timestamp': payload['timestamp']
        })

    return response(200, {'status': 'processed', 'requestId': context.aws_request_id})


def put_metric(name, value):
    """Push custom metric to CloudWatch."""
    try:
        cloudwatch.put_metric_data(
            Namespace=f'{PROJECT_NAME}/Application',
            MetricData=[{
                'MetricName': name,
                'Value': value,
                'Unit': 'Count',
                'Dimensions': [
                    {'Name': 'Environment', 'Value': ENVIRONMENT},
                    {'Name': 'Project', 'Value': PROJECT_NAME}
                ]
            }]
        )
    except Exception as e:
        logger.warning(f"Failed to push metric {name}: {str(e)}")


def response(status_code, body):
    """Standard API Gateway response."""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'X-Request-ID': body.get('requestId', ''),
            'X-Environment': ENVIRONMENT
        },
        'body': json.dumps(body)
    }
