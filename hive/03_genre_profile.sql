-- ============================================================
-- 脚本 03：流派画像分析（Value 的核心）
-- ============================================================
USE music_db;

-- 1) 流派爆炸拆分表：一首歌多流派 → 一行一流派
DROP VIEW IF EXISTS genre_exploded;
CREATE VIEW genre_exploded AS
SELECT track_id, popularity, danceability, energy, valence,
       acousticness, instrumentalness, tempo, loudness,
       genre_tag
FROM songs
LATERAL VIEW explode(split(track_genre, ',')) g AS genre_tag;

-- 2) 各流派歌曲数与平均特征（Top 20 歌曲数最多的流派）
DROP TABLE IF EXISTS genre_profile;
CREATE TABLE genre_profile AS
SELECT
  genre_tag,
  COUNT(*)                              AS song_cnt,
  ROUND(AVG(popularity), 2)             AS avg_popularity,
  ROUND(AVG(danceability), 4)           AS avg_danceability,
  ROUND(AVG(energy), 4)                 AS avg_energy,
  ROUND(AVG(valence), 4)                AS avg_valence,
  ROUND(AVG(acousticness), 4)           AS avg_acousticness,
  ROUND(AVG(instrumentalness), 4)       AS avg_instrumentalness,
  ROUND(AVG(tempo), 2)                  AS avg_tempo,
  ROUND(AVG(loudness), 2)               AS avg_loudness
FROM genre_exploded
WHERE genre_tag IS NOT NULL AND genre_tag != ''
GROUP BY genre_tag
HAVING COUNT(*) >= 100;

SELECT * FROM genre_profile ORDER BY song_cnt DESC LIMIT 20;

-- 3) 平均流行度 Top 10 流派（价值洞察）
SELECT genre_tag, song_cnt, avg_popularity, avg_energy, avg_valence
FROM genre_profile
ORDER BY avg_popularity DESC
LIMIT 10;
