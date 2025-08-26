#!/usr/bin/env python3
"""
用于设置每天自动运行的脚本
支持从外部文件加载收件人列表
"""
import subprocess
import sys
import os
import argparse


def main():
    # 设置命令行参数解析
    parser = argparse.ArgumentParser(description='必应4K壁纸邮件服务定时任务')
    parser.add_argument('--recipients', type=str, help='收件人邮箱列表，用逗号分隔')
    parser.add_argument('--recipients-file', type=str, help='收件人列表文件路径')
    args = parser.parse_args()

    # 获取脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    script_path = os.path.join(script_dir, "bing_wallpaper_mailer.py")

    # 构建命令
    cmd = [sys.executable, script_path]

    # 添加收件人参数
    if args.recipients:
        cmd.extend(['--recipients', args.recipients])
    elif args.recipients_file:
        cmd.extend(['--recipients', args.recipients_file])

    # 运行主脚本
    result = subprocess.run(cmd, capture_output=True, text=True)

    # 输出结果
    print("STDOUT:", result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)

    return result.returncode


if __name__ == "__main__":
    exit(main())