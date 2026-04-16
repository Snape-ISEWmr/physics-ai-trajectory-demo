"""
生成测试视频 - 使用OpenCV创建一个包含简单动画的视频
"""

import cv2
import numpy as np
import os

# 视频参数
width, height = 640, 360
fps = 30
duration = 10  # 秒
total_frames = fps * duration

# 输出路径
output_path = 'input/test_video.mp4'

# 创建视频写入器
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

print(f"生成测试视频: {output_path}")
print(f"分辨率: {width}x{height}, 帧率: {fps}fps, 时长: {duration}秒")

# 生成帧
for frame_idx in range(total_frames):
    # 创建黑色背景
    frame = np.zeros((height, width, 3), dtype=np.uint8)

    # 绘制移动的圆形（模拟人物）
    t = frame_idx / fps  # 时间（秒）

    # 主圆形（身体中心）
    center_x = int(width/2 + 100 * np.sin(t * 2))
    center_y = int(height/2 + 50 * np.cos(t * 1.5))
    cv2.circle(frame, (center_x, center_y), 30, (0, 255, 0), -1)

    # 头部
    head_x = int(center_x + 20 * np.sin(t * 3))
    head_y = int(center_y - 40)
    cv2.circle(frame, (head_x, head_y), 15, (0, 200, 255), -1)

    # 手臂（模拟动作）
    arm_length = 40
    left_arm_x = int(center_x - arm_length * np.sin(t * 4))
    left_arm_y = int(center_y - arm_length * np.cos(t * 4))
    cv2.line(frame, (center_x, center_y), (left_arm_x, left_arm_y), (255, 0, 0), 3)
    cv2.circle(frame, (left_arm_x, left_arm_y), 8, (255, 0, 0), -1)

    right_arm_x = int(center_x + arm_length * np.sin(t * 4 + np.pi/2))
    right_arm_y = int(center_y - arm_length * np.cos(t * 4 + np.pi/2))
    cv2.line(frame, (center_x, center_y), (right_arm_x, right_arm_y), (255, 0, 0), 3)
    cv2.circle(frame, (right_arm_x, right_arm_y), 8, (255, 0, 0), -1)

    # 腿部
    leg_length = 50
    left_leg_x = int(center_x - 30 + leg_length * np.sin(t * 2))
    left_leg_y = int(center_y + 40 + leg_length * np.abs(np.cos(t * 2)))
    cv2.line(frame, (center_x - 15, center_y + 30), (left_leg_x, left_leg_y), (0, 0, 255), 3)

    right_leg_x = int(center_x + 30 + leg_length * np.sin(t * 2 + np.pi))
    right_leg_y = int(center_y + 40 + leg_length * np.abs(np.cos(t * 2 + np.pi)))
    cv2.line(frame, (center_x + 15, center_y + 30), (right_leg_x, right_leg_y), (0, 0, 255), 3)

    # 添加帧号
    cv2.putText(frame, f'Frame: {frame_idx}/{total_frames}', (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # 写入帧
    out.write(frame)

    # 显示进度
    if frame_idx % 30 == 0:
        print(f"进度: {frame_idx}/{total_frames} ({frame_idx/total_frames*100:.1f}%)")

# 释放资源
out.release()

print(f"\n测试视频生成完成: {output_path}")
print(f"文件大小: {os.path.getsize(output_path) / (1024*1024):.2f} MB")
