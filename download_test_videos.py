"""
下载测试视频脚本 - 使用可直接访问的公开视频
"""

import urllib.request
import os
import sys

def download_video(url, output_path, description=""):
    """
    下载视频文件

    Args:
        url: 视频URL
        output_path: 输出文件路径
        description: 视频描述

    Returns:
        bool: 下载是否成功
    """
    try:
        print(f"\n{'='*60}")
        print(f"正在下载: {description}")
        print(f"URL: {url}")
        print(f"输出: {output_path}")
        print(f"{'='*60}")

        # 显示下载进度
        def show_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            percent = downloaded / total_size * 100 if total_size > 0 else 0
            mb_downloaded = downloaded / (1024 * 1024)
            mb_total = total_size / (1024 * 1024)
            print(f"\r进度: {percent:.1f}% ({mb_downloaded:.1f}MB / {mb_total:.1f}MB)", end='')

        # 下载文件
        urllib.request.urlretrieve(url, output_path, show_progress)
        print()  # 换行

        # 显示文件信息
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        print(f"[OK] 下载完成: {file_size:.2f} MB")
        return True

    except Exception as e:
        print(f"\n[X] 下载失败: {e}")
        return False

def main():
    """主函数"""
    # 测试视频列表（使用可直接访问的Google测试视频）
    test_videos = [
        {
            "name": "big_buck_bunny.mp4",
            "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
            "description": "Big Buck Bunny - 经典开源动画视频"
        },
        {
            "name": "elephants_dream.mp4",
            "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
            "description": "Elephants Dream - 开源3D动画电影"
        },
        {
            "name": "for_bigger_blazes.mp4",
            "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
            "description": "For Bigger Blazes - 动作场景"
        },
        {
            "name": "for_bigger_escapes.mp4",
            "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4",
            "description": "For Bigger Escapes - 逃脱场景"
        },
        {
            "name": "for_bigger_fun.mp4",
            "url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4",
            "description": "For Bigger Fun - 娱乐场景"
        },
    ]

    # 创建输出目录
    output_dir = 'input'
    os.makedirs(output_dir, exist_ok=True)

    print("="*60)
    print("测试视频下载工具")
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

        # 检查文件是否已存在
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path) / (1024 * 1024)
            print(f"\n[{i}/{len(test_videos)}] 跳过: {video['name']} (已存在, {file_size:.2f} MB)")
            skip_count += 1
            continue

        # 下载视频
        if download_video(video['url'], output_path, video['description']):
            success_count += 1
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

    if success_count > 0:
        print("\n[OK] 下载完成！可以使用以下命令测试:")
        print(f"  python -m standalone.main -i input/ -o output")

    if fail_count > 0:
        print("\n[X] 部分视频下载失败，可能原因:")
        print("  1. 网络连接问题")
        print("  2. 视频源不可用")
        print("  3. 防火墙或代理设置")
        print("\n建议:")
        print("  - 检查网络连接")
        print("  - 尝试使用浏览器下载")
        print("  - 参考 docs/QUICK_TEST_VIDEOS.md 获取更多视频源")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n下载已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n发生错误: {e}")
        sys.exit(1)
