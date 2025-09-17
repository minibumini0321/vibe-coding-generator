#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import json
import datetime
from pathlib import Path
from collections import defaultdict

class SmartProjectAnalyzer:
    """深度分析项目，提取具体的函数名、组件名、功能细节"""

    def __init__(self):
        self.today = datetime.date.today()
        self.project_details = {}
        self.functions_added = []
        self.components_created = []
        self.specific_features = []
        self.actual_tech = set()
        self.code_snippets = []

    def analyze_project_deeply(self, project_path):
        """深度分析项目文件，提取具体内容"""

        project_name = os.path.basename(project_path)
        print(f"🔍 深度分析项目: {project_name}")

        details = {
            'name': project_name,
            'files_modified': [],
            'functions': [],
            'components': [],
            'features': [],
            'tech_used': set(),
            'specific_changes': []
        }

        for root, dirs, files in os.walk(project_path):
            # 跳过不需要的目录
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__', '.vscode'}]

            for file in files:
                file_path = os.path.join(root, file)

                # 检查是否是今天修改的
                try:
                    mtime = os.path.getmtime(file_path)
                    mdate = datetime.date.fromtimestamp(mtime)

                    if mdate == self.today:
                        details['files_modified'].append(file)

                        # 分析具体文件内容
                        self.analyze_file_content(file_path, file, details)

                except Exception as e:
                    continue

        return details

    def analyze_file_content(self, file_path, filename, details):
        """分析文件内容，提取具体的函数名、组件名等"""

        try:
            # 只读取文本文件
            if filename.endswith(('.py', '.js', '.jsx', '.tsx', '.ts', '.html', '.css', '.vue')):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

                    # JavaScript/TypeScript 文件
                    if filename.endswith(('.js', '.jsx', '.ts', '.tsx')):
                        details['tech_used'].add('JavaScript')

                        # 提取函数名
                        functions = re.findall(r'function\s+(\w+)\s*\(|const\s+(\w+)\s*=\s*\([^)]*\)\s*=>|const\s+(\w+)\s*=\s*async\s*\(', content)
                        for func_tuple in functions:
                            func_name = next(f for f in func_tuple if f)
                            if func_name and not func_name.startswith('_'):
                                details['functions'].append(func_name)

                                # 根据函数名推测功能
                                if 'analyze' in func_name.lower():
                                    details['features'].append('自动分析功能')
                                elif 'generate' in func_name.lower():
                                    details['features'].append('内容生成功能')
                                elif 'copy' in func_name.lower():
                                    details['features'].append('复制功能')
                                elif 'save' in func_name.lower() or 'storage' in func_name.lower():
                                    details['features'].append('本地存储功能')
                                elif 'update' in func_name.lower():
                                    details['features'].append('实时更新功能')

                        # 提取 React 组件
                        components = re.findall(r'(?:function|const)\s+([A-Z]\w+)\s*[=\(]', content)
                        details['components'].extend(components)

                        # 检测具体技术
                        if 'useState' in content or 'useEffect' in content:
                            details['tech_used'].add('React Hooks')
                            details['features'].append('状态管理')
                        if 'getElementById' in content:
                            details['tech_used'].add('原生DOM操作')
                        if 'localStorage' in content:
                            details['features'].append('本地数据持久化')
                        if 'fetch(' in content or 'axios' in content:
                            details['features'].append('API请求')

                    # Python 文件
                    elif filename.endswith('.py'):
                        details['tech_used'].add('Python')

                        # 提取类和函数
                        classes = re.findall(r'class\s+(\w+)', content)
                        functions = re.findall(r'def\s+(\w+)\s*\(', content)

                        details['components'].extend(classes)
                        details['functions'].extend([f for f in functions if not f.startswith('_')])

                        # 检测具体库
                        if 'import os' in content or 'from pathlib' in content:
                            details['features'].append('文件系统操作')
                        if 'import json' in content:
                            details['features'].append('JSON数据处理')
                        if 'import re' in content:
                            details['features'].append('正则表达式匹配')
                        if 'git' in content.lower():
                            details['features'].append('Git集成')

                    # HTML 文件
                    elif filename.endswith('.html'):
                        details['tech_used'].add('HTML5')

                        # 提取具体元素
                        if '<textarea' in content:
                            details['features'].append('文本输入框')
                        if '<button' in content:
                            buttons = re.findall(r'<button[^>]*>([^<]+)</button>', content)
                            for btn_text in buttons[:3]:  # 只取前3个按钮
                                if '分析' in btn_text:
                                    details['features'].append('一键分析按钮')
                                elif '生成' in btn_text:
                                    details['features'].append('内容生成按钮')
                                elif '复制' in btn_text:
                                    details['features'].append('一键复制按钮')

                    # CSS 文件
                    elif filename.endswith('.css'):
                        details['tech_used'].add('CSS3')

                        # 检测特殊样式
                        if 'box-shadow' in content:
                            shadow_count = content.count('box-shadow')
                            if shadow_count > 10:
                                details['features'].append('新拟物主义UI设计')
                        if '@keyframes' in content:
                            details['features'].append('CSS动画效果')
                        if 'grid' in content or 'flex' in content:
                            details['features'].append('响应式布局')

        except Exception as e:
            print(f"  读取文件失败: {filename} - {e}")

    def generate_specific_content(self, all_details):
        """根据具体的项目细节生成打卡内容"""

        # 选择修改最多的项目作为主项目
        main_project = max(all_details, key=lambda d: len(d['files_modified']))

        # 只使用主项目的信息，避免混淆
        main_functions = main_project['functions'][:3] if main_project['functions'] else []
        main_features = list(dict.fromkeys(main_project['features']))[:3] if main_project['features'] else []
        main_tech = list(main_project['tech_used'])[:2] if main_project['tech_used'] else []

        # 其他项目简单提及
        other_projects = [d['name'] for d in all_details if d != main_project][:2]

        if not main_project:
            return self.generate_default_content()

        # 生成具体且自然的内容

        # 行动描述 - 具体但简洁
        if main_functions and main_features:
            # 选择最重要的2个函数
            funcs = '、'.join(main_functions[:2])

            if other_projects:
                action = f"今天完成打卡生成器的{funcs}等函数开发，实现了{main_features[0]}，同时优化了{other_projects[0]}项目"
            else:
                action = f"今天在{main_project['name']}完成了{funcs}等核心函数，实现了{main_features[0]}和{main_features[1] if len(main_features) > 1 else '界面优化'}"
        else:
            action = f"今天完成了{main_project['name']}的{len(main_project['files_modified'])}个模块开发，实现了核心功能优化"

        # 收获描述 - 技术提升
        if main_tech and main_functions:
            gain = f"掌握了{main_functions[0]}的实现方法，深入理解了{main_tech[0]}的应用场景，提升了{main_features[0] if main_features else '开发'}能力"
        else:
            gain = f"提升了{main_tech[0] if main_tech else '编程'}能力，加深了项目架构理解，积累了实战经验"

        # 感悟描述 - 简短有力
        insights = [
            f"通过实现{main_functions[0] if main_functions else '功能'}深刻体会到代码设计的重要性，AI辅助让开发更高效",
            f"今天的{main_features[0] if main_features else '开发'}让我明白细节决定成败，持续学习才能不断进步",
            f"完成{main_project['name']}的开发后，更加理解了工程化思维的价值",
            f"Claude Code帮我快速解决了{main_functions[0] if main_functions else '技术'}难题，编程需要工具和思考并重"
        ]
        insight = insights[len(main_project['name']) % len(insights)]  # 根据项目名选择不同感悟

        # 构建完整内容
        full_content = f"【今日行动】{action} 【实操收获】{gain} 【学习感悟】{insight}"

        # 确保长度在140-200之间
        if len(full_content) > 200:
            # 智能缩短，保持语义完整
            if len(action) > 60:
                action = action[:action.rfind('，')] if '，' in action else action[:60]
            if len(gain) > 45:
                gain = gain[:gain.rfind('，')] if '，' in gain else gain[:45]
            if len(insight) > 45:
                insight = insight[:insight.rfind('，')] if '，' in insight else insight[:45]
            full_content = f"【今日行动】{action} 【实操收获】{gain} 【学习感悟】{insight}"
        elif len(full_content) < 140:
            # 补充一些内容
            if len(action) < 50:
                action += f"，共修改{len(main_project['files_modified'])}个文件"
            full_content = f"【今日行动】{action} 【实操收获】{gain} 【学习感悟】{insight}"

        return {
            'action': action,
            'gain': gain,
            'insight': insight,
            'full_content': full_content,
            'length': len(full_content),
            'details': {
                'main_project': main_project['name'],
                'functions': main_functions,
                'features': main_features,
                'tech': main_tech
            }
        }

    def generate_default_content(self):
        """默认内容（当没有找到具体信息时）"""
        return {
            'action': '今天完成了项目的功能开发，优化了代码结构',
            'gain': '提升了编程能力，加深了技术理解',
            'insight': '持续学习和实践是进步的关键',
            'full_content': '【今日行动】今天完成了项目的功能开发，优化了代码结构 【实操收获】提升了编程能力，加深了技术理解 【学习感悟】持续学习和实践是进步的关键',
            'length': 96,
            'details': {}
        }

def main():
    print("🚀 智能打卡内容生成器 - 深度分析版")
    print("=" * 60)

    analyzer = SmartProjectAnalyzer()

    # 分析今天修改的项目
    base_path = "/Volumes/Mini/my projects"
    all_project_details = []

    # 扫描所有项目
    for item in os.listdir(base_path):
        project_path = os.path.join(base_path, item)
        if os.path.isdir(project_path) and not item.startswith('.'):
            # 检查是否有今天修改的文件
            has_today_files = False
            for root, dirs, files in os.walk(project_path):
                for file in files:
                    try:
                        file_path = os.path.join(root, file)
                        mtime = os.path.getmtime(file_path)
                        if datetime.date.fromtimestamp(mtime) == analyzer.today:
                            has_today_files = True
                            break
                    except:
                        continue
                if has_today_files:
                    break

            if has_today_files:
                details = analyzer.analyze_project_deeply(project_path)
                if details['files_modified']:
                    all_project_details.append(details)
                    print(f"  ✓ 发现 {len(details['files_modified'])} 个修改文件")
                    if details['functions']:
                        print(f"    - 函数: {', '.join(details['functions'][:3])}")
                    if details['features']:
                        print(f"    - 功能: {', '.join(details['features'][:3])}")

    if not all_project_details:
        print("❌ 未找到今天修改的项目")
        return

    # 生成具体内容
    print("\n" + "=" * 60)
    content = analyzer.generate_specific_content(all_project_details)

    print("📝 生成的打卡内容（包含具体细节）:")
    print("=" * 60)
    print(f"\n{content['full_content']}\n")
    print(f"📊 字数: {content['length']}字")

    if 'details' in content and content['details']:
        print(f"🎯 主项目: {content['details'].get('main_project', 'N/A')}")
        if content['details'].get('functions'):
            print(f"🔧 核心函数: {', '.join(content['details']['functions'][:3])}")
        if content['details'].get('features'):
            print(f"✨ 具体功能: {', '.join(content['details']['features'][:3])}")
        if content['details'].get('tech'):
            print(f"💻 技术栈: {', '.join(content['details']['tech'])}")

    # 保存结果
    with open('smart_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(content, f, ensure_ascii=False, indent=2)
    print(f"\n✅ 分析结果已保存到: smart_analysis.json")

if __name__ == "__main__":
    main()