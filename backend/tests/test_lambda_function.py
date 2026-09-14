"""
Tests unitaires de la fonction Lambda, avec DynamoDB simulé par moto
(aucun appel réel à AWS n'est fait pendant les tests).
"""
import json
import os

os.environ.setdefault("TABLE_NAME", "test-visitor-counter")
os.environ.setdefault("AWS_DEFAULT_REGION", "eu-west-3")

import boto3
import pytest
from moto import mock_aws


@pytest.fixture
def dynamodb_table():
    with mock_aws():
        resource = boto3.resource("dynamodb", region_name="eu-west-3")
        table = resource.create_table(
            TableName="test-visitor-counter",
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        table.wait_until_exists()
        yield table


def test_handler_starts_at_one(dynamodb_table, monkeypatch):
    from backend import lambda_function

    monkeypatch.setattr(lambda_function, "table", dynamodb_table)

    result = lambda_function.handler({}, None)
    body = json.loads(result["body"])

    assert result["statusCode"] == 200
    assert body["count"] == 1


def test_handler_increments_on_each_call(dynamodb_table, monkeypatch):
    from backend import lambda_function

    monkeypatch.setattr(lambda_function, "table", dynamodb_table)

    lambda_function.handler({}, None)
    lambda_function.handler({}, None)
    result = lambda_function.handler({}, None)
    body = json.loads(result["body"])

    assert body["count"] == 3


def test_handler_returns_cors_headers(dynamodb_table, monkeypatch):
    from backend import lambda_function

    monkeypatch.setattr(lambda_function, "table", dynamodb_table)

    result = lambda_function.handler({}, None)

    assert result["headers"]["Access-Control-Allow-Origin"] == "*"
    assert result["headers"]["Content-Type"] == "application/json"
