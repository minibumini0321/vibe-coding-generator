#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的API服务器，用于调用分析脚本
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import subprocess
import os

class AnalyzerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/analyze':
            # 运行分析脚本
            try:
                result = subprocess.run(
                    ['python3', 'ultimate-analyzer.py'],
                    capture_output=True,
                    text=True,
                    cwd='/Volumes/Mini/my projects/打卡生成器'
                )

                # 读取生成的JSON文件
                json_files = [f for f in os.listdir('.') if f.startswith('vibe_coding_') and f.endswith('.json')]
                if json_files:
                    latest_file = sorted(json_files)[-1]
                    with open(latest_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)

                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps(data).encode())
                else:
                    self.send_error(500, 'No analysis result')
            except Exception as e:
                self.send_error(500, str(e))
        else:
            self.send_error(404)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.end_headers()

if __name__ == '__main__':
    port = 8081
    server = HTTPServer(('localhost', port), AnalyzerHandler)
    print(f'API服务器运行在 http://localhost:{port}')
    print('访问 http://localhost:8081/analyze 获取分析结果')
    server.serve_forever()