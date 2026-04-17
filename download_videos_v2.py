"""
测试视频下载脚本 V2 - 使用多种方法尝试下载
"""

import os
import sys
import subprocess
import urllib.request

def try_download_with_urllib(url, output_path):
    """使用urllib下载"""
    try:
        print(f"尝试方法1: urllib下载...")
        urllib.request.urlretrieve(url, output_path)
        print(f"[OK] urllib下载成功")
        return True
    except Exception as e:
        print(f"[X] urllib下载失败: {e}")
        return False

def try_download_with_curl(url, output_path):
    """使用curl下载"""
    try:
        print(f"尝试方法2: curl下载...")
        cmd = f'curl -L -o "{output_path}" "{url}"'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
        if result.returncode == 0 and os.path.exists(output_path):
            print(f"[OK] curl下载成功")
            return True
        else:
            print(f"[X] curl下载失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"[X] curl下载失败: {e}")
        return False

def try_download_with_powershell(url, output_path):
    """使用PowerShell下载"""
    try:
        print(f"尝试方法3: PowerShell下载...")
        cmd = f'Invoke-WebRequest -Uri "{url}" -OutFile "{output_path}" -TimeoutSec 60'
        result = subprocess.run(['powershell', '-Command', cmd], capture_output=True, text=True, timeout=300)
        if result.returncode == 0 and os.path.exists(output_path):
            print(f"[OK] PowerShell下载成功")
            return True
        else:
            print(f"[X] PowerShell下载失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"[X] PowerShell下载失败: {e}")
        return False

def download_video_multi_method(url, output_path, description=""):
    """使用多种方法尝试下载视频"""
    print(f"\n{'='*60}")
    print(f"下载: {description}")
    print(f"URL: {url}")
    print(f"输出: {output_path}")
    print(f"{'='*60}")

    # 检查文件是否已存在
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        print(f"[SKIP] 文件已存在 ({file_size:.2f} MB)")
        return True

    # 尝试多种下载方法
    methods = [
        try_download_with_powershell,
        try_download_with_curl,
        try_download_with_urllib,
    ]

    for method in methods:
        try:
            if method(url, output_path):
                # 验证文件
                if os.path.exists(output_path):
                    file_size = os.path.getsize(output_path) / (1024 * 1024)
                    if file_size > 0.1:  # 至少100KB
                        print(f"[SUCCESS] 下载完成: {file_size:.2f} MB")
                        return True
                    else:
                        print(f"[WARNING] 文件太小 ({file_size:.2f} MB)，删除重试")
                        os.remove(output_path)
        except Exception as e:
            print(f"[ERROR] 方法执行失败: {e}")
            continue

    print(f"[FAILED] 所有下载方法都失败")
    return False

def main():
    """主函数"""
    # 测试视频列表 - 使用多个不同的源
    test_videos = [
        {
            "name": "big_buck_bunny.mp4",
            "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
            "description": "Big Buck Bunny - 经典开源动画"
        },
        {
            "name": "elephants_dream.mp4",
            "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
            "description": "Elephants Dream - 开源3D动画"
        },
        {
            "name": "sample_video.mp4",
            "url": "https://sample-videos.com/video321/mp4/720/big_buck_bunny_720p_1mb.mp4",
            "description": "Sample Video - 1MB测试视频"
        },
        {
            "name": "test_clip.mp4",
            "url": "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_2mb.mp4",
            "description": "Test Clip - 2MB测试视频"
        },
    ]

    # 创建输出目录
    output_dir = 'input'
    os.makedirs(output_dir, exist_ok=True)

    print("="*60)
    print("测试视频下载工具 V2")
    print("="*60)
    print(f"输出目录: {output_dir}")
    print(f"待下载视频: {len(test_videos)} 个")
    print("="*60)

    # 统计
    success_count = 0
    skip_count = 0
    fail_count = 0

    # 下载视频
    for i, video in enumerate(test_videos, 1):
        output_path = os.path.join(output_dir, video['name'])

        print(f"\n[{i}/{len(test_videos)}] 开始下载...")
        if download_video_multi_method(video['url'], output_path, video['description']):
            success_count += 1
        elif os.path.exists(output_path):
            skip_count += 1
        else:
            fail_count += 1

    # 显示汇总
    print("\n" + "="*60)
    print("下载汇总")
    print("="*60)
    print(f"成功: {success_count} 个")
    print(f"跳过: {skip_count} 个")
    print(f"失败: {fail_count} 个")
    print(f"总计: {len(test_videos)} 个")
    print("="*60)

    # 列出当前可用的视频
    print("\n当前可用视频:")
    video_files = [f for f in os.listdir(output_dir) if f.endswith(('.mp4', '.mov', '.avi', '.mkv'))]
    if video_files:
        for f in video_files:
            path = os.path.join(output_dir, f)
            size = os.path.getsize(path) / (1024 * 1024)
            print(f"  - {f} ({size:.2f} MB)")
    else:
        print("  (无)")

    if success_count > 0:
        print("\n[OK] 下载完成！可以使用以下命令测试:")
        print(f"  python -m standalone.main -i input/ -o output")

    if fail_count > 0:
        print("\n[INFO] 部分视频下载失败，建议:")
        print("  1. 检查网络连接")
        print("  2. 尝试使用浏览器手动下载")
        print("  3. 使用现有的测试视频:")
        print("     - video.mp4")
        print("     - test_video.mp4")
        print("     - robot_motion.mp4")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n下载已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n发生错误: {e}")
        sys.exit(1)
