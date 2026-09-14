"""
Fonction Lambda du Cloud Resume Challenge.

Incrémente un compteur de visites stocké dans DynamoDB de façon atomique
(pas de lecture puis écriture séparées, qui créerait une race condition
si deux visiteurs arrivent en même temps) et renvoie le compteur à jour.
"""
import json
import os

import boto3

TABLE_NAME = os.environ["TABLE_NAME"]
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Content-Type": "application/json",
}


def handler(event, context):
    try:
        response = table.update_item(
            Key={"id": "visitor_count"},
            UpdateExpression="ADD visits :inc",
            ExpressionAttributeValues={":inc": 1},
            ReturnValues="UPDATED_NEW",
        )
        count = int(response["Attributes"]["visits"])

        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": json.dumps({"count": count}),
        }
    except Exception as exc:  # noqa: BLE001 - on log et on renvoie une 500 propre
        print(f"Erreur lors de la mise à jour du compteur : {exc}")
        return {
            "statusCode": 500,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": "Impossible de mettre à jour le compteur"}),
        }
