"""
Coser视频自动化处理工具 - 视频抽帧模块
使用 Decord 引擎从视频中提取关键帧
"""

import os
import sys
import numpy as np

# 添加项目根目录到路径，支持独立运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.utils import setup_logger, ensure_dir, get_video_name, print_progress
from common.config import DEFAULT_EXTRACT_CONFIG

logger = setup_logger("extract_frames")


def extract_frames(video_path, output_dir, config=None):
    """
    从视频中提取关键帧

    Args:
        video_path: 视频文件路径
        output_dir: 输出目录路径
        config: 抽帧配置字典，包含以下键：
            - interval: 每秒抽帧数（默认1）
            - start_time: 起始时间秒（默认0）
            - end_time: 结束时间秒（默认None，表示到末尾）
            - output_format: 输出格式 png/jpg（默认png）

    Returns:
        list: 输出图片文件路径列表

    Raises:
        FileNotFoundError: 视频文件不存在
        ValueError: 视频文件格式不支持或参数无效
        RuntimeError: 视频解码失败
    """
    from decord import VideoReader, cpu

    # 参数校验
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    # 合并默认配置
    cfg = DEFAULT_EXTRACT_CONFIG.copy()
    if config:
        cfg.update(config)

    interval = cfg["interval"]
    start_time = cfg["start_time"]
    end_time = cfg["end_time"]
    output_format = cfg["output_format"]

    if interval <= 0:
        raise ValueError(f"抽帧间隔必须大于0，当前值: {interval}")

    # 确保输出目录存在
    ensure_dir(output_dir)

    # 直接使用传入的输出目录，不再创建额外的子目录
    frame_output_dir = output_dir

    logger.info(f"开始抽帧: {video_path}")
    logger.info(f"配置: 间隔={interval}帧/秒, 起始={start_time}秒, 格式={output_format}")

    try:
        # 使用 Decord 读取视频
        vr = VideoReader(video_path, ctx=cpu(0))
        total_frames = len(vr)
        fps = vr.get_avg_fps()

        if fps <= 0:
            raise ValueError(f"无法获取视频帧率，文件可能已损坏: {video_path}")

        logger.info(f"视频信息: 总帧数={total_frames}, 帧率={fps:.2f}fps")

        # 计算抽帧的帧索引
        # 每秒抽 interval 帧，即每隔 fps/interval 帧取一帧
        frame_step = int(fps / interval)
        if frame_step < 1:
            frame_step = 1

        # 计算起始和结束帧索引
        start_frame = int(start_time * fps)
        if end_time is not None:
            end_frame = min(int(end_time * fps), total_frames)
        else:
            end_frame = total_frames

        if start_frame >= total_frames:
            raise ValueError(
                f"起始时间超出视频时长: start_time={start_time}秒, 视频时长={total_frames/fps:.2f}秒"
            )

        # 生成要抽取的帧索引列表
        frame_indices = list(range(start_frame, end_frame, frame_step))
        logger.info(f"计划抽取 {len(frame_indices)} 帧")

        # 批量读取帧
        output_files = []
        frames = vr.get_batch(frame_indices).asnumpy()

        for i, (frame_idx, frame) in enumerate(zip(frame_indices, frames)):
            # 生成输出文件名
            frame_number = i + 1
            output_filename = f"frame_{frame_number:04d}.{output_format}"
            output_path = os.path.join(frame_output_dir, output_filename)

            # 保存图片
            _save_frame(frame, output_path, output_format)
            output_files.append(output_path)

            # 打印进度
            print_progress(i + 1, len(frame_indices), prefix="抽帧进度")

        logger.info(f"抽帧完成: 共提取 {len(output_files)} 帧到 {frame_output_dir}")
        return output_files

    except ImportError:
        raise ImportError("请安装 decord 库: pip install decord")
    except Exception as e:
        logger.error(f"抽帧失败: {e}")
        raise RuntimeError(f"视频解码失败: {e}")


def _save_frame(frame, output_path, output_format="png"):
    """
    保存帧为图片文件

    Args:
        frame: numpy数组，RGB格式的帧数据
        output_path: 输出文件路径
        output_format: 输出格式 png/jpg
    """
    import cv2

    # Decord 输出 RGB 格式，OpenCV 使用 BGR 格式，需要转换
    frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

    if output_format == "jpg":
        # JPEG 格式使用高质量压缩
        cv2.imwrite(output_path, frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
    else:
        # PNG 格式无损保存
        cv2.imwrite(output_path, frame_bgr)


def extract_frames_from_directory(input_dir, output_dir, config=None):
    """
    从目录中批量提取视频帧

    Args:
        input_dir: 输入视频目录路径
        output_dir: 输出目录路径
        config: 抽帧配置字典

    Returns:
        dict: 视频名到输出文件列表的映射
    """
    from common.utils import list_video_files

    video_files = list_video_files(input_dir)
    if not video_files:
        logger.warning(f"目录中没有找到视频文件: {input_dir}")
        return {}

    logger.info(f"找到 {len(video_files)} 个视频文件")

    results = {}
    for i, video_path in enumerate(video_files):
        video_name = get_video_name(video_path)
        logger.info(f"处理视频 [{i+1}/{len(video_files)}]: {video_name}")

        try:
            output_files = extract_frames(video_path, output_dir, config)
            results[video_name] = output_files
        except Exception as e:
            logger.error(f"处理视频 {video_name} 失败: {e}")
            results[video_name] = []

    return results


if __name__ == "__main__":
    # 独立运行时的简单测试
    import argparse

    parser = argparse.ArgumentParser(description="视频抽帧工具")
    parser.add_argument("video_path", type=str, help="视频文件路径")
    parser.add_argument("-o", "--output", type=str, default="./output/frames", help="输出目录")
    parser.add_argument("--interval", type=float, default=1, help="每秒抽帧数")
    parser.add_argument("--format", type=str, choices=["png", "jpg"], default="png", help="输出格式")
    args = parser.parse_args()

    config = {
        "interval": args.interval,
        "output_format": args.format,
    }

    files = extract_frames(args.video_path, args.output, config)
    print(f"\n抽帧完成，共生成 {len(files)} 张图片")
