"""
Coser视频自动化处理工具 - 轨迹生成模块
使用 RoboWheel 引擎进行人物检测、关节点检测和轨迹生成
"""

import os
import sys
import json
import cv2
import numpy as np

# 添加项目根目录到路径，支持独立运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.utils import setup_logger, ensure_dir, list_image_files, print_progress
from common.config import DEFAULT_TRACK_CONFIG

logger = setup_logger("gen_track")


def gen_track(input_dir, output_dir, config=None):
    """
    基于清洗后的图片生成人物动作轨迹

    Args:
        input_dir: 输入图片目录路径（清洗后的图片）
        output_dir: 输出目录路径
        config: 轨迹配置字典，包含以下键：
            - detect_persons: 是否检测人物（默认True）
            - detect_joints: 是否检测关节点（默认True）
            - detect_gestures: 是否检测手势（默认True）
            - confidence_threshold: 置信度阈值（默认0.5）
            - visualize: 是否生成可视化（默认True）

    Returns:
        dict: 轨迹数据字典，包含身体轨迹、关节轨迹、手势轨迹

    Raises:
        FileNotFoundError: 输入目录不存在
    """
    if not os.path.exists(input_dir):
        raise FileNotFoundError(f"输入目录不存在: {input_dir}")

    # 合并默认配置
    cfg = DEFAULT_TRACK_CONFIG.copy()
    if config:
        cfg.update(config)

    # 确保输出目录存在
    ensure_dir(output_dir)

    # 获取输入图片列表
    image_files = list_image_files(input_dir)
    if not image_files:
        logger.warning(f"目录中没有找到图片文件: {input_dir}")
        return {}

    logger.info(f"开始轨迹生成: {input_dir}")
    logger.info(f"配置: 人物检测={cfg['detect_persons']}, 关节检测={cfg['detect_joints']}, 手势检测={cfg['detect_gestures']}")
    logger.info(f"共 {len(image_files)} 张图片待处理")

    # 初始化 RoboWheel 检测器
    detector = _init_detector(cfg)

    # 逐帧检测并收集轨迹数据
    all_tracks = {
        "body_tracks": [],      # 身体轨迹
        "joint_tracks": [],     # 关节轨迹
        "gesture_tracks": [],   # 手势轨迹
    }

    for i, image_path in enumerate(image_files):
        try:
            img = cv2.imread(image_path)
            if img is None:
                logger.warning(f"无法读取图片: {image_path}")
                continue

            frame_data = _process_frame(img, detector, cfg, i)
            _merge_frame_data(all_tracks, frame_data)

            # 生成可视化
            if cfg["visualize"]:
                _visualize_frame(img, frame_data, image_path, output_dir, cfg)

            # 打印进度
            print_progress(i + 1, len(image_files), prefix="轨迹生成进度")

        except Exception as e:
            logger.error(f"处理图片 {image_path} 失败: {e}")
            continue

    # 保存轨迹数据
    output_path = os.path.join(output_dir, "tracks.json")
    _save_tracks(all_tracks, output_path)

    # 生成轨迹可视化总图
    if cfg["visualize"]:
        _visualize_all_tracks(all_tracks, image_files, output_dir)

    logger.info(f"轨迹生成完成: 数据保存到 {output_path}")
    return all_tracks


def _init_detector(config):
    """
    初始化 RoboWheel 检测器

    Args:
        config: 配置字典

    Returns:
        dict: 检测器对象（包含模型引用）
    """
    try:
        # 尝试导入 RoboWheel
        from robowheel import PoseDetector

        detector = PoseDetector(
            confidence_threshold=config["confidence_threshold"]
        )
        logger.info("RoboWheel 检测器初始化成功")
        return {"type": "robowheel", "detector": detector}

    except ImportError:
        logger.warning("RoboWheel 未安装，使用 OpenCV DNN 作为后备方案")
        return _init_opencv_detector(config)


def _init_opencv_detector(config):
    """
    使用 OpenCV DNN 模块初始化姿态检测器作为后备方案

    Args:
        config: 配置字典

    Returns:
        dict: 检测器对象
    """
    # 使用 OpenCV 内置的 HOG 人物检测器作为基础
    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

    logger.info("使用 OpenCV HOG 检测器作为后备方案")
    return {"type": "opencv_hog", "detector": hog, "confidence_threshold": config["confidence_threshold"]}


def _process_frame(img, detector, config, frame_index):
    """
    处理单帧图片，检测人物和关节点

    Args:
        img: 输入图片（BGR格式）
        detector: 检测器对象
        config: 配置字典
        frame_index: 帧索引

    Returns:
        dict: 当前帧的检测数据
    """
    frame_data = {
        "frame_index": frame_index,
        "timestamp": frame_index,  # 假设1fps，后续可调整
        "persons": [],
    }

    if detector["type"] == "robowheel":
        frame_data = _detect_with_robowheel(img, detector["detector"], config, frame_index)
    elif detector["type"] == "opencv_hog":
        frame_data = _detect_with_opencv(img, detector, config, frame_index)

    return frame_data


def _detect_with_robowheel(img, detector, config, frame_index):
    """
    使用 RoboWheel 检测人物姿态

    Args:
        img: 输入图片
        detector: RoboWheel 检测器
        config: 配置字典
        frame_index: 帧索引

    Returns:
        dict: 检测结果
    """
    results = detector.detect(img)

    persons = []
    for person in results:
        person_data = {
            "person_id": person.id,
            "confidence": person.confidence,
            "bbox": person.bbox,  # [x, y, w, h]
        }

        if config["detect_joints"]:
            person_data["joints"] = [
                {
                    "name": joint.name,
                    "x": joint.x,
                    "y": joint.y,
                    "confidence": joint.confidence,
                }
                for joint in person.joints
                if joint.confidence >= config["confidence_threshold"]
            ]

        if config["detect_gestures"]:
            person_data["gestures"] = person.gestures if hasattr(person, "gestures") else []

        persons.append(person_data)

    return {
        "frame_index": frame_index,
        "timestamp": frame_index,
        "persons": persons,
    }


def _detect_with_opencv(img, detector, config, frame_index):
    """
    使用 OpenCV HOG 检测人物位置（后备方案）

    Args:
        img: 输入图片
        detector: OpenCV HOG 检测器
        config: 配置字典
        frame_index: 帧索引

    Returns:
        dict: 检测结果
    """
    hog = detector["detector"]

    # 检测人物
    regions, weights = hog.detectMultiScale(
        img,
        winStride=(8, 8),
        padding=(4, 4),
        scale=1.05,
    )

    persons = []
    for i, (x, y, w, h) in enumerate(regions):
        # 修复权重访问错误
        if len(weights) > i:
            if isinstance(weights[i], np.ndarray) and weights[i].size > 0:
                confidence = float(weights[i][0])
            else:
                confidence = float(weights[i]) if len(weights) > 0 else 0.5
        else:
            confidence = 0.5

        if confidence < detector["confidence_threshold"]:
            continue

        person_data = {
            "person_id": i,
            "confidence": confidence,
            "bbox": [int(x), int(y), int(w), int(h)],
            "body_center": [int(x + w / 2), int(y + h / 2)],
        }

        # 使用简单的关键点估计（基于边界框）
        if config["detect_joints"]:
            person_data["joints"] = _estimate_joints_from_bbox(x, y, w, h)

        persons.append(person_data)

    return {
        "frame_index": frame_index,
        "timestamp": frame_index,
        "persons": persons,
    }


def _estimate_joints_from_bbox(x, y, w, h):
    """
    从边界框估计简单的关节点位置

    Args:
        x, y, w, h: 边界框坐标和尺寸

    Returns:
        list: 估计的关节点列表
    """
    # 基于人体比例的简单关节点估计
    joints = [
        {"name": "head", "x": int(x + w / 2), "y": int(y + h * 0.12), "confidence": 0.6},
        {"name": "neck", "x": int(x + w / 2), "y": int(y + h * 0.2), "confidence": 0.6},
        {"name": "left_shoulder", "x": int(x + w * 0.25), "y": int(y + h * 0.25), "confidence": 0.5},
        {"name": "right_shoulder", "x": int(x + w * 0.75), "y": int(y + h * 0.25), "confidence": 0.5},
        {"name": "left_elbow", "x": int(x + w * 0.15), "y": int(y + h * 0.38), "confidence": 0.4},
        {"name": "right_elbow", "x": int(x + w * 0.85), "y": int(y + h * 0.38), "confidence": 0.4},
        {"name": "left_wrist", "x": int(x + w * 0.1), "y": int(y + h * 0.5), "confidence": 0.3},
        {"name": "right_wrist", "x": int(x + w * 0.9), "y": int(y + h * 0.5), "confidence": 0.3},
        {"name": "left_hip", "x": int(x + w * 0.35), "y": int(y + h * 0.55), "confidence": 0.5},
        {"name": "right_hip", "x": int(x + w * 0.65), "y": int(y + h * 0.55), "confidence": 0.5},
        {"name": "left_knee", "x": int(x + w * 0.35), "y": int(y + h * 0.73), "confidence": 0.4},
        {"name": "right_knee", "x": int(x + w * 0.65), "y": int(y + h * 0.73), "confidence": 0.4},
        {"name": "left_ankle", "x": int(x + w * 0.35), "y": int(y + h * 0.9), "confidence": 0.3},
        {"name": "right_ankle", "x": int(x + w * 0.65), "y": int(y + h * 0.9), "confidence": 0.3},
    ]
    return joints


def _merge_frame_data(all_tracks, frame_data):
    """
    将单帧数据合并到总轨迹数据中

    Args:
        all_tracks: 总轨迹数据
        frame_data: 单帧数据
    """
    for person in frame_data["persons"]:
        person_id = person["person_id"]

        # 身体轨迹 - 记录身体中心位置
        if "body_center" in person:
            all_tracks["body_tracks"].append({
                "frame_index": frame_data["frame_index"],
                "person_id": person_id,
                "x": person["body_center"][0],
                "y": person["body_center"][1],
                "confidence": person["confidence"],
            })
        elif "bbox" in person:
            bx, by, bw, bh = person["bbox"]
            all_tracks["body_tracks"].append({
                "frame_index": frame_data["frame_index"],
                "person_id": person_id,
                "x": int(bx + bw / 2),
                "y": int(by + bh / 2),
                "confidence": person["confidence"],
            })

        # 关节轨迹
        if "joints" in person:
            for joint in person["joints"]:
                all_tracks["joint_tracks"].append({
                    "frame_index": frame_data["frame_index"],
                    "person_id": person_id,
                    "joint_name": joint["name"],
                    "x": joint["x"],
                    "y": joint["y"],
                    "confidence": joint["confidence"],
                })

        # 手势轨迹
        if "gestures" in person and person["gestures"]:
            for gesture in person["gestures"]:
                all_tracks["gesture_tracks"].append({
                    "frame_index": frame_data["frame_index"],
                    "person_id": person_id,
                    "gesture": gesture,
                })


def _save_tracks(tracks, output_path):
    """
    保存轨迹数据为JSON文件

    Args:
        tracks: 轨迹数据字典
        output_path: 输出文件路径
    """
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(tracks, f, ensure_ascii=False, indent=2)


def _visualize_frame(img, frame_data, image_path, output_dir, config):
    """
    可视化单帧检测结果

    Args:
        img: 原始图片
        frame_data: 帧检测数据
        image_path: 原始图片路径
        output_dir: 输出目录
        config: 配置字典
    """
    vis_dir = os.path.join(output_dir, "visualize")
    ensure_dir(vis_dir)

    vis_img = img.copy()

    for person in frame_data["persons"]:
        # 绘制边界框
        if "bbox" in person:
            x, y, w, h = person["bbox"]
            cv2.rectangle(vis_img, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # 绘制关节点
        if "joints" in person:
            for joint in person["joints"]:
                jx, jy = joint["x"], joint["y"]
                cv2.circle(vis_img, (jx, jy), 4, (0, 0, 255), -1)
                cv2.putText(vis_img, joint["name"], (jx + 5, jy - 5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255), 1)

    # 保存可视化图片
    filename = os.path.basename(image_path)
    vis_path = os.path.join(vis_dir, f"vis_{filename}")
    cv2.imwrite(vis_path, vis_img)


def _visualize_all_tracks(all_tracks, image_files, output_dir):
    """
    生成轨迹总可视化图

    Args:
        all_tracks: 总轨迹数据
        image_files: 图片文件列表
        output_dir: 输出目录
    """
    if not image_files:
        return

    vis_dir = os.path.join(output_dir, "visualize")
    ensure_dir(vis_dir)

    # 读取第一帧作为背景
    first_img = cv2.imread(image_files[0])
    if first_img is None:
        return

    h, w = first_img.shape[:2]
    track_img = np.zeros((h, w, 3), dtype=np.uint8)
    track_img[:] = 30  # 深灰色背景

    # 绘制身体轨迹线
    if all_tracks["body_tracks"]:
        # 按人物ID分组
        person_tracks = {}
        for pt in all_tracks["body_tracks"]:
            pid = pt["person_id"]
            if pid not in person_tracks:
                person_tracks[pid] = []
            person_tracks[pid].append((pt["x"], pt["y"]))

        colors = [(0, 255, 0), (255, 0, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255)]
        for pid, points in person_tracks.items():
            color = colors[pid % len(colors)]
            for j in range(1, len(points)):
                cv2.line(track_img, points[j-1], points[j], color, 2)
            # 标记轨迹点
            for px, py in points:
                cv2.circle(track_img, (px, py), 3, color, -1)

    # 绘制关节轨迹线
    if all_tracks["joint_tracks"]:
        joint_tracks = {}
        for jt in all_tracks["joint_tracks"]:
            key = (jt["person_id"], jt["joint_name"])
            if key not in joint_tracks:
                joint_tracks[key] = []
            joint_tracks[key].append((jt["x"], jt["y"]))

        joint_colors = [
            (255, 128, 0), (0, 128, 255), (128, 255, 0),
            (128, 0, 255), (255, 0, 128), (0, 255, 128),
        ]
        for idx, (key, points) in enumerate(joint_tracks.items()):
            color = joint_colors[idx % len(joint_colors)]
            for j in range(1, len(points)):
                cv2.line(track_img, points[j-1], points[j], color, 1)

    # 保存轨迹总图
    track_vis_path = os.path.join(vis_dir, "track_overview.png")
    cv2.imwrite(track_vis_path, track_img)
    logger.info(f"轨迹可视化保存到: {track_vis_path}")


if __name__ == "__main__":
    # 独立运行时的简单测试
    import argparse

    parser = argparse.ArgumentParser(description="轨迹生成工具")
    parser.add_argument("input_dir", type=str, help="输入图片目录")
    parser.add_argument("-o", "--output", type=str, default="./output/tracks", help="输出目录")
    parser.add_argument("--no-visualize", action="store_true", help="禁用可视化")
    args = parser.parse_args()

    config = DEFAULT_TRACK_CONFIG.copy()
    if args.no_visualize:
        config["visualize"] = False

    tracks = gen_track(args.input_dir, args.output, config)
    print(f"\n轨迹生成完成")
    print(f"  身体轨迹点: {len(tracks.get('body_tracks', []))}")
    print(f"  关节轨迹点: {len(tracks.get('joint_tracks', []))}")
    print(f"  手势轨迹点: {len(tracks.get('gesture_tracks', []))}")
