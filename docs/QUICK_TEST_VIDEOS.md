# 快速获取测试视频指南

## 问题说明

之前提到的专业数据集（Human3.6M、MPII等）无法直接下载，原因：
1. 需要注册账号和申请许可
2. 文件体积巨大（几十GB）
3. 当前环境网络受限

## 解决方案

以下提供**可以直接下载**的测试视频资源：

---

## 方案1：使用公开测试视频（推荐）

### Google Test Videos
这些是Google用于测试的公开视频，可以直接下载：

```bash
# 下载示例1：Big Buck Bunny（经典测试视频）
curl -L -o input/big_buck_bunny.mp4 "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"

# 下载示例2：Elephants Dream
curl -L -o input/elephants_dream.mp4 "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4"

# 下载示例3：For Bigger Blazes
curl -L -o input/for_bigger_blazes.mp4 "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"

# 下载示例4：For Bigger Escapes
curl -L -o input/for_bigger_escapes.mp4 "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4"

# 下载示例5：For Bigger Fun
curl -L -o input/for_bigger_fun.mp4 "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4"
```

### Pexels 免费视频库
Pexels提供大量免费的高质量视频，无需注册：

```bash
# 下载示例：人物行走视频
curl -L -o input/person_walking.mp4 "https://videos.pexels.com/video-files/5432766/5432766-uhd_2560_1440_25fps.mp4"

# 下载示例：人物挥手
curl -L -o input/person_waving.mp4 "https://videos.pexels.com/video-files/6145393/6145393-uhd_2560_1440_30fps.mp4"

# 下载示例：人物跑步
curl -L -o input/person_running.mp4 "https://videos.pexels.com/video-files/5386764/5386764-uhd_2560_1440_30fps.mp4"
```

**注意**: Pexels的URL可能会变化，建议访问官网搜索最新链接。

---

## 方案2：使用Python脚本下载

创建下载脚本 `download_test_videos.py`:

```python
"""
下载测试视频脚本
"""
import urllib.request
import os

def download_video(url, output_path):
    """下载视频文件"""
    try:
        print(f"正在下载: {output_path}")
        urllib.request.urlretrieve(url, output_path)
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        print(f"下载完成: {file_size:.2f} MB")
        return True
    except Exception as e:
        print(f"下载失败: {e}")
        return False

# 测试视频列表
test_videos = [
    {
        "name": "big_buck_bunny.mp4",
        "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        "description": "经典测试视频 - 兔子动画"
    },
    {
        "name": "elephants_dream.mp4",
        "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
        "description": "开源动画电影"
    },
    {
        "name": "for_bigger_blazes.mp4",
        "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
        "description": "动作场景"
    },
]

# 创建输出目录
os.makedirs('input', exist_ok=True)

# 下载视频
for video in test_videos:
    output_path = os.path.join('input', video['name'])
    if not os.path.exists(output_path):
        print(f"\n下载: {video['description']}")
        download_video(video['url'], output_path)
    else:
        print(f"\n跳过: {video['name']} (已存在)")

print("\n所有视频下载完成！")
```

运行脚本：
```bash
python download_test_videos.py
```

---

## 方案3：使用YouTube下载工具

### 安装 youtube-dl 或 yt-dlp

```bash
# 安装 yt-dlp（推荐，更新更频繁）
pip install yt-dlp

# 或安装 youtube-dl
pip install youtube-dl
```

### 下载测试视频

```bash
# 下载OpenPose演示视频
yt-dlp -o input/openpose_demo.mp4 "https://www.youtube.com/watch?v=h7l0fGJq-0o"

# 下载MediaPipe演示视频
yt-dlp -o input/mediapipe_demo.mp4 "https://www.youtube.com/watch?v=ASzZTITYTlU"

# 下载人体动作视频
yt-dlp -o input/human_action.mp4 "https://www.youtube.com/watch?v=K6eMf3V3R0M"
```

### 批量下载

创建 `youtube_videos.txt`:
```
https://www.youtube.com/watch?v=h7l0fGJq-0o
https://www.youtube.com/watch?v=ASzZTITYTlU
https://www.youtube.com/watch?v=K6eMf3V3R0M
```

批量下载：
```bash
yt-dlp -a youtube_videos.txt -o "input/%(title)s.%(ext)s"
```

---

## 方案4：使用浏览器下载

### 步骤：
1. 访问以下网站：
   - https://www.pexels.com/videos/
   - https://pixabay.com/videos/
   - https://mixkit.co/free-stock-video/

2. 搜索关键词：
   - "person walking"
   - "human motion"
   - "gesture"
   - "action"

3. 下载视频到 `input/` 目录

### 推荐搜索词：
- person walking
- human running
- hand waving
- body movement
- dance
- exercise
- yoga

---

## 方案5：使用FFmpeg截取视频片段

如果您有长视频，可以使用FFmpeg截取包含动作的片段：

```bash
# 截取10-20秒的片段
ffmpeg -i input/long_video.mp4 -ss 00:00:10 -t 00:00:10 -c copy input/clip.mp4

# 截取多个片段
ffmpeg -i input/long_video.mp4 -ss 00:00:05 -t 00:00:05 -c copy input/clip1.mp4
ffmpeg -i input/long_video.mp4 -ss 00:00:15 -t 00:00:05 -c copy input/clip2.mp4
ffmpeg -i input/long_video.mp4 -ss 00:00:25 -t 00:00:05 -c copy input/clip3.mp4
```

---

## 快速测试命令

下载视频后，立即测试：

```bash
# 测试1：基本功能
python -m standalone.main -i input/big_buck_bunny.mp4 -o output

# 测试2：调整抽帧间隔
python -m standalone.main -i input/elephants_dream.mp4 -o output --interval 0.5

# 测试3：指定时间范围
python -m standalone.main -i input/for_bigger_blazes.mp4 -o output --start-time 5 --end-time 15

# 测试4：禁用某些步骤
python -m standalone.main -i input/for_bigger_fun.mp4 -o output --skip-track
```

---

## 常见问题

### Q1: curl下载失败怎么办？
**A**: 尝试使用Python脚本或浏览器下载。

### Q2: YouTube下载失败？
**A**:
1. 更新 yt-dlp: `pip install --upgrade yt-dlp`
2. 检查网络连接
3. 尝试其他视频源

### Q3: 下载的视频格式不支持？
**A**: 使用FFmpeg转换：
```bash
ffmpeg -i input/video.mov -c:v libx264 -c:a aac input/video.mp4
```

### Q4: 视频太大怎么办？
**A**: 压缩或截取片段：
```bash
# 压缩
ffmpeg -i input/large.mp4 -crf 28 input/compressed.mp4

# 截取片段
ffmpeg -i input/large.mp4 -ss 0 -t 30 output/clip.mp4
```

---

## 推荐的测试视频组合

### 组合1：基础测试
- big_buck_bunny.mp4 (动画)
- elephants_dream.mp4 (动画)
- for_bigger_blazes.mp4 (动作场景)

### 组合2：真实人物测试
- person_walking.mp4 (行走)
- person_waving.mp4 (挥手)
- person_running.mp4 (跑步)

### 组合3：多样化测试
- 动画视频
- 真实人物视频
- 不同动作类型
- 不同时长

---

**文档版本**: v1.0
**最后更新**: 2026-04-16
