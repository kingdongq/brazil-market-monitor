#!/usr/bin/env python3
"""
Notion MCP集成脚本
通过MCP服务器将数据存储到Notion数据库
"""

import json
import subprocess
from datetime import datetime
from typing import Dict, List, Any, Optional


class NotionIntegration:
    """Notion MCP集成类"""
    
    def __init__(self):
        self.server_name = "notion"
    
    def call_mcp_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用MCP工具
        
        Args:
            tool_name: 工具名称
            input_data: 输入数据
        
        Returns:
            工具执行结果
        """
        try:
            # 将输入数据转换为JSON字符串
            input_json = json.dumps(input_data, ensure_ascii=False)
            
            # 调用manus-mcp-cli
            cmd = [
                'manus-mcp-cli',
                'tool',
                'call',
                tool_name,
                '--server', self.server_name,
                '--input', input_json
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                # 解析输出
                return {'success': True, 'output': result.stdout}
            else:
                return {'success': False, 'error': result.stderr}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def create_stock_database(self, parent_page_id: Optional[str] = None) -> Dict[str, Any]:
        """
        创建股票数据库
        
        Args:
            parent_page_id: 父页面ID（可选）
        
        Returns:
            创建结果
        """
        # 构建数据库schema
        database_content = """
<database inline="false" icon="📈">巴西股票监测数据库</database>

| 股票代码 | 公司名称 | 当前价格 | 涨跌幅 | 行业 | 市盈率 | 更新时间 |
|---------|---------|---------|--------|------|--------|---------|
"""
        
        # 如果有父页面，在其下创建
        if parent_page_id:
            input_data = {
                "parent": {"page_id": parent_page_id},
                "pages": [{
                    "properties": {"title": "巴西股票监测数据库"},
                    "content": database_content
                }]
            }
        else:
            # 创建为独立页面
            input_data = {
                "pages": [{
                    "properties": {"title": "巴西股票监测数据库"},
                    "content": database_content
                }]
            }
        
        return self.call_mcp_tool('notion-create-pages', input_data)
    
    def create_market_report_page(self, report_content: str, title: str) -> Dict[str, Any]:
        """
        创建市场分析报告页面
        
        Args:
            report_content: 报告内容（Markdown格式）
            title: 报告标题
        
        Returns:
            创建结果
        """
        input_data = {
            "pages": [{
                "properties": {"title": title},
                "content": report_content
            }]
        }
        
        return self.call_mcp_tool('notion-create-pages', input_data)
    
    def search_pages(self, query: str) -> Dict[str, Any]:
        """
        搜索Notion页面
        
        Args:
            query: 搜索查询
        
        Returns:
            搜索结果
        """
        input_data = {
            "query": query,
            "query_type": "internal"
        }
        
        return self.call_mcp_tool('notion-search', input_data)


class AsanaIntegration:
    """Asana MCP集成类"""
    
    def __init__(self):
        self.server_name = "asana"
    
    def call_mcp_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用MCP工具
        
        Args:
            tool_name: 工具名称
            input_data: 输入数据
        
        Returns:
            工具执行结果
        """
        try:
            input_json = json.dumps(input_data, ensure_ascii=False)
            
            cmd = [
                'manus-mcp-cli',
                'tool',
                'call',
                tool_name,
                '--server', self.server_name,
                '--input', input_json
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                return {'success': True, 'output': result.stdout}
            else:
                return {'success': False, 'error': result.stderr}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_workspaces(self) -> Dict[str, Any]:
        """
        获取所有工作区
        
        Returns:
            工作区列表
        """
        input_data = {}
        return self.call_mcp_tool('asana_list_workspaces', input_data)
    
    def create_monitoring_task(self, 
                              workspace_gid: str,
                              task_name: str,
                              notes: str,
                              assignee: Optional[str] = None) -> Dict[str, Any]:
        """
        创建监测任务
        
        Args:
            workspace_gid: 工作区GID
            task_name: 任务名称
            notes: 任务备注
            assignee: 指派人（可选）
        
        Returns:
            创建结果
        """
        input_data = {
            "name": task_name,
            "notes": notes,
            "workspace": workspace_gid
        }
        
        if assignee:
            input_data["assignee"] = assignee
        
        return self.call_mcp_tool('asana_create_task', input_data)


class GmailIntegration:
    """Gmail MCP集成类"""
    
    def __init__(self):
        self.server_name = "gmail"
    
    def call_mcp_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用MCP工具
        
        Args:
            tool_name: 工具名称
            input_data: 输入数据
        
        Returns:
            工具执行结果
        """
        try:
            input_json = json.dumps(input_data, ensure_ascii=False)
            
            cmd = [
                'manus-mcp-cli',
                'tool',
                'call',
                tool_name,
                '--server', self.server_name,
                '--input', input_json
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                return {'success': True, 'output': result.stdout}
            else:
                return {'success': False, 'error': result.stderr}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def send_market_report(self, 
                          to_emails: List[str],
                          subject: str,
                          content: str,
                          attachments: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        发送市场报告邮件
        
        Args:
            to_emails: 收件人邮箱列表
            subject: 邮件主题
            content: 邮件内容
            attachments: 附件路径列表（可选）
        
        Returns:
            发送结果
        """
        message = {
            "to": to_emails,
            "subject": subject,
            "content": content
        }
        
        if attachments:
            message["attachments"] = attachments
        
        input_data = {
            "messages": [message]
        }
        
        return self.call_mcp_tool('gmail_send_messages', input_data)


def main():
    """主函数 - 测试MCP集成"""
    
    print("=" * 60)
    print("测试MCP集成功能")
    print("=" * 60)
    
    # 测试Notion集成
    print("\n1. 测试Notion集成")
    print("-" * 60)
    notion = NotionIntegration()
    
    # 搜索现有页面
    print("搜索Notion中的巴西市场相关页面...")
    search_result = notion.search_pages("巴西")
    print(f"搜索结果: {search_result.get('success', False)}")
    
    # 创建市场报告页面
    print("\n创建市场分析报告页面...")
    report_title = f"巴西市场分析报告 - {datetime.now().strftime('%Y-%m-%d')}"
    
    try:
        with open('/home/ubuntu/brazil_market_monitor/reports/market_analysis_20251026.md', 'r', encoding='utf-8') as f:
            report_content = f.read()
        
        create_result = notion.create_market_report_page(report_content, report_title)
        print(f"创建结果: {create_result.get('success', False)}")
        
    except FileNotFoundError:
        print("未找到市场分析报告文件")
    
    # 测试Asana集成
    print("\n2. 测试Asana集成")
    print("-" * 60)
    asana = AsanaIntegration()
    
    # 获取工作区
    print("获取Asana工作区...")
    workspaces_result = asana.get_workspaces()
    print(f"获取结果: {workspaces_result.get('success', False)}")
    
    # 注意：实际创建任务需要有效的workspace_gid
    # 这里仅作为示例
    print("\n创建监测任务示例（需要有效的workspace_gid）...")
    print("跳过实际创建，避免错误")
    
    # 测试Gmail集成
    print("\n3. 测试Gmail集成")
    print("-" * 60)
    gmail = GmailIntegration()
    
    print("Gmail集成已准备就绪")
    print("注意：实际发送邮件需要提供收件人邮箱")
    
    print("\n" + "=" * 60)
    print("MCP集成测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()

