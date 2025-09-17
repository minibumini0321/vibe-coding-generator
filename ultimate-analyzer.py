#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ultimate VibeCoding 打卡生成器
自动分析多个项目，生成具体且自然的打卡内容
"""

import os
import re
import json
import datetime
from pathlib import Path
from collections import defaultdict, Counter

class UltimateAnalyzer:
    def __init__(self, base_path="/Volumes/Mini/my projects"):
        self.base_path = base_path
        self.today = datetime.date.today()
        self.projects_data = []

        # 功能动词映射
        self.action_verbs = {
            'create': ['创建', '开发', '实现', '构建'],
            'update': ['优化', '完善', '改进', '更新'],
            'fix': ['修复', '解决', '调试', '处理'],
            'add': ['添加', '集成', '引入', '增加']
        }

    def scan_all_projects(self):
        """扫描所有今天修改的项目"""
        print("🔍 扫描项目目录...")

        for item in os.listdir(self.base_path):
            if item.startswith('.'):
                continue

            project_path = os.path.join(self.base_path, item)
            if os.path.isdir(project_path):
                project_info = self.analyze_single_project(project_path)
                if project_info and project_info['files_count'] > 0:
                    self.projects_data.append(project_info)
                    print(f"  ✓ {project_info['name']}: {project_info['files_count']}个文件")

    def analyze_single_project(self, project_path):
        """深度分析单个项目"""
        project_name = os.path.basename(project_path)

        info = {
            'name': project_name,
            'path': project_path,
            'files_count': 0,
            'functions': [],
            'features': [],
            'tech_stack': set(),
            'key_changes': [],
            'file_types': Counter()
        }

        for root, dirs, files in os.walk(project_path):
            # 跳过不需要的目录
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__', '.vscode', '.wrangler'}]

            for file in files:
                file_path = os.path.join(root, file)

                try:
                    mtime = os.path.getmtime(file_path)
                    if datetime.date.fromtimestamp(mtime) == self.today:
                        info['files_count'] += 1

                        # 统计文件类型
                        ext = os.path.splitext(file)[1].lower()
                        if ext:
                            info['file_types'][ext] += 1

                        # 分析文件内容
                        self.analyze_file_deeply(file_path, file, info)

                except Exception:
                    continue

        # 根据文件类型推断主要技术栈
        info['tech_stack'] = self.infer_tech_stack(info['file_types'], project_name)

        return info

    def analyze_file_deeply(self, file_path, filename, info):
        """深度分析文件内容，提取具体信息"""
        ext = os.path.splitext(filename)[1].lower()

        if ext not in ['.py', '.js', '.jsx', '.tsx', '.ts', '.html', '.css', '.vue']:
            return

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

                # JavaScript/TypeScript 分析
                if ext in ['.js', '.jsx', '.ts', '.tsx']:
                    # 提取函数名（更精确的正则）
                    func_patterns = [
                        r'(?:async\s+)?function\s+(\w+)',
                        r'const\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>',
                        r'(?:export\s+)?const\s+(\w+)\s*=\s*(?:async\s*)?function'
                    ]

                    for pattern in func_patterns:
                        matches = re.findall(pattern, content)
                        info['functions'].extend([m for m in matches if not m.startswith('_')])

                    # 识别具体功能
                    self.detect_js_features(content, info)

                # Python 分析
                elif ext == '.py':
                    # 提取函数和类
                    functions = re.findall(r'def\s+(\w+)\s*\(', content)
                    classes = re.findall(r'class\s+(\w+)', content)

                    info['functions'].extend([f for f in functions if not f.startswith('_')])
                    info['functions'].extend(classes)

                    # 识别Python特性
                    self.detect_python_features(content, info)

                # HTML 分析
                elif ext == '.html':
                    self.detect_html_features(content, info)

                # CSS 分析
                elif ext == '.css':
                    self.detect_css_features(content, info)

        except Exception:
            pass

    def detect_js_features(self, content, info):
        """检测JavaScript具体功能"""
        feature_patterns = {
            '状态管理': ['useState', 'useReducer', 'redux', 'store'],
            'API请求': ['fetch', 'axios', 'ajax', 'XMLHttpRequest'],
            'DOM操作': ['getElementById', 'querySelector', 'addEventListener'],
            '本地存储': ['localStorage', 'sessionStorage', 'IndexedDB'],
            '路由功能': ['Router', 'Route', 'navigate', 'push'],
            '表单处理': ['onSubmit', 'onChange', 'validation', 'formData'],
            '动画效果': ['animate', 'transition', 'keyframes', 'motion'],
            '异步处理': ['async', 'await', 'Promise', 'then']
        }

        for feature, keywords in feature_patterns.items():
            if any(keyword in content for keyword in keywords):
                info['features'].append(feature)

    def detect_python_features(self, content, info):
        """检测Python具体功能"""
        feature_patterns = {
            '文件处理': ['open(', 'with open', 'os.path', 'pathlib'],
            '数据分析': ['pandas', 'numpy', 'matplotlib', 'dataframe'],
            'Web开发': ['flask', 'django', 'fastapi', 'request'],
            '爬虫功能': ['requests', 'BeautifulSoup', 'scrapy', 'selenium'],
            'AI/ML': ['tensorflow', 'pytorch', 'sklearn', 'model'],
            '数据库': ['sqlite', 'mysql', 'postgresql', 'mongodb'],
            'JSON处理': ['json.loads', 'json.dumps', 'json.load'],
            '正则匹配': ['re.search', 're.findall', 're.match', 're.compile']
        }

        for feature, keywords in feature_patterns.items():
            if any(keyword in content.lower() for keyword in keywords):
                info['features'].append(feature)

    def detect_html_features(self, content, info):
        """检测HTML具体功能"""
        if '<form' in content:
            info['features'].append('表单交互')
        if '<canvas' in content:
            info['features'].append('Canvas绘图')
        if '<video' in content or '<audio' in content:
            info['features'].append('多媒体支持')
        if 'onclick' in content or 'addEventListener' in content:
            info['features'].append('事件处理')

    def detect_css_features(self, content, info):
        """检测CSS具体功能"""
        if 'box-shadow' in content and content.count('box-shadow') > 5:
            info['features'].append('新拟物主义UI')
        if '@keyframes' in content:
            info['features'].append('CSS动画')
        if 'grid' in content or 'flex' in content:
            info['features'].append('响应式布局')
        if '@media' in content:
            info['features'].append('媒体查询')

    def infer_tech_stack(self, file_types, project_name):
        """根据文件类型推断技术栈"""
        tech_stack = set()

        # 根据文件扩展名推断
        tech_mapping = {
            '.js': 'JavaScript',
            '.jsx': 'React',
            '.tsx': 'TypeScript/React',
            '.ts': 'TypeScript',
            '.py': 'Python',
            '.html': 'HTML5',
            '.css': 'CSS3',
            '.vue': 'Vue',
            '.java': 'Java',
            '.go': 'Go',
            '.rs': 'Rust'
        }

        for ext, count in file_types.items():
            if ext in tech_mapping:
                tech_stack.add(tech_mapping[ext])

        # 特殊项目识别
        if '游戏' in project_name or '矿工' in project_name:
            tech_stack.add('Canvas游戏开发')
        if '生成器' in project_name:
            tech_stack.add('工具开发')

        return tech_stack

    def generate_natural_content(self):
        """生成自然的打卡内容"""
        if not self.projects_data:
            return self.get_default_content()

        # 按文件修改数量排序，选择前3个项目
        sorted_projects = sorted(self.projects_data, key=lambda x: x['files_count'], reverse=True)
        main_projects = sorted_projects[:3]

        # 收集所有信息
        all_functions = []
        all_features = []
        all_tech = set()

        for proj in main_projects:
            all_functions.extend(proj['functions'][:2])  # 每个项目取2个函数
            all_features.extend(proj['features'][:2])    # 每个项目取2个功能
            all_tech.update(proj['tech_stack'])

        # 去重并限制数量
        all_functions = list(dict.fromkeys(all_functions))[:4]
        all_features = list(dict.fromkeys(all_features))[:4]
        all_tech = list(all_tech)[:3]

        # 生成内容
        action = self.generate_action(main_projects, all_functions, all_features)
        gain = self.generate_gain(all_tech, all_features, all_functions)
        insight = self.generate_insight(main_projects)

        full_content = f"【今日行动】{action} 【实操收获】{gain} 【学习感悟】{insight}"

        # 确保长度合适
        full_content = self.adjust_length(full_content, action, gain, insight)

        return {
            'content': full_content,
            'length': len(full_content),
            'projects': [p['name'] for p in main_projects],
            'functions': all_functions,
            'features': all_features,
            'tech': all_tech
        }

    def generate_action(self, projects, functions, features):
        """生成行动部分"""
        project_names = [p['name'] for p in projects]

        if len(projects) == 1:
            # 单项目
            proj = projects[0]
            func_str = '、'.join(functions[:2]) if functions else '核心功能'
            feat_str = features[0] if features else '主要功能'
            return f"今天完成了{proj['name']}的{feat_str}开发，实现了{func_str}等{proj['files_count']}个模块"

        elif len(projects) == 2:
            # 双项目
            return f"今天完成了{projects[0]['name']}的{functions[0] if functions else '功能'}开发，同时优化了{projects[1]['name']}的{features[0] if features else '界面'}"

        else:
            # 三个或更多项目
            main_proj = projects[0]
            func_str = '和'.join(functions[:2]) if functions else '核心功能'
            other_projs = '、'.join([p['name'] for p in projects[1:3]])

            return f"今天完成了{main_proj['name']}的{features[0] if features else '智能'}功能开发，实现了{func_str}等核心函数；优化了{other_projs}"

    def generate_gain(self, tech, features, functions):
        """生成收获部分"""
        if not tech:
            tech = ['编程']
        if not features:
            features = ['开发']

        tech_str = tech[0] if tech else '技术'
        feat_str = features[0] if features else '功能'

        gains = [
            f"深入掌握了{tech_str}的实战应用，理解了{feat_str}的实现原理，提升了多项目并行开发能力",
            f"掌握了{functions[0] if functions else '模块'}的实现方法，深入理解了{tech_str}在{feat_str}的应用",
            f"提升了{tech_str}和{tech[1] if len(tech) > 1 else '前端'}技术，加深了对{feat_str}的理解"
        ]

        return gains[len(tech) % len(gains)]

    def generate_insight(self, projects):
        """生成感悟部分"""
        project_count = len(projects)

        insights = [
            f"通过一天开发{project_count}个项目，体会到技术栈切换的灵活性。Claude Code让开发效率大幅提升",
            f"完成{projects[0]['name']}的开发让我明白细节决定成败，AI辅助编程是未来趋势",
            "今天的开发实践证明了模块化思维的重要性，保持学习热情才能不断进步",
            "通过实际项目开发深刻理解了工程化思维，Claude Code帮我快速解决技术难题"
        ]

        return insights[project_count % len(insights)]

    def adjust_length(self, full_content, action, gain, insight):
        """调整内容长度到140-200字"""
        length = len(full_content)

        if length > 200:
            # 缩短最长的部分
            if len(action) > 60:
                action = action[:action.rfind('；')] if '；' in action else action[:60]
            if len(gain) > 45:
                gain = gain[:45]
            full_content = f"【今日行动】{action} 【实操收获】{gain} 【学习感悟】{insight}"

        elif length < 140:
            # 补充内容
            if len(self.projects_data) > 0:
                total_files = sum(p['files_count'] for p in self.projects_data)
                action += f"，共修改{total_files}个文件"
            full_content = f"【今日行动】{action} 【实操收获】{gain} 【学习感悟】{insight}"

        return full_content

    def get_default_content(self):
        """默认内容"""
        return {
            'content': '【今日行动】今天完成了项目开发工作 【实操收获】提升了编程能力 【学习感悟】持续学习很重要',
            'length': 60,
            'projects': [],
            'functions': [],
            'features': [],
            'tech': []
        }

    def save_result(self, result):
        """保存结果"""
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'vibe_coding_{timestamp}.json'

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"\n✅ 结果已保存到: {filename}")
        return filename

def main():
    print("=" * 60)
    print("🚀 Ultimate VibeCoding 打卡生成器")
    print("=" * 60)

    analyzer = UltimateAnalyzer()

    # 扫描所有项目
    analyzer.scan_all_projects()

    if not analyzer.projects_data:
        print("❌ 未找到今天修改的项目")
        return

    # 生成内容
    result = analyzer.generate_natural_content()

    print("\n" + "=" * 60)
    print("📝 生成的打卡内容:")
    print("=" * 60)
    print(f"\n{result['content']}\n")
    print(f"📊 字数: {result['length']}字")
    print(f"📁 项目: {', '.join(result['projects'])}")
    print(f"🔧 函数: {', '.join(result['functions'][:3])}")
    print(f"✨ 功能: {', '.join(result['features'][:3])}")
    print(f"💻 技术: {', '.join(result['tech'])}")

    # 保存结果
    analyzer.save_result(result)

if __name__ == "__main__":
    main()