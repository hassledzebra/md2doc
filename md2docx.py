#!/usr/bin/env python3
"""
Markdown to DOCX Converter
Converts markdown files to formatted DOCX with:
- Times New Roman, 12pt, black font
- Double spacing, justified alignment
- Equations rendered as images
- Math notations italicized
- Section titles bolded
"""

import re
import os
import sys
from pathlib import Path
from io import BytesIO
import argparse

try:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("Error: python-docx not installed. Install with: pip install python-docx")
    sys.exit(1)

try:
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    import matplotlib.pyplot as plt
    from matplotlib import mathtext
except ImportError:
    print("Error: matplotlib not installed. Install with: pip install matplotlib")
    sys.exit(1)


class MarkdownToDocxConverter:
    """Convert Markdown files to formatted DOCX documents"""

    def __init__(self):
        self.doc = Document()
        self.temp_images = []

    def set_default_formatting(self, paragraph, is_title=False):
        """Apply default formatting to a paragraph"""
        # Set font
        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
        font = run.font
        font.name = 'Times New Roman'
        font.size = Pt(12)
        font.color.rgb = RGBColor(0, 0, 0)

        if is_title:
            font.bold = True

        # Set paragraph formatting
        paragraph_format = paragraph.paragraph_format
        paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE

        # Ensure Times New Roman for the entire paragraph
        rPr = paragraph._element.get_or_add_pPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = OxmlElement('w:rFonts')
            rPr.append(rFonts)
        rFonts.set(qn('w:ascii'), 'Times New Roman')
        rFonts.set(qn('w:hAnsi'), 'Times New Roman')

    def render_equation_to_image(self, equation_text):
        """Render LaTeX equation to image using matplotlib with Cambria font"""
        # Clean equation text - remove delimiters if present
        equation_text = equation_text.strip()

        # Remove various delimiters
        for delim in ['$$', '\\[', '\\]', '$', '\\(', '\\)']:
            if equation_text.startswith(delim):
                equation_text = equation_text[len(delim):]
            if equation_text.endswith(delim):
                equation_text = equation_text[:-len(delim)]

        equation_text = equation_text.strip()

        if not equation_text:
            return None

        # Configure matplotlib to use Cambria-like font
        plt.rcParams['mathtext.fontset'] = 'stix'  # STIX fonts are similar to Cambria
        plt.rcParams['font.family'] = 'STIXGeneral'

        # Create figure with height for two lines, minimal width margins
        fig = plt.figure(figsize=(10, 1.2))
        fig.patch.set_facecolor('white')

        # Remove all spacing
        ax = fig.add_axes([0, 0, 1, 1])
        ax.axis('off')

        try:
            # Render equation - wrap in display math
            ax.text(0.5, 0.5, f'${equation_text}$',
                   fontsize=16, ha='center', va='center',
                   color='black', transform=ax.transAxes)

            # Save with no horizontal padding, minimal vertical
            img_buffer = BytesIO()
            # Use custom bbox to remove left/right margins only
            from matplotlib.transforms import Bbox
            extent = ax.get_window_extent().transformed(fig.dpi_scale_trans.inverted())

            plt.savefig(img_buffer, format='png', dpi=300, bbox_inches='tight',
                       facecolor='white', edgecolor='none', pad_inches=0)
            img_buffer.seek(0)
            plt.close(fig)

            return img_buffer
        except Exception as e:
            print(f"Warning: Failed to render equation '{equation_text[:50]}...': {e}")
            plt.close(fig)
            return None

    def process_inline_math(self, text):
        """Process inline math notations and return formatted runs"""
        # Pattern for inline math: $...$ or \(...\)
        # Use negative lookahead/lookbehind to match the delimiters correctly
        parts = []
        last_end = 0

        # Find all inline math instances
        i = 0
        while i < len(text):
            # Check for \( delimiter
            if i < len(text) - 1 and text[i:i+2] == '\\(':
                # Find the matching \)
                depth = 1
                j = i + 2
                math_content = ''
                while j < len(text) - 1 and depth > 0:
                    if text[j:j+2] == '\\(':
                        depth += 1
                        math_content += text[j:j+2]
                        j += 2
                    elif text[j:j+2] == '\\)':
                        depth -= 1
                        if depth > 0:
                            math_content += text[j:j+2]
                        j += 2
                    else:
                        math_content += text[j]
                        j += 1

                if depth == 0:  # Found matching delimiter
                    # Add text before match
                    if i > last_end:
                        parts.append(('text', text[last_end:i]))
                    parts.append(('math', math_content))
                    last_end = j
                    i = j
                else:
                    i += 1
            # Check for $ delimiter
            elif text[i] == '$' and (i == 0 or text[i-1] != '$'):
                # Make sure it's not $$
                if i < len(text) - 1 and text[i+1] == '$':
                    i += 1
                    continue

                # Find matching $
                j = i + 1
                while j < len(text) and text[j] != '$':
                    j += 1

                if j < len(text):  # Found matching $
                    # Add text before match
                    if i > last_end:
                        parts.append(('text', text[last_end:i]))
                    parts.append(('math', text[i+1:j]))
                    last_end = j + 1
                    i = j + 1
                else:
                    i += 1
            else:
                i += 1

        # Add remaining text
        if last_end < len(text):
            parts.append(('text', text[last_end:]))

        return parts if parts else [('text', text)]

    def convert_to_unicode_subscript(self, char):
        """Convert character to Unicode subscript if available"""
        subscript_map = {
            '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄',
            '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉',
            'a': 'ₐ', 'e': 'ₑ', 'h': 'ₕ', 'i': 'ᵢ', 'j': 'ⱼ',
            'k': 'ₖ', 'l': 'ₗ', 'm': 'ₘ', 'n': 'ₙ', 'o': 'ₒ',
            'p': 'ₚ', 'r': 'ᵣ', 's': 'ₛ', 't': 'ₜ', 'u': 'ᵤ',
            'v': 'ᵥ', 'x': 'ₓ',
            '+': '₊', '-': '₋', '=': '₌', '(': '₍', ')': '₎'
        }
        return subscript_map.get(char, char)

    def convert_to_unicode_superscript(self, char):
        """Convert character to Unicode superscript if available"""
        superscript_map = {
            '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
            '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹',
            'a': 'ᵃ', 'b': 'ᵇ', 'c': 'ᶜ', 'd': 'ᵈ', 'e': 'ᵉ',
            'f': 'ᶠ', 'g': 'ᵍ', 'h': 'ʰ', 'i': 'ⁱ', 'j': 'ʲ',
            'k': 'ᵏ', 'l': 'ˡ', 'm': 'ᵐ', 'n': 'ⁿ', 'o': 'ᵒ',
            'p': 'ᵖ', 'r': 'ʳ', 's': 'ˢ', 't': 'ᵗ', 'u': 'ᵘ',
            'v': 'ᵛ', 'w': 'ʷ', 'x': 'ˣ', 'y': 'ʸ', 'z': 'ᶻ',
            'A': 'ᴬ', 'B': 'ᴮ', 'D': 'ᴰ', 'E': 'ᴱ', 'G': 'ᴳ',
            'H': 'ᴴ', 'I': 'ᴵ', 'J': 'ᴶ', 'K': 'ᴷ', 'L': 'ᴸ',
            'M': 'ᴹ', 'N': 'ᴺ', 'O': 'ᴼ', 'P': 'ᴾ', 'R': 'ᴿ',
            'T': 'ᵀ', 'U': 'ᵁ', 'W': 'ᵂ',
            '+': '⁺', '-': '⁻', '=': '⁼', '(': '⁽', ')': '⁾'
        }
        return superscript_map.get(char, char)

    def clean_latex_for_text(self, latex_str):
        """Convert LaTeX math to plain text for inline display"""
        # Extract content from \text{...} commands (handle nested braces)
        while r'\text{' in latex_str:
            latex_str = re.sub(r'\\text\{([^}]+)\}', r'\1', latex_str)

        # Handle blackboard bold letters (\mathbb)
        blackboard_map = {
            r'\mathbb{R}': 'ℝ', r'\mathbb{N}': 'ℕ', r'\mathbb{Z}': 'ℤ',
            r'\mathbb{Q}': 'ℚ', r'\mathbb{C}': 'ℂ', r'\mathbb{P}': 'ℙ',
            r'\mathbb{E}': '𝔼', r'\mathbb{H}': 'ℍ'
        }
        for latex, unicode_char in blackboard_map.items():
            latex_str = latex_str.replace(latex, unicode_char)

        # Handle calligraphic letters (\mathcal)
        calligraphic_map = {
            r'\mathcal{L}': '𝓛', r'\mathcal{M}': '𝓜', r'\mathcal{N}': '𝓝',
            r'\mathcal{O}': '𝓞', r'\mathcal{P}': '𝓟', r'\mathcal{H}': '𝓗',
            r'\mathcal{D}': '𝓓', r'\mathcal{G}': '𝓖', r'\mathcal{A}': '𝓐',
            r'\mathcal{B}': '𝓑', r'\mathcal{C}': '𝓒', r'\mathcal{E}': '𝓔',
            r'\mathcal{F}': '𝓕', r'\mathcal{I}': '𝓘', r'\mathcal{J}': '𝓙',
            r'\mathcal{K}': '𝓚', r'\mathcal{R}': '𝓡', r'\mathcal{S}': '𝓢',
            r'\mathcal{T}': '𝓣', r'\mathcal{U}': '𝓤', r'\mathcal{V}': '𝓥',
            r'\mathcal{W}': '𝓦', r'\mathcal{X}': '𝓧', r'\mathcal{Y}': '𝓨',
            r'\mathcal{Z}': '𝓩'
        }
        for latex, unicode_char in calligraphic_map.items():
            latex_str = latex_str.replace(latex, unicode_char)

        # Handle bold math (\mathbf)
        latex_str = re.sub(r'\\mathbf\{([^}]+)\}', r'\1', latex_str)

        # Handle hat and tilde
        latex_str = re.sub(r'\\hat\{([^}]+)\}', r'\1̂', latex_str)
        latex_str = re.sub(r'\\tilde\{([^}]+)\}', r'\1̃', latex_str)

        # Replace common Greek letters with Unicode equivalents
        greek_letters = {
            r'\alpha': 'α', r'\beta': 'β', r'\gamma': 'γ', r'\delta': 'δ',
            r'\epsilon': 'ε', r'\rho': 'ρ', r'\sigma': 'σ', r'\mu': 'μ',
            r'\eta': 'η', r'\nu': 'ν', r'\omega': 'ω', r'\pi': 'π',
            r'\theta': 'θ', r'\phi': 'φ', r'\lambda': 'λ', r'\Delta': 'Δ',
            r'\Psi': 'Ψ', r'\psi': 'ψ', r'\Omega': 'Ω', r'\Gamma': 'Γ',
            r'\Sigma': 'Σ', r'\Theta': 'Θ', r'\Phi': 'Φ', r'\Lambda': 'Λ'
        }
        for latex, unicode_char in greek_letters.items():
            latex_str = latex_str.replace(latex, unicode_char)

        # Replace common math symbols
        latex_str = latex_str.replace(r'\cdot', '·')
        latex_str = latex_str.replace(r'\odot', '⊙')
        latex_str = latex_str.replace(r'\in', '∈')
        latex_str = latex_str.replace(r'\times', '×')
        latex_str = latex_str.replace(r'\geq', '≥')
        latex_str = latex_str.replace(r'\leq', '≤')
        latex_str = latex_str.replace(r'\sum', '∑')
        latex_str = latex_str.replace(r'\int', '∫')
        latex_str = latex_str.replace(r'\sqrt', '√')
        latex_str = latex_str.replace(r'\pm', '±')
        latex_str = latex_str.replace(r'\approx', '≈')
        latex_str = latex_str.replace(r'\neq', '≠')
        latex_str = latex_str.replace(r'\partial', '∂')
        latex_str = latex_str.replace(r'\infty', '∞')

        # Remove escaped braces
        latex_str = latex_str.replace(r'\{', '{')
        latex_str = latex_str.replace(r'\}', '}')

        # Handle subscripts with Unicode subscript characters
        def replace_subscript(match):
            content = match.group(1)
            # Try to convert each character to subscript
            converted = ''.join(self.convert_to_unicode_subscript(c) for c in content)
            # If any character wasn't converted (still the same), keep underscore notation
            if converted == content:
                return '_' + content
            elif any(c == self.convert_to_unicode_subscript(c) for c in content if c.isalpha()):
                # Some characters couldn't be converted, keep underscore
                return '_' + content
            return converted

        latex_str = re.sub(r'_\{([^}]+)\}', replace_subscript, latex_str)
        # Simple subscript without braces (e.g., h_c or p_i)
        def replace_simple_subscript(match):
            char = match.group(1)
            converted = self.convert_to_unicode_subscript(char)
            if converted == char and char.isalpha():
                # Character can't be converted to subscript, keep underscore
                return '_' + char
            return converted

        latex_str = re.sub(r'_([a-zA-Z0-9])', replace_simple_subscript, latex_str)

        # Handle superscripts with Unicode superscript characters
        def replace_superscript(match):
            content = match.group(1)
            # Convert each character to superscript if possible
            result = ''.join(self.convert_to_unicode_superscript(c) for c in content)
            return result

        latex_str = re.sub(r'\^\{([^}]+)\}', replace_superscript, latex_str)
        # Simple superscript without braces (e.g., x^2)
        latex_str = re.sub(r'\^([a-zA-Z0-9])', lambda m: self.convert_to_unicode_superscript(m.group(1)), latex_str)

        # Remove remaining backslashes for simple commands
        latex_str = re.sub(r'\\([a-zA-Z]+)', r'\1', latex_str)

        return latex_str

    def process_bold_text(self, text):
        """Process **bold** markdown syntax"""
        parts = []
        pattern = r'\*\*([^*]+)\*\*'
        last_end = 0

        for match in re.finditer(pattern, text):
            # Add text before match
            if match.start() > last_end:
                parts.append(('text', text[last_end:match.start()]))
            # Add bold text
            parts.append(('bold', match.group(1)))
            last_end = match.end()

        # Add remaining text
        if last_end < len(text):
            parts.append(('text', text[last_end:]))

        return parts if parts else [('text', text)]

    def add_math_with_formatting(self, paragraph, text):
        """Add math text with proper subscript/superscript DOCX formatting"""
        # Split by subscripts and superscripts that use _ and ^
        parts = []
        i = 0
        current = ''

        while i < len(text):
            if text[i] == '_':
                # Save current text
                if current:
                    parts.append(('normal', current))
                    current = ''
                # Get subscript text
                i += 1
                if i < len(text):
                    current = ''
                    parts.append(('subscript', text[i]))
                    i += 1
            elif text[i] == '^':
                # Save current text
                if current:
                    parts.append(('normal', current))
                    current = ''
                # Get superscript text
                i += 1
                if i < len(text):
                    current = ''
                    parts.append(('superscript', text[i]))
                    i += 1
            else:
                current += text[i]
                i += 1

        if current:
            parts.append(('normal', current))

        # Create runs with proper formatting
        for part_type, content in parts:
            run = paragraph.add_run(content)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(0, 0, 0)
            run.font.italic = True

            if part_type == 'subscript':
                run.font.subscript = True
            elif part_type == 'superscript':
                run.font.superscript = True

    def add_formatted_text(self, paragraph, text, is_title=False):
        """Add text to paragraph with proper formatting"""
        math_parts = self.process_inline_math(text)

        for part_type, content in math_parts:
            if part_type == 'math':
                # Inline math: display as italicized text with subscript/superscript formatting
                clean_text = self.clean_latex_for_text(content)

                # Check if there are remaining _ or ^ for DOCX formatting
                if '_' in clean_text or '^' in clean_text:
                    self.add_math_with_formatting(paragraph, clean_text)
                else:
                    run = paragraph.add_run(clean_text)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)
                    run.font.color.rgb = RGBColor(0, 0, 0)
                    run.font.italic = True
            else:
                # Regular text - check for bold markdown
                bold_parts = self.process_bold_text(content)
                for bold_type, bold_content in bold_parts:
                    run = paragraph.add_run(bold_content)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)
                    run.font.color.rgb = RGBColor(0, 0, 0)

                    if is_title or bold_type == 'bold':
                        run.font.bold = True

        # Set paragraph formatting
        paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE

    def is_standalone_equation(self, line):
        """Check if line contains only a single equation (should be rendered as image)"""
        stripped = line.strip()
        # Check if entire line is just \(...\)
        if stripped.startswith('\\(') and stripped.endswith('\\)'):
            # Make sure there's no other text
            return True
        return False

    def parse_markdown(self, md_content):
        """Parse markdown content and convert to DOCX"""
        lines = md_content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]

            # Block equations ($$...$$ or \[...\])
            if line.strip().startswith('$$') or line.strip().startswith('\\['):
                is_bracket = line.strip().startswith('\\[')
                start_delim = '\\[' if is_bracket else '$$'
                end_delim = '\\]' if is_bracket else '$$'

                # Remove starting delimiter
                equation_lines = [line.strip()[len(start_delim):]]
                i += 1

                # Collect lines until we find the ending delimiter
                while i < len(lines):
                    if lines[i].strip().endswith(end_delim):
                        # Add the line without the ending delimiter
                        equation_lines.append(lines[i].strip()[:-len(end_delim)])
                        break
                    else:
                        equation_lines.append(lines[i])
                        i += 1

                equation_text = ' '.join(equation_lines).strip()
                if equation_text:
                    img_buffer = self.render_equation_to_image(equation_text)

                    if img_buffer:
                        paragraph = self.doc.add_paragraph()
                        paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
                        run = paragraph.add_run()
                        run.add_picture(img_buffer, width=Inches(4))
                        self.temp_images.append(img_buffer)

                i += 1
                continue

            # Standalone equations using \(...\) on their own line (render as image)
            if self.is_standalone_equation(line):
                equation_text = line.strip()[2:-2]  # Remove \( and \)
                img_buffer = self.render_equation_to_image(equation_text)

                if img_buffer:
                    paragraph = self.doc.add_paragraph()
                    paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
                    run = paragraph.add_run()
                    run.add_picture(img_buffer, width=Inches(4))
                    self.temp_images.append(img_buffer)

                i += 1
                continue

            # Section titles (# ## ###)
            title_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if title_match:
                title_text = title_match.group(2)
                # Remove numbering like "1.", "1.1", "2.3.4", etc.
                title_text = re.sub(r'^\d+(\.\d+)*\.?\s*', '', title_text)
                paragraph = self.doc.add_paragraph()
                self.add_formatted_text(paragraph, title_text, is_title=True)
                i += 1
                continue

            # Empty lines
            if not line.strip():
                i += 1
                continue

            # Check if line contains inline block equations $$...$$ or \[...\]
            if '$$' in line:
                # Handle inline block equations
                parts = line.split('$$')
                for j, part in enumerate(parts):
                    if j % 2 == 0:  # Regular text
                        if part.strip():
                            paragraph = self.doc.add_paragraph()
                            self.add_formatted_text(paragraph, part)
                    else:  # Equation
                        img_buffer = self.render_equation_to_image(part)
                        if img_buffer:
                            paragraph = self.doc.add_paragraph()
                            paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
                            run = paragraph.add_run()
                            run.add_picture(img_buffer, width=Inches(4))
                            self.temp_images.append(img_buffer)
                i += 1
                continue

            # Regular paragraph
            paragraph = self.doc.add_paragraph()
            self.add_formatted_text(paragraph, line)
            i += 1

    def convert(self, input_file, output_file):
        """Convert markdown file to DOCX"""
        # Read markdown file
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
        except Exception as e:
            print(f"Error reading input file: {e}")
            sys.exit(1)

        # Parse and convert
        self.parse_markdown(md_content)

        # Save DOCX
        try:
            self.doc.save(output_file)
            print(f"Successfully converted '{input_file}' to '{output_file}'")
        except Exception as e:
            print(f"Error saving output file: {e}")
            sys.exit(1)

        # Clean up temp images
        for img_buffer in self.temp_images:
            img_buffer.close()


def main():
    parser = argparse.ArgumentParser(
        description='Convert Markdown files to formatted DOCX documents'
    )
    parser.add_argument('input', help='Input markdown file')
    parser.add_argument('output', nargs='?', help='Output DOCX file (optional)')

    args = parser.parse_args()

    input_file = args.input

    # Generate output filename if not provided
    if args.output:
        output_file = args.output
    else:
        output_file = Path(input_file).stem + '.docx'

    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)

    # Convert
    converter = MarkdownToDocxConverter()
    converter.convert(input_file, output_file)


if __name__ == '__main__':
    main()
