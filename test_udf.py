"""
测试Spark UDF函数
"""

import sys
sys.path.insert(0, '.')

import json
from spark_udf.udf_extract import udf_extract
from spark_udf.udf_clean import udf_clean
from spark_udf.udf_track import udf_track

# 测试抽帧UDF
print("=" * 60)
print("测试抽帧UDF")
print("=" * 60)
result = udf_extract('input/video.mp4', 'output/frames/test_udf', '{"interval": 1.0}')
data = json.loads(result)
print(f"状态: {data['status']}")
print(f"帧数: {data['frame_count']}")

# 测试清洗UDF
print("\n" + "=" * 60)
print("测试清洗UDF")
print("=" * 60)
result = udf_clean('output/frames/test_udf', 'output/cleaned/test_udf', '{}')
data = json.loads(result)
print(f"状态: {data['status']}")
print(f"清洗数: {data['cleaned_count']}")

# 测试轨迹生成UDF
print("\n" + "=" * 60)
print("测试轨迹生成UDF")
print("=" * 60)
result = udf_track('output/cleaned/test_udf', 'output/tracks/test_udf', '{}')
data = json.loads(result)
print(f"状态: {data['status']}")
print(f"轨迹点数: {data['track_count']}")

print("\n" + "=" * 60)
print("UDF测试完成")
print("=" * 60)
