#!/usr/bin/env python3
"""
ChatGPT Share URL to HTML Converter

This tool converts a ChatGPT shared conversation URL to a simple HTML file.
Usage: python chatgpt_to_html.py <url> [output_file]
"""

import sys
import asyncio
import argparse
import re
from pathlib import Path
from playwright.async_api import async_playwright
from html.parser import HTMLParser


class HTMLToMarkdown(HTMLParser):
    """Convert HTML to Markdown"""

    def __init__(self):
        super().__init__()
        self.markdown = []
        self.current_tag = None
        self.list_level = 0
        self.list_index = {}
        self.in_code_block = False
        self.in_pre = False
        self.in_table = False
        self.table_rows = []
        self.current_row = []
        self.current_cell = []
        self.is_header_row = False

    def handle_starttag(self, tag, attrs):
        self.current_tag = tag
        attrs_dict = dict(attrs)

        if tag == 'table':
            self.in_table = True
            self.table_rows = []
        elif tag == 'tr' and self.in_table:
            self.current_row = []
            self.is_header_row = False
        elif tag in ['th', 'td'] and self.in_table:
            self.current_cell = []
            if tag == 'th':
                self.is_header_row = True
        elif not self.in_table:
            if tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                level = int(tag[1])
                self.markdown.append('\n' + '#' * level + ' ')
            elif tag == 'a':
                self.markdown.append('[')
                self.link_href = attrs_dict.get('href', '')
            elif tag == 'pre':
                self.in_pre = True
                self.markdown.append('\n```\n')
            elif tag == 'code' and not self.in_pre:
                self.markdown.append('`')
            elif tag in ['strong', 'b']:
                self.markdown.append('**')
            elif tag in ['em', 'i']:
                self.markdown.append('*')
            elif tag == 'ul':
                self.list_level += 1
            elif tag == 'ol':
                self.list_level += 1
                self.list_index[self.list_level] = 1
            elif tag == 'li':
                indent = '  ' * (self.list_level - 1)
                if self.list_level in self.list_index:
                    self.markdown.append(f'\n{indent}{self.list_index[self.list_level]}. ')
                    self.list_index[self.list_level] += 1
                else:
                    self.markdown.append(f'\n{indent}- ')
            elif tag == 'blockquote':
                self.markdown.append('\n> ')
            elif tag == 'br':
                self.markdown.append('\n')
            elif tag == 'p':
                self.markdown.append('\n')

    def handle_endtag(self, tag):
        if tag == 'table' and self.in_table:
            self.in_table = False
            # Build Markdown table
            if self.table_rows:
                self.markdown.append('\n')
                for row_idx, row in enumerate(self.table_rows):
                    # Add row
                    self.markdown.append('| ' + ' | '.join(row) + ' |\n')
                    # Add separator after first row (header row)
                    if row_idx == 0:
                        separator = ['---'] * len(row)
                        self.markdown.append('| ' + ' | '.join(separator) + ' |\n')
                self.markdown.append('\n')
            self.table_rows = []
        elif tag == 'tr' and self.in_table:
            if self.current_row:
                self.table_rows.append(self.current_row)
            self.current_row = []
        elif tag in ['th', 'td'] and self.in_table:
            cell_content = ''.join(self.current_cell).strip()
            self.current_row.append(cell_content)
            self.current_cell = []
        elif not self.in_table:
            if tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                self.markdown.append('\n\n')
            elif tag == 'a':
                self.markdown.append(f']({self.link_href})')
            elif tag == 'pre':
                self.in_pre = False
                self.markdown.append('\n```\n\n')
            elif tag == 'code' and not self.in_pre:
                self.markdown.append('`')
            elif tag in ['strong', 'b']:
                self.markdown.append('**')
            elif tag in ['em', 'i']:
                self.markdown.append('*')
            elif tag == 'ul':
                self.list_level -= 1
                self.markdown.append('\n')
            elif tag == 'ol':
                if self.list_level in self.list_index:
                    del self.list_index[self.list_level]
                self.list_level -= 1
                self.markdown.append('\n')
            elif tag == 'blockquote':
                self.markdown.append('\n\n')
            elif tag == 'p':
                self.markdown.append('\n\n')

    def handle_data(self, data):
        if self.in_table and self.current_tag in ['th', 'td']:
            self.current_cell.append(data)
        elif data.strip():
            self.markdown.append(data)

    def get_markdown(self):
        result = ''.join(self.markdown)
        # Clean up extra newlines
        result = re.sub(r'\n{3,}', '\n\n', result)
        return result.strip()


def html_to_markdown(html_content):
    """Convert HTML content to Markdown"""
    parser = HTMLToMarkdown()
    parser.feed(html_content)
    return parser.get_markdown()


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Roboto", "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
            padding: 20px;
        }}

        .container {{
            max-width: 900px;
            margin: 0 auto;
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}

        h1 {{
            font-size: 2em;
            margin-bottom: 0.5em;
            color: #1a1a1a;
            border-bottom: 2px solid #10a37f;
            padding-bottom: 10px;
        }}

        h2 {{
            font-size: 1.5em;
            margin-top: 1.5em;
            margin-bottom: 0.5em;
            color: #2a2a2a;
        }}

        h3 {{
            font-size: 1.2em;
            margin-top: 1.2em;
            margin-bottom: 0.5em;
            color: #3a3a3a;
        }}

        h4 {{
            font-size: 1.1em;
            margin-top: 1em;
            margin-bottom: 0.5em;
            color: #4a4a4a;
        }}

        p {{
            margin-bottom: 1em;
        }}

        .message {{
            margin-bottom: 2em;
            padding: 20px;
            border-radius: 8px;
        }}

        .message.user {{
            background-color: #f7f7f8;
            border-left: 4px solid #10a37f;
        }}

        .message.assistant {{
            background-color: #fff;
            border-left: 4px solid #3b82f6;
        }}

        .message-role {{
            font-weight: bold;
            font-size: 0.9em;
            text-transform: uppercase;
            margin-bottom: 0.5em;
            color: #666;
        }}

        .message.user .message-role {{
            color: #10a37f;
        }}

        .message.assistant .message-role {{
            color: #3b82f6;
        }}

        .message-content {{
            color: #1a1a1a;
        }}

        ul, ol {{
            margin-left: 2em;
            margin-bottom: 1em;
        }}

        li {{
            margin-bottom: 0.5em;
        }}

        code {{
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Courier New", Courier, monospace;
            font-size: 0.9em;
        }}

        pre {{
            background-color: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            margin-bottom: 1em;
        }}

        pre code {{
            background-color: transparent;
            padding: 0;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 1em;
            overflow-x: auto;
            display: block;
        }}

        th, td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}

        th {{
            background-color: #f4f4f4;
            font-weight: bold;
        }}

        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}

        blockquote {{
            border-left: 4px solid #ddd;
            padding-left: 1em;
            margin-left: 0;
            margin-bottom: 1em;
            color: #666;
            font-style: italic;
        }}

        a {{
            color: #10a37f;
            text-decoration: none;
        }}

        a:hover {{
            text-decoration: underline;
        }}

        hr {{
            border: none;
            border-top: 1px solid #ddd;
            margin: 2em 0;
        }}

        .metadata {{
            font-size: 0.9em;
            color: #666;
            margin-bottom: 2em;
            padding: 10px;
            background-color: #f9f9f9;
            border-radius: 5px;
        }}

        @media print {{
            body {{
                background-color: white;
                padding: 0;
            }}

            .container {{
                box-shadow: none;
                padding: 20px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        {content}
    </div>
</body>
</html>
"""


async def extract_content(url: str, wait_time: int = 5):
    """
    Extract content from ChatGPT share URL

    Args:
        url: The ChatGPT share URL
        wait_time: Time to wait for page to load (seconds)

    Returns:
        tuple: (title, content_html)
    """
    print(f"Opening URL: {url}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        page.set_default_timeout(60000)

        try:
            print("Loading page...")
            await page.goto(url, wait_until='domcontentloaded', timeout=60000)

            print(f"Waiting {wait_time} seconds for content to fully load...")
            await asyncio.sleep(wait_time)

            # Extract title
            title = await page.title()

            # Extract main content
            print("Extracting content...")
            content = await page.evaluate("""
                () => {
                    // Simple approach: extract text from conversation turns
                    const messages = [];

                    // Find all message divs
                    const messageDivs = document.querySelectorAll('[data-message-author-role]');

                    messageDivs.forEach(div => {
                        const role = div.getAttribute('data-message-author-role');

                        // Get the text content
                        const textContent = div.textContent || div.innerText || '';
                        if (!textContent.trim()) return;

                        // Try to preserve some HTML structure from markdown
                        const markdown = div.querySelector('.markdown');
                        let content = '';

                        if (markdown) {
                            // Clone and clean the markdown content
                            const clone = markdown.cloneNode(true);

                            // Convert links to [*] format and mark them for preservation
                            clone.querySelectorAll('a').forEach(el => {
                                el.textContent = '[*]';
                                el.setAttribute('data-keep-link', 'true');
                            });

                            // Move links out of elements that will be removed
                            clone.querySelectorAll('.citation, [class*="citation"], span[data-testid="webpage-citation-pill"]').forEach(parent => {
                                const links = parent.querySelectorAll('a[data-keep-link="true"]');
                                links.forEach(link => {
                                    if (parent.parentNode) {
                                        parent.parentNode.insertBefore(link, parent);
                                    }
                                });
                            });

                            // Remove unwanted elements
                            clone.querySelectorAll('button, svg, img, span[data-testid="webpage-citation-pill"], .citation, [class*="citation"]').forEach(el => el.remove());

                            // Clean up the marker attribute
                            clone.querySelectorAll('a[data-keep-link]').forEach(el => {
                                el.removeAttribute('data-keep-link');
                            });

                            // Get the HTML
                            content = clone.innerHTML;
                        } else {
                            // Fallback to text content
                            content = '<p>' + textContent.trim().replace(/\\n\\n+/g, '</p><p>').replace(/\\n/g, '<br>') + '</p>';
                        }

                        messages.push({
                            role: role === 'user' ? 'user' : 'assistant',
                            content: content
                        });
                    });

                    // Build HTML from messages
                    let html = '';

                    if (messages.length === 0) {
                        return {
                            title: document.title,
                            html: '<p>No messages found</p>'
                        };
                    }

                    messages.forEach(msg => {
                        const roleClass = msg.role;
                        const roleLabel = msg.role === 'user' ? 'ユーザー' : 'ChatGPT';

                        html += `
                            <div class="message ${roleClass}">
                                <div class="message-role">${roleLabel}</div>
                                <div class="message-content">
                                    ${msg.content}
                                </div>
                            </div>
                        `;
                    });

                    return {
                        title: document.title,
                        html: html
                    };
                }
            """)

            return content['title'], content['html']

        except Exception as e:
            print(f"✗ Error: {e}", file=sys.stderr)
            raise
        finally:
            await browser.close()


def extract_messages_from_html(content_html: str):
    """Extract messages from HTML content"""
    messages = []
    # Parse the HTML to extract individual messages
    # The content_html contains <div class="message user/assistant"> blocks
    import re
    pattern = r'<div class="message (user|assistant)">.*?<div class="message-role">(.*?)</div>.*?<div class="message-content">(.*?)</div>.*?</div>'
    matches = re.finditer(pattern, content_html, re.DOTALL)

    for match in matches:
        role = match.group(1)
        role_label = match.group(2)
        content = match.group(3)
        messages.append({
            'role': role,
            'role_label': role_label,
            'content': content
        })

    return messages


def generate_markdown(title: str, content_html: str) -> str:
    """Generate Markdown from content HTML"""
    markdown_output = [f"# {title}\n\n"]

    messages = extract_messages_from_html(content_html)

    for msg in messages:
        role_label = msg['role_label']
        content = msg['content']

        markdown_output.append(f"## {role_label}\n\n")

        # Convert HTML content to Markdown
        md_content = html_to_markdown(content)
        markdown_output.append(md_content)
        markdown_output.append('\n\n---\n\n')

    markdown_result = ''.join(markdown_output)

    # ## ユーザー と ## ChatGPT 以外の ## で始まる行を太字にする
    def make_bold_heading(match):
        content = match.group(1).strip()
        if content == 'ユーザー' or content == 'ChatGPT':
            return match.group(0)  # そのまま返す（見出しとして保持）
        return f'**## {content}**'  # 太字にする

    markdown_result = re.sub(r'^## (.+)$', make_bold_heading, markdown_result, flags=re.MULTILINE)

    return markdown_result


async def convert_url_to_html(url: str, output_file: str, wait_time: int = 5, format: str = 'both'):
    """
    Convert a ChatGPT share URL to HTML and/or Markdown

    Args:
        url: The ChatGPT share URL
        output_file: Output file path
        wait_time: Time to wait for page to load (seconds)
        format: Output format ('html', 'markdown', or 'both')
    """
    title, content_html = await extract_content(url, wait_time)

    output_path = Path(output_file)
    base_name = output_path.stem
    output_dir = output_path.parent

    if format in ['html', 'both']:
        # Generate final HTML
        html_output = HTML_TEMPLATE.format(
            title=title,
            content=content_html
        )

        # Write HTML file
        html_file = output_dir / f"{base_name}.html"
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_output)

        print(f"✓ HTML successfully created: {html_file}")

    if format in ['markdown', 'both']:
        # Generate Markdown
        markdown_output = generate_markdown(title, content_html)

        # Write Markdown file
        md_file = output_dir / f"{base_name}.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(markdown_output)

        print(f"✓ Markdown successfully created: {md_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert ChatGPT share URL to simple HTML',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://chatgpt.com/share/abc123
  %(prog)s https://chatgpt.com/share/abc123 output.html
  %(prog)s https://chatgpt.com/share/abc123 --wait 10
        """
    )

    parser.add_argument(
        'url',
        help='ChatGPT share URL'
    )

    parser.add_argument(
        'output',
        nargs='?',
        default='chatgpt_conversation.html',
        help='Output HTML file path (default: chatgpt_conversation.html)'
    )

    parser.add_argument(
        '-w', '--wait',
        type=int,
        default=5,
        help='Wait time for page to load in seconds (default: 5)'
    )

    parser.add_argument(
        '-f', '--format',
        choices=['html', 'markdown', 'both'],
        default='both',
        help='Output format: html, markdown, or both (default: both)'
    )

    args = parser.parse_args()

    # Validate URL
    if not args.url.startswith('http'):
        print("Error: URL must start with http:// or https://", file=sys.stderr)
        sys.exit(1)

    # Ensure output has .html extension
    output_path = Path(args.output)
    if output_path.suffix.lower() not in ['.html', '.htm']:
        output_path = output_path.with_suffix('.html')

    # Run conversion
    try:
        asyncio.run(convert_url_to_html(args.url, str(output_path), args.wait, args.format))
    except KeyboardInterrupt:
        print("\n✗ Conversion cancelled by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"\n✗ Conversion failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
