# Coser视频自动化处理工具 - 使用说明文档

## 目录
- [1. 单节点使用说明](#1-单节点使用说明)
- [2. 集群使用说明](#2-集群使用说明)
- [3. 配置参数说明](#3-配置参数说明)
- [4. 示例代码](#4-示例代码)
- [5. 最佳实践建议](#5-最佳实践建议)

---

## 1. 单节点使用说明

### 1.1 环境准备

**激活虚拟环境（推荐）:**

```bash
# Linux/macOS
source venv/bin/activate

# Windows PowerShell
.\venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate.bat
```

**确认虚拟环境已激活:**
命令行提示符前应显示 `(venv)` 标识符。

**验证安装:**
```bash
python -c "import decord; import cv2; print('依赖安装成功')"
```

### 1.2 基本用法

#### 处理单个视频

```bash
python -m standalone.main -i input/video.mp4 -o output
```

#### 批量处理目录中的视频

```bash
python -m standalone.main -i input/ -o output
```

### 1.3 命令行参数

| 参数 | 简写 | 类型 | 默认值 | 说明 |
|------|------|------|--------|------|
| --input | -i | string | ./input | 输入视频文件或目录 |
| --output | -o | string | ./output | 输出目录 |
| --interval | - | float | 1.0 | 每秒抽帧数 |
| --start-time | - | float | 0.0 | 抽帧起始时间（秒） |
| --end-time | - | float | None | 抽帧结束时间（秒） |
| --format | - | string | png | 输出图片格式（png/jpg） |
| --no-denoise | - | flag | False | 禁用去噪处理 |
| --no-sharpen | - | flag | False | 禁用锐化处理 |
| --no-beauty | - | flag | False | 禁用美颜处理 |
| --no-brightness | - | flag | False | 禁用亮度调整 |
| --config | - | string | None | 配置文件路径（JSON） |
| --skip-extract | - | flag | False | 跳过抽帧步骤 |
| --skip-clean | - | flag | False | 跳过清洗步骤 |
| --skip-track | - | flag | False | 跳过轨迹生成 |

### 1.4 使用示例

#### 示例1：基本处理

```bash
python -m standalone.main -i video.mp4 -o output
```

#### 示例2：调整抽帧间隔

```bash
# 每2秒抽1帧
python -m standalone.main -i video.mp4 -o output --interval 0.5

# 每秒抽2帧
python -m standalone.main -i video.mp4 -o output --interval 2
```

#### 示例3：指定时间范围

```bash
# 只处理视频的10-30秒部分
python -m standalone.main -i video.mp4 -o output --start-time 10 --end-time 30
```

#### 示例4：禁用某些处理步骤

```bash
# 禁用美颜和亮度调整
python -m standalone.main -i video.mp4 -o output --no-beauty --no-brightness

# 只做抽帧，跳过清洗和轨迹
python -m standalone.main -i video.mp4 -o output --skip-clean --skip-track
```

#### 示例5：使用配置文件

创建配置文件 `config.json`：

```json
{
  "extract": {
    "interval": 1.5,
    "output_format": "jpg"
  },
  "clean": {
    "denoise_strength": 15,
    "beauty_strength": 40
  },
  "track": {
    "confidence_threshold": 0.6,
    "visualize": true
  }
}
```

使用配置文件：

```bash
python -m standalone.main -i video.mp4 -o output --config config.json
```

### 1.5 输出目录结构

```
output/
├── frames/                # 抽帧输出
│   └── video_name/
│       ├── frame_0001.png
│       ├── frame_0002.png
│       └── ...
├── cleaned/               # 清洗后图片
│   └── video_name/
│       ├── frame_0001.png
│       ├── frame_0002.png
│       └── ...
└── tracks/                # 轨迹输出
    └── video_name/
        ├── tracks.json
        └── visualize/
            ├── vis_frame_0001.png
            ├── vis_frame_0002.png
            └── track_overview.png
```

---

## 2. 集群使用说明

### 2.1 基本用法

#### 本地Spark模式（测试用）

```bash
python -m spark_udf.spark_run -i input/ -o output --master local[*]
```

#### 连接Spark集群

```bash
python -m spark_udf.spark_run \
    -i hdfs://namenode/input/videos \
    -o hdfs://namenode/output \
    --master spark://master-host:7077
```

### 2.2 命令行参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| --input | string | ./input | 输入视频目录 |
| --output | string | ./output | 输出目录 |
| --master | string | local[*] | Spark Master地址 |
| --config | string | None | 配置文件路径（JSON） |

### 2.3 使用示例

#### 示例1：本地Spark批量处理

```bash
python -m spark_udf.spark_run -i input/ -o output --master local[4]
```

#### 示例2：连接远程集群

```bash
python -m spark_udf.spark_run \
    -i /data/videos \
    -o /data/output \
    --master spark://spark-master:7077
```

### 2.4 Spark Web UI

运行时可以通过 Web UI 监控任务状态：
- 默认地址: `http://<driver-host>:4040`
- Master UI: `http://<master-host>:8080`

---

## 3. 配置参数说明

### 3.1 抽帧配置 (extract)

| 参数 | 类型 | 默认值 | 范围 | 说明 |
|------|------|--------|------|------|
| interval | float | 1.0 | 0.1-30 | 每秒抽帧数 |
| start_time | float | 0.0 | ≥0 | 抽帧起始时间（秒） |
| end_time | float | None | ≥0 | 抽帧结束时间（秒） |
| output_format | string | "png" | png/jpg | 输出图片格式 |

### 3.2 清洗配置 (clean)

| 参数 | 类型 | 默认值 | 范围 | 说明 |
|------|------|--------|------|------|
| denoise | bool | True | - | 是否去噪 |
| denoise_strength | int | 10 | 1-100 | 去噪强度 |
| sharpen | bool | True | - | 是否锐化 |
| sharpen_strength | float | 1.0 | 0.1-5.0 | 锐化强度 |
| beauty | bool | True | - | 是否美颜 |
| beauty_strength | int | 30 | 1-100 | 美颜强度 |
| brightness_adjust | bool | True | - | 是否亮度调整 |
| brightness_target | int | 128 | 0-255 | 目标亮度值 |

### 3.3 轨迹配置 (track)

| 参数 | 类型 | 默认值 | 范围 | 说明 |
|------|------|--------|------|------|
| detect_persons | bool | True | - | 是否检测人物 |
| detect_joints | bool | True | - | 是否检测关节点 |
| detect_gestures | bool | True | - | 是否检测手势 |
| confidence_threshold | float | 0.5 | 0-1 | 置信度阈值 |
| visualize | bool | True | - | 是否生成可视化 |

---

## 4. 示例代码

### 4.1 Python脚本调用

```python
import sys
sys.path.insert(0, 'coser_video_tool')

from standalone.extract_frames import extract_frames
from standalone.clean_face import clean_face
from standalone.gen_track import gen_track

# 抽帧
frames = extract_frames('input/video.mp4', 'output/frames', {
    'interval': 1.0,
    'output_format': 'png'
})

# 清洗
cleaned = clean_face('output/frames/video', 'output/cleaned/video', {
    'denoise': True,
    'beauty': True
})

# 轨迹生成
tracks = gen_track('output/cleaned/video', 'output/tracks/video', {
    'visualize': True
})
```

### 4.2 批量处理脚本

```python
import os
from common.utils import list_video_files, get_video_name
from standalone.main import process_single_video

# 获取所有视频
video_files = list_video_files('input/')

# 逐个处理
for video_path in video_files:
    result = process_single_video(
        video_path,
        'output',
        config={'extract': {'interval': 2.0}}
    )
    print(f"处理完成: {result['video_name']}")
```

---

## 5. 最佳实践建议

### 5.1 性能优化

1. **合理设置抽帧间隔**
   - 短视频（<30秒）：interval=2.0
   - 中等视频（30s-5min）：interval=1.0
   - 长视频（>5min）：interval=0.5

2. **批量处理使用Spark模式**
   - 单个视频：使用单节点模式
   - 10-100个视频：使用本地Spark模式
   - 100+个视频：使用集群Spark模式

3. **调整清洗参数**
   - 高质量视频：降低清洗强度
   - 低质量视频：提高去噪和锐化强度

### 5.2 资源管理

1. **内存管理**
   - 大视频文件：降低抽帧间隔
   - 批量处理：限制并发数
   - Spark模式：合理分配Executor内存

2. **磁盘空间**
   - 定期清理临时文件
   - 使用压缩格式（jpg）节省空间
   - 处理完成后删除中间文件

### 5.3 故障处理

1. **错误重试**
   - 网络错误：重试3次
   - 视频损坏：跳过并记录日志
   - 内存不足：降低批次大小

2. **日志记录**
   - 保留详细日志便于排查问题
   - 定期归档旧日志
   - 监控关键指标（处理时间、成功率）

### 5.4 安全建议

1. **输入验证**
   - 检查视频文件格式
   - 验证文件完整性
   - 限制处理文件大小

2. **权限控制**
   - 限制输出目录权限
   - 定期备份重要数据
   - 使用用户隔离执行

---

**文档版本**: v1.0
**最后更新**: 2026-04-16
