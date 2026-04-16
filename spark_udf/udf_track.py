"""
Coser视频自动化处理工具 - 轨迹生成UDF
将 standalone/gen_track.py 逻辑封装为 Spark UDF
"""

import os
import sys
import json

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from standalone.gen_track import gen_track
from common.utils import setup_logger, ensure_dir

logger = setup_logger("udf_track")


def udf_track(input_dir, output_dir, config_json=None):
    """
    轨迹生成UDF - 供Spark调用的轨迹生成函数

    Args:
        input_dir: 输入图片目录路径（清洗后）
        output_dir: 输出目录路径
        config_json: 配置JSON字符串

    Returns:
        str: 轨迹数据的JSON字符串
    """
    config = {}
    if config_json:
        config = json.loads(config_json)

    try:
        tracks = gen_track(input_dir, output_dir, config)
        track_count = (
            len(tracks.get("body_tracks", []))
            + len(tracks.get("joint_tracks", []))
            + len(tracks.get("gesture_tracks", []))
        )
        return json.dumps({
            "status": "success",
            "input_dir": input_dir,
            "track_count": track_count,
        })
    except Exception as e:
        logger.error(f"UDF轨迹生成失败 [{input_dir}]: {e}")
        return json.dumps({
            "status": "error",
            "input_dir": input_dir,
            "error": str(e),
        })


def spark_track_batch(spark, input_dirs, output_dir, config=None):
    """
    使用Spark批量执行轨迹生成

    Args:
        spark: SparkSession对象
        input_dirs: 输入目录路径列表
        output_dir: 输出根目录
        config: 轨迹配置字典

    Returns:
        DataFrame: 包含轨迹生成结果的DataFrame
    """
    from pyspark.sql.types import StringType, StructType, StructField

    config_json = json.dumps(config) if config else None

    # 注册UDF
    spark.udf.register(
        "track_udf",
        lambda input_dir: udf_track(input_dir, output_dir, config_json),
        StringType()
    )

    # 创建输入DataFrame
    schema = StructType([StructField("input_dir", StringType(), True)])
    df = spark.createDataFrame(
        [(dir_path,) for dir_path in input_dirs],
        schema
    )

    # 执行UDF
    result_df = df.selectExpr("input_dir", "track_udf(input_dir) as result")

    return result_df
