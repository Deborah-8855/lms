from worker.config import get_settings
from worker.mq import consume
from worker.ingest_pdf import ingest_one


def main():
    settings = get_settings()

    def handler(payload: dict):
        print("[ai_ingestion_worker] Job received:", payload)
        ingest_one(settings, payload)

    consume(settings.rabbitmq_url, settings.queue_name, handler)


if __name__ == "__main__":
    main()
