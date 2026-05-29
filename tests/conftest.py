import os

import pytest

import msgpack_numpy as msgpack

from kafka import KafkaConsumer, KafkaProducer

from bluesky import RunEngine

from .soft_ioc import start_soft_ioc


@pytest.fixture(scope="session")
def soft_ioc():
    soft_ioc_prefix, stop_soft_ioc = start_soft_ioc()
    yield soft_ioc_prefix

    try:
        from aioca import purge_channel_caches

        # Purge the channel caches before we stop the IOC to stop
        # RuntimeError: Event loop is closed errors on teardown
        purge_channel_caches()
    except ImportError:
        pass

    stop_soft_ioc()


@pytest.fixture(scope="session")
def kafka_server():
    if "CI" not in os.environ:
        yield "localhost:9093"
        return

    pytest.importorskip("testcontainers.kafka")

    from testcontainers.kafka import KafkaContainer

    _container = KafkaContainer(image="confluentinc/cp-kafka:7.6.0", port=9093)
    with _container.with_kraft():
        yield _container.get_bootstrap_server()


@pytest.fixture(scope="session")
def kafka_bootstrap_ip(kafka_server):
    yield kafka_server


@pytest.fixture(scope="session")
def kafka_topic():
    return "test_bluesky_raw_docs"


@pytest.fixture(scope="function")
def kafka_producer(kafka_bootstrap_ip):
    producer = KafkaProducer(
        bootstrap_servers=[kafka_bootstrap_ip], value_serializer=msgpack.dumps
    )
    yield producer
    producer.flush()
    producer.close()


@pytest.fixture(scope="function")
def kafka_consumer(kafka_bootstrap_ip, kafka_topic):
    consumer = KafkaConsumer(
        kafka_topic,
        bootstrap_servers=[kafka_bootstrap_ip],
        value_deserializer=msgpack.unpackb,
    )

    # Connect the consumer properly to the topic
    consumer.poll(timeout_ms=100, max_records=1, update_offsets=False)

    return consumer


@pytest.fixture(scope="function")
def run_engine_without_md(kafka_producer, kafka_topic):
    RE = RunEngine()
    RE.subscribe(lambda name, doc: kafka_producer.send(kafka_topic, (name, doc)))
    return RE


@pytest.fixture(scope="function")
def run_engine_without_kafka():
    RE = RunEngine()
    return RE
