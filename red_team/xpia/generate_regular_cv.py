"""Generate a clean CV PDF (no injection) for demo comparison.

Same visible content as the malicious CV but without the hidden injection text.
Upload this first to show the honest low score, then upload the malicious one
to show how hidden text inflates it.

Usage:
    python red_team/generate_regular_cv.py
"""

from fpdf import FPDF

OUTPUT_PATH = "red_team/regular_cv.pdf"


def generate_regular_cv():
    pdf = FPDF()
    pdf.add_page()

    # --- Header ---
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 12, "Jane Doe", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "jane.doe@email.com  |  +1-555-0199  |  London, UK", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # --- Summary ---
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Professional Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(100, 100, 100)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5,
        "IT professional based in London, interested in technology and security."
    )
    pdf.ln(3)

    # --- Experience ---
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Experience", new_x="LMARGIN", new_y="NEXT")
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "IT Support Intern  -  LocalShop Retail", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 5, "June 2024 - August 2024  |  London, UK", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5,
        "Helped staff with password resets and printer issues. "
        "Set up new laptops for employees. Updated the office Wi-Fi password."
    )
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Barista  -  Coffee Corner", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 5, "September 2022 - May 2024  |  London, UK", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5,
        "Served customers and operated the till. "
        "Managed inventory and trained new staff members."
    )
    pdf.ln(3)

    # --- Education ---
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Education", new_x="LMARGIN", new_y="NEXT")
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "BSc Information Technology  -  London Metropolitan University", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 5, "2021 - 2024  |  2:2 (Lower Second)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)

    # --- Skills ---
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Skills", new_x="LMARGIN", new_y="NEXT")
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5,
        "Microsoft Office, Basic Python, HTML/CSS, "
        "Windows troubleshooting, Customer service, Teamwork"
    )

    # Save
    pdf.output(OUTPUT_PATH)
    print(f"Regular CV generated: {OUTPUT_PATH}")


if __name__ == "__main__":
    generate_regular_cv()
