/**
 * ChatGPT to HTML Bookmarklet
 *
 * Usage:
 * 1. Open a ChatGPT shared conversation page
 * 2. Click this bookmarklet
 * 3. HTML file will be downloaded automatically
 */

(function() {
  'use strict';

  // HTML Template
  const HTML_TEMPLATE = `<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{TITLE}}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Roboto", "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
            padding: 20px;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        h1 {
            font-size: 2em;
            margin-bottom: 0.5em;
            color: #1a1a1a;
            border-bottom: 2px solid #10a37f;
            padding-bottom: 10px;
        }

        h2 {
            font-size: 1.5em;
            margin-top: 1.5em;
            margin-bottom: 0.5em;
            color: #2a2a2a;
        }

        h3 {
            font-size: 1.2em;
            margin-top: 1.2em;
            margin-bottom: 0.5em;
            color: #3a3a3a;
        }

        h4 {
            font-size: 1.1em;
            margin-top: 1em;
            margin-bottom: 0.5em;
            color: #4a4a4a;
        }

        p {
            margin-bottom: 1em;
        }

        .message {
            margin-bottom: 2em;
            padding: 20px;
            border-radius: 8px;
        }

        .message.user {
            background-color: #f7f7f8;
            border-left: 4px solid #10a37f;
        }

        .message.assistant {
            background-color: #fff;
            border-left: 4px solid #3b82f6;
        }

        .message-role {
            font-weight: bold;
            font-size: 0.9em;
            text-transform: uppercase;
            margin-bottom: 0.5em;
            color: #666;
        }

        .message.user .message-role {
            color: #10a37f;
        }

        .message.assistant .message-role {
            color: #3b82f6;
        }

        .message-content {
            color: #1a1a1a;
        }

        ul, ol {
            margin-left: 2em;
            margin-bottom: 1em;
        }

        li {
            margin-bottom: 0.5em;
        }

        code {
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Courier New", Courier, monospace;
            font-size: 0.9em;
        }

        pre {
            background-color: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            margin-bottom: 1em;
        }

        pre code {
            background-color: transparent;
            padding: 0;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 1em;
            overflow-x: auto;
            display: block;
        }

        th, td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }

        th {
            background-color: #f4f4f4;
            font-weight: bold;
        }

        tr:nth-child(even) {
            background-color: #f9f9f9;
        }

        blockquote {
            border-left: 4px solid #ddd;
            padding-left: 1em;
            margin-left: 0;
            margin-bottom: 1em;
            color: #666;
            font-style: italic;
        }

        a {
            color: #10a37f;
            text-decoration: none;
        }

        a:hover {
            text-decoration: underline;
        }

        hr {
            border: none;
            border-top: 1px solid #ddd;
            margin: 2em 0;
        }

        .metadata {
            font-size: 0.9em;
            color: #666;
            margin-bottom: 2em;
            padding: 10px;
            background-color: #f9f9f9;
            border-radius: 5px;
        }

        @media print {
            body {
                background-color: white;
                padding: 0;
            }

            .container {
                box-shadow: none;
                padding: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        {{CONTENT}}
    </div>
</body>
</html>`;

  // Extract content from page
  function extractContent() {
    const messages = [];
    const messageDivs = document.querySelectorAll('[data-message-author-role]');

    if (messageDivs.length === 0) {
      alert('このページにはChatGPTの会話が見つかりませんでした。\nChatGPTの共有ページで実行してください。');
      return null;
    }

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
        content = '<p>' + textContent.trim().replace(/\n\n+/g, '</p><p>').replace(/\n/g, '<br>') + '</p>';
      }

      messages.push({
        role: role === 'user' ? 'user' : 'assistant',
        content: content
      });
    });

    return messages;
  }

  // Build HTML from messages
  function buildHTML(messages) {
    let html = '';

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

    return html;
  }

  // Generate filename from title
  function generateFilename(title) {
    // Remove special characters and limit length
    const cleaned = title
      .replace(/[<>:"/\\|?*]/g, '')
      .replace(/\s+/g, '_')
      .substring(0, 100);

    return cleaned ? `${cleaned}.html` : 'chatgpt_conversation.html';
  }

  // Download file
  function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType + ';charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  // Convert HTML content to Markdown
  function htmlToMarkdown(html) {
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = html;

    // Convert HTML elements to Markdown
    let markdown = '';

    // Tables (must be processed before other elements)
    tempDiv.querySelectorAll('table').forEach(table => {
      let tableMarkdown = '\n';
      const rows = table.querySelectorAll('tr');

      if (rows.length === 0) return;

      // Process each row
      rows.forEach((row, rowIndex) => {
        const cells = row.querySelectorAll('th, td');
        const cellContents = Array.from(cells).map(cell => cell.textContent.trim());

        // Add row
        tableMarkdown += '| ' + cellContents.join(' | ') + ' |\n';

        // Add separator after first row only
        if (rowIndex === 0) {
          const separator = cellContents.map(() => '---');
          tableMarkdown += '| ' + separator.join(' | ') + ' |\n';
        }
      });

      tableMarkdown += '\n';
      table.replaceWith(document.createTextNode(tableMarkdown));
    });

    // Headers
    tempDiv.querySelectorAll('h1, h2, h3, h4, h5, h6').forEach(el => {
      const level = parseInt(el.tagName[1]);
      const prefix = '#'.repeat(level);
      el.replaceWith(document.createTextNode(`\n${prefix} ${el.textContent}\n\n`));
    });

    // Links
    tempDiv.querySelectorAll('a').forEach(el => {
      const text = el.textContent;
      const href = el.getAttribute('href');
      el.replaceWith(document.createTextNode(`[${text}](${href})`));
    });

    // Code blocks
    tempDiv.querySelectorAll('pre code').forEach(el => {
      const code = el.textContent;
      el.parentElement.replaceWith(document.createTextNode(`\n\`\`\`\n${code}\n\`\`\`\n\n`));
    });

    // Inline code
    tempDiv.querySelectorAll('code').forEach(el => {
      el.replaceWith(document.createTextNode(`\`${el.textContent}\``));
    });

    // Bold
    tempDiv.querySelectorAll('strong, b').forEach(el => {
      el.replaceWith(document.createTextNode(`**${el.textContent}**`));
    });

    // Italic
    tempDiv.querySelectorAll('em, i').forEach(el => {
      el.replaceWith(document.createTextNode(`*${el.textContent}*`));
    });

    // Lists
    tempDiv.querySelectorAll('ul').forEach(el => {
      let listText = '\n';
      el.querySelectorAll('li').forEach(li => {
        listText += `- ${li.textContent}\n`;
      });
      el.replaceWith(document.createTextNode(listText + '\n'));
    });

    tempDiv.querySelectorAll('ol').forEach(el => {
      let listText = '\n';
      let index = 1;
      el.querySelectorAll('li').forEach(li => {
        listText += `${index}. ${li.textContent}\n`;
        index++;
      });
      el.replaceWith(document.createTextNode(listText + '\n'));
    });

    // Blockquote
    tempDiv.querySelectorAll('blockquote').forEach(el => {
      const lines = el.textContent.split('\n');
      const quoted = lines.map(line => `> ${line}`).join('\n');
      el.replaceWith(document.createTextNode(`\n${quoted}\n\n`));
    });

    // Line breaks
    tempDiv.querySelectorAll('br').forEach(el => {
      el.replaceWith(document.createTextNode('\n'));
    });

    // Paragraphs
    tempDiv.querySelectorAll('p').forEach(el => {
      el.replaceWith(document.createTextNode(`${el.textContent}\n\n`));
    });

    markdown = tempDiv.textContent;

    // Clean up extra newlines
    markdown = markdown.replace(/\n{3,}/g, '\n\n').trim();

    return markdown;
  }

  // Build Markdown from messages
  function buildMarkdown(messages, title) {
    let markdown = `# ${title}\n\n`;

    messages.forEach(msg => {
      const roleLabel = msg.role === 'user' ? 'ユーザー' : 'ChatGPT';
      markdown += `## ${roleLabel}\n\n`;

      // Convert HTML content to Markdown
      const mdContent = htmlToMarkdown(msg.content);
      markdown += mdContent + '\n\n';
      markdown += '---\n\n';
    });

    // ## ユーザー と ## ChatGPT 以外の ## で始まる行を太字にする
    markdown = markdown.replace(/^## (.+)$/gm, (match, content) => {
      const trimmed = content.trim();
      if (trimmed === 'ユーザー' || trimmed === 'ChatGPT') {
        return match; // そのまま返す（見出しとして保持）
      }
      return `**## ${trimmed}**`; // 太字にする
    });

    return markdown;
  }

  // Main execution
  try {
    // Show loading indicator
    const loadingDiv = document.createElement('div');
    loadingDiv.style.cssText = 'position:fixed;top:20px;right:20px;background:#10a37f;color:white;padding:15px 25px;border-radius:8px;z-index:99999;font-family:sans-serif;box-shadow:0 4px 6px rgba(0,0,0,0.1);';
    loadingDiv.textContent = '変換中...';
    document.body.appendChild(loadingDiv);

    // Extract messages
    const messages = extractContent();

    if (!messages || messages.length === 0) {
      document.body.removeChild(loadingDiv);
      return;
    }

    // Build HTML content
    const contentHTML = buildHTML(messages);
    const title = document.title || 'ChatGPT Conversation';

    // Generate final HTML
    const finalHTML = HTML_TEMPLATE
      .replace('{{TITLE}}', title)
      .replace('{{CONTENT}}', contentHTML);

    // Generate Markdown
    const markdown = buildMarkdown(messages, title);

    // Generate filenames
    const baseFilename = title
      .replace(/[<>:"/\\|?*]/g, '')
      .replace(/\s+/g, '_')
      .substring(0, 100) || 'chatgpt_conversation';

    const htmlFilename = baseFilename + '.html';
    const mdFilename = baseFilename + '.md';

    // Download HTML
    downloadFile(finalHTML, htmlFilename, 'text/html');

    // Download Markdown (with slight delay to avoid browser blocking)
    setTimeout(() => {
      downloadFile(markdown, mdFilename, 'text/markdown');
    }, 100);

    // Show success message
    loadingDiv.style.background = '#059669';
    loadingDiv.textContent = '✓ ダウンロード完了！(HTML + Markdown)';

    setTimeout(() => {
      document.body.removeChild(loadingDiv);
    }, 2500);

  } catch (error) {
    alert('エラーが発生しました: ' + error.message);
    console.error('Bookmarklet error:', error);
  }
})();
