import re
import sys

def convert_md_to_html(md_text):
    html = """<!DOCTYPE html>
<html>
<head>
<style>
body { font-family: Helvetica, Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; line-height: 1.6; }
h1, h2, h3 { color: #333; }
h1 { border-bottom: 2px solid #eee; padding-bottom: 10px; }
h2 { border-bottom: 1px solid #eee; padding-bottom: 5px; margin-top: 30px; }
table { border-collapse: collapse; width: 100%; margin: 20px 0; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background-color: #f2f2f2; }
blockquote { border-left: 4px solid #ddd; padding-left: 15px; color: #666; margin: 20px 0; }
code { background-color: #f5f5f5; padding: 2px 5px; border-radius: 3px; font-family: monospace; }
pre { background-color: #f5f5f5; padding: 15px; border-radius: 5px; overflow-x: auto; }
</style>
</head>
<body>
"""
    
    lines = md_text.split('\n')
    in_table = False
    in_code = False
    
    for line in lines:
        line = line.strip()
        
        # Headers
        if line.startswith('# '):
            html += f"<h1>{line[2:]}</h1>\n"
        elif line.startswith('## '):
            html += f"<h2>{line[3:]}</h2>\n"
        elif line.startswith('### '):
            html += f"<h3>{line[4:]}</h3>\n"
            
        # Horizontal Rule
        elif line.startswith('---'):
            html += "<hr>\n"
            
        # Tables
        elif line.startswith('|'):
            if not in_table:
                html += "<table>\n"
                in_table = True
            
            # Check if divider line
            if '---' in line:
                continue
                
            cells = [c.strip() for c in line.split('|') if c.strip()]
            tag = "td"
            if in_table and len(html.split("<table>")[-1]) < 10: # Rough check for first row
                tag = "th"
                
            row = "<tr>"
            for cell in cells:
                row += f"<{tag}>{cell}</{tag}>"
            row += "</tr>\n"
            html += row
        
        # Lists
        elif line.startswith('- '):
            if in_table:
                html += "</table>\n"
                in_table = False
            html += f"<ul><li>{line[2:]}</li></ul>\n" # Simple list approach
        
        # Normal text
        elif line:
            if in_table:
                html += "</table>\n"
                in_table = False
            
            # Bold
            line = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', line)
            # Italic
            line = re.sub(r'\*(.*?)\*', r'<em>\1</em>', line)
            # Links
            line = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', line)
            
            html += f"<p>{line}</p>\n"
            
        else:
            if in_table:
                html += "</table>\n"
                in_table = False
    
    if in_table:
        html += "</table>\n"
        
    html += "</body></html>"
    return html

if __name__ == "__main__":
    with open("HOCC_Training_Manual_Combined.md", "r") as f:
        md = f.read()
    
    html = convert_md_to_html(md)
    
    with open("HOCC_Training_Manual.html", "w") as f:
        f.write(html)
