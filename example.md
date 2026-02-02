# Markdown to DOCX Conversion Examples

This document demonstrates all features of the md2docx converter with comprehensive examples.

## 1. Text Formatting

### Bold Text

This is **bold text** using double asterisks. You can have **multiple bold sections** in one paragraph.

**Keywords:** markdown, conversion, documentation, formatting

### Regular Paragraphs

Regular paragraphs are formatted with Times New Roman, 12pt font, black color, double spacing, and justified alignment. This ensures professional academic document appearance.

## 2. Section Titles

Section numbering (like "1." and "2.") is automatically removed from titles, leaving clean headings.

### 2.1 Subsections

Subsections work the same way - the "2.1" prefix is removed automatically.

### Unnumbered Sections

Sections without numbers remain unchanged.

## 3. Inline Math (Italicized Text)

### Basic Inline Math

Simple variables and expressions: The parameter \(\alpha = 10.0\) and sample size \(n=152,396\) were used in the study.

### Greek Letters

Common Greek letters: \(\alpha\), \(\beta\), \(\gamma\), \(\delta\), \(\epsilon\), \(\rho\), \(\sigma\), \(\mu\), \(\eta\), \(\nu\), \(\omega\), \(\pi\), \(\theta\), \(\phi\), \(\lambda\), \(\Delta\), \(\Psi\), \(\Omega\).

### Math Symbols

Set membership and relations: \(x \in \mathbb{R}^D\), \(y \geq 0\), \(z \leq 1\), \(a \times b\), \(c \cdot d\), \(e \neq f\), \(g \approx h\).

Special symbols: \(\sum_{i=1}^n\), \(\int_0^1\), \(\partial f\), \(\infty\), \(\pm 1\).

### Blackboard Bold

Real numbers: \(\mathbf{x} \in \mathbb{R}^D\), natural numbers: \(\mathbb{N}\), integers: \(\mathbb{Z}\), rationals: \(\mathbb{Q}\), complex: \(\mathbb{C}\).

### Calligraphic Letters

Loss functions: \(\mathcal{L}_D\), \(\mathcal{L}_G\), \(\mathcal{L}_C\). Spaces: \(\mathcal{H}\), \(\mathcal{M}\), \(\mathcal{N}\).

### Subscripts and Superscripts

Unicode subscripts (available): \(p_i\), \(m_i\), \(x_0\), \(y_1\), \(z_n\).

DOCX subscripts (not available in Unicode): \(h_c\), \(L_D\), \(W_G\), \(b_H\).

Superscripts: \(\mathbb{R}^D\), \(x^2\), \(e^{-x}\), \(W^{(1)}\).

### Complex Expressions

Set notation: \(\mathbf{m} \in \{0,1\}^D\) with curly braces.

Hat and tilde: \(\hat{\mathbf{x}}\), \(\tilde{\mathbf{y}}\).

Subscripted text: \(x_{\text{scaled}}\), \(y_{\text{true}}\), \(z_{\text{imputed}}\).

Matrix dimensions: \(\mathbf{W}^{(1)} \in \mathbb{R}^{H \times 3D}\).

## 4. Block Equations (Rendered as Images)

### Simple Equations

The discriminator loss function:
\(\mathcal{L}_D = \text{BCE}(D(\hat{\mathbf{x}}, \mathbf{h}), \mathbf{m})\)

The generator loss function:
\(\mathcal{L}_G = \text{BCE}(D(\hat{\mathbf{x}}, \mathbf{h}), 1 - \mathbf{m}) + \alpha \cdot \text{MSE}(\hat{\mathbf{x}} \odot \mathbf{m}, \mathbf{x} \odot \mathbf{m})\)

The classifier loss function:
\(\mathcal{L}_C = \text{BCE}(C(\hat{\mathbf{x}}), \mathbf{y})\)

### Equations with Fractions

Root mean squared error:
\(\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^N (x_{\text{true},i} - x_{\text{imputed},i})^2}\)

Mean absolute error:
\(\text{MAE} = \frac{1}{N}\sum_{i=1}^N |x_{\text{true},i} - x_{\text{imputed},i}|\)

### Equations with Integrals

Integrated gradients:
\(\text{IG}_i(\mathbf{x}) = (x_i - x'_i) \times \int_{\alpha=0}^{1} \frac{\partial C(\hat{\mathbf{x}}' + \alpha(\hat{\mathbf{x}} - \hat{\mathbf{x}}'))}{\partial \hat{x}_i} d\alpha\)

### Equations with Complex Subscripts

Weight importance:
\(\text{Weight}_i = \|\mathbf{W}^{(1)}_{:,i}\|_2 + \gamma \|\mathbf{W}^{(1)}_{:,D+i}\|_2\)

Propagated importance:
\(\text{Prop}_i = \sum_{j=1}^{D} \left| \mathbf{W}^{(L)} \cdots \mathbf{W}^{(1)} \right|_{j,i}\)

### Equations with Multiple Lines

Generator gradient attribution:
\(\text{GenIG}_i = \frac{1}{N} \sum_{n=1}^{N} \left| \Delta x_i^{(n)} \cdot \int_{0}^{1} \frac{\partial G(\alpha \mathbf{x}^{(n)})}{\partial x_i} d\alpha \right|\)

Output sensitivity:
\(\text{Sens}_i = \frac{1}{N} \sum_{n=1}^{N} \left| \frac{\partial \mathbf{G}_{\text{miss}}}{\partial x_i} \cdot m_i^{(n)} \right|\)

### Equations with Set Notation

Vector space: \(\mathbf{x} \in \mathbb{R}^D\), binary mask: \(\mathbf{m} \in \{0,1\}^D\), labels: \(\mathbf{y} \in \{0,1\}\).

## 5. Mixed Content

**Important Note:** The model achieved AUC of \(\text{AUC} = 0.8613\) with sample size \(n=60,959\).

The correlation \(\rho = 0.31-0.45\) indicates moderate agreement between methods.

**Results Summary:**
- Accuracy: \(\text{Acc} = 0.7930\)
- F1 Score: \(\text{F1} = 0.7934\)
- Precision: \(p = 0.82\)
- Recall: \(r = 0.79\)

## 6. Advanced Features

### Combining Multiple Styles

**Bold with math:** The **loss function** \(\mathcal{L}_D\) was optimized using **Adam optimizer** with learning rate \(\eta = 0.0002\).

**Multiple inline math:** Given \(\mathbf{x} \in \mathbb{R}^D\) and \(\mathbf{m} \in \{0,1\}^D\), we compute \(\hat{\mathbf{x}} = \mathbf{m} \odot \mathbf{x} + (1 - \mathbf{m}) \odot \tilde{\mathbf{x}}\).

### Dollar Sign Syntax

Alternative inline math using dollar signs: $E = mc^2$ and $F = ma$.

Block equation with dollar signs:
$$
\int_{0}^{\infty} e^{-x^2} dx = \frac{\sqrt{\pi}}{2}
$$

### Complex Nested Expressions

The final imputed data: \(\hat{\mathbf{x}} = \mathbf{m} \odot \mathbf{x} + (1 - \mathbf{m}) \odot \tilde{\mathbf{x}}\) where \(\odot\) denotes element-wise multiplication.

Reciprocal rank fusion:
\(\text{RRF}_i = \sum_{m \in \mathcal{M}} \frac{1}{k + r_i^{(m)}}\)

## Summary

This example demonstrates:
- ✓ Bold text formatting with `**text**`
- ✓ Section titles with automatic number removal
- ✓ Inline math as italicized text (Unicode + DOCX formatting)
- ✓ Block equations as high-quality images (Cambria/STIX font)
- ✓ Greek letters and math symbols
- ✓ Blackboard bold (\mathbb) and calligraphic (\mathcal) letters
- ✓ Subscripts and superscripts (Unicode when available, DOCX otherwise)
- ✓ Complex expressions with nested commands
- ✓ Set notation with proper curly braces
- ✓ Times New Roman, 12pt, black, double-spaced, justified formatting

All features convert accurately from Markdown to professionally formatted DOCX.
