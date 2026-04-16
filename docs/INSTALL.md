# Coser视频自动化处理工具 - 安装部署文档

## 目录
- [1. 依赖安装指南](#1-依赖安装指南)
- [2. 环境配置指南](#2-环境配置指南)
- [3. 单节点部署指南](#3-单节点部署指南)
- [4. 集群部署指南](#4-集群部署指南)
- [5. 常见问题解答](#5-常见问题解答)

---

## 1. 依赖安装指南

### 1.1 系统要求

| 项目 | 最低要求 | 推荐配置 |
|------|----------|----------|
| 操作系统 | Windows 10+, Linux, macOS | Linux (Ubuntu 20.04+) |
| Python | 3.8+ | 3.10 |
| 内存 | 8GB | 16GB+ |
| 磁盘 | 10GB 可用空间 | 50GB+ SSD |

### 1.2 Python虚拟环境配置（推荐）

为了避免与本地已有的Python环境冲突，强烈建议使用虚拟环境：

**Linux/macOS:**
```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖到虚拟环境
pip install -r requirements.txt

# 使用完成后退出虚拟环境
deactivate
```

**Windows (PowerShell):**
```powershell
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 如果遇到执行策略错误，先运行：
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 安装依赖到虚拟环境
pip install -r requirements.txt

# 使用完成后退出虚拟环境
deactivate
```

**Windows (CMD):**
```cmd
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate.bat

# 安装依赖到虚拟环境
pip install -r requirements.txt

# 使用完成后退出虚拟环境
deactivate
```

**虚拟环境优势:**
- 完全隔离，不影响本地Python环境
- 可以轻松删除整个venv目录清理
- 不同项目可以使用不同版本的依赖
- 便于依赖管理和版本控制

```bash
# 进入项目目录
cd coser_video_tool

# 安装所有依赖
pip install -r requirements.txt
```

### 1.3 在虚拟环境中安装依赖

激活虚拟环境后，安装所有依赖：

```bash
# 确保虚拟环境已激活
# (venv) 标识符应出现在命令行提示符前

# 安装所有依赖
pip install -r requirements.txt
```

### 1.4 Decord 安装

Decord 是视频解码引擎，需要单独安装：

**Linux/macOS:**
```bash
pip install decord
```

**Windows:**
```bash
# 推荐使用预编译的wheel包
pip install decord -i https://pypi.org/simple
```

**如果安装失败，请从源码编译:**
```bash
git clone https://github.com/dmlc/decord.git
cd decord
python setup.py install
```

### 1.5 OpenCV 安装

OpenCV 已包含在 requirements.txt 中，如需手动安装：

```bash
pip install opencv-python
```

### 1.6 RoboWheel 安装（可选）

RoboWheel 是专业的姿态检测引擎，提供更准确的轨迹生成：

```bash
pip install robowheel
```

**注意**: RoboWheel 可能需要额外的依赖和配置，请参考官方文档。

**后备方案**: 如果未安装 RoboWheel，系统会自动使用 OpenCV HOG 检测器作为后备方案。

### 1.7 PySpark 安装（集群模式）

如需使用 Spark 批量处理功能：

```bash
pip install pyspark
```

**注意**: PySpark 需要 Java 环境（JDK 8 或 JDK 11）。

---

## 2. 环境配置指南

### 2.1 Python环境变量

确保 Python 可执行文件在系统 PATH 中：

```bash
# Linux/macOS
export PATH=$PATH:/usr/local/bin/python3

# Windows
# 在系统环境变量中添加 Python 安装路径
```

### 2.2 Java环境（Spark模式）

安装 JDK 8 或 JDK 11：

```bash
# Linux (Ubuntu)
sudo apt-get install openjdk-11-jdk

# macOS
brew install openjdk@11

# Windows
# 下载并安装 Oracle JDK 或 OpenJDK
```

配置 JAVA_HOME 环境变量：

```bash
# Linux/macOS
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk
export PATH=$PATH:$JAVA_HOME/bin

# Windows
# 设置系统环境变量 JAVA_HOME = C:\Program Files\Java\jdk-11
```

### 2.3 Spark环境配置

如需连接远程 Spark 集群，配置 Spark 环境变量：

```bash
# Linux/macOS
export SPARK_HOME=/path/to/spark
export PATH=$PATH:$SPARK_HOME/bin

# Windows
# 设置系统环境变量 SPARK_HOME
```

### 2.4 目录权限

确保以下目录有读写权限：

```bash
# 输入目录
input/

# 输出目录
output/
output/frames/
output/cleaned/
output/tracks/
```

---

## 3. 单节点部署指南

### 3.1 快速开始

```bash
# 1. 克隆或下载项目
cd coser_video_tool

# 2. 安装依赖
pip install -r requirements.txt

# 3. 准备测试视频
# 将视频文件放入 input/ 目录

# 4. 运行单节点模式
python -m standalone.main -i input/video.mp4 -o output
```

### 3.2 目录结构验证

确保以下目录结构完整：

```
coser_video_tool/
├── standalone/
│   ├── extract_frames.py
│   ├── clean_face.py
│   ├── gen_track.py
│   └── main.py
├── common/
│   ├── config.py
│   └── utils.py
├── input/
└── output/
    ├── frames/
    ├── cleaned/
    └── tracks/
```

### 3.3 验证安装

运行验证脚本：

```bash
# 验证依赖
python -c "import decord; import cv2; print('依赖安装成功')"

# 验证模块导入
python -c "from standalone.extract_frames import extract_frames; print('模块导入成功')"
```

---

## 4. 集群部署指南

### 4.1 Spark 集群架构

```
Driver (Master)
    ├── Executor 1 (Worker)
    ├── Executor 2 (Worker)
    └── Executor N (Worker)
```

### 4.2 部署步骤

#### 4.2.1 在所有节点安装依赖

```bash
# 在每个 Worker 节点执行
pip install -r requirements.txt
pip install pyspark
```

#### 4.2.2 配置 Spark Master

```bash
# 启动 Spark Master
$SPARK_HOME/sbin/start-master.sh

# 默认地址: spark://localhost:7077
```

#### 4.2.3 启动 Spark Workers

```bash
# 在每个 Worker 节点执行
$SPARK_HOME/sbin/start-worker.sh spark://<master-host>:7077
```

#### 4.2.4 验证集群状态

访问 Spark Web UI: `http://<master-host>:8080`

#### 4.2.5 运行批量处理

```bash
python -m spark_udf.spark_run \
    -i hdfs://namenode/input/videos \
    -o hdfs://namenode/output \
    --master spark://master-host:7077
```

### 4.3资源配置建议

| 规模 | Executor数量 | 每Executor内存 | 每Executor核心 |
|------|--------------|----------------|----------------|
| 小规模 (10视频) | 2 | 4GB | 2 |
| 中规模 (100视频) | 8 | 8GB | 4 |
| 大规模 (1000+视频) | 20+ | 16GB | 8 |

---

## 5. 常见问题解答

### 5.1 依赖安装问题

**Q: pip install decord 失败？**

A: Windows 用户可能需要从源码编译或使用预编译 wheel：
```bash
pip install decord -i https://pypi.org/simple
```

**Q: OpenCV 导入错误？**

A: 卸载旧版本并重新安装：
```bash
pip uninstall opencv-python opencv-python-headless
pip install opencv-python
```

### 5.2 运行问题

**Q: 抽帧时报错 "VideoReader: cannot open file"？**

A: 检查以下几点：
1. 视频文件格式是否支持（mp4, mov, avi, mkv）
2. 视频文件是否损坏
3. 文件路径中是否包含特殊字符

**Q: 轨迹生成速度很慢？**

A: 轨迹生成是计算密集型任务，可以：
1. 降低图片分辨率
2. 使用 GPU 加速（如果 RoboWheel 支持）
3. 使用 Spark 批量处理并行化

**Q: 内存不足错误？**

A: 调整内存配置：
```bash
# 单节点模式
python -m standalone.main -i video.mp4 -o output

# Spark 模式
python -m spark_udf.spark_run --master "local[*]" \
    --conf spark.driver.memory=8g \
    --conf spark.executor.memory=8g
```

### 5.3 Spark 集群问题

**Q: Worker 连接 Master 失败？**

A: 检查防火墙设置和端口开放：
- Master 默认端口: 7077 (RPC), 8080 (Web UI)
- Worker 默认端口: 8081 (Web UI)

**Q: 任务卡住不执行？**

A: 检查 Spark 日志：
```bash
# 查看 Master 日志
tail -f $SPARK_HOME/logs/spark-*.out

# 查看 Worker 日志
tail -f $SPARK_HOME/work/*/stderr
```

### 5.4 其他问题

**Q: 如何卸载？**

A: 删除项目目录和 Python 包：
```bash
pip uninstall decord opencv-python pyspark
rm -rf coser_video_tool
```

**Q: 如何获取技术支持？**

A: 请提交 Issue 到项目仓库或联系技术支持团队。

---

**文档版本**: v1.0
**最后更新**: 2026-04-16
