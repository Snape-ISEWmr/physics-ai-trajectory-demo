"""
Coser视频自动化处理工具 - Spark批量运行入口
编排：抽帧UDF → 清洗UDF → 轨迹生成UDF
"""

import os
import sys
import json
import time
import argparse

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from common.config import (
    DEFAULT_INPUT_DIR,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_EXTRACT_CONFIG,
    DEFAULT_CLEAN_CONFIG,
    DEFAULT_TRACK_CONFIG,
    load_config,
    merge_config,
)
from common.utils import (
    setup_logger,
    ensure_dir,
    list_video_files,
    get_video_name,
    format_duration,
)

from spark_udf.udf_extract import udf_extract, spark_extract_batch
from spark_udf.udf_clean import udf_clean, spark_clean_batch
from spark_udf.udf_track import udf_track, spark_track_batch

logger = setup_logger("spark_run")


def create_spark_session(app_name="CoserVideoTool", master="local[*]"):
    """
    创建SparkSession

    Args:
        app_name: 应用名称
        master: Spark Master地址

    Returns:
        SparkSession: Spark会话对象
    """
    from pyspark.sql import SparkSession

    spark = SparkSession.builder \
        .appName(app_name) \
        .master(master) \
        .config("spark.driver.memory", "4g") \
        .config("spark.executor.memory", "4g") \
        .config("spark.sql.adaptive.enabled", "true") \
        .getOrCreate()

    logger.info(f"SparkSession创建成功: app={app_name}, master={master}")
    return spark


def spark_process_batch(spark, video_paths, output_dir, config=None):
    """
    使用Spark批量处理视频的完整流程

    Args:
        spark: SparkSession对象
        video_paths: 视频文件路径列表
        output_dir: 输出根目录
        config: 完整配置字典

    Returns:
        list: 各视频处理结果列表
    """
    if config is None:
        config = {}

    extract_config = config.get("extract", DEFAULT_EXTRACT_CONFIG)
    clean_config = config.get("clean", DEFAULT_CLEAN_CONFIG)
    track_config = config.get("track", DEFAULT_TRACK_CONFIG)

    results = []
    total = len(video_paths)

    logger.info(f"开始Spark批量处理: {total} 个视频")

    # 步骤1：批量抽帧
    logger.info(f"[步骤1/3] 批量视频抽帧...")
    step_start = time.time()

    frames_dir = os.path.join(output_dir, "frames")
    ensure_dir(frames_dir)

    for i, video_path in enumerate(video_paths):
        video_name = get_video_name(video_path)
        video_frames_dir = os.path.join(frames_dir, video_name)

        result_json = udf_extract(
            video_path,
            frames_dir,
            json.dumps(extract_config)
        )
        result = json.loads(result_json)
        results.append({
            "video_name": video_name,
            "video_path": video_path,
            "extract": result,
        })
        logger.info(f"  [{i+1}/{total}] 抽帧: {video_name} - {result.get('status', 'unknown')}")

    logger.info(f"批量抽帧完成, 耗时: {format_duration(time.time() - step_start)}")

    # 步骤2：批量清洗
    logger.info(f"[步骤2/3] 批量画面清洗...")
    step_start = time.time()

    cleaned_dir = os.path.join(output_dir, "cleaned")
    ensure_dir(cleaned_dir)

    for i, r in enumerate(results):
        if r["extract"].get("status") != "success":
            continue

        video_name = r["video_name"]
        video_frames_dir = os.path.join(frames_dir, video_name)
        video_cleaned_dir = os.path.join(cleaned_dir, video_name)

        result_json = udf_clean(
            video_frames_dir,
            cleaned_dir,
            json.dumps(clean_config)
        )
        r["clean"] = json.loads(result_json)
        logger.info(f"  [{i+1}/{total}] 清洗: {video_name} - {r['clean'].get('status', 'unknown')}")

    logger.info(f"批量清洗完成, 耗时: {format_duration(time.time() - step_start)}")

    # 步骤3：批量轨迹生成
    logger.info(f"[步骤3/3] 批量轨迹生成...")
    step_start = time.time()

    tracks_dir = os.path.join(output_dir, "tracks")
    ensure_dir(tracks_dir)

    for i, r in enumerate(results):
        if r.get("clean", {}).get("status") != "success":
            continue

        video_name = r["video_name"]
        video_cleaned_dir = os.path.join(cleaned_dir, video_name)
        video_tracks_dir = os.path.join(tracks_dir, video_name)

        result_json = udf_track(
            video_cleaned_dir,
            tracks_dir,
            json.dumps(track_config)
        )
        r["track"] = json.loads(result_json)
        logger.info(f"  [{i+1}/{total}] 轨迹: {video_name} - {r['track'].get('status', 'unknown')}")

    logger.info(f"批量轨迹生成完成, 耗时: {format_duration(time.time() - step_start)}")

    return results


def print_spark_summary(results):
    """
    打印Spark批量处理结果汇总

    Args:
        results: 处理结果列表
    """
    total = len(results)
    extract_success = sum(1 for r in results if r.get("extract", {}).get("status") == "success")
    clean_success = sum(1 for r in results if r.get("clean", {}).get("status") == "success")
    track_success = sum(1 for r in results if r.get("track", {}).get("status") == "success")

    print("\n" + "=" * 60)
    print("Spark批量处理结果汇总")
    print("=" * 60)
    print(f"  视频总数: {total}")
    print(f"  抽帧成功: {extract_success}")
    print(f"  清洗成功: {clean_success}")
    print(f"  轨迹成功: {track_success}")
    print("=" * 60)


def main():
    """
    Spark批量运行主入口
    """
    parser = argparse.ArgumentParser(description="Coser视频工具 - Spark批量模式")
    parser.add_argument("-i", "--input", type=str, default=DEFAULT_INPUT_DIR, help="输入视频目录")
    parser.add_argument("-o", "--output", type=str, default=DEFAULT_OUTPUT_DIR, help="输出目录")
    parser.add_argument("--master", type=str, default="local[*]", help="Spark Master地址")
    parser.add_argument("--config", type=str, default=None, help="配置文件路径")
    args = parser.parse_args()

    # 加载配置
    config = {}
    if args.config:
        config = load_config(args.config)

    # 获取视频列表
    video_files = list_video_files(args.input)
    if not video_files:
        logger.error(f"目录中没有找到视频文件: {args.input}")
        sys.exit(1)

    logger.info(f"Coser视频自动化处理工具 - Spark批量模式")
    logger.info(f"输入: {args.input} ({len(video_files)} 个视频)")
    logger.info(f"输出: {args.output}")
    logger.info(f"Spark Master: {args.master}")

    # 创建Spark会话
    spark = create_spark_session(master=args.master)

    # 执行批量处理
    start_time = time.time()
    results = spark_process_batch(spark, video_files, args.output, config)
    total_duration = time.time() - start_time

    # 打印汇总
    print_spark_summary(results)
    print(f"总耗时: {format_duration(total_duration)}")

    # 停止Spark
    spark.stop()
    logger.info("SparkSession已关闭")


if __name__ == "__main__":
    main()
