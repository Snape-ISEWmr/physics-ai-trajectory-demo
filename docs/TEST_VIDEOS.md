# 测试视频获取指南

## 当前测试视频

项目已包含以下测试视频：

1. **video.mp4** - 原始测试视频
2. **test_video.mp4** - 生成的简单动画视频（10秒）
3. **robot_motion.mp4** - 生成的机器人运动视频（15秒）

这些视频用于验证项目的基本功能，但由于是生成的人工图形，OpenCV HOG检测器可能无法有效检测到人物。

---

## 推荐的测试视频来源

### 1. 公开数据集

#### Human3.6M 数据集
- **描述**: 专业的3D人体动作捕捉数据集
- **内容**: 包含多种动作（行走、挥手、坐下等）
- **获取**: https://vision.imar.ro/human3.6m/

#### MPII Human Pose Dataset
- **描述**: 人体姿态估计数据集
- **内容**: 包含超过25,000张标注图片和视频
- **获取**: http://human-pose.mpi-inf.mpg.de/

#### COCO Keypoint Detection
- **描述**: 大规模人体关键点检测数据集
- **内容**: 包含超过33万张标注图片
- **获取**: https://cocodataset.org/#keypoints-2020

### 2. 视频网站

#### YouTube
搜索关键词：
- "robot motion capture"
- "human action recognition"
- "pose estimation demo"
- "walking animation"
- "gesture recognition"

推荐频道：
- **CMU Graphics Lab** - 高质量动作捕捉数据
- **NVIDIA Research** - AI视觉研究视频
- **OpenAI** - 机器人研究视频

#### Vimeo
搜索关键词：
- "motion graphics"
- "character animation"
- "3D character rigging"

### 3. 开源项目

#### OpenPose 示例视频
- **描述**: OpenPose姿态估计库的测试视频
- **内容**: 真实人体动作视频
- **获取**: https://github.com/CMU-Perceptual-Computing-Lab/openpose

#### MediaPipe 示例视频
- **描述**: Google的机器学习管道示例
- **内容**: 手势、姿态检测演示
- **获取**: https://github.com/google/mediapipe

### 4. 机器人制造商

#### Boston Dynamics
- **描述**: 著名的机器人公司
- **内容**: Atlas、Spot等机器人的运动视频
- **获取**: https://www.bostondynamics.com/videos

#### Toyota Research Institute
- **描述**: 机器人研究视频
- **内容**: 人机协作、动作学习
- **获取**: https://www.tri.global/videos

---

## 视频要求

为了获得最佳的轨迹生成效果，测试视频应满足以下条件：

### 必要条件
- ✅ 格式：MP4、MOV、AVI、MKV
- ✅ 分辨率：至少 480p，推荐 720p 或 1080p
- ✅ 帧率：至少 24fps，推荐 30fps
- ✅ 时长：5-30秒（用于快速测试）

### 推荐条件
- ✅ 人物清晰可见，无严重遮挡
- ✅ 光照均匀，避免过暗或过亮
- ✅ 背景简洁，避免复杂干扰
- ✅ 动作明显，如行走、挥手、跳跃等
- ✅ 人物在画面中占比适中（20%-50%）

### 避免的情况
- ❌ 人物过小或过远
- ❌ 严重遮挡或模糊
- ❌ 复杂动态背景
- ❌ 极端光照条件
- ❌ 快速运动导致模糊

---

## 下载和准备

### 下载方法

#### 方法1：直接下载
```bash
# 使用curl
curl -L -o test_video.mp4 "视频URL"

# 使用wget
wget -O test_video.mp4 "视频URL"

# 使用Python
python -c "import urllib.request; urllib.request.urlretrieve('视频URL', 'test_video.mp4')"
```

#### 方法2：使用下载工具
- **Internet Download Manager (IDM)** - Windows
- **DownThemAll!** - Firefox插件
- **YouTube-DL** - 命令行工具

### 视频转换（如需要）

如果视频格式不支持，可以使用FFmpeg转换：

```bash
# 转换为MP4
ffmpeg -i input.mov -c:v libx264 -c:a aac output.mp4

# 调整分辨率
ffmpeg -i input.mp4 -vf scale=1280:720 output_720p.mp4

# 调整帧率
ffmpeg -i input.mp4 -r 30 output_30fps.mp4

# 提取片段
ffmpeg -i input.mp4 -ss 00:00:10 -t 00:00:20 -c copy output_clip.mp4
```

---

## 测试流程

### 1. 准备视频
```bash
# 将视频放入input目录
cp /path/to/your/video.mp4 input/
```

### 2. 运行处理
```bash
# 单节点模式
python -m standalone.main -i input/video.mp4 -o output

# 调整抽帧间隔
python -m standalone.main -i input/video.mp4 -o output --interval 0.5
```

### 3. 查看结果
```bash
# 查看抽帧输出
ls output/frames/video/

# 查看清洗输出
ls output/cleaned/video/

# 查看轨迹输出
ls output/tracks/video/
```

### 4. 分析轨迹数据
```bash
# 查看轨迹JSON
python -c "import json; print(json.dumps(json.load(open('output/tracks/video/tracks.json')), indent=2))"

# 查看可视化图片
# output/tracks/video/visualize/track_overview.png
```

---

## 常见问题

### Q1: 为什么生成的轨迹点为空？
**A**: 可能的原因：
1. 使用的是OpenCV HOG后备方案，对非真实人体效果有限
2. 视频中人物太小或模糊
3. 光照条件不佳
4. 建议使用真实人体视频或安装RoboWheel

### Q2: 如何提高轨迹检测精度？
**A**:
1. 使用高质量、清晰的视频
2. 安装RoboWheel引擎（专业版本）
3. 调整置信度阈值参数
4. 使用更高分辨率的视频

### Q3: 支持多人物检测吗？
**A**: 是的，支持多人物检测和轨迹分离。每个检测到的人物都会有独立的轨迹。

### Q4: 可以处理实时视频流吗？
**A**: 当前版本主要处理离线视频文件。如需实时处理，需要修改代码以支持摄像头输入。

---

## 推荐测试场景

### 场景1：基本功能测试
- 视频：简单行走视频
- 目标：验证抽帧、清洗、轨迹生成基本流程
- 预期：输出完整的帧图片和轨迹数据

### 场景2：复杂动作测试
- 视频：包含多种动作（挥手、跳跃、转身）
- 目标：验证轨迹生成的准确性
- 预期：轨迹点与实际动作一致

### 场景3：多人物测试
- 视频：包含多个人的场景
- 目标：验证多人物检测和轨迹分离
- 预期：每个人的轨迹独立记录

### 场景4：批量处理测试
- 视频：多个视频文件
- 目标：验证批量处理能力
- 预期：所有视频正确处理，结果分类存储

---

**文档版本**: v1.0
**最后更新**: 2026-04-16
