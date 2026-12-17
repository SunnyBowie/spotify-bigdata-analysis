-- ============================================================
-- 脚本 02：Veracity 数据质量核验（准确性）
-- ============================================================
USE music_db;

-- 总行数
SELECT COUNT(*) AS total_songs FROM songs;

-- 缺失值检查（各列 NULL / 空串计数）
SELECT
  SUM(CASE WHEN track_id IS NULL OR track_id='' THEN 1 ELSE 0 END)         AS null_track_id,
  SUM(CASE WHEN artists IS NULL OR artists='' THEN 1 ELSE 0 END)           AS null_artists,
  SUM(CASE WHEN track_name IS NULL OR track_name='' THEN 1 ELSE 0 END)     AS null_track_name,
  SUM(CASE WHEN popularity IS NULL THEN 1 ELSE 0 END)                      AS null_popularity,
  SUM(CASE WHEN track_genre IS NULL OR track_genre='' THEN 1 ELSE 0 END)   AS null_genre
FROM songs;

-- 数值字段越界检查（danceability/energy 应在 [0,1]）
SELECT
  COUNT(*) AS total,
  SUM(CASE WHEN danceability < 0 OR danceability > 1 THEN 1 ELSE 0 END) AS bad_danceability,
  SUM(CASE WHEN energy < 0 OR energy > 1 THEN 1 ELSE 0 END)             AS bad_energy,
  SUM(CASE WHEN popularity < 0 OR popularity > 100 THEN 1 ELSE 0 END)   AS bad_popularity,
  SUM(CASE WHEN valence < 0 OR valence > 1 THEN 1 ELSE 0 END)           AS bad_valence
FROM songs;

-- 重复 track_id 检查（应为 0）
SELECT COUNT(*) - COUNT(DISTINCT track_id) AS duplicate_ids FROM songs;
