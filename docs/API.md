# Coser视频自动化处理工具 - API接口文档

## 目录
- [1. 公共模块API](#1-公共模块api)
- [2. 抽帧模块API](#2-抽帧模块api)
- [3. 清洗模块API](#3-清洗模块api)
- [4. 轨迹生成模块API](#4-轨迹生成模块api)
- [5. Spark UDF API](#5-spark-udf-api)

---

## 1. 公共模块API

### 1.1 配置模块 (common/config)

#### `parse_args()`

解析命令行参数。

**返回值**: `argparse.Namespace`

```python
from common.config import parse_args

args = parse_args()
print(args.input)      # 输入路径
print(args.interval)   # 抽帧间隔
```

#### `build_config_from_args(args)`

从命令行参数构建配置字典。

**参数**:
- `args`: `argparse.Namespace` 对象

**返回值**: `dict` - 包含各模块配置的字典

```python
from common.config import parse_args, build_config_from_args

args = parse_args()
config = build_config_from_args(args)
# config = {
#     "input": "...",
#     "output": "...",
#     "extract": {...},
#     "clean": {...},
#     "track": {...}
# }
```

#### `load_config(config_path)`

从JSON配置文件加载配置。

**参数**:
- `config_path`: `str` - 配置文件路径

**返回值**: `dict` - 配置字典

```python
from common.config import load_config

config = load_config("config.json")
```

#### `merge_config(default_config, user_config)`

合并默认配置和用户配置。

**参数**:
- `default_config`: `dict` - 默认配置
- `user_config`: `dict` - 用户配置

**返回值**: `dict` - 合并后的配置

```python
from common.config import merge_config, DEFAULT_EXTRACT_CONFIG

merged = merge_config(DEFAULT_EXTRACT_CONFIG, {"interval": 2.0})
```

### 1.2 工具模块 (common/utils)

#### `setup_logger(name, level=logging.INFO, log_file=None)`

配置日志记录器。

**参数**:
- `name`: `str` - 日志记录器名称
- `level`: `int` - 日志级别（默认INFO）
- `log_file`: `str` - 日志文件路径（可选）

**返回值**: `logging.Logger`

```python
from common.utils import setup_logger

logger = setup_logger("my_module", log_file="app.log")
logger.info("日志信息")
```

#### `list_video_files(directory)`

列出目录中所有支持格式的视频文件。

**参数**:
- `directory`: `str` - 目录路径

**返回值**: `list` - 视频文件路径列表

```python
from common.utils import list_video_files

videos = list_video_files("input/")
for video in videos:
    print(video)
```

#### `list_image_files(directory)`

列出目录中所有支持格式的图片文件。

**参数**:
- `directory`: `str` - 目录路径

**返回值**: `list` - 图片文件路径列表

```python
from common.utils import list_image_files

images = list_image_files("output/frames/")
```

#### `get_video_name(video_path)`

获取视频文件名（不含扩展名）。

**参数**:
- `video_path`: `str` - 视频文件路径

**返回值**: `str` - 文件名

```python
from common.utils import get_video_name

name = get_video_name("input/video.mp4")  # 返回 "video"
```

#### `ensure_dir(dir_path)`

确保目录存在，不存在则创建。

**参数**:
- `dir_path`: `str` - 目录路径

**返回值**: `str` - 目录路径

```python
from common.utils import ensure_dir

ensure_dir("output/frames")
```

---

## 2. 抽帧模块API

### 2.1 extract_frames()

从视频中提取关键帧。

**函数签名**:
```python
def extract_frames(video_path, output_dir, config=None):
```

**参数**:
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| video_path | str | 是 | - | 视频文件路径 |
| output_dir | str | 是 | - | 输出目录路径 |
| config | dict | 否 | None | 抽帧配置 |

**config参数说明**:
| 键 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| interval | float | 1.0 | 每秒抽帧数 |
| start_time | float | 0.0 | 起始时间（秒） |
| end_time | float | None | 结束时间（秒） |
| output_format | str | "png" | 输出格式（png/jpg） |

**返回值**: `list` - 输出图片文件路径列表

**异常**:
- `FileNotFoundError` - 视频文件不存在
- `ValueError` - 视频格式不支持或参数无效
- `RuntimeError` - 视频解码失败

**示例**:
```python
from standalone.extract_frames import extract_frames

frames = extract_frames(
    "input/video.mp4",
    "output/frames",
    config={
        "interval": 1.0,
        "output_format": "png"
    }
)
print(f"提取了 {len(frames)} 帧")
```

### 2.2 extract_frames_from_directory()

批量从目录中提取视频帧。

**函数签名**:
```python
def extract_frames_from_directory(input_dir, output_dir, config=None):
```

**参数**:
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| input_dir | str | 是 | - | 输入视频目录路径 |
| output_dir | str | 是 | - | 输出目录路径 |
| config | dict | 否 | None | 抽帧配置 |

**返回值**: `dict` - 视频名到输出文件列表的映射

**示例**:
```python
from standalone.extract_frames import extract_frames_from_directory

results = extract_frames_from_directory("input/", "output/frames")
for video_name, files in results.items():
    print(f"{video_name}: {len(files)} 帧")
```

---

## 3. 清洗模块API

### 3.1 clean_face()

对图片进行画面清洗/美颜处理。

**函数签名**:
```python
def clean_face(input_dir, output_dir, config=None):
```

**参数**:
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| input_dir | str | 是 | - | 输入图片目录路径 |
| output_dir | str | 是 | - | 输出目录路径 |
| config | dict | 否 | None | 清洗配置 |

**config参数说明**:
| 键 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| denoise | bool | True | 是否去噪 |
| denoise_strength | int | 10 | 去噪强度（1-100） |
| sharpen | bool | True | 是否锐化 |
| sharpen_strength | float | 1.0 | 锐化强度（0.1-5.0） |
| beauty | bool | True | 是否美颜 |
| beauty_strength | int | 30 | 美颜强度（1-100） |
| brightness_adjust | bool | True | 是否亮度调整 |
| brightness_target | int | 128 | 目标亮度值（0-255） |

**返回值**: `list` - 输出图片文件路径列表

**异常**:
- `FileNotFoundError` - 输入目录不存在
- `ValueError` - 配置参数无效

**示例**:
```python
from standalone.clean_face import clean_face

cleaned = clean_face(
    "output/frames/video",
    "output/cleaned/video",
    config={
        "denoise": True,
        "beauty": True,
        "beauty_strength": 40
    }
)
print(f"清洗了 {len(cleaned)} 张图片")
```

---

## 4. 轨迹生成模块API

### 4.1 gen_track()

基于清洗后的图片生成人物动作轨迹。

**函数签名**:
```python
def gen_track(input_dir, output_dir, config=None):
```

**参数**:
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| input_dir | str | 是 | - | 输入图片目录路径 |
| output_dir | str | 是 | - | 输出目录路径 |
| config | dict | 否 | None | 轨迹配置 |

**config参数说明**:
| 键 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| detect_persons | bool | True | 是否检测人物 |
| detect_joints | bool | True | 是否检测关节点 |
| detect_gestures | bool | True | 是否检测手势 |
| confidence_threshold | float | 0.5 | 置信度阈值（0-1） |
| visualize | bool | True | 是否生成可视化 |

**返回值**: `dict` - 轨迹数据字典

**轨迹数据结构**:
```python
{
    "body_tracks": [
        {
            "frame_index": 0,
            "person_id": 0,
            "x": 640,
            "y": 360,
            "confidence": 0.95
        },
        ...
    ],
    "joint_tracks": [
        {
            "frame_index": 0,
            "person_id": 0,
            "joint_name": "left_wrist",
            "x": 500,
            "y": 400,
            "confidence": 0.85
        },
        ...
    ],
    "gesture_tracks": [
        {
            "frame_index": 0,
            "person_id": 0,
            "gesture": "wave"
        },
        ...
    ]
}
```

**异常**:
- `FileNotFoundError` - 输入目录不存在

**示例**:
```python
from standalone.gen_track import gen_track

tracks = gen_track(
    "output/cleaned/video",
    "output/tracks/video",
    config={
        "confidence_threshold": 0.6,
        "visualize": True
    }
)
print(f"生成了 {len(tracks['body_tracks'])} 个身体轨迹点")
```

---

## 5. Spark UDF API

### 5.1 udf_extract()

抽帧UDF函数。

**函数签名**:
```python
def udf_extract(video_path, output_dir, config_json=None):
```

**参数**:
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| video_path | str | 是 | - | 视频文件路径 |
| output_dir | str | 是 | - | 输出目录路径 |
| config_json | str | 否 | None | 配置JSON字符串 |

**返回值**: `str` - 结果JSON字符串

**返回值结构**:
```json
{
  "status": "success",
  "video_path": "...",
  "output_files": ["...", ...],
  "frame_count": 180
}
```

### 5.2 udf_clean()

清洗UDF函数。

**函数签名**:
```python
def udf_clean(input_dir, output_dir, config_json=None):
```

**参数**:
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| input_dir | str | 是 | - | 输入图片目录路径 |
| output_dir | str | 是 | - | 输出目录路径 |
| config_json | str | 否 | None | 配置JSON字符串 |

**返回值**: `str` - 结果JSON字符串

### 5.3 udf_track()

轨迹生成UDF函数。

**函数签名**:
```python
def udf_track(input_dir, output_dir, config_json=None):
```

**参数**:
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| input_dir | str | 是 | - | 输入图片目录路径 |
| output_dir | str | 是 | - | 输出目录路径 |
| config_json | str | 否 | None | 配置JSON字符串 |

**返回值**: `str` - 结果JSON字符串

### 5.4 spark_extract_batch()

使用Spark批量执行抽帧。

**函数签名**:
```python
def spark_extract_batch(spark, video_paths, output_dir, config=None):
```

**参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| spark | SparkSession | 是 | Spark会话对象 |
| video_paths | list | 是 | 视频文件路径列表 |
| output_dir | str | 是 | 输出目录 |
| config | dict | 否 | 抽帧配置 |

**返回值**: `DataFrame` - 包含抽帧结果的DataFrame

**示例**:
```python
from pyspark.sql import SparkSession
from spark_udf.udf_extract import spark_extract_batch

spark = SparkSession.builder.appName("BatchExtract").getOrCreate()
video_paths = ["input/video1.mp4", "input/video2.mp4"]

result_df = spark_extract_batch(
    spark,
    video_paths,
    "output/frames",
    config={"interval": 1.0}
)

result_df.show()
spark.stop()
```

---

## 输入输出格式说明

### 输入视频格式

支持的视频格式：
- MP4 (.mp4)
- MOV (.mov)
- AVI (.avi)
- MKV (.mkv)

### 输入图片格式

支持的图片格式：
- PNG (.png)
- JPG (.jpg)
- JPEG (.jpeg)

### 输出格式

**帧图片**:
- 格式: PNG 或 JPG
- 命名: frame_0001.png, frame_0002.png, ...
- 位置: output/frames/<video_name>/

**清洗图片**:
- 格式: PNG 或 JPG
- 命名: 与输入文件同名
- 位置: output/cleaned/<video_name>/

**轨迹数据**:
- 格式: JSON
- 文件: tracks.json
- 位置: output/tracks/<video_name>/

**可视化图片**:
- 格式: PNG
- 帧可视化: vis_frame_0001.png, ...
- 轨迹总览: track_overview.png
- 位置: output/tracks/<video_name>/visualize/

---

**文档版本**: v1.0
**最后更新**: 2026-04-16
