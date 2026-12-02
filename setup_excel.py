"""Creates a starter catalog.xlsx. Run once: python setup_excel.py"""
import os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

if os.path.exists("catalog.xlsx") and "--force" not in sys.argv:
    sys.exit("catalog.xlsx already exists. Use 'python setup_excel.py --force' to overwrite it.")

business = [
    ("business_name", "Zenith Projects"),
    ("legal_name", "Zenith Projects LLP"),
    ("tagline", "Government tendering, public procurement and manpower supply, Lucknow"),
    ("hero_title", "Government tenders, procurement contracts and manpower supply."),
    ("hero_sub", "Zenith Projects LLP files tenders, bids for public procurement contracts and delivers the work once it is awarded. We also supply manpower to organisations that need a dependable work force."),
    ("about_title", "What Zenith Projects does"),
    ("about_intro", "Zenith Projects LLP is a Lucknow firm working in public procurement. We track government tenders, prepare the documents, submit our bids and take up the contracts we win. We also supply manpower for work sites, offices and projects. Send us your requirement and we will tell you plainly whether we can take it up."),
    ("city", "Lucknow, Uttar Pradesh"),
    ("address", "H No. 592/KN-086SA, Ward Ibrahimpur, Sakoorpur, Nilmatha, Lucknow, Uttar Pradesh 226002"),
    ("gstin", "09AAEFZ5507H1ZX"),
    ("contact1_name", "Pravin Singh"),
    ("phone", "+91 94527 03008"),
    ("whatsapp", "919452703008"),
    ("phone2", "+91 99365 62376"),
    ("email", "zenithprojectsllp@gmail.com"),
    ("hours_text", "Mon-Sat: 10:00 AM - 7:00 PM (Sunday closed)"),
    ("open_hour", "10"),
    ("close_hour", "19"),
    ("years", "2026"),
    ("google_form_url", "https://forms.gle/REPLACE_WITH_YOUR_FORM"),
    ("map_embed_url", "https://www.google.com/maps?q=Sakoorpur+Nilmatha+Lucknow+226002&output=embed"),
    ("map_directions_url", "https://www.google.com/maps/search/?api=1&query=Sakoorpur+Nilmatha+Lucknow+226002"),
]
products = []   # products are not shown on the site right now
brands = [("Brand One", ""), ("Brand Two", ""), ("Brand Three", "")]

wb = Workbook()
def sheet(ws, headers, rows, widths):
    ws.append(headers)
    for r in rows: ws.append(list(r))
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="17332E")
        c.alignment = Alignment(vertical="center")
    for i, w in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"

sheet(wb.active, ["key", "value"], business, [22, 90]); wb.active.title = "Business_Info"
sheet(wb.create_sheet("Products"),
      ["id", "name", "category", "brand", "image", "spec1", "spec2", "spec3", "spec4", "brochure", "in_stock"],
      products, [10, 36, 14, 16, 14, 28, 28, 28, 28, 16, 10])
sheet(wb.create_sheet("Brands"), ["name", "logo"], brands, [24, 24])
wb.save("catalog.xlsx")
print("Created catalog.xlsx")


