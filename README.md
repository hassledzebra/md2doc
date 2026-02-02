# Markdown to DOCX Converter

A Python tool to convert Markdown files to professionally formatted DOCX documents with comprehensive LaTeX math support.

## Features

- **Font**: Times New Roman, 12pt, black color
- **Spacing**: Double spaced
- **Alignment**: Justified
- **Block equations**: Rendered as high-quality images (Cambria/STIX font, 300 DPI)
- **Inline math**: Italicized text with Unicode symbols and DOCX formatting
- **Section titles**: Bolded (automatic numbering removal)
- **Bold text**: Support for `**bold**` markdown syntax
- **Math symbols**: Full support for Greek letters, blackboard bold, calligraphic letters, subscripts, superscripts

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install python-docx matplotlib
```

## Usage

### Basic Usage

Convert a markdown file to DOCX:
```bash
python3 md2docx.py input.md
```

This will create `input.docx` in the same directory.

### Specify Output File

```bash
python3 md2docx.py input.md output.docx
```

### Make Script Executable (Optional)

```bash
chmod +x md2docx.py
./md2docx.py input.md
```

## Markdown Syntax Support

### Section Titles
Section numbering is automatically removed:
```markdown
# 1. Introduction → Introduction
## 2.1 Methods → Methods
### Subsection → Subsection
```

### Bold Text
```markdown
**bold text** or within sentences like **this**
```

### Inline Math (Italicized Text)
Inline math is displayed as italicized text with LaTeX converted to Unicode/DOCX:
```markdown
The equation $E = mc^2$ shows mass-energy equivalence.
The correlation \(\rho = 0.31-0.45\) indicates moderate agreement.
Data vector: \(\mathbf{x} \in \mathbb{R}^D\)
Loss function: \(\mathcal{L}_D\) with subscript D
```

Supported delimiters:
- `$...$` - Dollar sign delimiters
- `\(...\)` - LaTeX-style delimiters

### Block Equations (Rendered as Images)
Equations on their own line are rendered as images with Cambria-style font:

Using `\(...\)` on separate line:
```markdown
The loss function:
\(\mathcal{L}_D = \text{BCE}(D(\hat{\mathbf{x}}, \mathbf{h}), \mathbf{m})\)
```

Using double dollar signs:
```markdown
$$
\int_{0}^{\infty} e^{-x^2} dx = \frac{\sqrt{\pi}}{2}
$$
```

Using `\[...\]`:
```markdown
\[
\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^N (x_i - \hat{x}_i)^2}
\]
```

### Supported LaTeX Commands

**Greek letters**: `\alpha`, `\beta`, `\gamma`, `\delta`, `\rho`, `\sigma`, `\mu`, `\pi`, `\theta`, `\phi`, `\lambda`, etc.

**Blackboard bold**: `\mathbb{R}`, `\mathbb{N}`, `\mathbb{Z}`, `\mathbb{Q}`, `\mathbb{C}`

**Calligraphic**: `\mathcal{L}`, `\mathcal{H}`, `\mathcal{M}`, `\mathcal{N}`, etc.

**Operators**: `\sum`, `\int`, `\partial`, `\infty`, `\sqrt`

**Relations**: `\in`, `\geq`, `\leq`, `\neq`, `\approx`, `\times`, `\cdot`, `\pm`

**Formatting**: `\text{...}`, `\mathbf{...}`, `\hat{...}`, `\tilde{...}`

**Subscripts/Superscripts**: `x_i`, `y^2`, `z_{ij}`, `w^{(n)}`

### Regular Text
Just write normally. Text will be justified and double-spaced automatically.

## Example

See `example.md` for a sample markdown file demonstrating all features.

## Features

- ✓ Automatic equation rendering to images
- ✓ LaTeX math support
- ✓ Professional formatting
- ✓ Inline and block math
- ✓ Section hierarchy
- ✓ Custom styling for math notations

## Troubleshooting

**ModuleNotFoundError**: Make sure you've installed all dependencies:
```bash
pip install python-docx matplotlib
```

**Equation rendering issues**: Ensure your LaTeX syntax is correct. The tool uses matplotlib's mathtext renderer.

## License

MIT License
