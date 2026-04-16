"""
Coser视频自动化处理工具 - 公共模块
"""

from .config import (
    PROJECT_ROOT,
    DEFAULT_INPUT_DIR,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_FRAMES_DIR,
    DEFAULT_CLEANED_DIR,
    DEFAULT_TRACKS_DIR,
    DEFAULT_EXTRACT_CONFIG,
    DEFAULT_CLEAN_CONFIG,
    DEFAULT_TRACK_CONFIG,
    load_config,
    merge_config,
    parse_args,
    build_config_from_args,
)

from .utils import (
    setup_logger,
    ensure_dir,
    list_video_files,
    list_image_files,
    get_video_name,
    clean_output_dir,
    format_duration,
    print_progress,
    get_timestamp,
)
