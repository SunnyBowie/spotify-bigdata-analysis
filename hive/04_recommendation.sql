-- ============================================================
-- 脚本 04：音乐推荐分析（Value）
-- ============================================================
USE music_db;

-- 1) 情绪分类：valence（情绪效价）分档
-- 注：Hive 终端输出中文可能显示为 ??（编码问题），这里用英文标签便于截图，
-- 对应关系：happy=快乐/积极, mid=中性, sad=忧郁/消极
DROP VIEW IF EXISTS mood_view;
CREATE VIEW mood_view AS
SELECT *,
  CASE
    WHEN valence >= 0.66 THEN 'happy'
    WHEN valence >= 0.33 THEN 'mid'
    ELSE 'sad'
  END AS mood
FROM songs;

-- 各情绪类别的歌曲数占比
SELECT mood, COUNT(*) AS cnt,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct,
       ROUND(AVG(energy), 4) AS avg_energy,
       ROUND(AVG(valence), 4) AS avg_valence
FROM mood_view
GROUP BY mood;

-- 2) 高能量 + 高律动 的"派对/健身"候选（推荐场景：运动）
SELECT track_id, track_name, artists, track_genre,
       popularity, energy, danceability, valence
FROM songs
WHERE energy >= 0.8 AND danceability >= 0.7 AND popularity >= 60
ORDER BY popularity DESC
LIMIT 10;

-- 3) 高原声 + 低能量的"睡前/放松"候选（推荐场景：助眠）
SELECT track_id, track_name, artists, track_genre,
       popularity, acousticness, energy, valence
FROM songs
WHERE acousticness >= 0.8 AND energy <= 0.4 AND popularity >= 40
ORDER BY popularity DESC
LIMIT 10;

-- 4) 高情绪效价 + 高律动 的"开心推荐"候选
SELECT track_id, track_name, artists, track_genre,
       popularity, valence, danceability, energy
FROM songs
WHERE valence >= 0.8 AND danceability >= 0.7 AND popularity >= 50
ORDER BY popularity DESC
LIMIT 10;
