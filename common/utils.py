"""
Coser视频自动化处理工具 - 通用工具模块
提供文件操作、日志记录等通用工具函数
"""

import os
import sys
import logging
import shutil
from pathlib import Path
from datetime import datetime

from .config import SUPPORTED_VIDEO_FORMATS, SUPPORTED_IMAGE_FORMATS


def setup_logger(name, level=logging.INFO, log_file=None):
    """
    配置并返回日志记录器

    Args:
        name: 日志记录器名称
        level: 日志级别
        log_file: 日志文件路径，None则只输出到控制台

    Returns:
        logging.Logger: 配置好的日志记录器
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # 避免重复添加handler
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # 控制台输出
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件输出
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def ensure_dir(dir_path):
    """
    确保目录存在，不存在则创建

    Args:
        dir_path: 目录路径

    Returns:
        str: 目录路径
    """
    os.makedirs(dir_path, exist_ok=True)
    return dir_path


def list_video_files(directory):
    """
    列出目录中所有支持格式的视频文件

    Args:
        directory: 目录路径

    Returns:
        list: 视频文件路径列表，按文件名排序
    """
    video_files = []
    if not os.path.exists(directory):
        return video_files

    for filename in os.listdir(directory):
        ext = os.path.splitext(filename)[1].lower()
        if ext in SUPPORTED_VIDEO_FORMATS:
            video_files.append(os.path.join(directory, filename))

    return sorted(video_files)


def list_image_files(directory):
    """
    列出目录中所有支持格式的图片文件

    Args:
        directory: 目录路径

    Returns:
        list: 图片文件路径列表，按文件名排序
    """
    image_files = []
    if not os.path.exists(directory):
        return image_files

    for filename in os.listdir(directory):
        ext = os.path.splitext(filename)[1].lower()
        if ext in SUPPORTED_IMAGE_FORMATS:
            image_files.append(os.path.join(directory, filename))

    return sorted(image_files)


def get_video_name(video_path):
    """
    从视频文件路径获取不含扩展名的文件名

    Args:
        video_path: 视频文件路径

    Returns:
        str: 不含扩展名的文件名
    """
    return os.path.splitext(os.path.basename(video_path))[0]


def clean_output_dir(dir_path):
    """
    清空输出目录中的所有文件

    Args:
        dir_path: 目录路径
    """
    if os.path.exists(dir_path):
        for filename in os.listdir(dir_path):
            file_path = os.path.join(dir_path, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)


def format_duration(seconds):
    """
    格式化时长为可读字符串

    Args:
        seconds: 秒数

    Returns:
        str: 格式化的时长字符串
    """
    if seconds < 60:
        return f"{seconds:.1f}秒"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}分{secs:.1f}秒"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours}时{minutes}分{secs:.1f}秒"


def print_progress(current, total, prefix="进度"):
    """
    打印进度信息

    Args:
        current: 当前进度
        total: 总数
        prefix: 进度前缀文字
    """
    percent = current / total * 100 if total > 0 else 0
    sys.stdout.write(f"\r{prefix}: {current}/{total} ({percent:.1f}%)")
    sys.stdout.flush()
    if current == total:
        sys.stdout.write("\n")


def get_timestamp():
    """
    获取当前时间戳字符串

    Returns:
        str: 格式化的时间戳
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")
