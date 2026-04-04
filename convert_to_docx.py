
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re

def parse_markdown_to_docx(md_file, docx_file):
    doc = Document()
    
    # 设置默认字体
    style = doc.styles['Normal']
    font = style.font
    font.name = 'PingFang SC'
    font.size = Pt(12)
    
    with open(md_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    in_code_block = False
    code_content = []
    
    for line in lines:
        line = line.rstrip('\n')
        
        # 代码块开始/结束
        if line.strip().startswith('```'):
            if in_code_block:
                # 添加代码块
                p = doc.add_paragraph()
                run = p.add_run('\n'.join(code_content))
                run.font.name = 'Courier New'
                run.font.size = Pt(10)
                code_content = []
                in_code_block = False
            else:
                in_code_block = True
            continue
        
        if in_code_block:
            code_content.append(line)
            continue
        
        # 标题
        if line.startswith('# '):
            p = doc.add_heading(line[2:], level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith('## '):
            p = doc.add_heading(line[3:], level=2)
        elif line.startswith('### '):
            p = doc.add_heading(line[4:], level=3)
        elif line.startswith('#### '):
            p = doc.add_heading(line[5:], level=4)
        # 分隔线
        elif line.strip() == '---':
            p = doc.add_paragraph()
            p.add_run('_' * 50)
        # 空行
        elif line.strip() == '':
            doc.add_paragraph()
        # 列表
        elif line.strip().startswith(('- ', '* ')):
            p = doc.add_paragraph(line.strip()[2:], style='List Bullet')
        elif re.match(r'^\d+\. ', line.strip()):
            p = doc.add_paragraph(re.sub(r'^\d+\. ', '', line.strip()), style='List Number')
        # 普通段落
        else:
            # 处理加粗 **text**
            processed_line = line
            while '**' in processed_line:
                processed_line = processed_line.replace('**', '', 2)
            
            # 处理行内代码 `code`
            parts = re.split(r'(`[^`]+`)', processed_line)
            p = doc.add_paragraph()
            for part in parts:
                if part.startswith('`') and part.endswith('`'):
                    run = p.add_run(part[1:-1])
                    run.font.name = 'Courier New'
                    run.font.size = Pt(10)
                else:
                    p.add_run(part)
    
    doc.save(docx_file)
    print(f"✅ Word 文档已生成: {docx_file}")

if __name__ == '__main__':
    parse_markdown_to_docx(
        '/Users/dianchi/Openclaw/企业版操作指南.md',
        '/Users/dianchi/Openclaw/企业版操作指南.docx'
    )
