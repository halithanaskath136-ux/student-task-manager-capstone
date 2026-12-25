import json
import os
import uuid
from datetime import datetime, timezone

import boto3
from boto3.dynamodb.conditions import Attr

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    path = event.get("rawPath", "/")
    path_params = event.get("pathParameters") or {}
    # The Terraform template uses an API Gateway $default route, so derive
    # the task ID from /tasks/{task_id} when no named path parameter exists.
    path_parts = [part for part in path.strip("/").split("/") if part]
    task_id = path_params.get("task_id")
    if task_id is None and len(path_parts) == 2 and path_parts[0] == "tasks":
        task_id = path_parts[1]

    if method == "GET" and path.endswith("/tasks"):
        result = table.scan()
        items = sorted(result.get("Items", []), key=lambda x: x.get("created_at", ""))
        return response(200, {"tasks": items})

    if method == "POST" and path.endswith("/tasks"):
        try:
            body = json.loads(event.get("body") or "{}")
        except json.JSONDecodeError:
            return response(400, {"error": "Request body must be valid JSON."})

        title = str(body.get("title", "")).strip()
        if not title:
            return response(400, {"error": "Task title is required."})

        item = {
            "task_id": str(uuid.uuid4()),
            "title": title[:160],
            "done": False,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        table.put_item(Item=item)
        return response(201, {"task": item})

    if method == "PUT" and task_id:
        try:
            body = json.loads(event.get("body") or "{}")
        except json.JSONDecodeError:
            return response(400, {"error": "Request body must be valid JSON."})

        if "done" not in body:
            return response(400, {"error": "Provide a boolean 'done' value."})

        if not isinstance(body["done"], bool):
            return response(400, {"error": "'done' must be true or false."})

        result = table.update_item(
            Key={"task_id": task_id},
            UpdateExpression="SET done = :done",
            ExpressionAttributeValues={":done": body["done"]},
            ConditionExpression=Attr("task_id").exists(),
            ReturnValues="ALL_NEW",
        )
        return response(200, {"task": result["Attributes"]})

    if method == "DELETE" and task_id:
        table.delete_item(Key={"task_id": task_id})
        return response(200, {"message": "Task deleted."})

    return response(404, {"error": "Route not found."})
