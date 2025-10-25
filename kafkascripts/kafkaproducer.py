import os
import json
from kafka import KafkaProducer

# Kafka setup
producer = KafkaProducer(
    bootstrap_servers=['kafka:9092'],  # or localhost:9092 if running locally
    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
    key_serializer=lambda k: k.encode('utf-8') if k else None
)

topic = "logs"
json_dir = "/logs/processed"  # your directory containing .json files

for filename in os.listdir(json_dir):
    if filename.lower().endswith(".json"):
        path = os.path.join(json_dir, filename)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = json.load(f)  # this keeps the structure

                # Each file is a list with one (or multiple) dicts
                # Send each element as one message to Kafka
                if content:
                    if isinstance(content, list):
                        for obj in content:
                            producer.send(topic, key=filename, value=obj)
                            print(f"✅ Sent object from {filename}")
                    else:
                        producer.send(topic, key=filename, value=content)
                        print(f"✅ Sent single JSON object from {filename}")
        except Exception as e:
            print(f"❌ Error reading {filename}: {e}")

producer.flush()
producer.close()
print("🎯 All JSON objects sent successfully.")
