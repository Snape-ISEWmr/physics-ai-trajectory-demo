"""
Coser视频自动化处理工具 - 画面清洗/美颜模块
使用 OpenCV 进行去噪、锐化、美颜、亮度调整
"""

import os
import sys
import cv2
import numpy as np

# 添加项目根目录到路径，支持独立运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.utils import setup_logger, ensure_dir, list_image_files, print_progress
from common.config import DEFAULT_CLEAN_CONFIG

logger = setup_logger("clean_face")


def clean_face(input_dir, output_dir, config=None):
    """
    对图片目录进行画面清洗/美颜处理

    Args:
        input_dir: 输入图片目录路径
        output_dir: 输出目录路径
        config: 清洗配置字典，包含以下键：
            - denoise: 是否去噪（默认True）
            - denoise_strength: 去噪强度1-100（默认10）
            - sharpen: 是否锐化（默认True）
            - sharpen_strength: 锐化强度0.1-5.0（默认1.0）
            - beauty: 是否美颜（默认True）
            - beauty_strength: 美颜强度1-100（默认30）
            - brightness_adjust: 是否亮度调整（默认True）
            - brightness_target: 目标亮度值（默认128）

    Returns:
        list: 输出图片文件路径列表

    Raises:
        FileNotFoundError: 输入目录不存在
        ValueError: 配置参数无效
    """
    if not os.path.exists(input_dir):
        raise FileNotFoundError(f"输入目录不存在: {input_dir}")

    # 合并默认配置
    cfg = DEFAULT_CLEAN_CONFIG.copy()
    if config:
        cfg.update(config)

    # 确保输出目录存在
    ensure_dir(output_dir)

    # 获取输入图片列表
    image_files = list_image_files(input_dir)
    if not image_files:
        logger.warning(f"目录中没有找到图片文件: {input_dir}")
        return []

    logger.info(f"开始画面清洗: {input_dir}")
    logger.info(f"配置: 去噪={cfg['denoise']}, 锐化={cfg['sharpen']}, 美颜={cfg['beauty']}, 亮度调整={cfg['brightness_adjust']}")
    logger.info(f"共 {len(image_files)} 张图片待处理")

    output_files = []
    for i, image_path in enumerate(image_files):
        try:
            # 读取图片
            img = cv2.imread(image_path)
            if img is None:
                logger.warning(f"无法读取图片: {image_path}")
                continue

            # 按顺序执行清洗流程
            result = img.copy()

            if cfg["denoise"]:
                result = _denoise(result, cfg["denoise_strength"])

            if cfg["sharpen"]:
                result = _sharpen(result, cfg["sharpen_strength"])

            if cfg["beauty"]:
                result = _beauty_face(result, cfg["beauty_strength"])

            if cfg["brightness_adjust"]:
                result = _adjust_brightness(result, cfg["brightness_target"])

            # 保存结果
            filename = os.path.basename(image_path)
            output_path = os.path.join(output_dir, filename)
            cv2.imwrite(output_path, result)
            output_files.append(output_path)

            # 打印进度
            print_progress(i + 1, len(image_files), prefix="清洗进度")

        except Exception as e:
            logger.error(f"处理图片 {image_path} 失败: {e}")
            continue

    logger.info(f"画面清洗完成: 共处理 {len(output_files)} 张图片到 {output_dir}")
    return output_files


def _denoise(img, strength=10):
    """
    去噪处理 - 使用非局部均值去噪算法

    Args:
        img: 输入图片（BGR格式）
        strength: 去噪强度（1-100），值越大去噪越强

    Returns:
        numpy.ndarray: 去噪后的图片
    """
    # 将强度映射到算法参数范围
    # strength 1-100 映射到 h 参数 3-30
    h = 3 + (strength / 100) * 27
    h = int(h)

    # 使用非局部均值去噪，对彩色图像处理
    result = cv2.fastNlMeansDenoisingColored(img, None, h, h, 7, 21)
    return result


def _sharpen(img, strength=1.0):
    """
    锐化处理 - 使用非锐化掩蔽（Unsharp Masking）算法

    Args:
        img: 输入图片（BGR格式）
        strength: 锐化强度（0.1-5.0），值越大锐化越强

    Returns:
        numpy.ndarray: 锐化后的图片
    """
    # 高斯模糊
    blurred = cv2.GaussianBlur(img, (0, 0), 3)

    # 非锐化掩蔽: result = img + strength * (img - blurred)
    result = cv2.addWeighted(img, 1.0 + strength, blurred, -strength, 0)

    return result


def _beauty_face(img, strength=30):
    """
    美颜处理 - 使用双边滤波实现磨皮效果

    Args:
        img: 输入图片（BGR格式）
        strength: 美颜强度（1-100），值越大磨皮越强

    Returns:
        numpy.ndarray: 美颜后的图片
    """
    # 将强度映射到双边滤波参数
    # strength 1-100 映射到混合权重 0.1-0.8
    alpha = 0.1 + (strength / 100) * 0.7

    # 双边滤波 - 在平滑的同时保持边缘
    # d=15 邻域直径, sigmaColor=75 颜色空间标准差, sigmaSpace=75 坐标空间标准差
    bilateral = cv2.bilateralFilter(img, 15, 75, 75)

    # 多次双边滤波增强磨皮效果
    bilateral2 = cv2.bilateralFilter(bilateral, 15, 75, 75)

    # 混合原图和磨皮结果
    result = cv2.addWeighted(img, 1 - alpha, bilateral2, alpha, 0)

    # 肤色优化 - 轻微提亮肤色区域
    result = _optimize_skin_tone(result)

    return result


def _optimize_skin_tone(img):
    """
    肤色优化 - 检测肤色区域并轻微提亮

    Args:
        img: 输入图片（BGR格式）

    Returns:
        numpy.ndarray: 优化后的图片
    """
    # 转换到YCrCb色彩空间，更容易检测肤色
    ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)

    # 肤色在YCrCb空间的范围
    lower_skin = np.array([0, 133, 77], dtype=np.uint8)
    upper_skin = np.array([255, 173, 127], dtype=np.uint8)

    # 创建肤色掩码
    skin_mask = cv2.inRange(ycrcb, lower_skin, upper_skin)

    # 对肤色区域轻微提亮（Y通道加5）
    y_channel = ycrcb[:, :, 0].astype(np.int16)
    y_channel[skin_mask > 0] = np.clip(y_channel[skin_mask > 0] + 5, 0, 255)
    ycrcb[:, :, 0] = y_channel.astype(np.uint8)

    # 转回BGR格式
    result = cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)
    return result


def _adjust_brightness(img, target_brightness=128):
    """
    亮度调整 - 自动调整图片亮度到目标值

    Args:
        img: 输入图片（BGR格式）
        target_brightness: 目标亮度值（0-255）

    Returns:
        numpy.ndarray: 亮度调整后的图片
    """
    # 计算当前平均亮度
    current_brightness = np.mean(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))

    if current_brightness < 1:
        return img

    # 计算调整系数
    ratio = target_brightness / current_brightness

    # 限制调整范围，避免过度调整
    ratio = max(0.5, min(2.0, ratio))

    # 如果亮度差异很小，不做调整
    if abs(ratio - 1.0) < 0.05:
        return img

    # 调整亮度
    result = np.clip(img.astype(np.float32) * ratio, 0, 255).astype(np.uint8)
    return result


if __name__ == "__main__":
    # 独立运行时的简单测试
    import argparse

    parser = argparse.ArgumentParser(description="画面清洗/美颜工具")
    parser.add_argument("input_dir", type=str, help="输入图片目录")
    parser.add_argument("-o", "--output", type=str, default="./output/cleaned", help="输出目录")
    parser.add_argument("--no-denoise", action="store_true", help="禁用去噪")
    parser.add_argument("--no-sharpen", action="store_true", help="禁用锐化")
    parser.add_argument("--no-beauty", action="store_true", help="禁用美颜")
    parser.add_argument("--no-brightness", action="store_true", help="禁用亮度调整")
    args = parser.parse_args()

    config = DEFAULT_CLEAN_CONFIG.copy()
    if args.no_denoise:
        config["denoise"] = False
    if args.no_sharpen:
        config["sharpen"] = False
    if args.no_beauty:
        config["beauty"] = False
    if args.no_brightness:
        config["brightness_adjust"] = False

    files = clean_face(args.input_dir, args.output, config)
    print(f"\n清洗完成，共处理 {len(files)} 张图片")
