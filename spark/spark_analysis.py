#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大作业：Spotify 音乐数据 · Spark 批处理分析
脚本：spark_analysis.py
功能：流派画像 + 情绪聚类 + 音乐推荐（与 Hive 口径一致，对比 Spark 分布式计算）
运行：spark-submit spark_analysis.py
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, DoubleType

import time

def main():
    spark = SparkSession.builder \
        .appName("SpotifyMusicBigData") \
        .config("spark.sql.shuffle.partitions", "4") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    # ---- 数据 schema（songs.tsv 20 列）----
    schema = StructType([
        StructField("track_id", StringType(), True),
        StructField("artists", StringType(), True),
        StructField("album_name", StringType(), True),
        StructField("track_name", StringType(), True),
        StructField("popularity", IntegerType(), True),
        StructField("duration_ms", LongType(), True),
        StructField("explicit", StringType(), True),
        StructField("track_genre", StringType(), True),
        StructField("danceability", DoubleType(), True),
        StructField("energy", DoubleType(), True),
        StructField("key", IntegerType(), True),
        StructField("loudness", DoubleType(), True),
        StructField("mode", IntegerType(), True),
        StructField("speechiness", DoubleType(), True),
        StructField("acousticness", DoubleType(), True),
        StructField("instrumentalness", DoubleType(), True),
        StructField("liveness", DoubleType(), True),
        StructField("valence", DoubleType(), True),
        StructField("tempo", DoubleType(), True),
        StructField("time_signature", IntegerType(), True),
    ])

    # ---- 读取数据 ----
    t0 = time.time()
    df = spark.read.option("sep", "\t") \
        .schema(schema) \
        .csv("/music_project/preprocessed/songs.tsv")
    cnt = df.count()
    print(f"[Spark] 读取歌曲数: {cnt}")
    print(f"[Spark] 读取耗时: {time.time() - t0:.2f}s")

    # ---- 1) Veracity：质量核验 ----
    print("\n===== Veracity 质量核验 =====")
    df.select([
        F.count("*").alias("total"),
        F.sum(F.when((F.col("danceability") < 0) | (F.col("danceability") > 1), 1).otherwise(0)).alias("bad_danceability"),
        F.sum(F.when((F.col("energy") < 0) | (F.col("energy") > 1), 1).otherwise(0)).alias("bad_energy"),
        F.sum(F.when((F.col("popularity") < 0) | (F.col("popularity") > 100), 1).otherwise(0)).alias("bad_popularity"),
    ]).show(truncate=False)

    # ---- 2) 流派画像（爆炸拆分 → 聚合）----
    print("\n===== 流派画像 Top 20 =====")
    t1 = time.time()
    genre_df = df.select(
        "track_id", "popularity", "danceability", "energy",
        "valence", "acousticness", "instrumentalness", "tempo", "loudness",
        F.explode(F.split(F.col("track_genre"), ",")).alias("genre_tag")
    )
    profile = genre_df.groupBy("genre_tag").agg(
        F.count("*").alias("song_cnt"),
        F.round(F.avg("popularity"), 2).alias("avg_popularity"),
        F.round(F.avg("danceability"), 4).alias("avg_danceability"),
        F.round(F.avg("energy"), 4).alias("avg_energy"),
        F.round(F.avg("valence"), 4).alias("avg_valence"),
    ).filter(F.col("song_cnt") >= 100)
    profile.orderBy(F.desc("song_cnt")).show(20, truncate=False)
    print(f"[Spark] 流派画像计算耗时: {time.time() - t1:.2f}s")

    # ---- 3) 情绪聚类 ----
    print("\n===== 情绪聚类 =====")
    mood_df = df.withColumn("mood",
        F.when(F.col("valence") >= 0.66, "快乐/积极")
         .when(F.col("valence") >= 0.33, "中性")
         .otherwise("忧郁/消极"))
    mood_df.groupBy("mood").agg(
        F.count("*").alias("cnt"),
        F.round(F.avg("energy"), 4).alias("avg_energy"),
        F.round(F.avg("valence"), 4).alias("avg_valence"),
    ).show(truncate=False)

    # ---- 4) 音乐推荐（三个场景）----
    print("\n===== 推荐场景1：运动(高能量高律动) =====")
    df.filter((F.col("energy") >= 0.8) & (F.col("danceability") >= 0.7) & (F.col("popularity") >= 60)) \
      .select("track_name", "artists", "track_genre", "popularity", "energy", "danceability") \
      .orderBy(F.desc("popularity")).show(10, truncate=False)

    print("\n===== 推荐场景2：助眠(高原声低能量) =====")
    df.filter((F.col("acousticness") >= 0.8) & (F.col("energy") <= 0.4) & (F.col("popularity") >= 40)) \
      .select("track_name", "artists", "track_genre", "popularity", "acousticness", "energy") \
      .orderBy(F.desc("popularity")).show(10, truncate=False)

    print("\n===== 推荐场景3：开心(高情绪高律动) =====")
    df.filter((F.col("valence") >= 0.8) & (F.col("danceability") >= 0.7) & (F.col("popularity") >= 50)) \
      .select("track_name", "artists", "track_genre", "popularity", "valence", "danceability") \
      .orderBy(F.desc("popularity")).show(10, truncate=False)

    spark.stop()

if __name__ == "__main__":
    main()
