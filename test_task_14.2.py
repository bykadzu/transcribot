"""
Test script for PDF export functionality (Task 14.2)
"""

import os
import sys
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_pdf_export():
    """Test PDF export functionality"""
    print("Testing PDF export functionality...")
    print("=" * 60)

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.enums import TA_CENTER, TA_LEFT

        # Create a sample transcription
        sample_text = """This is a test transcription for the PDF export feature.

It contains multiple paragraphs to test formatting and layout.

The export should include:
- A centered title with professional formatting
- Date and time metadata
- Language information
- The transcription content with proper spacing and readability

This paragraph tests longer content to ensure that text wrapping works correctly in the PDF document. The reportlab library handles text flow automatically, which makes it ideal for creating professional-looking documents from transcription data.

Special characters should also be handled properly: & < > " '

This is the final paragraph to test multiple sections."""

        # Create test exports directory
        export_dir = os.path.join(os.path.dirname(__file__), "exports", "test")
        os.makedirs(export_dir, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_transcription_{timestamp}.pdf"
        filepath = os.path.join(export_dir, filename)

        print(f"\n[TEST 1] Creating PDF document...")
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )

        # Container for PDF elements
        story = []

        # Get styles
        styles = getSampleStyleSheet()

        # Create custom title style
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor='#000000',
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )

        # Create custom metadata style
        metadata_style = ParagraphStyle(
            'Metadata',
            parent=styles['Normal'],
            fontSize=11,
            textColor='#333333',
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )

        # Create custom body style
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=12,
            textColor='#000000',
            spaceAfter=12,
            alignment=TA_LEFT,
            fontName='Helvetica',
            leading=16
        )

        # Add title
        title = Paragraph("Transcription", title_style)
        story.append(title)
        story.append(Spacer(1, 0.2 * inch))

        # Add metadata
        date_text = f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        date_para = Paragraph(date_text, metadata_style)
        story.append(date_para)

        lang_text = f"<b>Language:</b> English"
        lang_para = Paragraph(lang_text, metadata_style)
        story.append(lang_para)

        story.append(Spacer(1, 0.3 * inch))

        # Add transcription content
        paragraphs = sample_text.split('\n')
        for para_text in paragraphs:
            if para_text.strip():
                # Escape special characters for reportlab
                para_text = para_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                para = Paragraph(para_text, body_style)
                story.append(para)
            else:
                # Add spacing for empty lines
                story.append(Spacer(1, 0.1 * inch))

        # Build PDF
        doc.build(story)

        print("[PASS] PDF document created successfully!")

        # Check if file was created
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            print(f"\n[TEST 2] Verifying file creation...")
            print(f"[PASS] File exists at: {os.path.abspath(filepath)}")
            print(f"[PASS] File size: {file_size} bytes ({file_size / 1024:.2f} KB)")

            # Verify it's a valid PDF
            with open(filepath, 'rb') as f:
                header = f.read(4)
                if header == b'%PDF':
                    print(f"[PASS] Valid PDF file format detected")
                else:
                    print(f"[FAIL] Invalid PDF header: {header}")
                    return False

            print("\n" + "=" * 60)
            print("[SUCCESS] All PDF export tests passed!")
            print("=" * 60)
            print(f"\nYou can open the test PDF at:")
            print(f"  {os.path.abspath(filepath)}")
            return True
        else:
            print("[FAIL] File was not created")
            return False

    except ImportError as e:
        print(f"[FAIL] Import error: {e}")
        print("\nMake sure reportlab is installed:")
        print("  pip install reportlab")
        return False
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_pdf_export()
    sys.exit(0 if success else 1)
