#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import subprocess
import json
import datetime
import re
from pathlib import Path
from collections import defaultdict

class ProjectAnalyzer:
    """自动分析今日项目工作并生成打卡内容"""

    def __init__(self):
        self.today = datetime.date.today()
        self.projects = []
        self.tech_stack = set()
        self.features = []

    def find_today_projects(self, base_path="/Volumes/Mini/my projects"):
        """查找今天修改过的项目"""
        print(f"🔍 扫描项目目录: {base_path}")

        projects = []
        for root, dirs, files in os.walk(base_path):
            # 跳过隐藏目录和node_modules
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'node_modules']

            for file in files:
                file_path = os.path.join(root, file)
                try:
                    # 获取文件修改时间
                    mtime = os.path.getmtime(file_path)
                    mdate = datetime.date.fromtimestamp(mtime)

                    # 如果是今天修改的文件
                    if mdate == self.today:
                        project_name = os.path.basename(root)
                        if project_name not in projects:
                            projects.append(project_name)

                        # 识别技术栈
                        self.detect_tech_from_file(file)

                except Exception:
                    continue

        self.projects = projects
        return projects

    def detect_tech_from_file(self, filename):
        """根据文件名识别技术栈"""
        filename_lower = filename.lower()

        tech_mapping = {
            '.html': 'HTML5',
            '.css': 'CSS3',
            '.js': 'JavaScript',
            '.jsx': 'React',
            '.tsx': 'TypeScript/React',
            '.ts': 'TypeScript',
            '.vue': 'Vue',
            '.py': 'Python',
            '.java': 'Java',
            '.go': 'Go',
            '.rs': 'Rust',
            '.swift': 'Swift',
            '.json': '配置管理',
            '.yaml': 'CI/CD',
            '.yml': 'CI/CD',
            '.md': '文档编写'
        }

        for ext, tech in tech_mapping.items():
            if filename_lower.endswith(ext):
                self.tech_stack.add(tech)

        # 特殊文件识别
        special_files = {
            'package.json': 'Node.js',
            'requirements.txt': 'Python',
            'dockerfile': 'Docker',
            'docker-compose': 'Docker',
            '.gitignore': 'Git',
            'readme.md': '项目文档'
        }

        for file, tech in special_files.items():
            if file in filename_lower:
                self.tech_stack.add(tech)

    def analyze_git_commits(self, repo_path):
        """分析Git提交记录"""
        try:
            os.chdir(repo_path)

            # 获取今天的提交
            cmd = f'git log --since="midnight" --pretty=format:"%s" --author="$(git config user.name)"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

            if result.returncode == 0 and result.stdout:
                commits = result.stdout.strip().split('\n')

                # 分析提交信息提取功能点
                for commit in commits:
                    # 提取关键词
                    if '添加' in commit or 'add' in commit.lower():
                        self.features.append('新功能开发')
                    if '修复' in commit or 'fix' in commit.lower():
                        self.features.append('Bug修复')
                    if '优化' in commit or 'optimize' in commit.lower():
                        self.features.append('性能优化')
                    if '重构' in commit or 'refactor' in commit.lower():
                        self.features.append('代码重构')
                    if '更新' in commit or 'update' in commit.lower():
                        self.features.append('功能更新')
                    if '文档' in commit or 'doc' in commit.lower():
                        self.features.append('文档编写')

                return commits
        except Exception as e:
            print(f"Git分析失败: {e}")

        return []

    def count_code_changes(self, repo_path):
        """统计代码变更量"""
        try:
            os.chdir(repo_path)

            # 获取今天的代码变更统计
            cmd = 'git diff --shortstat "@{midnight}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

            if result.returncode == 0 and result.stdout:
                # 解析输出，例如: "3 files changed, 120 insertions(+), 30 deletions(-)"
                stats = result.stdout.strip()

                # 提取数字
                files_match = re.search(r'(\d+)\s+file', stats)
                insertions_match = re.search(r'(\d+)\s+insertion', stats)
                deletions_match = re.search(r'(\d+)\s+deletion', stats)

                files = int(files_match.group(1)) if files_match else 0
                insertions = int(insertions_match.group(1)) if insertions_match else 0
                deletions = int(deletions_match.group(1)) if deletions_match else 0

                return {
                    'files': files,
                    'insertions': insertions,
                    'deletions': deletions,
                    'total': insertions + deletions
                }
        except Exception as e:
            print(f"代码统计失败: {e}")

        return {'files': 0, 'insertions': 0, 'deletions': 0, 'total': 0}

    def estimate_work_time(self, code_changes):
        """根据代码变更量估算工作时间"""
        total_changes = code_changes['total']

        if total_changes < 50:
            return "2-3"
        elif total_changes < 150:
            return "3-4"
        elif total_changes < 300:
            return "4-5"
        elif total_changes < 500:
            return "5-6"
        else:
            return "6+"

    def generate_content(self):
        """生成打卡内容"""

        # 默认值
        if not self.projects:
            self.projects = ['项目']
        if not self.tech_stack:
            self.tech_stack = {'前端开发'}
        if not self.features:
            self.features = ['功能开发']

        # 去重
        self.features = list(set(self.features))

        # 估算工作时间（可以根据文件数量或代码行数）
        work_time = "4-5"

        # 生成内容
        projects_str = '、'.join(self.projects[:3])
        tech_str = '、'.join(list(self.tech_stack)[:3])
        features_str = '、'.join(self.features[:3])

        action = f"今天花了{work_time}小时使用Claude Code完成了{projects_str}的开发工作，主要运用{tech_str}等技术栈，成功实现了{features_str}等核心功能模块，代码质量和项目进度都达到预期目标"

        gain = f"深入掌握了{list(self.tech_stack)[0]}的实战应用技巧，透彻理解了项目架构设计原理，同时提升了问题解决能力，代码质量和开发效率都有明显提升，为后续开发积累了宝贵经验"

        insight = f"通过今天{projects_str}的开发实践，深刻体会到AI辅助编程带来的效率提升。Claude Code不仅帮助快速实现功能，更重要的是提供了最佳实践思路。保持学习热情，每天都有新收获，技术之路永无止境"

        full_content = f"【今日行动】{action} 【实操收获】{gain} 【学习感悟】{insight}"

        return {
            'action': action,
            'gain': gain,
            'insight': insight,
            'full_content': full_content,
            'length': len(full_content),
            'projects': self.projects,
            'tech_stack': list(self.tech_stack),
            'features': self.features
        }

    def save_to_json(self, data):
        """保存分析结果为JSON"""
        output_file = 'today_analysis.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✅ 分析结果已保存到: {output_file}")
        return output_file

def main():
    print("🚀 Vibe Coding 自动分析工具")
    print("=" * 50)

    analyzer = ProjectAnalyzer()

    # 1. 查找今天修改的项目
    projects = analyzer.find_today_projects()
    print(f"📁 今日项目: {', '.join(projects) if projects else '未检测到'}")

    # 2. 分析Git提交（如果有）
    for project in projects[:3]:  # 只分析前3个项目
        project_path = f"/Volumes/Mini/my projects/{project}"
        if os.path.exists(os.path.join(project_path, '.git')):
            print(f"📊 分析Git历史: {project}")
            analyzer.analyze_git_commits(project_path)
            stats = analyzer.count_code_changes(project_path)
            if stats['total'] > 0:
                print(f"   - 代码变更: {stats['files']}个文件, +{stats['insertions']}/-{stats['deletions']}行")

    # 3. 生成内容
    content = analyzer.generate_content()

    print("\n" + "=" * 50)
    print("📝 生成的打卡内容:")
    print("=" * 50)
    print(f"\n{content['full_content']}\n")
    print(f"📊 字数统计: {content['length']}字")
    print(f"💻 技术栈: {', '.join(content['tech_stack'])}")
    print(f"✨ 功能点: {', '.join(content['features'])}")

    # 4. 保存结果
    analyzer.save_to_json(content)

    # 5. 生成HTML文件供浏览器使用
    html_content = f"""
    <script>
        // 自动填充到打卡生成器
        if (window.opener || window.parent !== window) {{
            const data = {json.dumps(content, ensure_ascii=False)};

            // 尝试填充父窗口的表单
            try {{
                if (window.parent.document.getElementById('action')) {{
                    window.parent.document.getElementById('action').value = data.action;
                    window.parent.document.getElementById('gain').value = data.gain;
                    window.parent.document.getElementById('insight').value = data.insight;
                    window.parent.updateWordCount && window.parent.updateWordCount();
                }}
            }} catch(e) {{
                console.log('无法访问父窗口');
            }}

            // 显示结果
            document.write('<h2>分析完成！</h2>');
            document.write('<p>已生成{content['length']}字的打卡内容</p>');
            document.write('<p>请返回打卡生成器查看</p>');
        }}
    </script>
    """

    with open('auto_result.html', 'w', encoding='utf-8') as f:
        f.write(html_content)

    return content

if __name__ == "__main__":
    main()