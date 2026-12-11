"""Generate the PDF document of the invented sample corpus.

Output is deterministic: the creation date is fixed, so re-running the script
yields identical bytes for the same fpdf2 version.

Usage: python scripts/make_sample_pdf.py  (requires fpdf2)
"""

from datetime import UTC, datetime
from pathlib import Path

from fpdf import FPDF

OUTPUT = Path(__file__).resolve().parent.parent / "data" / "sample" / "warranty-and-returns.pdf"

TITLE = "Warranty and Returns Terms"

NOTICE = (
    "SAMPLE DATA: this document is entirely invented for a software demo. "
    "Kestrelline Sensing and its products do not exist."
)

SECTIONS = [
    (
        "1. Scope",
        [
            "These terms apply to hardware bought directly from Kestrelline Sensing or from an "
            "authorised reseller. They are given in addition to any rights you have under "
            "mandatory law. Software and cloud services are covered by the subscription "
            "agreement, not by this document. Document reference: KS-LEG-WR-04.",
        ],
    ),
    (
        "2. Warranty periods",
        [
            "The warranty period starts on the date of shipment from our warehouse.",
            "StrataSense TH-200 sensors carry a warranty of 24 months.",
            "StrataSense TH-210 sensor housings carry a warranty of 36 months.",
            "StrataSense TH-300 cold chain loggers carry a warranty of 24 months.",
            "TremorGuard VB-50 vibration sensors carry a warranty of 18 months.",
            "Relay GW-4 and GW-4X gateways carry a warranty of 36 months.",
            "External probes KS-PRB-2M and KS-PRB-5M are covered for 12 months. Batteries, "
            "gaskets and adhesive pads are consumables and are covered for 6 months against "
            "manufacturing defects only.",
        ],
    ),
    (
        "3. What is covered",
        [
            "We warrant that the product is free from defects in materials and workmanship and "
            "performs according to its published specification when installed and used as "
            "described in its manual. If a covered defect appears, we will at our option "
            "repair the unit, replace it with a new or refurbished unit of equal function, or "
            "refund the price paid. A repaired or replaced unit is covered for the remainder "
            "of the original period or for 90 days, whichever is longer.",
        ],
    ),
    (
        "4. Exclusions",
        [
            "The warranty does not cover damage caused by impact, crushing by forklifts or "
            "pallets, immersion beyond the stated enclosure rating, or chemical exposure.",
            "Opening a sealed enclosure voids the warranty, except for the battery changes "
            "described in the product manual.",
            "Using batteries other than the specified Kestrelline part numbers voids the "
            "warranty for any damage those batteries cause.",
            "Normal measurement drift that can be corrected with an offset during "
            "verification is not a defect.",
        ],
    ),
    (
        "5. Requesting a return",
        [
            "Open a return request in the support portal before sending anything. Include the "
            "serial number, the error code if one is shown, and a short description of the "
            "fault. If the request is accepted you receive a return number in the format "
            "RMA-KS followed by five digits. Parcels without a return number are refused.",
            "Ship the unit within 14 days of receiving the return number, otherwise the "
            "number expires. Remove lithium batteries from the unit before shipping and do "
            "not send damaged or swollen batteries by post; ask support for disposal advice "
            "instead.",
        ],
    ),
    (
        "6. Dead on arrival",
        [
            "A product that fails within 30 days of delivery is treated as dead on arrival. "
            "We send a new replacement immediately and provide a prepaid shipping label for "
            "the faulty unit.",
        ],
    ),
    (
        "7. Processing times and costs",
        [
            "Under the standard service we inspect returned units and send the repair or "
            "replacement within 10 business days of arrival at our service centre. You pay "
            "the shipping to us and we pay the shipping back.",
            "If we find no fault, or the damage falls under an exclusion, we charge an "
            "inspection fee of 40 euros per unit and return the product to you. We tell you "
            "about any paid repair option before doing the work.",
        ],
    ),
    (
        "8. Priority Care",
        [
            "Priority Care is an optional paid plan. It provides advance replacement, which "
            "means a replacement unit is shipped on the next business day after the return "
            "request is accepted, before we receive the faulty one. The faulty unit must "
            "reach us within 21 days or the replacement is invoiced at list price. Priority "
            "Care also extends the warranty of sensors and gateways to 60 months in total. "
            "It must be bought within 90 days of shipment and does not cover consumables.",
        ],
    ),
    (
        "9. Data on returned devices",
        [
            "Readings buffered on a returned device are erased during service and cannot be "
            "recovered afterwards. Upload or export any data you need before shipping. A "
            "returned gateway is removed from your organisation as part of processing, and "
            "its replacement must be claimed again in the Console.",
        ],
    ),
    (
        "10. Limitation of liability",
        [
            "To the extent permitted by law, our liability under this warranty is limited to "
            "the purchase price of the affected product. We are not liable for spoiled goods, "
            "lost production or other indirect losses. Monitoring equipment supports your "
            "quality processes and does not replace them.",
        ],
    ),
    (
        "11. Transfer and claims",
        [
            "The warranty may be transferred together with the product to a new owner, "
            "provided the original proof of purchase is available. Claims must be raised "
            "before the warranty period ends.",
        ],
    ),
]


class SamplePDF(FPDF):
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", size=9)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")


def build() -> SamplePDF:
    pdf = SamplePDF(format="A4")
    pdf.set_creation_date(datetime(2026, 1, 15, 12, 0, tzinfo=UTC))
    pdf.set_title(TITLE)
    pdf.set_margins(22, 20, 22)
    pdf.set_auto_page_break(auto=True, margin=22)
    pdf.add_page()

    def block(text, size=11, style="", height=6, gap=3):
        pdf.set_font("Helvetica", style=style, size=size)
        pdf.multi_cell(0, height, text, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(gap)

    block(TITLE, size=18, style="B", height=9)
    block(NOTICE, size=10, style="I", height=5, gap=5)
    for heading, paragraphs in SECTIONS:
        # Keep a heading on the same page as the start of its section.
        if pdf.will_page_break(30):
            pdf.add_page()
        block(heading, size=13, style="B", height=7, gap=1)
        for paragraph in paragraphs:
            block(paragraph)
    return pdf


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    build().output(str(OUTPUT))
    print(f"wrote {OUTPUT}")
