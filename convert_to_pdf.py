from markdown_pdf import MarkdownPdf, Section
import os

# Get the current directory
current_dir = os.path.dirname(os.path.abspath(__file__))
md_file = os.path.join(current_dir, 'PROJECT_SUMMARY.md')
pdf_file = os.path.join(current_dir, 'PROJECT_SUMMARY.pdf')

# Create PDF
pdf = MarkdownPdf(toc_level=2)

# Read markdown content
with open(md_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Add content as a section
pdf.add_section(Section(content))

# Save PDF
pdf.save(pdf_file)

print(f"✅ PDF created successfully: {pdf_file}")
