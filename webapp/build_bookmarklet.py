#!/usr/bin/env python3
"""
Build compressed bookmarklet from bookmarklet.js

Usage: python build_bookmarklet.py
"""

import re
import urllib.parse
from pathlib import Path

def minify_js(code):
    """Simple JavaScript minification"""
    # Remove /* */ comments
    code = re.sub(r'/\*\*[\s\S]*?\*/', '', code)
    # Remove // comments
    code = re.sub(r'//.*$', '', code, flags=re.MULTILINE)
    # Collapse whitespace
    code = re.sub(r'\s+', ' ', code)
    # Remove spaces around operators
    code = re.sub(r'\s*([{}();,:])\s*', r'\1', code)
    code = re.sub(r'\s*=\s*', '=', code)
    code = re.sub(r'\s*\+\s*', '+', code)
    return code.strip()

def build_bookmarklet():
    """Build compressed bookmarklet"""
    script_dir = Path(__file__).parent
    source_file = script_dir / 'bookmarklet.js'

    # Read source
    source = source_file.read_text(encoding='utf-8')

    # Extract IIFE content
    match = re.search(r'\(function\(\)\s*\{([\s\S]*)\}\)\(\);', source)
    if not match:
        print('Error: Could not find IIFE pattern in bookmarklet.js')
        return

    function_body = match.group(1)

    # Minify
    minified = minify_js(function_body)

    # Wrap in IIFE
    wrapped = f'(function(){{{minified}}})()'

    # URL encode
    encoded = 'javascript:' + urllib.parse.quote(wrapped, safe='')

    print('Compressed bookmarklet:')
    print(f'Length: {len(encoded)} characters')
    print(f'\n{encoded}\n')

    # Write to file
    output_file = script_dir / 'bookmarklet.min.txt'
    output_file.write_text(encoded, encoding='utf-8')
    print(f'✓ Saved to {output_file.name}')

    # Update install.html
    install_file = script_dir / 'install.html'
    if install_file.exists():
        html = install_file.read_text(encoding='utf-8')

        # Replace the href in bookmarklet button
        html = re.sub(
            r'<a href="javascript:[^"]*" class="bookmarklet-button">',
            f'<a href="{encoded}" class="bookmarklet-button">',
            html
        )

        install_file.write_text(html, encoding='utf-8')
        print(f'✓ Updated {install_file.name}')

if __name__ == '__main__':
    build_bookmarklet()
