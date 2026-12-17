# -*- coding: utf-8 -*-
"""
大作业：Spotify 音乐数据 · 本地图表生成
环境：Week3 (Python 3.9.25, matplotlib 3.9.4)
运行：/d/ANACONDA/envs/Week3/python.exe make_charts.py
输出：charts/ 目录下 5 张 PNG，供报告和 PPT 使用
主题：流派画像与音乐推荐
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd
import os

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

# ---- 配色（浅色主题，统一风格）----
SURFACE   = "#fcfcfb"
INK       = "#0b0b0b"
SECONDARY = "#52514e"
MUTED     = "#898781"
GRID      = "#e1e0d9"
AXIS      = "#c3c2b7"
BLUE      = "#2a78d6"
RED       = "#e34948"
GREEN     = "#1f9d5c"
ORANGE    = "#e08a2e"
BLUE_L    = "#cde2fb"
BLUE_D    = "#0d366b"

plt.rcParams["figure.facecolor"] = SURFACE
plt.rcParams["axes.facecolor"] = SURFACE
plt.rcParams["axes.edgecolor"] = AXIS
plt.rcParams["axes.labelcolor"] = INK
plt.rcParams["text.color"] = INK
plt.rcParams["xtick.color"] = SECONDARY
plt.rcParams["ytick.color"] = SECONDARY
plt.rcParams["grid.color"] = GRID
plt.rcParams["grid.linewidth"] = 0.8

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(OUT, exist_ok=True)

def style_ax(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS)
    ax.grid(axis="x", alpha=0.6)
    ax.set_axisbelow(True)

# ============ 读取数据 ============
SRC = r"E:/大数据处理/大数据作业二/music_project/dataset.csv"
df = pd.read_csv(SRC)
# 去掉无名字段的行号列（第 0 列）
df = df.drop(columns=df.columns[0])
print("原始数据:", df.shape)

# ============ 图1：情绪分类分布（valence 分档）============
def mood(v):
    if v >= 0.66: return "快乐/积极"
    if v >= 0.33: return "中性"
    return "忧郁/消极"

df["mood"] = df["valence"].apply(mood)
mood_cnt = df["mood"].value_counts().reindex(["快乐/积极", "中性", "忧郁/消极"])
colors = [ORANGE, BLUE, GREEN]

fig, ax = plt.subplots(figsize=(6.5, 4.2))
bars = ax.bar(mood_cnt.index, mood_cnt.values, color=colors, width=0.55)
ymax = mood_cnt.max() * 1.12
ax.set_ylim(0, ymax)
for i, c in enumerate(mood_cnt.values):
    ax.text(i, c + mood_cnt.max() * 0.02, f"{c:,}\n{c/mood_cnt.sum()*100:.1f}%",
            ha="center", va="bottom", color=SECONDARY, fontsize=9)
ax.set_xlabel("情绪类别（按 valence 情绪效价分档）")
ax.set_ylabel("歌曲数")
ax.set_title("歌曲情绪分布（valence 分三档）", fontsize=12)
style_ax(ax)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "chart1_mood.png"), dpi=170)
plt.close()
print("chart1 done")

# ============ 图2：Top 15 流派歌曲数 ============
df["genre_list"] = df["track_genre"].fillna("").astype(str).str.split(",")
genre_exploded = df.explode("genre_list")
genre_exploded["genre_list"] = genre_exploded["genre_list"].str.strip()
genre_cnt = genre_exploded["genre_list"].value_counts().head(15)

fig, ax = plt.subplots(figsize=(7, 5))
ax.barh(genre_cnt.index[::-1], genre_cnt.values[::-1], color=BLUE, height=0.62)
for i, v in enumerate(genre_cnt.values[::-1]):
    ax.text(v + 300, i, f"{v:,}", va="center", color=SECONDARY, fontsize=8)
ax.set_xlabel("歌曲数（按流派标签计数）")
ax.set_title("歌曲数最多的 15 个流派", fontsize=12)
style_ax(ax)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "chart2_genre_cnt.png"), dpi=170)
plt.close()
print("chart2 done")

# ============ 图3：Top 10 流派平均流行度（含能量）============
gp = genre_exploded.groupby("genre_list").agg(
    song_cnt=("track_id", "count"),
    avg_pop=("popularity", "mean"),
    avg_energy=("energy", "mean"),
).query("song_cnt >= 100")
top_pop = gp.sort_values("avg_pop", ascending=False).head(10)

x = np.arange(len(top_pop))
w = 0.38
fig, ax = plt.subplots(figsize=(8, 4.8))
b1 = ax.bar(x - w/2, top_pop["avg_pop"], width=w, color=BLUE, label="平均流行度")
b2 = ax.bar(x + w/2, top_pop["avg_energy"]*100, width=w, color=ORANGE, label="平均能量(×100)")
for xi, v in zip(x, top_pop["avg_pop"]):
    ax.text(xi - w/2, v + 0.8, f"{v:.0f}", ha="center", va="bottom", color=SECONDARY, fontsize=7)
for xi, v in zip(x, top_pop["avg_energy"]*100):
    ax.text(xi + w/2, v + 0.8, f"{v/100:.2f}", ha="center", va="bottom", color=SECONDARY, fontsize=7)
ax.set_xticks(x)
ax.set_xticklabels(top_pop.index, rotation=40, ha="right", fontsize=8)
ax.set_ylim(0, max(top_pop["avg_pop"].max(), (top_pop["avg_energy"]*100).max()) * 1.15)
ax.set_ylabel("平均流行度 / 平均能量")
ax.set_title("平均流行度最高的 10 个流派（歌曲数≥100）", fontsize=12)
ax.legend(frameon=False)
style_ax(ax)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "chart3_top_pop_genres.png"), dpi=170)
plt.close()
print("chart3 done")

# ============ 图4：能量 vs 律动 散点（按流行度着色）============
sample = df.sample(6000, random_state=42)
cmap = LinearSegmentedColormap.from_list("blue_seq", [BLUE_L, BLUE_D])
fig, ax = plt.subplots(figsize=(7, 5))
sc = ax.scatter(sample["energy"], sample["danceability"],
                c=sample["popularity"], cmap=cmap, s=10, alpha=0.45, linewidths=0)
cb = plt.colorbar(sc, ax=ax, pad=0.02)
cb.set_label("流行度 popularity", fontsize=9)
cb.ax.tick_params(labelsize=8)
ax.set_xlabel("能量 energy")
ax.set_ylabel("律动感 danceability")
ax.set_title("能量–律动感分布（颜色=流行度，标注推荐区域）", fontsize=12)
# 标注推荐区域：高能量高律动（运动）
ax.axhline(0.7, color=RED, linewidth=1, linestyle="--", alpha=0.7)
ax.axvline(0.8, color=RED, linewidth=1, linestyle="--", alpha=0.7)
ax.text(0.83, 0.82, "运动推荐区", color=RED, fontsize=9)
style_ax(ax)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "chart4_scatter_recommend.png"), dpi=170)
plt.close()
print("chart4 done")

# ============ 图5：各音频特征与流行度相关性 ============
feat_cols = ["duration_ms", "danceability", "energy", "loudness",
             "speechiness", "acousticness", "instrumentalness",
             "liveness", "valence", "tempo"]
feat_names = ["时长", "律动感", "能量", "响度", "语音度",
              "原声度", "器乐度", "现场感", "情绪效价", "速度"]
r = [df["popularity"].corr(df[c]) for c in feat_cols]
order = np.argsort(r)
feat_names = [feat_names[i] for i in order]
r = [r[i] for i in order]
colors = [BLUE if v >= 0 else RED for v in r]

fig, ax = plt.subplots(figsize=(7, 4.6))
ax.barh(feat_names, r, color=colors, height=0.6)
ax.axvline(0, color=AXIS, linewidth=1)
for i, v in enumerate(r):
    ax.text(v + (0.002 if v >= 0 else -0.002), i, f"{v:+.3f}",
            va="center", ha="left" if v >= 0 else "right",
            color=SECONDARY, fontsize=8)
ax.set_xlabel("与流行度的 Pearson 相关系数 r")
ax.set_title("各音频特征与流行度的相关性（正=蓝，负=红）", fontsize=12)
style_ax(ax)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "chart5_correlation.png"), dpi=170)
plt.close()
print("chart5 done")

print("ALL CHARTS DONE ->", OUT)
