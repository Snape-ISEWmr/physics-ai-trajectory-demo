"""
Coser视频自动化处理工具 - 抽帧UDF
将 standalone/extract_frames.py 逻辑封装为 Spark UDF
"""

import os
import sys
import json

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from standalone.extract_frames import extract_frames
from common.utils import setup_logger, ensure_dir

logger = setup_logger("udf_extract")


def udf_extract(video_path, output_dir, config_json=None):
    """
    抽帧UDF - 供Spark调用的抽帧函数

    Args:
        video_path: 视频文件路径
        output_dir: 输出目录路径
        config_json: 配置JSON字符串

    Returns:
        str: 输出文件列表的JSON字符串
    """
    config = {}
    if config_json:
        config = json.loads(config_json)

    try:
        output_files = extract_frames(video_path, output_dir, config)
        return json.dumps({
            "status": "success",
            "video_path": video_path,
            "output_files": output_files,
            "frame_count": len(output_files),
        })
    except Exception as e:
        logger.error(f"UDF抽帧失败 [{video_path}]: {e}")
        return json.dumps({
            "status": "error",
            "video_path": video_path,
            "error": str(e),
        })


def spark_extract_batch(spark, video_paths, output_dir, config=None):
    """
    使用Spark批量执行抽帧

    Args:
        spark: SparkSession对象
        video_paths: 视频文件路径列表
        output_dir: 输出目录
        config: 抽帧配置字典

    Returns:
        DataFrame: 包含抽帧结果的DataFrame
    """
    from pyspark.sql.types import StringType, StructType, StructField

    config_json = json.dumps(config) if config else None

    # 注册UDF
    spark.udf.register(
        "extract_udf",
        lambda path: udf_extract(path, output_dir, config_json),
        StringType()
    )

    # 创建输入DataFrame
    schema = StructType([StructField("video_path", StringType(), True)])
    df = spark.createDataFrame(
        [(path,) for path in video_paths],
        schema
    )

    # 执行UDF
    result_df = df.selectExpr("video_path", "extract_udf(video_path) as result")

    return result_df
