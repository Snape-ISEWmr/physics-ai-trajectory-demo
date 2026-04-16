"""
Coser视频自动化处理工具 - 单节点全流程入口
串联：视频抽帧 → 画面清洗 → 轨迹生成
"""

import os
import sys
import time

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common.config import (
    DEFAULT_FRAMES_DIR,
    DEFAULT_CLEANED_DIR,
    DEFAULT_TRACKS_DIR,
    parse_args,
    build_config_from_args,
)
from common.utils import (
    setup_logger,
    ensure_dir,
    list_video_files,
    get_video_name,
    format_duration,
)

from standalone.extract_frames import extract_frames, extract_frames_from_directory
from standalone.clean_face import clean_face
from standalone.gen_track import gen_track

logger = setup_logger("main")


def process_single_video(video_path, output_dir, config):
    """
    处理单个视频的完整流程

    Args:
        video_path: 视频文件路径
        output_dir: 输出根目录
        config: 完整配置字典

    Returns:
        dict: 处理结果统计
    """
    video_name = get_video_name(video_path)
    logger.info(f"=" * 60)
    logger.info(f"开始处理视频: {video_name}")
    logger.info(f"=" * 60)

    start_time = time.time()
    result = {
        "video_name": video_name,
        "video_path": video_path,
        "success": False,
        "frame_count": 0,
        "cleaned_count": 0,
        "track_count": 0,
        "duration": 0,
        "error": None,
    }

    try:
        # 设置各步骤的输出目录
        frames_dir = os.path.join(output_dir, "frames", video_name)
        cleaned_dir = os.path.join(output_dir, "cleaned", video_name)
        tracks_dir = os.path.join(output_dir, "tracks", video_name)

        # 步骤1：视频抽帧
        if not config.get("skip_extract", False):
            logger.info(f"[步骤1/3] 视频抽帧...")
            step_start = time.time()
            frame_files = extract_frames(video_path, frames_dir, config["extract"])
            result["frame_count"] = len(frame_files)
            logger.info(f"抽帧完成: {len(frame_files)} 帧, 耗时 {format_duration(time.time() - step_start)}")
        else:
            logger.info("[步骤1/3] 跳过抽帧步骤")
            # 如果跳过抽帧，尝试从已有目录读取
            from common.utils import list_image_files
            frame_files = list_image_files(frames_dir)
            result["frame_count"] = len(frame_files)

        # 步骤2：画面清洗
        if not config.get("skip_clean", False) and result["frame_count"] > 0:
            logger.info(f"[步骤2/3] 画面清洗/美颜...")
            step_start = time.time()
            cleaned_files = clean_face(frames_dir, cleaned_dir, config["clean"])
            result["cleaned_count"] = len(cleaned_files)
            logger.info(f"清洗完成: {len(cleaned_files)} 张, 耗时 {format_duration(time.time() - step_start)}")
        else:
            if config.get("skip_clean", False):
                logger.info("[步骤2/3] 跳过清洗步骤")
            else:
                logger.warning("[步骤2/3] 无帧图片可清洗，跳过")
            from common.utils import list_image_files
            cleaned_files = list_image_files(cleaned_dir)
            result["cleaned_count"] = len(cleaned_files)

        # 步骤3：轨迹生成
        if not config.get("skip_track", False) and result["cleaned_count"] > 0:
            logger.info(f"[步骤3/3] 轨迹生成...")
            step_start = time.time()
            tracks = gen_track(cleaned_dir, tracks_dir, config["track"])
            result["track_count"] = (
                len(tracks.get("body_tracks", []))
                + len(tracks.get("joint_tracks", []))
                + len(tracks.get("gesture_tracks", []))
            )
            logger.info(f"轨迹生成完成: {result['track_count']} 个轨迹点, 耗时 {format_duration(time.time() - step_start)}")
        else:
            if config.get("skip_track", False):
                logger.info("[步骤3/3] 跳过轨迹生成步骤")
            else:
                logger.warning("[步骤3/3] 无清洗图片可生成轨迹，跳过")

        result["success"] = True
        result["duration"] = time.time() - start_time
        logger.info(f"视频 {video_name} 处理完成! 总耗时: {format_duration(result['duration'])}")

    except Exception as e:
        result["error"] = str(e)
        result["duration"] = time.time() - start_time
        logger.error(f"视频 {video_name} 处理失败: {e}")

    return result


def process_batch(input_dir, output_dir, config):
    """
    批量处理目录中的视频

    Args:
        input_dir: 输入视频目录
        output_dir: 输出根目录
        config: 完整配置字典

    Returns:
        list: 各视频处理结果列表
    """
    video_files = list_video_files(input_dir)
    if not video_files:
        logger.error(f"目录中没有找到视频文件: {input_dir}")
        return []

    logger.info(f"找到 {len(video_files)} 个视频文件，开始批量处理")

    results = []
    for i, video_path in enumerate(video_files):
        logger.info(f"\n处理进度: [{i+1}/{len(video_files)}]")
        result = process_single_video(video_path, output_dir, config)
        results.append(result)

    return results


def print_summary(results):
    """
    打印处理结果汇总

    Args:
        results: 处理结果列表
    """
    total = len(results)
    success = sum(1 for r in results if r["success"])
    failed = total - success
    total_frames = sum(r["frame_count"] for r in results)
    total_cleaned = sum(r["cleaned_count"] for r in results)
    total_tracks = sum(r["track_count"] for r in results)
    total_duration = sum(r["duration"] for r in results)

    print("\n" + "=" * 60)
    print("处理结果汇总")
    print("=" * 60)
    print(f"  视频总数: {total}")
    print(f"  成功: {success}")
    print(f"  失败: {failed}")
    print(f"  总帧数: {total_frames}")
    print(f"  清洗图片: {total_cleaned}")
    print(f"  轨迹点数: {total_tracks}")
    print(f"  总耗时: {format_duration(total_duration)}")
    print("=" * 60)

    # 打印失败详情
    if failed > 0:
        print("\n失败视频:")
        for r in results:
            if not r["success"]:
                print(f"  - {r['video_name']}: {r['error']}")


def main():
    """
    主入口函数
    """
    args = parse_args()
    config = build_config_from_args(args)

    input_path = config["input"]
    output_dir = config["output"]

    # 确保输出目录存在
    ensure_dir(output_dir)
    ensure_dir(os.path.join(output_dir, "frames"))
    ensure_dir(os.path.join(output_dir, "cleaned"))
    ensure_dir(os.path.join(output_dir, "tracks"))

    logger.info("Coser视频自动化处理工具 - 单节点模式")
    logger.info(f"输入: {input_path}")
    logger.info(f"输出: {output_dir}")

    # 判断输入是文件还是目录
    if os.path.isfile(input_path):
        results = [process_single_video(input_path, output_dir, config)]
    elif os.path.isdir(input_path):
        results = process_batch(input_path, output_dir, config)
    else:
        logger.error(f"输入路径不存在: {input_path}")
        sys.exit(1)

    # 打印汇总
    print_summary(results)

    # 返回退出码
    all_success = all(r["success"] for r in results)
    sys.exit(0 if all_success else 1)


if __name__ == "__main__":
    main()
