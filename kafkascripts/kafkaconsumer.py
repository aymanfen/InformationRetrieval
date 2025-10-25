from kafka import KafkaConsumer
from elasticsearch import Elasticsearch
from datetime import datetime
import json

# Config
KAFKA_BROKER = "kafka:9092"
TOPIC_NAME = "logs"
ELASTICSEARCH_HOST = "http://elasticsearch:9200"

def safe_deserialize(v):
    try:
        if not v:
            return None
        return json.loads(v.decode('utf-8'))
    except json.JSONDecodeError:
        print("⚠️ Skipped non-JSON or empty message")
        return None

# Consumer setup
consumer = KafkaConsumer(
    TOPIC_NAME,
    bootstrap_servers=[KAFKA_BROKER],
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    value_deserializer=lambda v: json.loads(v.decode("utf-8"))
    )


print(f"Listening to Kafka topic '{TOPIC_NAME}'...")

# Elasticsearch connection
es = Elasticsearch(ELASTICSEARCH_HOST)

for message in consumer:
    data = message.value  # already a dict (not string)
    indexname = f"log-{datetime.utcnow().strftime('%Y.%m.%d')}"

    # Add a timestamp but keep everything else identical
    doc = {"timestamp": datetime.utcnow().isoformat(), **data}

    try:
        es.index(index=indexname, document=doc)
        print(f"✅ Indexed document into {indexname}")
    except Exception as e:
        print(f"❌ Failed to index document: {e}")
