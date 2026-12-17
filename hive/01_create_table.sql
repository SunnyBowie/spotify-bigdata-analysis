-- ============================================================
-- 大作业：Spotify 音乐数据 · Hive 数据仓库
-- 脚本 01：建库建表 + 加载数据
-- 对应 songs.tsv 的 20 列（作业二已聚合去重，89,740 首唯一歌曲）
-- 列序：0 track_id, 1 artists, 2 album_name, 3 track_name, 4 popularity,
--       5 duration_ms, 6 explicit, 7 track_genre, 8 danceability, 9 energy,
--       10 key, 11 loudness, 12 mode, 13 speechiness, 14 acousticness,
--       15 instrumentalness, 16 liveness, 17 valence, 18 tempo, 19 time_signature
-- ============================================================

-- 建库
CREATE DATABASE IF NOT EXISTS music_db
  COMMENT 'Spotify 音乐数据仓库（大作业）'
  LOCATION '/user/hive/warehouse/music_db.db';

USE music_db;

-- 建表（外部表，指向 HDFS 上的 songs.tsv）
DROP TABLE IF EXISTS songs;
CREATE EXTERNAL TABLE IF NOT EXISTS songs (
  track_id         STRING  COMMENT '歌曲唯一ID',
  artists          STRING  COMMENT '艺术家',
  album_name       STRING  COMMENT '专辑名',
  track_name       STRING  COMMENT '歌曲名',
  popularity       INT     COMMENT '流行度 0-100',
  duration_ms      BIGINT  COMMENT '时长(毫秒)',
  explicit         STRING  COMMENT '是否含限制级内容',
  track_genre      STRING  COMMENT '流派(逗号分隔多值)',
  danceability     DOUBLE  COMMENT '律动感 0-1',
  energy           DOUBLE  COMMENT '能量 0-1',
  key              INT     COMMENT '调性 0-11',
  loudness         DOUBLE  COMMENT '响度(dB)',
  mode             INT     COMMENT '大调=1/小调=0',
  speechiness      DOUBLE  COMMENT '语音度 0-1',
  acousticness     DOUBLE  COMMENT '原声度 0-1',
  instrumentalness DOUBLE  COMMENT '器乐度 0-1',
  liveness         DOUBLE  COMMENT '现场感 0-1',
  valence          DOUBLE  COMMENT '情绪效价 0-1',
  tempo            DOUBLE  COMMENT '速度(BPM)',
  time_signature   INT     COMMENT '拍号'
)
ROW FORMAT DELIMITED
  FIELDS TERMINATED BY '\t'
  LINES TERMINATED BY '\n'
STORED AS TEXTFILE
LOCATION '/music_project/songs'
TBLPROPERTIES ('skip.header.line.count'='0');

-- 注意：LOCATION 必须指向只含 songs.tsv 的独立目录 /music_project/songs，
-- 不能指向 /music_project/preprocessed（该目录下还有 tracks.tsv，
-- Hive 外部表会读入整个目录的所有文件，导致行数翻倍、track_id 重复）。
