"""
Coser视频自动化处理工具 - 统一配置模块
提供默认配置值、配置文件读取、命令行参数解析功能
"""

import os
import json
import argparse
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# 默认目录配置
DEFAULT_INPUT_DIR = str(PROJECT_ROOT / "input")
DEFAULT_OUTPUT_DIR = str(PROJECT_ROOT / "output")
DEFAULT_FRAMES_DIR = str(PROJECT_ROOT / "output" / "frames")
DEFAULT_CLEANED_DIR = str(PROJECT_ROOT / "output" / "cleaned")
DEFAULT_TRACKS_DIR = str(PROJECT_ROOT / "output" / "tracks")

# 支持的视频格式
SUPPORTED_VIDEO_FORMATS = [".mp4", ".mov", ".avi", ".mkv"]

# 支持的图片格式
SUPPORTED_IMAGE_FORMATS = [".png", ".jpg", ".jpeg"]

# 抽帧默认配置
DEFAULT_EXTRACT_CONFIG = {
    "interval": 1,          # 每秒抽帧数
    "start_time": 0.0,      # 起始时间（秒）
    "end_time": None,       # 结束时间（秒），None表示到视频末尾
    "output_format": "png", # 输出图片格式
}

# 清洗默认配置
DEFAULT_CLEAN_CONFIG = {
    "denoise": True,            # 是否去噪
    "denoise_strength": 10,     # 去噪强度（1-100）
    "sharpen": True,            # 是否锐化
    "sharpen_strength": 1.0,    # 锐化强度（0.1-5.0）
    "beauty": True,             # 是否美颜
    "beauty_strength": 30,      # 美颜强度（1-100）
    "brightness_adjust": True,  # 是否亮度调整
    "brightness_target": 128,   # 目标亮度值
}

# 轨迹生成默认配置
DEFAULT_TRACK_CONFIG = {
    "detect_persons": True,     # 是否检测人物
    "detect_joints": True,      # 是否检测关节点
    "detect_gestures": True,    # 是否检测手势
    "confidence_threshold": 0.5,# 置信度阈值
    "visualize": True,          # 是否生成可视化
}


def load_config(config_path):
    """
    从JSON配置文件加载配置

    Args:
        config_path: 配置文件路径

    Returns:
        dict: 配置字典，文件不存在时返回空字典
    """
    if not os.path.exists(config_path):
        return {}
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def merge_config(default_config, user_config):
    """
    合并默认配置和用户配置，用户配置覆盖默认值

    Args:
        default_config: 默认配置字典
        user_config: 用户配置字典

    Returns:
        dict: 合并后的配置字典
    """
    merged = default_config.copy()
    for key, value in user_config.items():
        if key in merged:
            merged[key] = value
    return merged


def parse_args():
    """
    解析命令行参数

    Returns:
        argparse.Namespace: 解析后的参数对象
    """
    parser = argparse.ArgumentParser(
        description="Coser视频自动化处理工具"
    )
    parser.add_argument(
        "-i", "--input",
        type=str,
        default=DEFAULT_INPUT_DIR,
        help=f"输入视频文件或目录路径（默认: {DEFAULT_INPUT_DIR}）"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=DEFAULT_OUTPUT_DIR,
        help=f"输出目录路径（默认: {DEFAULT_OUTPUT_DIR}）"
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=DEFAULT_EXTRACT_CONFIG["interval"],
        help=f"每秒抽帧数（默认: {DEFAULT_EXTRACT_CONFIG['interval']}）"
    )
    parser.add_argument(
        "--start-time",
        type=float,
        default=DEFAULT_EXTRACT_CONFIG["start_time"],
        help="抽帧起始时间，单位秒（默认: 0）"
    )
    parser.add_argument(
        "--end-time",
        type=float,
        default=None,
        help="抽帧结束时间，单位秒（默认: 视频末尾）"
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=["png", "jpg"],
        default=DEFAULT_EXTRACT_CONFIG["output_format"],
        help=f"输出图片格式（默认: {DEFAULT_EXTRACT_CONFIG['output_format']}）"
    )
    parser.add_argument(
        "--no-denoise",
        action="store_true",
        help="禁用去噪处理"
    )
    parser.add_argument(
        "--no-sharpen",
        action="store_true",
        help="禁用锐化处理"
    )
    parser.add_argument(
        "--no-beauty",
        action="store_true",
        help="禁用美颜处理"
    )
    parser.add_argument(
        "--no-brightness",
        action="store_true",
        help="禁用亮度调整"
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="配置文件路径（JSON格式）"
    )
    parser.add_argument(
        "--skip-extract",
        action="store_true",
        help="跳过抽帧步骤"
    )
    parser.add_argument(
        "--skip-clean",
        action="store_true",
        help="跳过清洗步骤"
    )
    parser.add_argument(
        "--skip-track",
        action="store_true",
        help="跳过轨迹生成步骤"
    )
    return parser.parse_args()


def build_config_from_args(args):
    """
    从命令行参数构建配置字典

    Args:
        args: argparse.Namespace 对象

    Returns:
        dict: 包含各模块配置的字典
    """
    extract_config = DEFAULT_EXTRACT_CONFIG.copy()
    extract_config["interval"] = args.interval
    extract_config["start_time"] = args.start_time
    extract_config["end_time"] = args.end_time
    extract_config["output_format"] = args.format

    clean_config = DEFAULT_CLEAN_CONFIG.copy()
    if args.no_denoise:
        clean_config["denoise"] = False
    if args.no_sharpen:
        clean_config["sharpen"] = False
    if args.no_beauty:
        clean_config["beauty"] = False
    if args.no_brightness:
        clean_config["brightness_adjust"] = False

    track_config = DEFAULT_TRACK_CONFIG.copy()

    # 如果指定了配置文件，加载并合并
    if args.config:
        user_config = load_config(args.config)
        if "extract" in user_config:
            extract_config = merge_config(extract_config, user_config["extract"])
        if "clean" in user_config:
            clean_config = merge_config(clean_config, user_config["clean"])
        if "track" in user_config:
            track_config = merge_config(track_config, user_config["track"])

    return {
        "input": args.input,
        "output": args.output,
        "extract": extract_config,
        "clean": clean_config,
        "track": track_config,
        "skip_extract": args.skip_extract,
        "skip_clean": args.skip_clean,
        "skip_track": args.skip_track,
    }
