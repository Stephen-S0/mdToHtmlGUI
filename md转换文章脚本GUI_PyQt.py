#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import subprocess
import platform
import shutil
import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTextEdit, QFileDialog, 
    QFrame, QSplitter, QMessageBox, QGroupBox, QDialog, QDialogButtonBox,
    QTextBrowser, QSizePolicy
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QUrl, QTimer, QObject
from PyQt5.QtGui import QFont, QPixmap, QImage
import urllib.request
# from md转换文章脚本 import ensure_html_template

class SettingsDialog(QDialog):
    """设置对话框，用于修改完整模板文件和标题图片"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("自定义设置")
        # 增加窗口高度并设置最小尺寸，确保所有内容可见
        self.resize(900, 1000)  # 进一步增加窗口高度
        self.setMinimumSize(800, 900)  # 设置最小尺寸
        # 设置窗口为默认最大化状态，确保所有内容都能看到
        self.showMaximized()
        
        # 设置布局
        main_layout = QVBoxLayout(self)
        
        # 使用垂直分割器来分隔主要内容区域
        main_splitter = QSplitter(Qt.Vertical)
        main_layout.addWidget(main_splitter)
        
        # 第一部分：HTML编辑区域
        html_edit_widget = QWidget()
        html_edit_layout = QVBoxLayout(html_edit_widget)
        
        template_label = QLabel("完整模板HTML:")
        html_edit_layout.addWidget(template_label)
        
        # 添加文本编辑框用于完整模板编辑
        self.template_text_edit = QTextEdit()
        self.template_text_edit.setPlaceholderText("请输入完整的HTML模板内容...")
        self.template_text_edit.setLineWrapMode(QTextEdit.NoWrap)  # 不自动换行，便于编辑代码
        html_edit_layout.addWidget(self.template_text_edit)
        
        # 添加预览按钮
        preview_btn_layout = QHBoxLayout()
        self.preview_btn = QPushButton("预览HTML")
        self.preview_btn.clicked.connect(self.preview_html)
        preview_btn_layout.addWidget(self.preview_btn)
        preview_btn_layout.addStretch()
        html_edit_layout.addLayout(preview_btn_layout)
        
        # 设置自动预览的定时器
        self.auto_preview_timer = QTimer(self)
        self.auto_preview_timer.setSingleShot(True)
        self.auto_preview_timer.setInterval(500)  # 500毫秒延迟，避免过于频繁的预览更新
        self.auto_preview_timer.timeout.connect(self.preview_html)
        
        # 连接文本变化信号到自动预览
        self.template_text_edit.textChanged.connect(self.schedule_auto_preview)
        
        # 将HTML编辑区域添加到主分割器
        main_splitter.addWidget(html_edit_widget)
        
        # 第二部分：HTML预览区域
        preview_widget = QWidget()
        preview_layout = QVBoxLayout(preview_widget)
        
        # 添加预览标签
        preview_label = QLabel("HTML预览:")
        preview_layout.addWidget(preview_label)
        
        # 添加HTML预览组件
        self.html_preview = QWebEngineView()
        self.html_preview.setMinimumHeight(300)
        preview_layout.addWidget(self.html_preview)
        
        # 将HTML预览区域添加到主分割器
        main_splitter.addWidget(preview_widget)
        
        # 第三部分：图片设置区域
        images_widget = QWidget()
        images_layout = QVBoxLayout(images_widget)
        
        # 添加二级标题图片URL设置
        h2_img_label = QLabel("二级标题图片URL:")
        images_layout.addWidget(h2_img_label)
        
        self.h2_img_edit = QLineEdit()
        self.h2_img_edit.setPlaceholderText("请输入二级标题图片URL...")
        self.h2_img_edit.textChanged.connect(self.update_h2_preview)
        images_layout.addWidget(self.h2_img_edit)
        
        # 添加二级标题图片预览
        self.h2_preview_label = QLabel("图片预览:")
        images_layout.addWidget(self.h2_preview_label)
        
        self.h2_preview = QLabel()
        self.h2_preview.setAlignment(Qt.AlignCenter)
        self.h2_preview.setFixedHeight(100)
        self.h2_preview.setStyleSheet("border: 1px solid #CCCCCC; background-color: #F5F5F5;")
        images_layout.addWidget(self.h2_preview)
        
        # 添加三级标题图片URL设置
        h3_img_label = QLabel("三级标题图片URL:")
        images_layout.addWidget(h3_img_label)
        
        self.h3_img_edit = QLineEdit()
        self.h3_img_edit.setPlaceholderText("请输入三级标题图片URL...")
        self.h3_img_edit.textChanged.connect(self.update_h3_preview)
        images_layout.addWidget(self.h3_img_edit)
        
        # 添加三级标题图片预览
        self.h3_preview_label = QLabel("图片预览:")
        images_layout.addWidget(self.h3_preview_label)
        
        self.h3_preview = QLabel()
        self.h3_preview.setAlignment(Qt.AlignCenter)
        self.h3_preview.setFixedHeight(100)
        self.h3_preview.setStyleSheet("border: 1px solid #CCCCCC; background-color: #F5F5F5;")
        images_layout.addWidget(self.h3_preview)
        
        # 添加底部引导图片URL设置
        footer_img_label = QLabel("底部引导图片URL:")
        images_layout.addWidget(footer_img_label)
        
        self.footer_img_edit = QLineEdit()
        self.footer_img_edit.setPlaceholderText("请输入底部引导图片URL...")
        self.footer_img_edit.textChanged.connect(self.update_footer_preview)
        images_layout.addWidget(self.footer_img_edit)
        
        # 添加底部引导图片预览
        self.footer_preview_label = QLabel("图片预览:")
        images_layout.addWidget(self.footer_preview_label)
        
        self.footer_preview = QLabel()
        self.footer_preview.setAlignment(Qt.AlignCenter)
        self.footer_preview.setFixedHeight(100)
        self.footer_preview.setStyleSheet("border: 1px solid #CCCCCC; background-color: #F5F5F5;")
        images_layout.addWidget(self.footer_preview)
        
        # 将图片设置区域添加到主分割器
        main_splitter.addWidget(images_widget)
        
        # 设置分割器初始大小和手柄宽度
        main_splitter.setSizes([300, 300, 300])  # 设置各部分初始大小
        main_splitter.setHandleWidth(8)  # 增大手柄宽度，更容易拖动
        
        # 加载当前设置
        self.load_current_settings()
        
        # 添加按钮
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)
    
    def load_current_settings(self):
        """加载当前的所有设置"""
        # 加载完整模板文件
        self.load_full_template()
        # 加载标题图片URLs
        self.load_title_images()
        # 加载底部引导图片URL
        self.load_footer_image()
        
    def load_full_template(self):
        """从模板文件中加载完整的HTML内容"""
        template_path = "./html/模版.html"
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
                self.template_text_edit.setPlainText(content)
        except Exception as e:
            QMessageBox.warning(self, "警告", f"读取模板文件失败: {str(e)}")
            
    def schedule_auto_preview(self):
        """安排自动预览，使用定时器避免过于频繁的更新"""
        self.auto_preview_timer.start()
        
    def preview_html(self):
        """预览当前编辑的HTML内容"""
        html_content = self.template_text_edit.toPlainText()
        if not html_content:
            return  # 内容为空时不显示警告，静默处理以避免频繁弹窗
        
        # 设置基础URL为模板文件所在目录，确保能正确加载相对路径的图片
        template_dir = "./html/"
        base_url = QUrl.fromLocalFile(template_dir)
        
        # 使用QWebEngineView的setHtml方法预览HTML
        self.html_preview.setHtml(html_content, base_url)
    
    def load_title_images(self):
        """从脚本文件中加载当前的标题图片URLs"""
        script_path = "./md转换文章脚本.py"
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # 使用正则表达式提取图片URLs
                import re
                # 提取二级标题图片URL
                h2_pattern = r'section_p_img\[\'src\'\]\s*=\s*\'([^\']*)\''
                h2_matches = re.finditer(h2_pattern, content)
                
                h2_urls = []
                for match in h2_matches:
                    h2_urls.append(match.group(1))
                
                # 第一个匹配通常是二级标题的图片
                if h2_urls:
                    self.h2_img_edit.setText(h2_urls[0])
                    self.update_h2_preview(h2_urls[0])
                
                # 提取三级标题图片URL
                # 我们需要更精确地找到三级标题的图片URL
                script_lines = content.split('\n')
                for i, line in enumerate(script_lines):
                    if 'def soupTitle3Html' in line and i + 10 < len(script_lines):
                        # 查找函数内的src设置
                        for j in range(i, min(i + 50, len(script_lines))):
                            if 'section_p_img[\'src\']' in script_lines[j]:
                                h3_match = re.search(h2_pattern, script_lines[j])
                                if h3_match:
                                    self.h3_img_edit.setText(h3_match.group(1))
                                    self.update_h3_preview(h3_match.group(1))
                                    break
                        break
        except Exception as e:
            QMessageBox.warning(self, "警告", f"读取脚本文件失败: {str(e)}")
            
    def load_footer_image(self):
        """从模板文件中加载当前的底部引导图片URL"""
        template_path = "./html/模版.html"
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # 使用正则表达式提取底部引导图片URL
                import re
                pattern = r'<img data-backh="161" data-backw="462" data-imgqrcoded="1" data-width="80%" draggable="false" src="([^"]*)" style="letter-spacing: 0.578px; width: 80%; transform: rotateZ\(0deg\);"/>'
                match = re.search(pattern, content)
                
                if match:
                    footer_image_url = match.group(1)
                    self.footer_img_edit.setText(footer_image_url)
                    self.update_footer_preview(footer_image_url)
                else:
                    self.footer_img_edit.setText("")
        except Exception as e:
            QMessageBox.warning(self, "警告", f"读取模板文件失败: {str(e)}")
    
    def update_image_preview(self, preview_label, text_edit, url=None):
        """更新图片预览的通用方法"""
        if url is None:
            url = text_edit.text()
        self._update_preview(preview_label, url)
    
    def update_h2_preview(self, url=None):
        """更新二级标题图片预览"""
        self.update_image_preview(self.h2_preview, self.h2_img_edit, url)
    
    def update_h3_preview(self, url=None):
        """更新三级标题图片预览"""
        self.update_image_preview(self.h3_preview, self.h3_img_edit, url)
        
    def update_footer_preview(self, url=None):
        """更新底部引导图片预览"""
        self.update_image_preview(self.footer_preview, self.footer_img_edit, url)
    
    def _update_preview(self, preview_label, url):
        """更新图片预览的通用方法"""
        if not url:
            preview_label.setText("无图片")
            return
        
        try:
            # 尝试加载图片
            image_data = urllib.request.urlopen(url).read()
            image = QImage()
            image.loadFromData(image_data)
            
            if not image.isNull():
                # 调整图片大小以适应预览区域
                scaled_image = image.scaled(
                    preview_label.width(), 
                    preview_label.height(), 
                    Qt.KeepAspectRatio, 
                    Qt.SmoothTransformation
                )
                preview_label.setPixmap(QPixmap.fromImage(scaled_image))
            else:
                preview_label.setText("无法加载图片")
        except Exception as e:
            preview_label.setText("无法加载图片")
    
    def save_settings(self):
        """保存所有设置"""
        # 保存完整模板文件
        template_saved = self.save_full_template()
        # 保存标题图片URLs
        images_saved = self.save_title_images()
        # 保存底部引导图片URL
        footer_saved = self.save_footer_image()
        
        return template_saved and images_saved and footer_saved
    
    def save_full_template(self):
        """保存完整的模板文件"""
        template_path = "./html/模版.html"
        new_template = self.template_text_edit.toPlainText()
        
        try:
            # 直接保存完整的模板内容
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write(new_template)
                
            return True
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存模板文件失败: {str(e)}")
            return False
    
    def _file_replace(self, file_path, replacement_func, error_message):
        """通用文件内容替换方法"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 调用替换函数处理内容
            updated_content = replacement_func(content)
            
            # 保存更新后的内容
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
                
            return True
        except Exception as e:
            QMessageBox.critical(self, "错误", f"{error_message}: {str(e)}")
            return False
            
    def save_title_images(self):
        """保存标题图片URLs到脚本文件"""
        script_path = "./md转换文章脚本.py"
        new_h2_img = self.h2_img_edit.text()
        new_h3_img = self.h3_img_edit.text()
        
        if not new_h2_img or not new_h3_img:
            return True  # 如果用户没有修改，则跳过保存
        
        def replace_func(lines_str):
            lines = lines_str.splitlines(keepends=True)
            import re
            h2_pattern = r"section_p_img\['src'\]\s*=\s*'([^']*)'"
            h2_found = False
            h3_found = False
            
            # 查找并替换二级标题的图片URL
            for i, line in enumerate(lines):
                if 'def soupTitle2Html' in line:
                    for j in range(i, min(i + 100, len(lines))):
                        if 'section_p_img[\'src\']' in lines[j] and not h2_found:
                            lines[j] = re.sub(h2_pattern, f"section_p_img['src'] = '{new_h2_img}'", lines[j])
                            h2_found = True
                            break
                    break
            
            # 查找并替换三级标题的图片URL
            for i, line in enumerate(lines):
                if 'def soupTitle3Html' in line:
                    for j in range(i, min(i + 100, len(lines))):
                        if 'section_p_img[\'src\']' in lines[j] and not h3_found:
                            lines[j] = re.sub(h2_pattern, f"section_p_img['src'] = '{new_h3_img}'", lines[j])
                            h3_found = True
                            break
                    break
            
            return ''.join(lines)
            
        return self._file_replace(script_path, replace_func, "保存脚本文件失败")
            
    def save_footer_image(self):
        """保存底部引导图片URL到模板文件"""
        template_path = "./html/模版.html"
        new_footer_img = self.footer_img_edit.text()
        
        if not new_footer_img:
            return True  # 如果用户没有修改，则跳过保存
        
        def replace_func(content):
            import re
            pattern = r'<img data-backh="161" data-backw="462" data-imgqrcoded="1" data-width="80%" draggable="false" src="([^"]*)" style="letter-spacing: 0.578px; width: 80%; transform: rotateZ\(0deg\);"/>'
            return re.sub(pattern, f'<img data-backh="161" data-backw="462" data-imgqrcoded="1" data-width="80%" draggable="false" src="{new_footer_img}" style="letter-spacing: 0.578px; width: 80%; transform: rotateZ(0deg);"/>', content)
            
        return self._file_replace(template_path, replace_func, "保存模板文件失败")

class BatchConvertManager(QObject):
    """批量转换管理器，负责批量处理多个Markdown文件的转换"""
    log_signal = pyqtSignal(str)
    file_complete_signal = pyqtSignal(bool, str, str)  # 单个文件完成信号 (成功, 源文件路径, 输出文件路径)
    batch_complete_signal = pyqtSignal(int, int)  # 批量完成信号 (成功数量, 总数量)
    html_content_signal = pyqtSignal(str, str)  # HTML内容信号 (文件名, HTML内容)
    
    def __init__(self, md_files, output_dir):
        super().__init__()
        self.md_files = md_files
        self.output_dir = output_dir
    
    def run(self):
        """执行批量转换"""
        success_count = 0
        total_count = len(self.md_files)
        
        try:
            # 确保输出目录存在
            if not os.path.exists(self.output_dir):
                try:
                    os.makedirs(self.output_dir)
                    self.log_signal.emit(f"已创建输出目录: {self.output_dir}")
                except Exception as e:
                    self.log_signal.emit(f"错误: 无法创建输出目录: {str(e)}")
                    self.batch_complete_signal.emit(0, total_count)
                    return
            
            # 获取当前脚本目录
            script_dir = os.path.dirname(os.path.abspath(__file__))
            main_script_path = os.path.join(script_dir, "md转换文章脚本.py")
            
            # 检查主脚本是否存在
            if not os.path.exists(main_script_path):
                self.log_signal.emit(f"错误: 找不到主脚本文件: {main_script_path}")
                self.batch_complete_signal.emit(0, total_count)
                return
            
            # 逐个处理文件
            for md_file_path in self.md_files:
                success, output_path = self._convert_single_file(md_file_path, main_script_path)
                if success:
                    success_count += 1
                
                # 发出单个文件完成信号
                self.file_complete_signal.emit(success, md_file_path, output_path)
                
        except Exception as e:
            self.log_signal.emit(f"批量转换过程中发生错误: {str(e)}")
        finally:
            # 发出批量完成信号
            self.batch_complete_signal.emit(success_count, total_count)
    
    def _convert_single_file(self, md_file_path, main_script_path):
        """转换单个Markdown文件"""
        try:
            # 确保md_file_path是绝对路径
            md_file_path_abs = os.path.abspath(md_file_path)
            md_file_name = os.path.basename(md_file_path_abs)
            output_dir = self.output_dir
            
            # 复制Markdown文件到固定输出目录
            try:
                target_md_path = os.path.join(output_dir, md_file_name)
                shutil.copy2(md_file_path_abs, target_md_path)
            except Exception as e:
                self.log_signal.emit(f"复制文件失败: {md_file_name} - {str(e)}")
                return False, ""
            
            # 执行主脚本，传递复制后的文件路径
            result = subprocess.run(
                [sys.executable, main_script_path, md_file_name],
                cwd=os.path.dirname(main_script_path),
                capture_output=True,
                text=True,
                encoding='utf-8'
            )
            
            # 检查执行结果
            if result.returncode != 0:
                self.log_signal.emit(f"转换失败: {md_file_name} - {result.stderr}")
                return False, ""
            else:
                # 生成的HTML文件路径
                name_without_ext = os.path.splitext(md_file_name)[0]
                html_file_name = name_without_ext + ".html"
                output_file_path = os.path.join(output_dir, str(html_file_name).replace(".html",".md.html"))
                
                # 读取HTML内容并发送信号
                try:
                    with open(output_file_path, 'r', encoding='utf-8') as f:
                        html_content = f.read()
                        # 发送HTML内容信号，包含文件名（不含扩展名）和内容
                        self.html_content_signal.emit(name_without_ext, html_content)
                except Exception as e:
                    self.log_signal.emit(f"读取HTML文件失败: {md_file_name} - {str(e)}")
                
                return True, output_file_path
                
        except Exception as e:
            self.log_signal.emit(f"文件转换过程中发生错误: {md_file_name} - {str(e)}")
            return False, ""

class ConvertThread(QThread):
    """转换线程，用于在后台执行Markdown转换操作"""
    log_signal = pyqtSignal(str)
    convert_complete_signal = pyqtSignal(bool, str)
    display_html_signal = pyqtSignal(str)

    def __init__(self, md_file_path, output_dir):
        super().__init__()
        self.md_file_path = md_file_path
        self.output_dir = output_dir
        self.output_file_path = None

    def run(self):
        try:
            # 检查文件是否存在
            if not os.path.exists(self.md_file_path):
                self.log_signal.emit("错误: 文件不存在")
                self.convert_complete_signal.emit(False, "")
                return

            # 确保输出目录存在
            if not os.path.exists(self.output_dir):
                try:
                    os.makedirs(self.output_dir)
                    self.log_signal.emit(f"已创建输出目录: {self.output_dir}")
                except Exception as e:
                    self.log_signal.emit(f"错误: 无法创建输出目录: {str(e)}")
                    self.convert_complete_signal.emit(False, "")
                    return

            # 获取当前脚本目录
            script_dir = os.path.dirname(os.path.abspath(__file__))
            main_script_path = os.path.join(script_dir, "md转换文章脚本.py")

            # 检查主脚本是否存在
            if not os.path.exists(main_script_path):
                self.log_signal.emit(f"错误: 找不到主脚本文件: {main_script_path}")
                self.convert_complete_signal.emit(False, "")
                return

            # 确保md_file_path是绝对路径
            md_file_path = os.path.abspath(self.md_file_path)
            md_file_name = os.path.basename(md_file_path)
            output_dir = self.output_dir
            
            # 复制Markdown文件到固定输出目录
            try:
                target_md_path = os.path.join(output_dir, md_file_name)
                shutil.copy2(md_file_path, target_md_path)
                self.log_signal.emit(f"已复制Markdown文件到: {target_md_path}")
            except Exception as e:
                self.log_signal.emit(f"复制Markdown文件失败: {str(e)}")
                self.convert_complete_signal.emit(False, "")
                return

            # 执行主脚本，传递复制后的文件路径
            result = subprocess.run(
                [sys.executable, main_script_path, md_file_name],
                cwd=script_dir,
                capture_output=True,
                text=True,
                encoding='utf-8'
            )

            # 检查执行结果
            if result.returncode != 0:
                self.log_signal.emit("转换失败!")
                self.log_signal.emit(f"错误输出: {result.stderr}")
                self.convert_complete_signal.emit(False, "")
            else:
                # 生成的HTML文件路径 - 修复扩展名问题
                name_without_ext = os.path.splitext(md_file_name)[0]  # 获取不带扩展名的文件名
                html_file_name = name_without_ext + ".html"  # 添加.html扩展名
                self.output_file_path = os.path.join(output_dir, str(html_file_name).replace(".html",".md.html"))

                self.log_signal.emit("转换成功!")
                self.log_signal.emit(f"输出文件: {self.output_file_path}")
                
                # 读取并显示HTML内容
                try:
                    with open(self.output_file_path, 'r', encoding='utf-8') as f:
                        html_content = f.read()
                        self.display_html_signal.emit(html_content)
                except Exception as e:
                    self.log_signal.emit(f"读取HTML文件失败: {str(e)}")
                
                self.convert_complete_signal.emit(True, self.output_file_path)
        except Exception as e:
            self.log_signal.emit(f"转换过程中发生错误: {str(e)}")
            self.convert_complete_signal.emit(False, "")

class MdToHtmlConverter(QMainWindow):
    """Markdown转微信公众号HTML工具的主窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Markdown转微信公众号HTML工具 ©️艺说IT")
        self.setGeometry(100, 100, 850, 950)
        
        # 设置中文字体
        font = QFont("SimHei", 10)
        self.setFont(font)
        
        # 批量转换相关变量
        self.is_batch_mode = False  # 是否为批量模式
        self.selected_directory = None  # 选中的目录
        self.batch_html_contents = {}  # 存储批量转换的HTML内容 {文件名: HTML内容}
        self.batch_total_files = 0  # 批量转换的文件总数
        
        # 状态变量
        self.output_file_path = None
        self.convert_thread = None
        self.last_click_time = 0
        self.click_interval = 0.3  # 点击间隔，避免过于频繁的点击
        
        # 固定输出目录
        self.fixed_output_dir = "./html/"
        
        # 确保固定输出目录存在
        if not os.path.exists(self.fixed_output_dir):
            os.makedirs(self.fixed_output_dir)
        
        self.latest_converted_html = None
        self.is_batch_mode = False  # 标记是否为批量转换模式
        self.selected_directory = None  # 存储选中的目录
        
        self.init_ui()
        
    def init_ui(self):
        """初始化UI组件"""
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 文件选择部分
        file_group = QGroupBox("文件选择")
        file_layout = QHBoxLayout()
        file_group.setLayout(file_layout)
        
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setReadOnly(True)
        file_layout.addWidget(self.file_path_edit, 1)
        
        self.browse_btn = QPushButton("浏览文件...")
        self.browse_btn.setFixedWidth(100)
        self.browse_btn.clicked.connect(self.browse_file)
        file_layout.addWidget(self.browse_btn)
        
        self.browse_dir_btn = QPushButton("浏览目录...")
        self.browse_dir_btn.setFixedWidth(100)
        self.browse_dir_btn.clicked.connect(self.browse_directory)
        file_layout.addWidget(self.browse_dir_btn)
        
        main_layout.addWidget(file_group)
        
        # 输出选项部分
        output_group = QGroupBox("输出选项")
        output_layout = QHBoxLayout()
        output_group.setLayout(output_layout)
        
        output_layout.addWidget(QLabel("输出目录:"))
        
        self.output_dir_edit = QLineEdit(self.fixed_output_dir)
        self.output_dir_edit.setReadOnly(True)
        output_layout.addWidget(self.output_dir_edit, 1)
        
        # 禁用浏览按钮
        self.browse_dir_btn = QPushButton("浏览...")
        self.browse_dir_btn.setFixedWidth(80)
        self.browse_dir_btn.setEnabled(False)
        output_layout.addWidget(self.browse_dir_btn)
        
        main_layout.addWidget(output_group)
        
        # 操作按钮部分
        buttons_layout = QHBoxLayout()
        
        self.convert_btn = QPushButton("开始转换")
        self.convert_btn.setFixedWidth(100)
        buttons_layout.addWidget(self.convert_btn)
        
        self.open_output_btn = QPushButton("打开输出目录")
        self.open_output_btn.setFixedWidth(120)
        self.open_output_btn.setEnabled(False)
        self.open_output_btn.clicked.connect(self.open_output_directory)
        buttons_layout.addWidget(self.open_output_btn)
        
        self.copy_html_btn = QPushButton("复制HTML内容")
        self.copy_html_btn.setFixedWidth(120)
        self.copy_html_btn.setEnabled(False)
        self.copy_html_btn.clicked.connect(self.copy_html_content)
        buttons_layout.addWidget(self.copy_html_btn)
        
        # 添加设置按钮
        self.settings_btn = QPushButton("设置")
        self.settings_btn.setFixedWidth(80)
        self.settings_btn.clicked.connect(self.on_settings_clicked)
        buttons_layout.addWidget(self.settings_btn)
        
        # 清除日志按钮放在右侧
        # self.clear_btn = QPushButton("清除日志")
        # self.clear_btn.setFixedWidth(80)
        # self.clear_btn.clicked.connect(self.clear_log)
        # buttons_layout.addWidget(self.clear_btn, alignment=Qt.AlignRight)
        
        main_layout.addLayout(buttons_layout)
        
        # 分割窗口为日志和HTML内容显示
        splitter = QSplitter(Qt.Vertical)
        splitter.setChildrenCollapsible(True)
        
        # 日志显示部分
        log_group = QGroupBox("转换日志")
        log_layout = QVBoxLayout()
        log_group.setLayout(log_layout)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setLineWrapMode(QTextEdit.WidgetWidth)
        log_layout.addWidget(self.log_text)
        
        splitter.addWidget(log_group)
        
        # HTML内容显示部分
        html_group = QGroupBox("HTML内容预览")
        html_layout = QVBoxLayout()
        html_group.setLayout(html_layout)
        
        # 添加内部垂直分割器，使HTML源代码和HTML渲染预览可以拖动
        html_inner_splitter = QSplitter(Qt.Vertical)
        html_inner_splitter.setChildrenCollapsible(True)
        
        # 文本内容预览容器
        html_source_widget = QWidget()
        html_source_layout = QVBoxLayout(html_source_widget)
        html_source_layout.addWidget(QLabel("HTML源代码:"))
        self.html_text = QTextEdit()
        self.html_text.setReadOnly(True)
        self.html_text.setLineWrapMode(QTextEdit.WidgetWidth)
        self.html_text.setMinimumHeight(0)  # 允许完全闭合
        self.html_text.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        html_source_widget.setMinimumHeight(0)  # 容器允许被压到 0 高度
        html_source_layout.addWidget(self.html_text)
        html_inner_splitter.addWidget(html_source_widget)
        
        # HTML渲染预览容器
        html_preview_widget = QWidget()
        html_preview_layout = QVBoxLayout(html_preview_widget)
        html_preview_layout.addWidget(QLabel("HTML渲染预览:"))
        
        # 使用QWebEngineView替代QTextBrowser，以获得更好的HTML和图片渲染能力
        self.html_preview = QWebEngineView()
        self.html_preview.setMinimumHeight(0)  # 允许完全闭合
        self.html_preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # 允许扩展
        
        html_preview_layout.addWidget(self.html_preview)
        html_inner_splitter.addWidget(html_preview_widget)
        
        # 调整分割器属性，使其支持鼠标拖动调整大小
        html_inner_splitter.setSizes([0, 0])  # 默认完全闭合内部垂直分割器
        html_inner_splitter.setHandleWidth(8)  # 设置分割手柄宽度，更容易拖动
        
        html_layout.addWidget(html_inner_splitter)
        
        splitter.addWidget(html_group)
        
        # 站点展示部分
        site_group = QGroupBox("微信公众号排版平台")
        site_layout = QVBoxLayout()
        site_group.setLayout(site_layout)

        # 使用QWebEngineView加载网站
        self.site_view = QWebEngineView()
        self.site_view.setMinimumHeight(220)
        self.site_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
       
        
        self.site_view.setUrl(QUrl("https://bj.96weixin.com/"))
        site_layout.addWidget(self.site_view)
        
        splitter.addWidget(site_group)
        
        # 设置分割器初始大小比例
        splitter.setCollapsible(1, True)
        splitter.setSizes([200, 0, 800])
        
        main_layout.addWidget(splitter, 1)
        
    def browse_file(self):
        """浏览选择Markdown文件"""
        if not self.debounce_click():
            return
            
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择Markdown文件", "", "Markdown文件 (*.md);;所有文件 (*.*)"
        )
        
        if file_path:
            self._set_path_and_mode(file_path, False)
            
    def _set_path_and_mode(self, path, is_batch):
        """设置路径和模式的通用方法（减少代码重复）"""
        self.file_path_edit.setText(path)
        self.log(f"已选择{'目录' if is_batch else '文件'}: {path}")
        self.is_batch_mode = is_batch
        self.selected_directory = path if is_batch else None
            
    def browse_directory(self):
        """浏览选择目录进行批量转换"""
        if not self.debounce_click():
            return
            
        directory = QFileDialog.getExistingDirectory(
            self, "选择目录", ""
        )
        
        if directory:
            self._set_path_and_mode(directory, True)
        
    def debounce_click(self):
        """防重复点击处理"""
        current_time = time.time()
        if current_time - self.last_click_time < self.click_interval:
            return False
        self.last_click_time = current_time
        return True
    
    def log(self, message):
        """记录格式化的日志信息"""
        # 添加完整的日期时间戳
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        
        self.log_text.append(log_message)
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def display_html_content(self, content):
        """显示HTML内容到文本框和HTML预览"""
        self.html_text.setPlainText(content)
        
        # 设置基础URL为HTML文件所在的目录，确保能正确加载相对路径的图片
        base_url = QUrl.fromLocalFile(self.fixed_output_dir)
        
        # 打印调试信息，帮助诊断问题
        self.log(f"设置基础URL: {base_url.toString()}")
        
        # 使用QWebEngineView的setHtml方法，它能更好地处理图片加载
        self.html_preview.setHtml(content, base_url)
        
        # 启用copy_html_btn
        self.copy_html_btn.setEnabled(True)
        
        # 记录最新转换内容并自动粘贴到底部网站编辑器
        self.latest_converted_html = content
    
    
    
    def open_output_directory(self):
        """打开输出目录"""
        # 打开输出目录而不是文件
        output_dir = self.fixed_output_dir
        if os.path.exists(output_dir):
            try:
                # 跨平台打开目录的方式
                if platform.system() == 'Windows':
                    os.startfile(output_dir)
                elif platform.system() == 'Darwin':  # macOS
                    subprocess.Popen(['open', output_dir])
                else:  # Linux
                    subprocess.Popen(['xdg-open', output_dir])
                self.log(f"已打开输出目录: {output_dir}")
            except Exception as e:
                self.log(f"打开目录失败: {str(e)}")
                QMessageBox.critical(self, "错误", f"打开目录失败: {str(e)}")
        else:
            self.log("错误: 输出目录不存在")
            QMessageBox.critical(self, "错误", "输出目录不存在")
    
    def copy_html_content(self):
        """复制HTML内容到剪贴板"""
        content = self.html_text.toPlainText()
        if content:
            clipboard = QApplication.clipboard()
            clipboard.setText(content)
            self.log("HTML内容已复制到剪贴板")
        else:
            self.log("没有HTML内容可复制")
    
    def on_settings_clicked(self):
        try:
            ensure_html_template()
        except Exception as e:
            self.log(f"初始化html模板失败: {e}")
        self.open_settings()
    
    def open_settings(self):
        """打开设置对话框"""
        if not self.debounce_click():
            return
            
        dialog = SettingsDialog(self)
        if dialog.exec_():
            if dialog.save_settings():
                self.log("设置已更新")

if __name__ == "__main__":
    # 设置应用程序的样式
    app = QApplication(sys.argv)
    
    # 在macOS上设置风格
    if platform.system() == 'Darwin':
        app.setStyle('Fusion')
    
    # 创建并显示主窗口
    window = MdToHtmlConverter()
    window.showMaximized()
    
    # 启动应用程序的主循环
    sys.exit(app.exec_())