import json, os, time
from kafka import KafkaConsumer

bootstrap = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:9092')
while True:
    try:
        consumer = KafkaConsumer('credit.score.generated', bootstrap_servers=bootstrap,
            value_deserializer=lambda b: json.loads(b.decode('utf-8')),
            auto_offset_reset='earliest', enable_auto_commit=True,
            group_id='cashflowscore-notification-worker')
        print('Listening for credit.score.generated events...', flush=True)
        for message in consumer:
            # Starter consumer: replace print with email/SMS/in-app notification integration.
            print('Received scoring event:', message.value, flush=True)
    except Exception as exc:
        print(f'Kafka not ready / consumer error: {exc}; retrying in 5s', flush=True)
        time.sleep(5)
