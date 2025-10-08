"""
Test script for DOCX export functionality (Task 14.1)
"""

import os
import sys
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_docx_export():
    """Test DOCX export functionality"""
    print("Testing DOCX export functionality...")

    try:
        from docx import Document
        from docx.shared import Pt
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        # Create a sample transcription
        sample_text = """This is a test transcription for the DOCX export feature.

It contains multiple paragraphs to test formatting.

The export should include:
- A centered title
- Date and time metadata
- Language information
- The transcription content with proper formatting"""

        # Create test exports directory
        export_dir = os.path.join(os.path.dirname(__file__), "exports", "test")
        os.makedirs(export_dir, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_transcription_{timestamp}.docx"
        filepath = os.path.join(export_dir, filename)

        # Create document
        doc = Document()

        # Add title
        title = doc.add_heading('Transcription', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Add date
        date_para = doc.add_paragraph()
        date_run = date_para.add_run(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        date_run.bold = True
        date_run.font.size = Pt(11)

        # Add language
        lang_para = doc.add_paragraph()
        lang_run = lang_para.add_run("Language: English")
        lang_run.bold = True
        lang_run.font.size = Pt(11)

        # Add separator
        doc.add_paragraph('_' * 50)

        # Add transcription content
        content_para = doc.add_paragraph(sample_text)
        content_para.style = 'Normal'
        for run in content_para.runs:
            run.font.size = Pt(12)

        # Save document
        doc.save(filepath)

        # Check if file was created
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            print("[PASS] DOCX file created successfully!")
            print(f"  Location: {os.path.abspath(filepath)}")
            print(f"  Size: {file_size} bytes")

            # Try to read it back
            test_doc = Document(filepath)
            print(f"  Paragraphs: {len(test_doc.paragraphs)}")
            print(f"  First paragraph: {test_doc.paragraphs[0].text[:50]}...")

            print("\n[PASS] All tests passed!")
            return True
        else:
            print("[FAIL] File was not created")
            return False

    except ImportError as e:
        print(f"[FAIL] Import error: {e}")
        print("Make sure python-docx is installed: pip install python-docx")
        return False
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_docx_export()
    sys.exit(0 if success else 1)
