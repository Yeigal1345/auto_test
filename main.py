# -*- coding: utf-8 -*-
"""
pywinauto 落地项目 - 终极连接修复版 (Ruff 规范版)
采用 "先启动进程，再强制连接" 的策略，并修复了所有 bare except 警告
"""

import os
import sys
import time
import logging
import traceback
import subprocess


# ================= 日志配置 =================
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - [%(levelname)s] - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


# ================= 记事本自动化 =================
def run_notepad_case():
    print("\n" + "=" * 40)
    print("[步骤 1] 开始执行：记事本自动化测试 (连接修复版)")
    print("=" * 40)

    app = None
    try:
        from pywinauto import Application

        # 1. 使用系统命令直接启动记事本，不依赖 pywinauto 的 start
        print("-> 正在通过系统命令启动记事本...")
        subprocess.Popen("notepad.exe")

        # 2. 给系统更长的初始化时间 (Win11 记事本启动较慢)
        print("-> 等待系统初始化记事本 (5秒)...")
        time.sleep(5)

        # 3. 核心修复：不通过 start 返回值，而是通过标题正则重新连接进程
        print("-> 正在尝试连接到记事本进程...")
        app = Application(backend="uia").connect(title_re=".*记事本.*|.*Notepad.*", timeout=10)

        # 4. 获取主窗口
        main_win = app.top_window()
        main_win.wait("ready", timeout=10)
        print(f"-> 成功锁定窗口，标题：{main_win.window_text()}")

        # 5. 强制激活窗口
        print("-> 正在激活窗口...")
        main_win.set_focus()
        main_win.maximize()
        time.sleep(1)

        # 6. 智能查找输入区域 (修复 bare except)
        print("-> 正在寻找输入区域...")
        edit_area = None
        try:
            # Win11 优先找 Document
            edit_area = main_win.child_window(control_type="Document")
            print("   -> 找到 Document 控件")
        except Exception:  # 修复点 1：指定异常类型
            try:
                # Win10 找 Edit
                edit_area = main_win.child_window(control_type="Edit")
                print("   -> 找到 Edit 控件")
            except Exception:  # 修复点 2：指定异常类型
                # 兜底：直接发给窗口
                edit_area = main_win
                print("   -> 使用主窗口作为输入目标")

        # 7. 输入文本
        print("-> 正在输入文本...")
        try:
            edit_area.click_input()  # 点击一下确保光标在
            time.sleep(0.5)
        except Exception:  # 修复点 3：指定异常类型
            pass

        text_to_type = "Hello pywinauto!\nThis is a connection test.\n"
        # 使用 send_keys 模拟底层键盘输入，兼容性更强
        edit_area.type_keys(text_to_type, with_spaces=True, pause=0.1)

        print("[PASS] 文本输入指令已发送！")

        # 8. 保存文件 (Ctrl+S)
        output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
        os.makedirs(output_dir, exist_ok=True)
        target_file = os.path.join(output_dir, "auto_save.txt")

        print(f"-> 正在保存文件到：{target_file}")
        main_win.type_keys("^s")  # Ctrl+S

        # 9. 处理另存为对话框 (修复 bare except)
        time.sleep(2)
        try:
            # 尝试连接另存为窗口
            save_dlg = app.window(title_re=".*另存为.*|.*Save As.*")
            save_dlg.wait("visible", timeout=5)
        except Exception:  # 修复点 4：指定异常类型
            save_dlg = app.top_window()  # 兜底

        print("-> 正在输入文件名...")
        save_dlg.type_keys(target_file, with_spaces=True)
        time.sleep(1)
        save_dlg.type_keys("{ENTER}")

        time.sleep(2)
        print("[PASS] 文件保存指令已发送！")

    except Exception as e:
        print(f"[ERROR] 记事本测试出错：{e}")
        traceback.print_exc()
    finally:
        print("\n-> 测试完成。请查看桌面上的记事本窗口。")


# ================= 主程序入口 =================
def main():
    setup_logging()
    print(">>> 程序启动...")

    try:
        run_notepad_case()
        print("\n" + "=" * 40)
        print("[SUCCESS] 流程执行完毕！")
        print("=" * 40)
    except Exception as e:
        print(f"\n[FATAL] 程序发生严重错误：{e}")
        traceback.print_exc()
    finally:
        input("\n请按【回车键】退出...")


if __name__ == "__main__":
    main()
