from pathlib import Path
from urllib.parse import quote

import markdown


ROOT = Path(__file__).resolve().parent
MD_PATH = ROOT / "PROJECT_REPORT.md"
HTML_PATH = ROOT / "PROJECT_REPORT.html"


LOGIN_IMG = Path(r"C:\Users\ASUS\OneDrive\Pictures\Screenshots\Screenshot 2026-04-21 210810.png")
DASHBOARD_IMG = Path(r"C:\Users\ASUS\OneDrive\Pictures\Screenshots\Screenshot 2026-04-21 210645.png")
INVENTORY_IMG = Path(r"C:\Users\ASUS\OneDrive\Pictures\Screenshots\Screenshot 2026-04-21 210720.png")
TRANSACTION_IMG = Path(r"C:\Users\ASUS\OneDrive\Pictures\Screenshots\Screenshot 2026-04-21 210740.png")


def build_cover() -> str:
    return """
    <section class="cover-page">
        <div class="cover-inner">
            <p class="cover-type">FINAL YEAR ENGINEERING PROJECT REPORT</p>
            <h1>SECOND-HAND CAR BUYING &amp; SELLING MANAGEMENT SYSTEM</h1>
            <p class="cover-subtitle">A web-based management platform for customer handling, used car inventory, sales tracking, and reporting</p>
            <div class="cover-grid">
                <div><strong>Organization:</strong><br>Shri Car and Motors</div>
                <div><strong>Technology Stack:</strong><br>Flask, PostgreSQL, Tailwind CSS, JavaScript</div>
                <div><strong>Prepared By:</strong><br>____________________</div>
                <div><strong>Guide:</strong><br>____________________</div>
                <div><strong>Department:</strong><br>____________________</div>
                <div><strong>Academic Year:</strong><br>____________________</div>
            </div>
            <div class="cover-footer">
                Submitted in partial fulfillment of the requirements for the award of the degree of Bachelor of Engineering / Bachelor of Technology
            </div>
        </div>
    </section>
    <div class="page-break"></div>
    """


def figure_from_image(path: Path, caption: str, wide: bool = True) -> str:
    css = "report-figure wide-figure" if wide else "report-figure"
    return (
        f"<figure class=\"{css}\">"
        f"<img src=\"{path.as_uri()}\" alt=\"{caption}\">"
        f"<figcaption>{caption}</figcaption>"
        f"</figure>"
    )


def figure_from_svg(svg: str, caption: str) -> str:
    return (
        "<figure class=\"report-figure diagram-figure\">"
        f"{svg}"
        f"<figcaption>{caption}</figcaption>"
        "</figure>"
    )


def er_diagram() -> str:
    svg = """
    <svg viewBox="0 0 960 520" xmlns="http://www.w3.org/2000/svg">
      <rect width="960" height="520" fill="#ffffff"/>
      <rect x="60" y="70" width="220" height="180" rx="18" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
      <text x="170" y="105" text-anchor="middle" font-size="24" font-weight="700" fill="#0f172a">Customer</text>
      <text x="80" y="140" font-size="16" fill="#1e293b">• customer_id (PK)</text>
      <text x="80" y="168" font-size="16" fill="#1e293b">• name</text>
      <text x="80" y="196" font-size="16" fill="#1e293b">• phone</text>
      <text x="80" y="224" font-size="16" fill="#1e293b">• type (Buyer/Seller)</text>

      <rect x="370" y="60" width="220" height="210" rx="18" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
      <text x="480" y="95" text-anchor="middle" font-size="24" font-weight="700" fill="#0f172a">Car</text>
      <text x="390" y="130" font-size="16" fill="#1e293b">• car_id (PK)</text>
      <text x="390" y="158" font-size="16" fill="#1e293b">• car_name</text>
      <text x="390" y="186" font-size="16" fill="#1e293b">• brand, year, price</text>
      <text x="390" y="214" font-size="16" fill="#1e293b">• owner_id (FK)</text>
      <text x="390" y="242" font-size="16" fill="#1e293b">• status</text>

      <rect x="680" y="140" width="220" height="180" rx="18" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
      <text x="790" y="175" text-anchor="middle" font-size="24" font-weight="700" fill="#0f172a">Transaction</text>
      <text x="700" y="210" font-size="16" fill="#1e293b">• transaction_id (PK)</text>
      <text x="700" y="238" font-size="16" fill="#1e293b">• buyer_id (FK)</text>
      <text x="700" y="266" font-size="16" fill="#1e293b">• car_id (FK)</text>
      <text x="700" y="294" font-size="16" fill="#1e293b">• sale_price, sold_at</text>

      <line x1="280" y1="150" x2="370" y2="150" stroke="#334155" stroke-width="3"/>
      <text x="315" y="135" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">1 : M</text>
      <text x="315" y="172" text-anchor="middle" font-size="14" fill="#475569">seller owns cars</text>

      <line x1="590" y1="220" x2="680" y2="220" stroke="#334155" stroke-width="3"/>
      <text x="635" y="205" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">1 : 1</text>
      <text x="635" y="242" text-anchor="middle" font-size="14" fill="#475569">car sold in one transaction</text>

      <path d="M170 250 C170 380, 790 380, 790 320" fill="none" stroke="#334155" stroke-width="3"/>
      <text x="480" y="410" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">1 : M</text>
      <text x="480" y="438" text-anchor="middle" font-size="14" fill="#475569">buyer can have multiple transactions</text>
    </svg>
    """
    return figure_from_svg(svg, "Figure 5: E-R diagram showing the relationship between Customer, Car, and Transaction entities.")


def dfd_context() -> str:
    svg = """
    <svg viewBox="0 0 960 420" xmlns="http://www.w3.org/2000/svg">
      <rect width="960" height="420" fill="#ffffff"/>
      <rect x="70" y="145" width="180" height="110" rx="18" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
      <text x="160" y="205" text-anchor="middle" font-size="28" font-weight="700" fill="#0f172a">Admin</text>

      <circle cx="540" cy="200" r="110" fill="#dcfce7" stroke="#16a34a" stroke-width="3"/>
      <text x="540" y="180" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">Second-Hand Car</text>
      <text x="540" y="208" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">Buying &amp; Selling</text>
      <text x="540" y="236" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">Management System</text>

      <line x1="250" y1="180" x2="425" y2="180" stroke="#334155" stroke-width="3"/>
      <polygon points="425,180 410,172 410,188" fill="#334155"/>
      <text x="338" y="160" text-anchor="middle" font-size="15" fill="#334155">Login, customer data, car data, sales data</text>

      <line x1="430" y1="240" x2="255" y2="240" stroke="#334155" stroke-width="3"/>
      <polygon points="255,240 270,232 270,248" fill="#334155"/>
      <text x="340" y="270" text-anchor="middle" font-size="15" fill="#334155">Dashboard, reports, lists, export files</text>
    </svg>
    """
    return figure_from_svg(svg, "Figure 6: Level 0 DFD (context diagram) showing the interaction between the Admin and the complete system.")


def dfd_level1() -> str:
    svg = """
    <svg viewBox="0 0 1080 620" xmlns="http://www.w3.org/2000/svg">
      <rect width="1080" height="620" fill="#ffffff"/>
      <rect x="40" y="250" width="150" height="90" rx="16" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
      <text x="115" y="305" text-anchor="middle" font-size="24" font-weight="700" fill="#0f172a">Admin</text>

      <rect x="250" y="70" width="220" height="80" rx="16" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
      <text x="360" y="118" text-anchor="middle" font-size="22" font-weight="700" fill="#0f172a">1. Authentication</text>

      <rect x="250" y="190" width="220" height="80" rx="16" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
      <text x="360" y="238" text-anchor="middle" font-size="22" font-weight="700" fill="#0f172a">2. Customer Mgmt</text>

      <rect x="250" y="310" width="220" height="80" rx="16" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
      <text x="360" y="358" text-anchor="middle" font-size="22" font-weight="700" fill="#0f172a">3. Car Inventory</text>

      <rect x="250" y="430" width="220" height="80" rx="16" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
      <text x="360" y="478" text-anchor="middle" font-size="22" font-weight="700" fill="#0f172a">4. Transactions</text>

      <rect x="560" y="120" width="180" height="74" rx="12" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
      <text x="650" y="165" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">Admin Store</text>

      <rect x="560" y="235" width="180" height="74" rx="12" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
      <text x="650" y="280" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">Customer Store</text>

      <rect x="560" y="350" width="180" height="74" rx="12" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
      <text x="650" y="395" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">Car Store</text>

      <rect x="560" y="465" width="180" height="74" rx="12" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
      <text x="650" y="510" text-anchor="middle" font-size="20" font-weight="700" fill="#0f172a">Transaction Store</text>

      <rect x="820" y="250" width="210" height="90" rx="16" fill="#ede9fe" stroke="#7c3aed" stroke-width="2"/>
      <text x="925" y="292" text-anchor="middle" font-size="22" font-weight="700" fill="#0f172a">5. Reports &amp;</text>
      <text x="925" y="320" text-anchor="middle" font-size="22" font-weight="700" fill="#0f172a">CSV Export</text>

      <line x1="190" y1="295" x2="250" y2="110" stroke="#334155" stroke-width="2"/>
      <line x1="190" y1="295" x2="250" y2="230" stroke="#334155" stroke-width="2"/>
      <line x1="190" y1="295" x2="250" y2="350" stroke="#334155" stroke-width="2"/>
      <line x1="190" y1="295" x2="250" y2="470" stroke="#334155" stroke-width="2"/>

      <line x1="470" y1="110" x2="560" y2="157" stroke="#334155" stroke-width="2"/>
      <line x1="470" y1="230" x2="560" y2="272" stroke="#334155" stroke-width="2"/>
      <line x1="470" y1="350" x2="560" y2="387" stroke="#334155" stroke-width="2"/>
      <line x1="470" y1="470" x2="560" y2="502" stroke="#334155" stroke-width="2"/>

      <line x1="740" y1="157" x2="820" y2="265" stroke="#334155" stroke-width="2"/>
      <line x1="740" y1="272" x2="820" y2="285" stroke="#334155" stroke-width="2"/>
      <line x1="740" y1="387" x2="820" y2="305" stroke="#334155" stroke-width="2"/>
      <line x1="740" y1="502" x2="820" y2="325" stroke="#334155" stroke-width="2"/>

      <text x="780" y="110" font-size="16" fill="#475569">reads data for reports</text>
      <text x="590" y="335" font-size="15" fill="#475569">status updated after sale</text>
    </svg>
    """
    return figure_from_svg(svg, "Figure 7: Level 1 DFD showing internal processes, data stores, and reporting flow.")


def folder_structure_diagram() -> str:
    svg = """
    <svg viewBox="0 0 860 520" xmlns="http://www.w3.org/2000/svg">
      <rect width="860" height="520" fill="#ffffff"/>
      <rect x="40" y="40" width="780" height="440" rx="18" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
      <text x="80" y="85" font-size="26" font-weight="700" fill="#0f172a">project/</text>
      <text x="110" y="130" font-size="20" fill="#1e293b">├── app.py</text>
      <text x="110" y="165" font-size="20" fill="#1e293b">├── config.py</text>
      <text x="110" y="200" font-size="20" fill="#1e293b">├── requirements.txt</text>
      <text x="110" y="235" font-size="20" fill="#1e293b">├── models/</text>
      <text x="160" y="270" font-size="19" fill="#475569">├── __init__.py</text>
      <text x="160" y="302" font-size="19" fill="#475569">└── entities.py</text>
      <text x="110" y="337" font-size="20" fill="#1e293b">├── routes/</text>
      <text x="160" y="372" font-size="19" fill="#475569">├── auth.py, cars.py, customers.py</text>
      <text x="160" y="404" font-size="19" fill="#475569">├── dashboard.py, transactions.py</text>
      <text x="160" y="436" font-size="19" fill="#475569">└── exports.py, helpers.py</text>
      <text x="470" y="235" font-size="20" fill="#1e293b">├── templates/</text>
      <text x="520" y="270" font-size="19" fill="#475569">base.html, dashboard.html</text>
      <text x="520" y="302" font-size="19" fill="#475569">customers.html, cars.html</text>
      <text x="520" y="334" font-size="19" fill="#475569">transactions.html, modal partials</text>
      <text x="470" y="385" font-size="20" fill="#1e293b">└── static/</text>
      <text x="520" y="420" font-size="19" fill="#475569">css/app.css</text>
      <text x="520" y="452" font-size="19" fill="#475569">js/app.js</text>
    </svg>
    """
    return figure_from_svg(svg, "Figure 8: Project folder structure showing the Flask app, routes, models, templates, and static assets.")


def wireframe_customer_form() -> str:
    svg = """
    <svg viewBox="0 0 900 620" xmlns="http://www.w3.org/2000/svg">
      <rect width="900" height="620" fill="#ffffff"/>
      <rect x="120" y="40" width="660" height="520" rx="24" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
      <text x="170" y="90" font-size="28" font-weight="700" fill="#0f172a">Add Customer Form</text>
      <rect x="160" y="120" width="250" height="70" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <text x="175" y="145" font-size="16" fill="#475569">Name</text>
      <rect x="490" y="120" width="250" height="70" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <text x="505" y="145" font-size="16" fill="#475569">Phone</text>
      <rect x="160" y="220" width="250" height="70" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <text x="175" y="245" font-size="16" fill="#475569">Email</text>
      <rect x="490" y="220" width="250" height="70" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <text x="505" y="245" font-size="16" fill="#475569">Type (Buyer/Seller)</text>
      <rect x="160" y="320" width="580" height="110" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <text x="175" y="345" font-size="16" fill="#475569">Address</text>
      <rect x="160" y="470" width="180" height="54" rx="14" fill="#0f172a"/>
      <text x="250" y="503" text-anchor="middle" font-size="18" font-weight="700" fill="#ffffff">Save Customer</text>
    </svg>
    """
    return figure_from_svg(svg, "Figure 9: Input design wireframe for the Add Customer form.")


def wireframe_car_form() -> str:
    svg = """
    <svg viewBox="0 0 980 700" xmlns="http://www.w3.org/2000/svg">
      <rect width="980" height="700" fill="#ffffff"/>
      <rect x="70" y="40" width="840" height="610" rx="24" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
      <text x="120" y="90" font-size="28" font-weight="700" fill="#0f172a">Add Car Form</text>
      <g fill="#ffffff" stroke="#94a3b8">
        <rect x="110" y="120" width="240" height="68" rx="12"/><rect x="380" y="120" width="240" height="68" rx="12"/>
        <rect x="110" y="210" width="240" height="68" rx="12"/><rect x="380" y="210" width="240" height="68" rx="12"/>
        <rect x="110" y="300" width="240" height="68" rx="12"/><rect x="380" y="300" width="240" height="68" rx="12"/>
        <rect x="110" y="390" width="510" height="68" rx="12"/><rect x="110" y="480" width="510" height="68" rx="12"/>
        <rect x="670" y="150" width="180" height="180" rx="18"/><rect x="670" y="360" width="180" height="120" rx="18"/>
      </g>
      <g font-size="15" fill="#475569">
        <text x="125" y="145">Car Name</text><text x="395" y="145">Brand</text>
        <text x="125" y="235">Year</text><text x="395" y="235">Price</text>
        <text x="125" y="325">KM Driven</text><text x="395" y="325">Fuel Type</text>
        <text x="125" y="415">Condition / Status</text><text x="125" y="505">Owner (Seller)</text>
        <text x="700" y="180">Image Preview</text><text x="700" y="390">Upload Area</text>
      </g>
      <rect x="110" y="575" width="190" height="54" rx="14" fill="#0f172a"/>
      <text x="205" y="608" text-anchor="middle" font-size="18" font-weight="700" fill="#ffffff">Save Car</text>
    </svg>
    """
    return figure_from_svg(svg, "Figure 10: Input design wireframe for the Add Car form with image upload and seller mapping.")


def customer_output_wireframe() -> str:
    svg = """
    <svg viewBox="0 0 980 540" xmlns="http://www.w3.org/2000/svg">
      <rect width="980" height="540" fill="#ffffff"/>
      <rect x="40" y="40" width="900" height="460" rx="20" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
      <text x="80" y="85" font-size="28" font-weight="700" fill="#0f172a">Customer Management Page</text>
      <rect x="80" y="110" width="520" height="54" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <rect x="730" y="110" width="150" height="54" rx="12" fill="#0f172a"/>
      <text x="800" y="144" text-anchor="middle" font-size="18" font-weight="700" fill="#ffffff">Add Customer</text>
      <rect x="80" y="190" width="800" height="250" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <line x1="80" y1="240" x2="880" y2="240" stroke="#cbd5e1" stroke-width="2"/>
      <g font-size="16" fill="#1e293b">
        <text x="100" y="222">Customer</text><text x="300" y="222">Contact</text><text x="460" y="222">Address</text><text x="660" y="222">Type</text><text x="780" y="222">Actions</text>
        <text x="100" y="285">Rahul Sharma</text><text x="300" y="285">9876543210</text><text x="460" y="285">Pune</text><text x="660" y="285">Buyer</text><text x="780" y="285">Edit / Delete</text>
        <text x="100" y="335">Anita Verma</text><text x="300" y="335">8765432109</text><text x="460" y="335">Mumbai</text><text x="660" y="335">Seller</text><text x="780" y="335">Edit / Delete</text>
        <text x="100" y="385">Sameer Khan</text><text x="300" y="385">9988776655</text><text x="460" y="385">Nashik</text><text x="660" y="385">Buyer</text><text x="780" y="385">Edit / Delete</text>
      </g>
    </svg>
    """
    return figure_from_svg(svg, "Figure 11: Output design wireframe for the customer listing page with search and table layout.")


def export_report_wireframe(title: str, subtitle: str, col1: str, col2: str, col3: str) -> str:
    svg = f"""
    <svg viewBox="0 0 920 500" xmlns="http://www.w3.org/2000/svg">
      <rect width="920" height="500" fill="#ffffff"/>
      <rect x="50" y="40" width="820" height="400" rx="18" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
      <text x="90" y="88" font-size="28" font-weight="700" fill="#0f172a">{title}</text>
      <text x="90" y="118" font-size="16" fill="#475569">{subtitle}</text>
      <rect x="90" y="150" width="740" height="220" rx="12" fill="#ffffff" stroke="#94a3b8"/>
      <line x1="90" y1="200" x2="830" y2="200" stroke="#cbd5e1" stroke-width="2"/>
      <text x="110" y="182" font-size="16" fill="#1e293b">{col1}</text>
      <text x="340" y="182" font-size="16" fill="#1e293b">{col2}</text>
      <text x="600" y="182" font-size="16" fill="#1e293b">{col3}</text>
      <text x="110" y="245" font-size="16" fill="#334155">Sample Row 1</text>
      <text x="340" y="245" font-size="16" fill="#334155">Sample Row 2</text>
      <text x="600" y="245" font-size="16" fill="#334155">Sample Row 3</text>
      <rect x="650" y="390" width="180" height="40" rx="12" fill="#0f172a"/>
      <text x="740" y="416" text-anchor="middle" font-size="16" font-weight="700" fill="#ffffff">Export CSV</text>
    </svg>
    """
    return svg


def replace_images(text: str) -> str:
    replacements = {
        "[Insert Project Home / Dashboard Screenshot Here]": figure_from_image(LOGIN_IMG, "Figure 1: Login page of the system showing the administrator sign-in interface."),
        "[Insert Dashboard Screenshot Here]": figure_from_image(DASHBOARD_IMG, "Figure 2: Dashboard page showing summary cards, charts, quick exports, and available inventory."),
        "[Insert Project Folder Structure Screenshot Here]": folder_structure_diagram(),
        "[Insert E-R Diagram Here]": er_diagram(),
        "[Insert Level 0 DFD Here]": dfd_context(),
        "[Insert Level 1 DFD Here]": dfd_level1(),
        "[Insert Add Customer Form Screenshot Here]": wireframe_customer_form(),
        "[Insert Add Car Form Screenshot Here]": wireframe_car_form(),
        "[Insert Sell Car Form Screenshot Here]": figure_from_image(TRANSACTION_IMG, "Figure 12: Sell Car form shown on the transaction page for recording used car sales."),
        "[Insert Customer Page Screenshot Here]": customer_output_wireframe(),
        "[Insert Car Inventory Screenshot Here]": figure_from_image(INVENTORY_IMG, "Figure 13: Car inventory screen with filters, grid-table toggle, and stock section."),
        "[Insert Transaction History Screenshot Here]": figure_from_image(TRANSACTION_IMG, "Figure 14: Sales transaction page showing transaction insights and history section."),
        "[Insert Export Output Screenshot Here]": figure_from_svg(export_report_wireframe("Export Output", "CSV export structure used for offline sharing and analysis.", "Customer / Car", "Important Details", "Status / Amount"), "Figure 15: Export output layout showing how system data can be downloaded for external reporting."),
        "[Insert Sales Report Screenshot Here]": figure_from_svg(export_report_wireframe("Sales Report", "Detailed report of sold vehicles and sale values.", "Buyer", "Car Details", "Sale Price"), "Figure 16: Sales report format used for revenue monitoring and sale auditing."),
        "[Insert Customer Report Screenshot Here]": figure_from_svg(export_report_wireframe("Customer Report", "Structured customer report for buyers and sellers.", "Customer Name", "Contact Details", "Customer Type"), "Figure 17: Customer report format for communication and data review."),
        "[Insert Car Availability Report Screenshot Here]": figure_from_svg(export_report_wireframe("Car Availability Report", "Inventory report showing available and sold cars.", "Car Name", "Owner / Fuel", "Status"), "Figure 18: Car availability report format used for stock control."),
        "[Insert Login Page Screenshot Here]": "",
        "[Insert Output Screenshot Here]": "",
    }

    for placeholder, html in replacements.items():
        text = text.replace(placeholder, html)

    text = text.replace("- [Insert Login Page Screenshot Here]", "- Login page screenshot inserted in Chapter 2")
    text = text.replace("- [Insert Dashboard Screenshot Here]", "- Dashboard screenshot inserted in Chapters 1 and 9")
    text = text.replace("- [Insert Customer Page Screenshot Here]", "- Customer page figure inserted in Chapter 9")
    text = text.replace("- [Insert Add Customer Form Screenshot Here]", "- Add Customer form figure inserted in Chapter 8")
    text = text.replace("- [Insert Car Inventory Screenshot Here]", "- Car inventory screenshot inserted in Chapters 9 and 10")
    text = text.replace("- [Insert Add Car Form Screenshot Here]", "- Add Car form figure inserted in Chapter 8")
    text = text.replace("- [Insert Sell Car Form Screenshot Here]", "- Sell Car screenshot inserted in Chapter 8")
    text = text.replace("- [Insert Transaction History Screenshot Here]", "- Transaction history screenshot inserted in Chapter 9")
    text = text.replace("- [Insert Sales Report Screenshot Here]", "- Sales report figure inserted in Chapter 10")
    text = text.replace("- [Insert Customer Report Screenshot Here]", "- Customer report figure inserted in Chapter 10")
    text = text.replace("- [Insert Car Availability Report Screenshot Here]", "- Car availability report figure inserted in Chapter 10")
    text = text.replace("- [Insert Output Screenshot Here]", "- Output figures inserted in relevant chapters")
    return text


def wrap_body(html_body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Project Report</title>
    <style>
        @page {{
            size: A4;
            margin: 20mm 16mm 18mm 16mm;
        }}
        body {{
            font-family: "Times New Roman", serif;
            color: #111827;
            line-height: 1.6;
            font-size: 12pt;
            margin: 0;
            padding: 0;
            background: #ffffff;
        }}
        .page-break {{
            page-break-after: always;
        }}
        .cover-page {{
            min-height: 250mm;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .cover-inner {{
            border: 2px solid #1e3a8a;
            padding: 32pt;
            width: 100%;
            text-align: center;
        }}
        .cover-type {{
            font-size: 12pt;
            letter-spacing: 1.5pt;
            margin-bottom: 16pt;
        }}
        .cover-page h1 {{
            font-size: 24pt;
            margin: 8pt 0 16pt;
            line-height: 1.35;
            color: #0f172a;
            page-break-before: auto;
        }}
        .cover-subtitle {{
            font-size: 13pt;
            margin: 0 auto 24pt;
            max-width: 85%;
        }}
        .cover-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 14pt;
            text-align: left;
            margin-top: 22pt;
        }}
        .cover-grid div {{
            border: 1px solid #cbd5e1;
            padding: 10pt;
        }}
        .cover-footer {{
            margin-top: 28pt;
            font-style: italic;
        }}
        .report {{
            width: 100%;
        }}
        h1 {{
            font-size: 19pt;
            color: #0f172a;
            border-bottom: 2px solid #cbd5e1;
            padding-bottom: 6pt;
            margin-top: 28pt;
            page-break-before: always;
        }}
        h1:first-of-type {{
            page-break-before: auto;
        }}
        h2 {{
            font-size: 15pt;
            color: #1e293b;
            margin-top: 18pt;
            margin-bottom: 6pt;
        }}
        h3 {{
            font-size: 13pt;
            color: #1f2937;
            margin-top: 14pt;
            margin-bottom: 5pt;
        }}
        h4 {{
            font-size: 12pt;
            margin-top: 10pt;
            margin-bottom: 4pt;
        }}
        p {{
            margin: 8pt 0;
            text-align: justify;
        }}
        ul, ol {{
            margin: 6pt 0 10pt 22pt;
        }}
        li {{
            margin: 4pt 0;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 12pt 0 16pt;
            font-size: 11pt;
        }}
        th, td {{
            border: 1px solid #475569;
            padding: 7pt;
            vertical-align: top;
        }}
        th {{
            background: #e2e8f0;
            text-align: left;
        }}
        hr {{
            border: none;
            border-top: 1px solid #cbd5e1;
            margin: 18pt 0;
        }}
        code {{
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 4px;
            padding: 1pt 4pt;
            font-size: 10pt;
        }}
        pre {{
            background: #f8fafc;
            border: 1px solid #cbd5e1;
            padding: 10pt;
            overflow: hidden;
            white-space: pre-wrap;
            font-size: 10pt;
        }}
        .report-figure {{
            margin: 16pt auto 18pt;
            text-align: center;
            page-break-inside: avoid;
        }}
        .wide-figure img {{
            max-width: 92%;
        }}
        .report-figure img {{
            max-width: 100%;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
        }}
        .diagram-figure svg {{
            max-width: 100%;
            height: auto;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            background: #ffffff;
        }}
        .report-figure figcaption {{
            margin-top: 6pt;
            font-size: 10.5pt;
            font-style: italic;
            color: #334155;
        }}
        strong {{
            color: #0f172a;
        }}
    </style>
</head>
<body>
    {build_cover()}
    <main class="report">
        {html_body}
    </main>
</body>
</html>"""


def main() -> None:
    text = MD_PATH.read_text(encoding="utf-8")
    text = replace_images(text)
    html_body = markdown.markdown(text, extensions=["tables", "fenced_code"])
    HTML_PATH.write_text(wrap_body(html_body), encoding="utf-8")
    print(HTML_PATH)


if __name__ == "__main__":
    main()
