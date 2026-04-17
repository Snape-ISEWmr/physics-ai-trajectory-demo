# 人类动作轨迹数据生成工具

<div align="center">

**人类动作轨迹数据生成工具** 是一个专为具身智能设计的视频自动化处理系统，实现从原始视频到高质量数据集的全流程自动化处理。**

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-stable-brightgreen.svg)]()

</div>

---

## 📖 项目简介
### 核心功能

- 🎥 **视频抽帧** - 使用Decord引擎高效提取视频帧
- ✨ **画面清洗** - 智能去噪、锐化、美颜处理
- 🎯 **轨迹生成** - 自动识别人体动作轨迹（身体/关节/手势）
- 🚀 **分布式处理** - 支持Spark集群批量并行处理
- 📊 **数据可视化** - 生成轨迹可视化图表和JSON数据

### 应用场景

- Coser舞蹈动作数据采集
- AI训练数据集生成
- 视频内容分析与标注
- 动作轨迹研究

---

## 🚀 快速开始

### 环境要求

| 项目 | 最低要求 | 推荐配置 |
|------|----------|----------|
| 操作系统 | Windows 10+, Linux, macOS | Linux (Ubuntu 20.04+) |
| Python | 3.8+ | 3.10 |
| 内存 | 8GB | 16GB+ |
| 磁盘 | 10GB 可用空间 | 50GB+ SSD |

### 安装步骤

```bash
# 1. 克隆项目
git clone <repository-url>
cd physics-ai-trajectory-demo

# 2. 创建虚拟环境（推荐）
python -m venv venv

# 3. 激活虚拟环境
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt
```

### 基本使用

```bash
# 处理单个视频
python standalone/main.py -i input/vedio_wuseng.mp4 -o output/wuseng_dataset --interval 2

# 批量处理目录中的视频
python standalone/main.py -i input/ -o output

# 使用Spark批量处理（需要Java环境）
python spark_udf/spark_run.py -i input/ -o output --master local[*]
```

---

## 📁 项目结构

```
physics-ai-trajectory-demo/
├── common/                    # 公共模块
│   ├── config.py             # 配置管理
│   └── utils.py              # 工具函数
├── standalone/                # 单节点模式
│   ├── extract_frames.py     # 视频抽帧
│   ├── clean_face.py         # 画面清洗
│   ├── gen_track.py          # 轨迹生成
│   └── main.py               # 全流程入口
├── spark_udf/                 # Spark分布式模式
│   ├── udf_extract.py        # 抽帧UDF
│   ├── udf_clean.py          # 清洗UDF
│   ├── udf_track.py          # 轨迹UDF
│   └── spark_run.py          # Spark批量入口
├── docs/                      # 文档目录
│   ├── INSTALL.md            # 安装部署文档
│   ├── USAGE.md              # 使用说明文档
│   └── API.md                # API接口文档
├── input/                     # 输入目录
├── output/                    # 输出目录
├── requirements.txt           # 依赖清单
└── README.md                  # 项目说明（本文档）
```

---

## 🎯 核心功能详解

### 1. 视频抽帧

使用 **Decord** 引擎进行高效视频解码，支持自定义抽帧间隔和时间范围。

**特性:**
- ✅ 高性能解码（GPU加速可选）
- ✅ 自定义抽帧间隔（每秒N帧）
- ✅ 指定时间范围抽帧
- ✅ 输出PNG/JPG格式

**示例:**
```bash
python standalone/main.py -i video.mp4 -o output --interval 2 --start-time 10 --end-time 30
```

### 2. 画面清洗/美颜

使用 **OpenCV** 进行专业图像处理，提升视频质量。

**处理流程:**
- 🔧 **去噪** - 非局部均值去噪算法
- 🔍 **锐化** - 非锐化掩蔽算法
- 💄 **美颜** - 双边滤波磨皮 + 肤色优化
- ☀️ **亮度调整** - 自动优化亮度

**示例:**
```bash
python standalone/main.py -i video.mp4 -o output --denoise-strength 15 --beauty-strength 40
```

### 3. 轨迹生成

支持双引擎：**RoboWheel**（专业）和 **OpenCV HOG**（后备）。

**检测内容:**
- 🏃 **身体轨迹** - 整体移动路径
- 🦴 **关节轨迹** - 14个关键关节点（头部、颈部、肩膀、肘部、手腕、髋部、膝盖、脚踝）
- 👋 **手势轨迹** - 手部动作路径

**输出格式:**
- 📄 `tracks.json` - 结构化轨迹数据
- 🖼️ `track_overview.png` - 轨迹可视化总图
- 📸 `vis_frame_*.png` - 各帧检测结果可视化

**示例:**
```bash
python standalone/main.py -i video.mp4 -o output --confidence-threshold 0.6
```

### 4. 分布式处理

使用 **Apache Spark** 封装UDF，支持批量视频并行处理。

**特性:**
- ✅ 严格UDF封装，无逻辑变更
- ✅ 支持动态资源分配
- ✅ 错误隔离，单任务失败不影响其他任务
- ✅ 实时进度监控

**示例:**
```bash
python spark_udf/spark_run.py -i input/ -o output --master spark://master:7077
```

---

## 📊 输出数据格式

### 目录结构

```
output/
├── frames/                # 原始帧图片
│   └── video_name/
│       ├── frame_0001.png
│       └── ...
├── cleaned/               # 清洗后图片
│   └── video_name/
│       ├── frame_0001.png
│       └── ...
└── tracks/                # 轨迹数据
    └── video_name/
        ├── tracks.json              # 轨迹数据JSON
        └── visualize/              # 可视化结果
            ├── track_overview.png  # 轨迹总览
            └── vis_frame_*.png     # 各帧可视化
```

### tracks.json 格式

```json
{
  "body_tracks": [
    {
      "frame_index": 0,
      "person_id": 0,
      "x": 1013,
      "y": 531,
      "confidence": 3.9
    }
  ],
  "joint_tracks": [
    {
      "frame_index": 0,
      "person_id": 0,
      "joint_name": "head",
      "x": 980,
      "y": 450,
      "confidence": 0.6
    }
  ],
  "gesture_tracks": []
}
```

---

## 📚 文档导航

| 文档 | 说明 |
|------|------|
| [INSTALL.md](docs/INSTALL.md) | 详细的安装部署指南 |
| [USAGE.md](docs/USAGE.md) | 完整的使用说明和示例 |
| [API.md](docs/API.md) | API接口文档 |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | 项目总结和技术栈 |

---

## ⚙️ 配置参数

### 抽帧配置 (extract)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| interval | float | 1.0 | 每秒抽帧数 |
| start_time | float | 0.0 | 抽帧起始时间（秒） |
| end_time | float | None | 抽帧结束时间（秒） |
| output_format | string | "png" | 输出图片格式（png/jpg） |

### 清洗配置 (clean)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| denoise | bool | True | 是否去噪 |
| denoise_strength | int | 10 | 去噪强度（1-100） |
| sharpen | bool | True | 是否锐化 |
| sharpen_strength | float | 1.0 | 锐化强度（0.1-5.0） |
| beauty | bool | True | 是否美颜 |
| beauty_strength | int | 30 | 美颜强度（1-100） |
| brightness_adjust | bool | True | 是否亮度调整 |
| brightness_target | int | 128 | 目标亮度值（0-255） |

### 轨迹配置 (track)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| detect_persons | bool | True | 是否检测人物 |
| detect_joints | bool | True | 是否检测关节点 |
| detect_gestures | bool | True | 是否检测手势 |
| confidence_threshold | float | 0.5 | 置信度阈值（0-1） |
| visualize | bool | True | 是否生成可视化 |

---

## 🎬 使用示例

### 示例1：生成舞蹈轨迹数据集

```bash
# 处理vedio_wuseng.mp4，每2秒抽1帧
python standalone/main.py -i input/vedio_wuseng.mp4 -o output/wuseng_dataset --interval 2
```

**输出结果:**
- 原始帧: 117张
- 清洗图片: 117张
- 身体轨迹点: 535个
- 关节轨迹点: 7,490个
- 处理时间: 约6分钟

### 示例2：批量处理多个视频

```bash
# 处理input目录下所有视频
python standalone/main.py -i input/ -o output --interval 1.5
```

### 示例3：自定义清洗参数

```bash
# 禁用美颜，增强去噪和锐化
python standalone/main.py -i video.mp4 -o output \
  --no-beauty \
  --denoise-strength 20 \
  --sharpen-strength 1.5
```

### 示例4：使用配置文件

创建 `config.json`:
```json
{
  "extract": {
    "interval": 2.0,
    "output_format": "jpg"
  },
  "clean": {
    "denoise_strength": 15,
    "beauty_strength": 40
  },
  "track": {
    "confidence_threshold": 0.6
  }
}
```

运行:
```bash
python standalone/main.py -i video.mp4 -o output --config config.json
```

---

## 🔧 技术栈

| 功能模块 | 技术栈 | 版本 |
|----------|--------|------|
| 视频抽帧 | Decord | 0.6.0+ |
| 图像处理 | OpenCV | 4.8.0+ |
| 轨迹生成 | RoboWheel/OpenCV HOG | - |
| 分布式处理 | Apache Spark (PySpark) | 3.5.0+ |
| 编程语言 | Python | 3.8+ |
| 数据处理 | NumPy | 1.24.0+ |

---

## ⚡ 性能指标

| 视频 | 时长 | 抽帧 | 清洗 | 轨迹 | 总耗时 |
|------|------|------|------|------|--------|
| test_video.mp4 | 10秒 | 0.4秒 | 18.5秒 | 1.0秒 | 19.9秒 |
| vedio_wuseng.mp4 | 58秒 | 8.7秒 | 5分39秒 | 53.2秒 | 6分34秒 |

**平均处理速度**: 约2秒/秒视频时长

---

## ❓ 常见问题

### Q1: pip install decord 失败？

**A:** Windows用户尝试使用预编译wheel:
```bash
pip install decord -i https://pypi.org/simple
```

### Q2: 轨迹生成速度慢？

**A:** 可以:
1. 降低抽帧间隔（如 `--interval 0.5`）
2. 使用Spark批量处理并行化
3. 降低图片分辨率

### Q3: 内存不足错误？

**A:** 调整内存配置:
```bash
# 单节点模式
python standalone/main.py -i video.mp4 -o output

# Spark模式
python spark_udf/spark_run.py --master "local[*]" \
  --conf spark.driver.memory=8g \
  --conf spark.executor.memory=8g
```

### Q4: Spark集群模式需要什么环境？

**A:** 需要Java运行时环境（JDK 8或JDK 11）:
```bash
# 安装OpenJDK 11
sudo apt-get install openjdk-11-jdk
```

更多问题请查看 [INSTALL.md](docs/INSTALL.md#5-常见问题解答)

---

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

### 开发流程

1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 📞 联系方式

- 项目主页: [GitHub Repository](https://github.com/yourusername/physics-ai-trajectory-demo)
- 问题反馈: [Issues](https://github.com/yourusername/physics-ai-trajectory-demo/issues)

---

## 🙏 致谢

感谢以下开源项目：

- [Decord](https://github.com/dmlc/decord) - 高效视频解码库
- [OpenCV](https://opencv.org/) - 计算机视觉库
- [Apache Spark](https://spark.apache.org/) - 大数据分布式处理框架

---

<div align="center">

**如果这个项目对您有帮助，请给一个 ⭐ Star**

Made with ❤️ by CodeArts代码智能体

</div>
