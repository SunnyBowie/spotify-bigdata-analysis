# Spotify 音乐数据的大数据处理与分析

《大数据处理技术》大作业 —— **流派画像与音乐推荐**

基于 **Hadoop + Hive + Spark** 技术栈，对 Kaggle 的 Spotify 音乐数据集（114,000 条歌曲记录）进行数据存储、质量核验、流派画像分析与场景化音乐推荐。

## 项目结构

```
.
├── hive/                      # Hive 数据仓库 SQL 脚本
│   ├── 01_create_table.sql    # 建库建表（external 表映射 HDFS 数据）
│   ├── 02_veracity_check.sql  # Veracity 数据质量核验
│   ├── 03_genre_profile.sql   # 流派画像分析
│   └── 04_recommendation.sql  # 音乐推荐（情绪分类 + 三场景）
├── spark/                     # Spark 批处理脚本
│   └── spark_analysis.py      # PySpark 全流程：核验/画像/聚类/推荐
├── charts/                    # 本地可视化
│   └── make_charts.py         # matplotlib 生成 5 张分析图表
└── 大作业操作手册.md           # 完整可复现操作步骤（含 time 计时）
```

## 数据说明

- 数据集：Kaggle 公开的 **Spotify Tracks Dataset**
- 规模：114,000 行 × 21 列，聚合去重后 **89,740 首唯一歌曲**
- 字段：元数据（track_id、artists、track_genre 等）+ 音频特征（danceability、energy、valence 等）+ 流行度

数据文件较大（约 20 MB），未随代码提交，可通过网盘获取（见报告第 1 节链接）。

## 环境要求

| 组件 | 版本 |
|---|---|
| Hadoop | 3.3.5 |
| Hive | 3.1.3 |
| Spark | 3.4.0（Scala 2.12） |
| Python | 3.10+（PySpark / matplotlib） |

## 快速开始

完整可复现步骤见 [`大作业操作手册.md`](大作业操作手册.md)，核心流程：

```bash
# 1. 上传数据到 HDFS（songs.tsv 放到独立目录）
hdfs dfs -mkdir -p /music_project/songs
hdfs dfs -put -f songs.tsv /music_project/songs/songs.tsv

# 2. Hive 分析
hive -f hive/01_create_table.sql
hive -f hive/02_veracity_check.sql
hive -f hive/03_genre_profile.sql
hive -f hive/04_recommendation.sql

# 3. Spark 分析
env HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop \
    YARN_CONF_DIR=/usr/local/hadoop/etc/hadoop \
    spark-submit --master yarn --deploy-mode client spark/spark_analysis.py

# 4. 本地图表（Windows 端）
python charts/make_charts.py
```

## 核心结论

- **Veracity（准确性）**：缺失值、越界值、重复记录核验均为 0
- **Velocity（速度）**：Spark 流派画像计算仅 **6.5 秒**，显著快于 Hive 的 MapReduce 落盘模型
- **Value（价值）**：流派画像 + 情绪聚类（快乐/中性/忧郁）+ 运动/助眠/开心三场景推荐

## 作者

徐煜林 · 辅修 2401 · 20230200857
