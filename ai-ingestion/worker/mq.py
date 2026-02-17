import json
import time
import pika
from typing import Callable
from pika.adapters.blocking_connection import BlockingChannel


def consume(rabbitmq_url: str, queue: str, handler: Callable[[dict], None]):
    # Retry connection (important for Docker Desktop)
    for attempt in range(1, 31):  # ~30 attempts
        try:
            params = pika.URLParameters(rabbitmq_url)
            conn = pika.BlockingConnection(params)
            break
        except pika.exceptions.AMQPConnectionError as e:
            wait = min(2 * attempt, 20)
            print(f"[ai_ingestion_worker] RabbitMQ not ready (attempt {attempt}/30). Retrying in {wait}s...")
            time.sleep(wait)
    else:
        raise RuntimeError("Could not connect to RabbitMQ after multiple retries")

    ch: BlockingChannel = conn.channel()
    ch.queue_declare(queue=queue, durable=True)
    ch.basic_qos(prefetch_count=1)

    def callback(ch, method, properties, body: bytes):
        payload = json.loads(body.decode("utf-8"))
        handler(payload)
        ch.basic_ack(delivery_tag=method.delivery_tag)

    ch.basic_consume(queue=queue, on_message_callback=callback)
    print(f"[ai_ingestion_worker] Connected. Listening on queue={queue}")
    ch.start_consuming()