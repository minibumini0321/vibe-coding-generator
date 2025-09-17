class VibeCodingGenerator {
    constructor() {
        this.taskInput = document.getElementById('taskInput');
        this.analyzeBtn = document.getElementById('analyzeBtn');
        this.actionInput = document.getElementById('action');
        this.gainInput = document.getElementById('gain');
        this.insightInput = document.getElementById('insight');
        this.wordCountEl = document.getElementById('wordCount');
        this.progressFillEl = document.getElementById('progressFill');
        this.generateBtn = document.getElementById('generateBtn');
        this.suggestBtn = document.getElementById('suggestBtn');
        this.copyBtn = document.getElementById('copyBtn');
        this.outputSection = document.getElementById('outputSection');
        this.outputContent = document.getElementById('outputContent');
        this.historyList = document.getElementById('historyList');
        this.clearHistoryBtn = document.getElementById('clearHistoryBtn');
        this.toast = document.getElementById('toast');

        this.minLength = 140;
        this.maxLength = 200;
        this.history = this.loadHistory();

        this.init();
    }

    init() {
        // 绑定事件 - 添加安全检查
        if (this.analyzeBtn) {
            this.analyzeBtn.addEventListener('click', () => this.analyzeTasks());
        }
        if (this.actionInput) {
            this.actionInput.addEventListener('input', () => this.updateWordCount());
        }
        if (this.gainInput) {
            this.gainInput.addEventListener('input', () => this.updateWordCount());
        }
        if (this.insightInput) {
            this.insightInput.addEventListener('input', () => this.updateWordCount());
        }
        if (this.generateBtn) {
            this.generateBtn.addEventListener('click', () => this.generate());
        }
        if (this.suggestBtn) {
            this.suggestBtn.addEventListener('click', () => this.showSuggestions());
        }
        if (this.copyBtn) {
            this.copyBtn.addEventListener('click', () => this.copyToClipboard());
        }
        if (this.clearHistoryBtn) {
            this.clearHistoryBtn.addEventListener('click', () => this.clearHistory());
        }

        // 初始化显示
        this.updateWordCount();
        this.renderHistory();
        this.loadDraft();
    }

    updateWordCount() {
        const content = this.getFormattedContent();
        const length = content.length;
        this.wordCountEl.textContent = length;

        // 更新进度条
        const percentage = Math.min((length / this.maxLength) * 100, 100);
        this.progressFillEl.style.width = `${percentage}%`;

        // 颜色变化
        if (length > this.maxLength) {
            this.wordCountEl.style.color = '#f44336';
            this.progressFillEl.style.background = 'linear-gradient(90deg, #ef5350, #f44336)';
        } else if (length >= this.minLength) {
            this.wordCountEl.style.color = '#4caf50';
            this.progressFillEl.style.background = 'linear-gradient(90deg, #66bb6a, #4caf50)';
        } else if (length > this.minLength * 0.9) {
            this.wordCountEl.style.color = '#ff9800';
            this.progressFillEl.style.background = 'linear-gradient(90deg, #ffa726, #ff9800)';
        } else {
            this.wordCountEl.style.color = '#5e35b1';
            this.progressFillEl.style.background = 'linear-gradient(90deg, #7e57c2, #5e35b1)';
        }

        // 自动保存草稿
        this.saveDraft();
    }

    getFormattedContent() {
        const action = this.actionInput.value.trim();
        const gain = this.gainInput.value.trim();
        const insight = this.insightInput.value.trim();

        if (!action && !gain && !insight) return '';

        let content = '';
        if (action) content += `【今日行动】${action} `;
        if (gain) content += `【实操收获】${gain} `;
        if (insight) content += `【学习感悟】${insight}`;

        return content.trim();
    }

    generate() {
        const content = this.getFormattedContent();

        if (!content) {
            this.showToast('请至少填写一项内容', 'error');
            return;
        }

        if (content.length < this.minLength) {
            this.showToast(`内容不足${this.minLength}字，请补充更多细节`, 'error');
            return;
        }

        if (content.length > this.maxLength) {
            this.showToast(`内容超出${this.maxLength}字限制，请适当精简`, 'error');
            return;
        }

        // 显示生成内容
        this.outputContent.textContent = content;
        this.outputSection.classList.add('show');

        // 添加到历史记录
        this.addToHistory(content);

        // 显示成功提示
        this.showToast('打卡内容已生成', 'success');

        // 震动反馈（如果支持）
        if (navigator.vibrate) {
            navigator.vibrate(50);
        }
    }

    analyzeTasks() {
        const taskText = this.taskInput.value.trim();

        if (!taskText) {
            this.showToast('请先输入今日完成的任务', 'error');
            return;
        }

        // 分析任务内容
        const analysis = this.analyzeTaskContent(taskText);

        // 根据分析生成内容
        this.actionInput.value = analysis.action;
        this.gainInput.value = analysis.gain;
        this.insightInput.value = analysis.insight;

        this.updateWordCount();

        // 如果生成的内容太短，补充更多细节
        let totalLength = this.getFormattedContent().length;
        while (totalLength < this.minLength) {
            // 补充细节
            this.actionInput.value = this.expandContent(this.actionInput.value, analysis.keywords, totalLength);
            this.gainInput.value = this.expandGain(this.gainInput.value, analysis.tech, totalLength);
            this.insightInput.value = this.expandInsight(this.insightInput.value, totalLength);
            this.updateWordCount();
            totalLength = this.getFormattedContent().length;

            // 防止无限循环
            if (totalLength > this.minLength * 0.95) break;
        }

        this.showToast(`根据你的任务生成了${this.getFormattedContent().length}字的内容`, 'success');
    }

    analyzeTaskContent(text) {
        // 提取关键信息
        const lines = text.split('\n').filter(line => line.trim());

        // 识别技术栈
        const techKeywords = {
            'html': 'HTML5',
            'css': 'CSS3',
            'js': 'JavaScript',
            'javascript': 'JavaScript',
            'react': 'React',
            'vue': 'Vue',
            'node': 'Node.js',
            'python': 'Python',
            'java': 'Java',
            'typescript': 'TypeScript',
            'ts': 'TypeScript',
            'next': 'Next.js',
            'express': 'Express',
            'django': 'Django',
            'flask': 'Flask',
            'spring': 'Spring Boot',
            'docker': 'Docker',
            'kubernetes': 'Kubernetes',
            'aws': 'AWS',
            'cloudflare': 'Cloudflare',
            'git': 'Git',
            'api': 'API',
            'ui': 'UI/UX',
            '新拟物': '新拟物主义',
            'database': '数据库',
            'mysql': 'MySQL',
            'mongodb': 'MongoDB',
            'redis': 'Redis'
        };

        const featureKeywords = {
            '生成器': '生成器功能',
            '打卡': '打卡系统',
            '登录': '认证功能',
            '注册': '用户系统',
            '支付': '支付模块',
            '搜索': '搜索功能',
            '上传': '文件上传',
            '下载': '下载功能',
            '缓存': '缓存优化',
            '优化': '性能优化',
            '重构': '代码重构',
            '测试': '单元测试',
            '部署': '项目部署',
            '设计': 'UI设计',
            '动画': '动画效果',
            '响应式': '响应式布局',
            '存储': '数据持久化',
            '本地': 'localStorage'
        };

        // 提取技术和功能
        let techs = [];
        let features = [];
        const lowerText = text.toLowerCase();

        for (let [key, value] of Object.entries(techKeywords)) {
            if (lowerText.includes(key)) {
                techs.push(value);
            }
        }

        for (let [key, value] of Object.entries(featureKeywords)) {
            if (lowerText.includes(key)) {
                features.push(value);
            }
        }

        // 如果没有识别到技术栈，使用默认
        if (techs.length === 0) techs = ['前端技术'];
        if (features.length === 0) features = ['核心功能'];

        // 生成内容
        const projectName = this.extractProjectName(text) || '项目';
        const duration = this.estimateDuration(lines.length);

        const action = `今天花了${duration}小时使用Claude Code完成了${projectName}的开发工作，主要运用${techs.slice(0, 3).join('、')}等技术栈，成功实现了${features.slice(0, 3).join('、')}等核心功能模块`;

        const gain = `深入掌握了${techs[0]}的实战应用技巧，透彻理解了${features[0]}的底层实现原理，同时提升了${techs[1] || '前端开发'}的熟练度，代码质量和开发效率都有明显提升`;

        const insight = `通过今天${projectName}的开发实践，深刻体会到AI辅助编程带来的效率提升。Claude Code不仅帮助快速实现功能，更重要的是提供了最佳实践思路。保持学习热情，每天都有新收获`;

        return {
            action,
            gain,
            insight,
            keywords: [...techs, ...features],
            tech: techs[0]
        };
    }

    extractProjectName(text) {
        // 尝试提取项目名称
        const patterns = [
            /(?:项目|应用|系统|网站|平台|工具|插件)[:：]?\s*([^\s,，。！\n]+)/,
            /(?:开发|创建|实现|完成|优化)了?\s*([^\s,，。！\n]+?)(?:项目|应用|系统|功能)/,
            /([^\s,，。！\n]+?)(?:生成器|管理器|编辑器|工具)/
        ];

        for (let pattern of patterns) {
            const match = text.match(pattern);
            if (match) {
                return match[1] || match[0];
            }
        }

        return null;
    }

    estimateDuration(taskCount) {
        // 根据任务数量估算时间
        if (taskCount <= 2) return '2-3';
        if (taskCount <= 4) return '3-4';
        if (taskCount <= 6) return '4-5';
        return '5+';
    }

    expandContent(content, keywords, currentTotal) {
        // 根据当前总字数动态补充内容
        const additions = [
            '，克服了多个技术难点',
            '，提升了项目整体质量',
            '，优化了用户体验',
            '，完善了功能细节',
            '，确保了代码规范',
            '，实现了预期目标',
            '，达到了理想效果',
            '，积累了项目经验',
            '，强化了技术基础',
            '，提高了编程能力'
        ];

        if (!content.includes('克服') && !content.includes('提升') && !content.includes('优化')) {
            return content + additions[Math.floor(Math.random() * additions.length)];
        }
        return content;
    }

    expandGain(gain, tech, currentTotal) {
        const additions = [
            '，为后续开发积累了宝贵经验',
            '，建立了完整的技术思维体系',
            '，形成了自己的最佳实践',
            '，提高了问题解决能力',
            '，加深了对架构设计的理解',
            '，熟悉了开发工具链的使用',
            '，增强了调试排错的能力',
            '，掌握了性能优化的技巧'
        ];

        if (!gain.includes('经验') && !gain.includes('体系') && !gain.includes('实践')) {
            return gain + additions[Math.floor(Math.random() * additions.length)];
        }
        return gain;
    }

    expandInsight(insight, currentTotal) {
        const additions = [
            '，编程之路需要不断探索与实践',
            '，技术成长源于日积月累',
            '，坚持是最好的学习方法',
            '，分享与交流让进步更快',
            '，每一行代码都是成长的印记',
            '，保持初心才能走得更远',
            '，学习永无止境，进步永不停歇',
            '，用代码创造价值是最大的快乐'
        ];

        if (!insight.includes('探索') && !insight.includes('成长') && !insight.includes('坚持')) {
            return insight + additions[Math.floor(Math.random() * additions.length)];
        }
        return insight;
    }

    showSuggestions() {
        // 获取今天的日期信息
        const today = new Date();
        const hour = today.getHours();
        const dayOfWeek = today.getDay();

        // 项目类型模板
        const projectTypes = [
            { name: '打卡生成器', tech: 'HTML/CSS/JS', feature: '新拟物主义UI设计' },
            { name: '个人博客系统', tech: 'React/Next.js', feature: '静态站点生成' },
            { name: '待办事项应用', tech: 'Vue3/TypeScript', feature: '拖拽排序功能' },
            { name: 'API接口服务', tech: 'Node.js/Express', feature: 'RESTful架构' },
            { name: '数据可视化项目', tech: 'D3.js/Canvas', feature: '动态图表渲染' },
            { name: '小程序开发', tech: '微信小程序框架', feature: '云开发能力' },
            { name: '后台管理系统', tech: 'Element UI', feature: '权限管理模块' },
            { name: '移动端H5页面', tech: 'Vite/移动适配', feature: '响应式布局' }
        ];

        // 随机选择今日项目
        const project = projectTypes[Math.floor(Math.random() * projectTypes.length)];

        // 生成更详细的行动描述
        const actionTemplates = [
            `今天使用Claude Code完成了${project.name}的核心功能开发，运用${project.tech}技术栈实现了${project.feature}`,
            `花了${3 + Math.floor(Math.random() * 3)}小时开发${project.name}，使用${project.tech}搭建项目架构，重点完成了${project.feature}的实现`,
            `从零开始构建了${project.name}项目，基于${project.tech}技术方案，成功实现了${project.feature}等关键特性`,
            `优化重构了${project.name}的代码结构，采用${project.tech}最佳实践，提升了${project.feature}的性能表现`,
            `深入研究并实践了${project.tech}在${project.name}中的应用，攻克了${project.feature}的技术难点`
        ];

        // 生成更具体的收获
        const gainTemplates = [
            `深入理解了${project.tech.split('/')[0]}的核心原理，掌握了组件化开发思想，代码复用性提升50%`,
            `学会了${project.feature}的实现技巧，理解了异步编程模式，调试能力得到显著提升`,
            `掌握了${project.tech}的工程化配置，熟练运用Git版本管理，开发效率提高了一个层次`,
            `突破了${project.feature}的技术瓶颈，理解了前端性能优化策略，代码质量明显改善`,
            `熟练运用了${project.tech.split('/')[0]}生态工具链，建立了模块化思维，项目架构能力增强`
        ];

        // 生成更有深度的感悟
        const insightTemplates = [
            `编程不仅是写代码，更是思维方式的训练。今天的${project.name}让我体会到架构设计的重要性`,
            `每个bug都是成长的机会，调试${project.feature}的过程让我对${project.tech.split('/')[0]}有了更深的认识`,
            `保持好奇心和耐心是进步的关键，${project.name}项目让我明白了循序渐进的道理`,
            `代码的优雅来自不断重构，今天优化${project.feature}的经历让我理解了什么是好代码`,
            `技术选型要因地制宜，${project.tech}在${project.name}中的应用让我学会了权衡取舍`,
            `与AI结对编程效率翻倍，Claude Code帮我快速定位问题，节省了大量排查时间`,
            `实践出真知，${project.name}的开发过程让我将理论知识转化为实际能力`
        ];

        // 根据时间段调整内容
        let timeContext = '';
        if (hour < 12) {
            timeContext = '上午';
        } else if (hour < 18) {
            timeContext = '下午';
        } else {
            timeContext = '晚上';
        }

        // 生成建议内容
        const action = actionTemplates[Math.floor(Math.random() * actionTemplates.length)];
        const gain = gainTemplates[Math.floor(Math.random() * gainTemplates.length)];
        const insight = insightTemplates[Math.floor(Math.random() * insightTemplates.length)];

        // 填充到输入框
        this.actionInput.value = action;
        this.gainInput.value = gain;
        this.insightInput.value = insight;

        this.updateWordCount();

        // 检查生成的总字数并调整
        let totalLength = this.getFormattedContent().length;
        while (totalLength < this.minLength) {
            // 补充内容直到达到最少字数
            const randomExpand = Math.random();
            if (randomExpand < 0.33) {
                this.actionInput.value = this.expandContent(this.actionInput.value, [], totalLength);
            } else if (randomExpand < 0.66) {
                this.gainInput.value = this.expandGain(this.gainInput.value, '', totalLength);
            } else {
                this.insightInput.value = this.expandInsight(this.insightInput.value, totalLength);
            }
            this.updateWordCount();
            totalLength = this.getFormattedContent().length;

            // 防止无限循环
            if (totalLength > this.minLength * 0.95) break;
        }

        this.showToast(`已生成${totalLength}字的打卡内容，可根据实际情况修改`, 'info');}
    }

    async copyToClipboard() {
        const content = this.outputContent.textContent;

        if (!content) {
            this.showToast('没有可复制的内容', 'error');
            return;
        }

        try {
            await navigator.clipboard.writeText(content);
            this.showToast('已复制到剪贴板', 'success');

            // 改变按钮状态
            this.copyBtn.innerHTML = '<span class="copy-icon">✅</span> 已复制';
            setTimeout(() => {
                this.copyBtn.innerHTML = '<span class="copy-icon">📋</span> 复制';
            }, 2000);
        } catch (err) {
            // 降级方案
            const textarea = document.createElement('textarea');
            textarea.value = content;
            textarea.style.position = 'fixed';
            textarea.style.opacity = '0';
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            this.showToast('已复制到剪贴板', 'success');
        }
    }

    addToHistory(content) {
        const item = {
            content: content,
            date: new Date().toISOString()
        };

        this.history.unshift(item);

        // 只保留最近30条
        if (this.history.length > 30) {
            this.history = this.history.slice(0, 30);
        }

        this.saveHistory();
        this.renderHistory();
    }

    renderHistory() {
        if (this.history.length === 0) {
            this.historyList.innerHTML = '<p style="text-align: center; color: #a0a0a0;">暂无历史记录</p>';
            return;
        }

        this.historyList.innerHTML = this.history.map(item => {
            const date = new Date(item.date);
            const dateStr = `${date.getMonth() + 1}月${date.getDate()}日 ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`;

            return `
                <div class="history-item">
                    <div class="history-date">${dateStr}</div>
                    <div class="history-content">${this.escapeHtml(item.content)}</div>
                </div>
            `;
        }).join('');
    }

    clearHistory() {
        if (confirm('确定要清空所有历史记录吗？')) {
            this.history = [];
            this.saveHistory();
            this.renderHistory();
            this.showToast('历史记录已清空', 'info');
        }
    }

    saveDraft() {
        const draft = {
            action: this.actionInput.value,
            gain: this.gainInput.value,
            insight: this.insightInput.value
        };
        localStorage.setItem('vibeCodingDraft', JSON.stringify(draft));
    }

    loadDraft() {
        const draftStr = localStorage.getItem('vibeCodingDraft');
        if (draftStr) {
            try {
                const draft = JSON.parse(draftStr);
                this.actionInput.value = draft.action || '';
                this.gainInput.value = draft.gain || '';
                this.insightInput.value = draft.insight || '';
                this.updateWordCount();
            } catch (e) {
                console.error('Failed to load draft:', e);
            }
        }
    }

    saveHistory() {
        localStorage.setItem('vibeCodingHistory', JSON.stringify(this.history));
    }

    loadHistory() {
        const historyStr = localStorage.getItem('vibeCodingHistory');
        if (historyStr) {
            try {
                return JSON.parse(historyStr);
            } catch (e) {
                console.error('Failed to load history:', e);
                return [];
            }
        }
        return [];
    }

    showToast(message, type = 'info') {
        this.toast.textContent = message;
        this.toast.className = `toast ${type}`;

        // 显示
        setTimeout(() => {
            this.toast.classList.add('show');
        }, 10);

        // 自动隐藏
        setTimeout(() => {
            this.toast.classList.remove('show');
        }, 3000);
    }

    escapeHtml(text) {
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, m => map[m]);
    }
}

// 初始化应用
document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded, initializing app...');
    try {
        const app = new VibeCodingGenerator();
        console.log('App initialized successfully');

        // 添加调试信息
        console.log('Elements found:', {
            analyzeBtn: !!app.analyzeBtn,
            suggestBtn: !!app.suggestBtn,
            generateBtn: !!app.generateBtn,
            taskInput: !!app.taskInput,
            actionInput: !!app.actionInput
        });
    } catch (error) {
        console.error('Error initializing app:', error);
    }
});