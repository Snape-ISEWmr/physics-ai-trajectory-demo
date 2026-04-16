"""
生成机器人运动测试视频 - 模拟真实人体动作轨迹
包含：行走、挥手、跳跃等动作，更适合测试轨迹生成功能
"""

import cv2
import numpy as np
import os
import math

# 视频参数
width, height = 640, 480
fps = 30
duration = 15  # 秒
total_frames = fps * duration

# 输出路径
output_path = 'input/robot_motion.mp4'

# 创建视频写入器
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

print(f"生成机器人运动测试视频: {output_path}")
print(f"分辨率: {width}x{height}, 帧率: {fps}fps, 时长: {duration}秒")

# 定义人体关节点的相对位置（基于人体比例）
def get_body_joints(center_x, center_y, scale=1.0, phase=0):
    """获取人体关节点坐标"""
    joints = {}

    # 头部
    joints['head'] = (int(center_x), int(center_y - 60 * scale))

    # 颈部
    joints['neck'] = (int(center_x), int(center_y - 45 * scale))

    # 肩膀
    joints['left_shoulder'] = (int(center_x - 20 * scale), int(center_y - 40 * scale))
    joints['right_shoulder'] = (int(center_x + 20 * scale), int(center_y - 40 * scale))

    # 肘部（带动作）
    elbow_offset = 25 * scale
    joints['left_elbow'] = (int(center_x - 35 * scale + elbow_offset * math.sin(phase)), int(center_y))
    joints['right_elbow'] = (int(center_x + 35 * scale + elbow_offset * math.sin(phase + 1)), int(center_y))

    # 手腕（带动作）
    wrist_offset = 30 * scale
    joints['left_wrist'] = (int(center_x - 45 * scale + wrist_offset * math.sin(phase * 2)), int(center_y + 20 * scale))
    joints['right_wrist'] = (int(center_x + 45 * scale + wrist_offset * math.sin(phase * 2 + 1.5)), int(center_y + 20 * scale))

    # 臀部
    joints['left_hip'] = (int(center_x - 15 * scale), int(center_y + 30 * scale))
    joints['right_hip'] = (int(center_x + 15 * scale), int(center_y + 30 * scale))

    # 膝盖（带行走动作）
    knee_offset = 20 * scale
    joints['left_knee'] = (int(center_x - 15 * scale + knee_offset * math.sin(phase * 3)), int(center_y + 60 * scale))
    joints['right_knee'] = (int(center_x + 15 * scale + knee_offset * math.sin(phase * 3 + math.pi)), int(center_y + 60 * scale))

    # 脚踝（带行走动作）
    ankle_offset = 25 * scale
    joints['left_ankle'] = (int(center_x - 15 * scale + ankle_offset * math.sin(phase * 3)), int(center_y + 90 * scale))
    joints['right_ankle'] = (int(center_x + 15 * scale + ankle_offset * math.sin(phase * 3 + math.pi)), int(center_y + 90 * scale))

    return joints

# 生成帧
for frame_idx in range(total_frames):
    # 创建深色背景
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:] = (30, 30, 40)  # 深蓝灰色背景

    t = frame_idx / fps  # 时间（秒）

    # 定义动作阶段
    if t < 5:
        # 阶段1：原地挥臂（0-5秒）
        action_name = "挥手"
        center_x = width // 2
        center_y = height // 2
        phase = t * 3  # 挥臂频率
        scale = 1.0
    elif t < 10:
        # 阶段2：行走（5-10秒）
        action_name = "行走"
        center_x = width // 2 + 80 * math.sin(t * 2)  # 左右移动
        center_y = height // 2 + 30 * math.sin(t * 4)  # 上下起伏
        phase = t * 4  # 行走频率
        scale = 1.0
    else:
        # 阶段3：跳跃（10-15秒）
        action_name = "跳跃"
        center_x = width // 2
        center_y = height // 2 - 50 * abs(math.sin(t * 5))  # 跳跃
        phase = t * 5  # 跳跃频率
        scale = 1.1  # 跳跃时稍微放大

    # 获取关节点
    joints = get_body_joints(center_x, center_y, scale, phase)

    # 绘制身体轮廓（简化版）
    # 头部
    cv2.circle(frame, joints['head'], 20, (0, 255, 200), -1)
    cv2.circle(frame, joints['head'], 20, (255, 255, 255), 2)

    # 躯干（颈部到臀部）
    hip_center_x = (joints['left_hip'][0] + joints['right_hip'][0]) // 2
    hip_center_y = (joints['left_hip'][1] + joints['right_hip'][1]) // 2
    cv2.line(frame, joints['neck'], (hip_center_x, hip_center_y), (0, 200, 255), 20)
    cv2.line(frame, joints['neck'], (hip_center_x, hip_center_y), (255, 255, 255), 2)

    # 左臂
    cv2.line(frame, joints['left_shoulder'], joints['left_elbow'], (0, 150, 255), 8)
    cv2.line(frame, joints['left_elbow'], joints['left_wrist'], (0, 150, 255), 8)
    cv2.circle(frame, joints['left_shoulder'], 8, (255, 200, 0), -1)
    cv2.circle(frame, joints['left_elbow'], 8, (255, 200, 0), -1)
    cv2.circle(frame, joints['left_wrist'], 10, (255, 100, 0), -1)

    # 右臂
    cv2.line(frame, joints['right_shoulder'], joints['right_elbow'], (0, 150, 255), 8)
    cv2.line(frame, joints['right_elbow'], joints['right_wrist'], (0, 150, 255), 8)
    cv2.circle(frame, joints['right_shoulder'], 8, (255, 200, 0), -1)
    cv2.circle(frame, joints['right_elbow'], 8, (255, 200, 0), -1)
    cv2.circle(frame, joints['right_wrist'], 10, (255, 100, 0), -1)

    # 左腿
    cv2.line(frame, joints['left_hip'], joints['left_knee'], (0, 100, 255), 10)
    cv2.line(frame, joints['left_knee'], joints['left_ankle'], (0, 100, 255), 10)
    cv2.circle(frame, joints['left_hip'], 10, (200, 255, 0), -1)
    cv2.circle(frame, joints['left_knee'], 8, (200, 255, 0), -1)
    cv2.circle(frame, joints['left_ankle'], 10, (150, 200, 0), -1)

    # 右腿
    cv2.line(frame, joints['right_hip'], joints['right_knee'], (0, 100, 255), 10)
    cv2.line(frame, joints['right_knee'], joints['right_ankle'], (0, 100, 255), 10)
    cv2.circle(frame, joints['right_hip'], 10, (200, 255, 0), -1)
    cv2.circle(frame, joints['right_knee'], 8, (200, 255, 0), -1)
    cv2.circle(frame, joints['right_ankle'], 10, (150, 200, 0), -1)

    # 绘制轨迹线（中心点轨迹）
    if frame_idx > 0:
        # 这里可以保存轨迹点，简化起见直接绘制
        cv2.circle(frame, (int(center_x), int(center_y)), 3, (255, 255, 0), -1)

    # 添加动作名称
    cv2.putText(frame, action_name, (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    cv2.putText(frame, action_name, (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 200, 255), 1)

    # 添加时间信息
    cv2.putText(frame, f'Time: {t:.1f}s / {duration}s', (20, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

    # 添加帧号
    cv2.putText(frame, f'Frame: {frame_idx}/{total_frames}', (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

    # 添加地面参考线
    cv2.line(frame, (0, height - 50), (width, height - 50), (100, 100, 100), 2)

    # 写入帧
    out.write(frame)

    # 显示进度
    if frame_idx % 30 == 0:
        print(f"进度: {frame_idx}/{total_frames} ({frame_idx/total_frames*100:.1f}%), 动作: {action_name}")

# 释放资源
out.release()

print(f"\n机器人运动测试视频生成完成: {output_path}")
print(f"文件大小: {os.path.getsize(output_path) / (1024*1024):.2f} MB")
print("\n视频包含三个动作阶段:")
print("  1. 挥手 (0-5秒)")
print("  2. 行走 (5-10秒)")
print("  3. 跳跃 (10-15秒)")
