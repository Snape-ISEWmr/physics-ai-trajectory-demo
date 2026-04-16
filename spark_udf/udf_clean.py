"""
Coser视频自动化处理工具 - 清洗UDF
将 standalone/clean_face.py 逻辑封装为 Spark UDF
"""

import os
import sys
import json

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from standalone.clean_face import clean_face
from common.utils import setup_logger, ensure_dir

logger = setup_logger("udf_clean")


def udf_clean(input_dir, output_dir, config_json=None):
    """
    清洗UDF - 供Spark调用的画面清洗函数

    Args:
        input_dir: 输入图片目录路径
        output_dir: 输出目录路径
        config_json: 配置JSON字符串

    Returns:
        str: 输出文件列表的JSON字符串
    """
    config = {}
    if config_json:
        config = json.loads(config_json)

    try:
        output_files = clean_face(input_dir, output_dir, config)
        return json.dumps({
            "status": "success",
            "input_dir": input_dir,
            "output_files": output_files,
            "cleaned_count": len(output_files),
        })
    except Exception as e:
        logger.error(f"UDF清洗失败 [{input_dir}]: {e}")
        return json.dumps({
            "status": "error",
            "input_dir": input_dir,
            "error": str(e),
        })


def spark_clean_batch(spark, input_dirs, output_dir, config=None):
    """
    使用Spark批量执行画面清洗

    Args:
        spark: SparkSession对象
        input_dirs: 输入目录路径列表
        output_dir: 输出根目录
        config: 清洗配置字典

    Returns:
        DataFrame: 包含清洗结果的DataFrame
    """
    from pyspark.sql.types import StringType, StructType, StructField

    config_json = json.dumps(config) if config else None

    # 注册UDF
    spark.udf.register(
        "clean_udf",
        lambda input_dir: udf_clean(input_dir, output_dir, config_json),
        StringType()
    )

    # 创建输入DataFrame
    schema = StructType([StructField("input_dir", StringType(), True)])
    df = spark.createDataFrame(
        [(dir_path,) for dir_path in input_dirs],
        schema
    )

    # 执行UDF
    result_df = df.selectExpr("input_dir", "clean_udf(input_dir) as result")

    return result_df
