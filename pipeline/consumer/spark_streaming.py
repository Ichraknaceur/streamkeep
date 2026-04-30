"""
Spark Structured Streaming — consumes user-events from Kafka,
enriches with subscriber profile, writes to silver.enriched_events.
"""
import os

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import FloatType, StringType, StructField, StructType, TimestampType

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC_USER_EVENTS", "user-events")
POSTGRES_URL = os.getenv("POSTGRES_URL", "jdbc:postgresql://postgres:5432/streamkeep")
POSTGRES_USER = os.getenv("POSTGRES_USER", "streamkeep")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

EVENT_SCHEMA = StructType([
    StructField("event_id", StringType()),
    StructField("subscriber_id", StringType()),
    StructField("event_type", StringType()),
    StructField("genre", StringType()),
    StructField("watch_duration_minutes", FloatType()),
    StructField("device", StringType()),
    StructField("timestamp", TimestampType()),
])


def main():
    spark = (
        SparkSession.builder
        .appName("StreamKeep-Consumer")
        .config("spark.sql.streaming.checkpointLocation", "/tmp/checkpoints")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    raw_stream = (
        spark.readStream
        .format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP_SERVERS)
        .option("subscribe", KAFKA_TOPIC)
        .option("startingOffsets", "latest")
        .load()
    )

    events = (
        raw_stream
        .select(F.from_json(F.col("value").cast("string"), EVENT_SCHEMA).alias("data"))
        .select("data.*")
        .withColumn("event_date", F.to_date("timestamp"))
    )

    # Aggregate per subscriber per day
    aggregated = (
        events
        .groupBy("subscriber_id", "event_date")
        .agg(
            F.sum("watch_duration_minutes").alias("total_watch_minutes"),
            F.count("event_id").alias("session_count"),
            F.countDistinct("genre").alias("distinct_genres"),
            F.collect_set("device").alias("device_types"),
        )
    )

    pg_props = {"user": POSTGRES_USER, "password": POSTGRES_PASSWORD, "driver": "org.postgresql.Driver"}

    def write_to_postgres(batch_df, batch_id):
        batch_df.write.jdbc(
            url=POSTGRES_URL,
            table="silver.enriched_events",
            mode="append",
            properties=pg_props,
        )

    query = (
        aggregated.writeStream
        .outputMode("update")
        .foreachBatch(write_to_postgres)
        .trigger(processingTime="30 seconds")
        .start()
    )

    query.awaitTermination()


if __name__ == "__main__":
    main()
