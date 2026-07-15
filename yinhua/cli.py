import sys
import json
import argparse
from yinhua.resolver import BASE_URL, get_html
from yinhua.parser import parse_homepage, parse_search, parse_detail_page

def format_table(videos, with_episodes):
    if not videos:
        return "No videos found."
    
    # Calculate column widths
    max_title = max((len(v['title']) for v in videos), default=10)
    max_title = min(max_title, 40) # Cap width for table display
    
    if with_episodes:
        fmt_str = f"{{:<{max_title}}} | {{:<15}} | {{:<12}} | {{:<15}} | {{}}"
        header = fmt_str.format("Title", "Status", "Eps(Max)", "Sources", "URL")
        separator = "-" * (max_title + 15 + 12 + 15 + 40)
    else:
        fmt_str = f"{{:<{max_title}}} | {{:<15}} | {{}}"
        header = fmt_str.format("Title", "Status", "URL")
        separator = "-" * (max_title + 15 + 40)
        
    lines = [separator, header, separator]
    
    for v in videos:
        # Truncate title if too long
        title = v['title'] if len(v['title']) <= max_title else v['title'][:max_title-3] + "..."
        
        if with_episodes and 'sources' in v:
            sources_dict = v.get('sources', {})
            source_names = list(sources_dict.keys())
            source_count = len(source_names)
            ep_count = max([len(eps) for eps in sources_dict.values()], default=0)
            
            sources_str = ",".join(source_names)
            if len(sources_str) > 13:
                sources_str = sources_str[:10] + "..."
                
            lines.append(fmt_str.format(title, v['status'], f"{ep_count}", sources_str, v['url']))
        else:
            lines.append(fmt_str.format(title, v['status'], v['url']))
        
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="樱花动漫 (yinhuadm.xyz) 命令行采集工具")
    subparsers = parser.add_subparsers(dest="command", required=True, help="采集命令模式")
    
    # Subcommand: index (homepage)
    parser_index = subparsers.add_parser("index", help="采集首页最新番剧")
    parser_index.add_argument("--output", choices=["text", "json"], default="text", help="输出格式 (默认: text)")
    parser_index.add_argument("--with-episodes", action="store_true", help="同时采集每部剧集的播放列表和分集")
    parser_index.add_argument("--resolve-streams", action="store_true", help="使用 CloakBrowser 解析真实的 m3u8 播放地址 (需要大量时间，仅在启用 --with-episodes 时有效)")
    
    # Subcommand: search
    parser_search = subparsers.add_parser("search", help="搜索番剧")
    parser_search.add_argument("keyword", help="搜索关键词")
    parser_search.add_argument("--output", choices=["text", "json"], default="text", help="输出格式 (默认: text)")
    
    # Subcommand: detail
    parser_detail = subparsers.add_parser("detail", help="采集指定番剧详情页")
    parser_detail.add_argument("url", help="番剧详情页 URL (例如: https://www.yinhuadm.xyz/v/29099.html)")
    parser_detail.add_argument("--output", choices=["text", "json"], default="text", help="输出格式 (默认: text)")
    parser_detail.add_argument("--no-episodes", action="store_true", help="不采集剧集播放列表（仅提取元数据）")
    parser_detail.add_argument("--resolve-streams", action="store_true", help="使用 CloakBrowser 解析真实的 m3u8 播放地址 (需要大量时间)")
    
    args = parser.parse_args()
    
    videos = []
    with_episodes_for_table = False
    
    if args.command == "index":
        html = get_html(BASE_URL)
        if html:
            videos = parse_homepage(html, args.with_episodes, args.resolve_streams)
            with_episodes_for_table = args.with_episodes
            
    elif args.command == "search":
        search_url = f"{BASE_URL}/vch/{args.keyword}.html"
        print(f"Searching for '{args.keyword}' via {search_url}...", file=sys.stderr)
        html = get_html(search_url)
        if html:
            videos = parse_search(html)
            
    elif args.command == "detail":
        print(f"Fetching details from {args.url}...", file=sys.stderr)
        html = get_html(args.url)
        if html:
            with_episodes = not args.no_episodes
            videos = parse_detail_page(args.url, html, with_episodes, args.resolve_streams)
            with_episodes_for_table = with_episodes
            
    if videos:
        if args.output == "json":
            print(json.dumps(videos, indent=2, ensure_ascii=False))
        else:
            print(format_table(videos, with_episodes_for_table))
