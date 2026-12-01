import datetime
import json
import os
from fpdf import FPDF
import streamlit as st
import gspread



st.set_page_config(page_title="Finance Form F-10-A-1", layout="wide")
LOOKUP_FILE = "lookup_data.json"

DEFAULT_DIR = {
    "Britain South": (
        "Battersea, London, England", "Bournemouth, England", "Camberwell, London", "Cambridge",
        "Canterbury, England GWS", "Central London, England", "Colchester, England", "Cornwall, England GWS",
        "Eastbourne, England", "Exeter, England", "Gillingham, Dorset GWS", "Guildford, England",
        "Heathrow North, London", "Heathrow, London", "Hertfordshire, England", "Ipswich, England GWS",
        "Jersey Island GWS", "Milton Keynes, England GWS", "North London, England", "Norwich, England",
        "Notting Hill, England", "Orpington, England", "Oxford GWS", "Plymouth, England GWS",
        "Portsmouth City, England", "Reading, England", "Romford, England", "Royal Greenwich, London GWS",
        "Salisbury, England GWS", "Southampton, England", "Southend, England GWS", "Stratford, London",
        "Sutton, England", "Swindon GWS", "Taunton, England GWS", "Torquay, England",
        "Watton, United Kingdom GWS", "Wimbledon, England"
    ),
    "Britain North": (
        "Birmingham, England", "Blackpool, England GWS", "Bristol, England GWS", "Cardiff, Wales",
        "Cheltenham, England", "Doncaster, England GWS", "Edinburgh, Scotland", "Flintshire, Wales",
        "Glasgow, Scotland", "Hull GWS", "Leeds, England", "Liverpool, England GWS",
        "Manchester, England", "Newport, Wales", "North Shields, England",
        "Nottingham, England EXT (Birmingham)", "Peterborough, England GWS", "Swansea, Wales GWS"
    ),
    "Ireland": (
        "Ballymena, Northern Ireland GWS", "Belfast, Northern Ireland", "Cork, Ireland GWS",
        "Dublin South", "Dublin, Ireland", "Dungannon, Northern Ireland ext (Belfast)",
        "Galway, Ireland", "Isle Of Man EXT (Belfast)", "Kilkenny GWS",
        "Limerick City, Ireland", "Navan GWS", "Portlaoise", "Reykjavik, Iceland GWS"
    ),
    "Spain": (
        "A. Coruna GWS", "Andorra GWS", "Barcelona", "Benidorm GWS", "Bilbao", "Fuengirola",
        "Gibraltar GWS", "Ibiza", "Las Palmas", "Lisbon, Portugal GWS", "Madrid",
        "Madrid Norte", "Madrid Sur", "Mallorca", "Marbella", "San Pedro", "Sevilla GWS",
        "Tenerife GWS", "Valencia GWS"
    ),
    "Central Europe": (
        "Almere, Netherlands GWS", "Amsterdam, Netherlands", "Arnstadt, Germany GWS", "Augsburg, Germany GWS",
        "Berlin, Germany", "Bern, Switzerland GWS", "Bielefeld, Germany EXT (Bonn)", "Bonn, Germany",
        "Bremen, Germany GWS", "Dordrecht, Netherlands", "Dortmund, Germany", "Dresden, Germany GWS",
        "Frankfurt City, Germany", "Frankfurt, Germany", "Freiburg, Germany GWS", "Goch, Germany GWS",
        "Hamburg, Germany", "Heidelberg, Germany", "Hohenfels, Germany GWS", "Jena, Germany GWS",
        "Kaiserslautern, Germany EXT (Heidelberg)", "Kassel, Germany GWS", "Leck, Germany GWS",
        "Lubeck, Germany GWS", "Luxembourg GWS", "Luzern, Switzerland GWS", "Meissen, Germany GWS",
        "Munich, Germany", "Nijmegen-Arnhem, The Netherlands", "Nuremberg, Germany GWS",
        "Ravensburg, Germany GWS", "Rendsburg, Germany GWS", "Rosenheim, Germany GWS",
        "Rotterdam, Netherlands", "Saint Gallen, Switzerland GWS", "Schwabisch, Germany GWS",
        "Stuttgart, Germany GWS", "Tashkent, Uzbekistan GWS", "The Hague, Netherlands GWS",
        "Wiesbaden, Germany", "Wuppertal, Germany EXT (Bonn)", "Zurich, Switzerland"
    ),
    "Mediterranean": (
        "Alanya, Turkey GWS", "Albania GWS", "Ankara, Turkey GWS", "Athens, Greece",
        "Baku, Azerbaijan GWS", "Be'er Sheva, Israel GWS", "Bugibba, Malta", "Crete, Greece GWS",
        "Dead Sea, Israel GWS", "Gozo, Malta GWS", "Haifa, Israel", "Istanbul, Turkey GWS",
        "Jerusalem, Israel", "Kadikoy, Turkey GWS", "Kfarsaba, Israel GWS", "Larnaca, Cyprus GWS",
        "Limassol, Cyprus", "Luqa, Malta GWS", "Malta", "Nicosia, Cyprus", "North Cyprus GWS",
        "Paphos, Cyprus", "Red Sea, Israel GWS", "Rhodes, Greece GWS", "Tel-Aviv, Israel",
        "Thessaloniki, Greece"
    ),
    "Western Europe": (
        "Aalst, Belgium GWS", "Antwerp, Belgium", "Bastille, France", "Brussels, Belgium",
        "Geneva North, Switzerland", "Geneva, Switzerland", "Gstaad, Switzerland GWS",
        "Heist-op-den-berg, Belgium GWS", "Kortrijk, Belgium EXT (Torhout)", "Marseille, France",
        "Monaco", "Nice, France", "Paris, France", "Torhout, Belgium GWS", "Tours, France GWS",
        "Val-D'oise, France", "Versailles, France"
    ),
    "Italy North": (
        "Bergamo GWS", "Bologna", "Brescia", "Como", "Cuneo GWS", "Genova",
        "Ljubljana, Slovenia GWS", "Milan", "Milan East", "Milan South", "Milan West",
        "Modena GWS", "Monza", "Padova GWS", "Parma", "Pordenone GWS", "Torino",
        "Trieste GWS", "Varese GWS", "Venice", "Vicenza GWS"
    ),
    "Italy South": (
        "Ancona GWS", "Arezzo", "Aversa GWS", "Cagliari GWS", "Calabria GWS", "Catania GWS",
        "Cosenza GWS", "Firenze", "Grosseto", "L'aquila GWS", "Lucca",
        "Messina ext (Catania GWS)", "Napoli/Naples", "Palermo GWS", "Pisa GWS",
        "Pisa Livorno GWS", "Roma Centro (Center)", "Roma Est (East)", "Roma Nord (North)",
        "Roma Ovest (West)", "Roma Sud (South)", "Rome", "Salerno GWS", "Terni GWS"
    ),
    "Northern Europe": (
        "Arboga, Sweden GWS", "Bergen, Norway GWS", "Boras, Sweden GWS", "Brno, Czech Republic",
        "Bucharest, Romania", "Budapest, Hungary", "Copenhagen, Denmark", "Debrecen, Hungary GWS",
        "Egersund, Norway Ext (Stavanger)", "Espoo, Finland GWS", "Gliwice, Poland",
        "Goteborg, Sweden", "Helsinki, Finland", "Horsens, Denmark GWS", "Hyvinkaa, Finland GWS",
        "Jonkoping, Sweden GWS", "Kajaani GWS, Finland", "Kaunas, Lithuania GWS",
        "Kristiansand, Norway GWS", "Kuopio, Finland", "Lapland, Finland GWS", "Larvik, Norway GWS",
        "Lowicz, Poland GWS", "Lund, Sweden GWS", "Mellbystrand, Sweden Ext",
        "Mjondalen, Norway GWS", "Moscow, Russia", "Narvik, Norway GWS", "Oslo East, Norway",
        "Oslo, Norway", "Oulu, Finland GWS", "Pazin, Croatia GWS", "Plock, Poland GWS",
        "Plzen, Czech Republic", "Prague, Czech Republic", "Rindal, Norway GWS",
        "Rjukan, Norway GWS", "Skanstull, Sweden GWS", "Skjern, Denmark GWS",
        "Split, Croatia GWS", "St. Petersburg, Russia GWS", "Stavanger, Norway",
        "Steyr, Upper Austria GWS", "Stockholm, Sweden", "Stord, Norway", "Tampere, Finland GWS",
        "Trnava GWS", "Turku, Finland GWS", "Vantaa, Finland GWS", "Vienna, Austria",
        "Vojens, Denmark GWS", "Warsaw, Poland GWS", "Wejherowo, Poland GWS", "Zagreb, Croatia"
    ),
}


def load_data():
    if os.path.isfile(LOOKUP_FILE):
        try:
            with open(LOOKUP_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"directory": {k: list(v) for k, v in DEFAULT_DIR.items()}, "employees": [{"first_name": "Juan", "last_name": "Dela Cruz", "district": "Britain South", "local": "Heathrow, London"}]}


def save_data(d):
    with open(LOOKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)


def safe_txt(t):
    for k, v in (("£", "GBP "), ("₱", "PHP "), ("€", "EUR "), ("¥", "JPY "), ("zł", "PLN ")):
        t = str(t).replace(k, v)
    return t.encode("latin-1", "replace").decode("latin-1")


def build_pdf(first, last, dist, loc, dt, wk, curr, amt, unit, trips, tot_d, tr, au, ch, de, sig_file=None):
    pdf = FPDF("P", "mm", "A4")
    pdf.add_page()
    pdf.set_auto_page_break(False)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_xy(15, 13); pdf.cell(45, 5, "Finance Form")
    pdf.set_xy(15, 18); pdf.cell(45, 5, "F-10-A-1")
    pdf.set_font("Helvetica", "B", 10.5); pdf.set_xy(60, 13); pdf.cell(90, 5, "Iglesia Ni Cristo", align="C")
    pdf.set_font("Helvetica", "", 9.5); pdf.set_xy(60, 18); pdf.cell(90, 5, "(Church Of Christ)", align="C")
    pdf.set_xy(150, 13); pdf.cell(45, 5, "Transportation", align="R")
    pdf.set_xy(150, 18); pdf.cell(45, 5, "Expenses", align="R")

    pdf.set_xy(15, 33); pdf.cell(20, 5, "First Name"); pdf.set_font("Helvetica", "B", 9); pdf.cell(40, 5, safe_txt(f" {first}"), border="B")
    pdf.set_font("Helvetica", "", 9); pdf.set_xy(83, 33); pdf.cell(14, 5, "District"); pdf.set_font("Helvetica", "B", 9); pdf.cell(43, 5, safe_txt(f" {dist}"), border="B")
    pdf.set_font("Helvetica", "", 9); pdf.set_xy(148, 33); pdf.cell(10, 5, "Date"); pdf.set_font("Helvetica", "B", 9); pdf.cell(37, 5, dt.strftime("%d/%m/%Y"), border="B", align="C")

    pdf.set_font("Helvetica", "", 9); pdf.set_xy(15, 40); pdf.cell(20, 5, "Last Name"); pdf.set_font("Helvetica", "B", 9); pdf.cell(40, 5, safe_txt(f" {last}"), border="B")
    pdf.set_font("Helvetica", "", 9); pdf.set_xy(83, 40); pdf.cell(14, 5, "Local"); pdf.set_font("Helvetica", "B", 9); pdf.cell(43, 5, safe_txt(f" {loc}"), border="B")
    pdf.set_font("Helvetica", "", 9); pdf.set_xy(148, 40); pdf.cell(24, 5, "Week Number"); pdf.set_font("Helvetica", "B", 9); pdf.cell(23, 5, str(wk), border="B", align="C")

    pdf.set_font("Helvetica", "", 9); pdf.set_xy(15, 53)
    for w, h in ((28, "Travel Date"), (44, "From"), (44, "To"), (20, "Distance"), (44, "Purpose")):
        pdf.cell(w, 6, h, align="C")

    pdf.set_font("Helvetica", "", 8)
    for i in range(15):
        r = trips[i] if i < len(trips) else {}
        pdf.set_xy(15, 59 + i * 6.2)
        pdf.cell(28, 6.2, r.get("date", ""), border=1, align="C")
        pdf.cell(44, 6.2, safe_txt(f" {r.get('from', '')[:26]}"), border=1)
        pdf.cell(44, 6.2, safe_txt(f" {r.get('to', '')[:26]}"), border=1)
        pdf.cell(20, 6.2, f"{r.get('distance', 0):.2f}" if r.get("distance", 0) > 0 else "", border=1, align="C")
        pdf.cell(44, 6.2, safe_txt(f" {r.get('purpose', '')[:26]}"), border=1)

    y_tot = 155
    pdf.set_font("Helvetica", "", 9); pdf.set_xy(25, y_tot); pdf.cell(23, 5, "Total Amount")
    pdf.set_font("Helvetica", "B", 9); pdf.cell(35, 5, safe_txt(f"{curr}{amt:,.2f}"), border="B", align="C")
    pdf.set_font("Helvetica", "", 9); pdf.set_xy(105, y_tot); pdf.cell(24, 5, "Total Distance")
    pdf.set_font("Helvetica", "B", 9); pdf.cell(32, 5, f"{tot_d:.2f} {unit}", border="B", align="C")

    pdf.set_font("Helvetica", "", 9); pdf.set_xy(35, 168); pdf.cell(40, 5, "Certified by:")
    for y_s, n1, l1, n2, l2 in ((181, tr, "Local Treasurer", au, "Local Auditor"), (198, ch, "Committee Chairman", de, "Head Deacon")):
        pdf.set_font("Helvetica", "B", 9); pdf.set_xy(35, y_s - 5); pdf.cell(55, 5, safe_txt(n1), align="C"); pdf.set_xy(120, y_s - 5); pdf.cell(55, 5, safe_txt(n2), align="C")
        pdf.set_font("Helvetica", "", 9); pdf.set_xy(35, y_s); pdf.cell(55, 5, l1, border="T", align="C"); pdf.set_xy(120, y_s); pdf.cell(55, 5, l2, border="T", align="C")

    pdf.set_xy(20, 210); pdf.cell(12, 5, "Payee"); pdf.set_font("Helvetica", "B", 9); pdf.cell(75, 5, safe_txt(f" {last}, {first}"), border="B")
    if sig_file is not None:
        ext = os.path.splitext(sig_file.name)[1].lower()
        if ext in (".png", ".jpg", ".jpeg"):
            sig_path = f"_temp_sig{ext}"
            with open(sig_path, "wb") as f:
                f.write(sig_file.getbuffer())
            pdf.image(sig_path, x=120, y=200, w=42, h=13)
    pdf.set_xy(120, 214)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(45, 4, "Payee Signature", border="T", align="C")

    pdf.set_font("Helvetica", "", 8.2)
    inst = (
        "1. This form should be accomplished and be submitted no later than 1 week after reporting date.",
        "2. Complete the information needed.",
        "3. It is important to put the exact address (house number, street, postcode or zipcode).",
        "4. Upload receipt or needed attachment and include translation in English (if necessary).",
        "5. Printed copy should be signed for certification and should be filed in the local.",
        "6. Payee should sign the form before submission.",
    )
    for idx, line in enumerate(inst):
        pdf.set_xy(18, 221 + idx * 4.5); pdf.cell(180, 4.5, line)

    pdf.set_text_color(180, 40, 40); pdf.set_font("Helvetica", "", 6.8)
    pdf.set_xy(15, 276); pdf.cell(180, 3.5, "This form is the copyrighted property of the Iglesia Ni Cristo (Church of Christ). It is intended strictly for official church administration", align="C")
    pdf.set_xy(15, 279.5); pdf.cell(180, 3.5, "purposes. Any unauthorized copying, sharing, or alteration of this form is prohibited.", align="C")
    pdf.set_text_color(0, 0, 0); pdf.set_xy(170, 279.5); pdf.cell(25, 3.5, "FinDep2026", align="R")
    return bytes(pdf.output())


st.markdown(
    """
    <style>
    div[data-testid="stHorizontalBlock"] div[data-testid="stDateInput"] svg {
        display: none !important;
    }
    div[data-testid="stHorizontalBlock"] div[data-testid="stDateInput"] input {
        padding-right: 8px !important;
        text-align: center !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "num_rows" not in st.session_state:
    st.session_state["num_rows"] = 1

data = load_data()
directory = data.get("directory", {})
employees = data.get("employees", [])
districts = tuple(sorted(directory.keys()))

with st.expander("Admin: Edit Lookup Lists (Employees, Districts, Locals)"):
    t1, t2, t3 = st.tabs(("Add Employee", "Add Local/GWS", "Add District"))
    with t1:
        c1, c2, c3 = st.columns((1.5, 1.5, 1.5))
        nf = c1.text_input("First Name", key="nf")
        nl = c2.text_input("Last Name", key="nl")
        nd = c3.selectbox("District", districts, key="nd")
        nloc = st.selectbox("Local", tuple(sorted(directory.get(nd, ()))), key="nloc")
        if st.button("Save Employee") and nf and nl:
            employees.append({"first_name": nf.strip(), "last_name": nl.strip(), "district": nd, "local": nloc})
            save_data(data); st.rerun()
    with t2:
        td = st.selectbox("District", districts, key="td")
        new_l = st.text_input("New Local/GWS Name")
        if st.button("Save Local") and new_l.strip():
            directory.setdefault(td, []).append(new_l.strip())
            directory[td] = sorted(set(directory[td]))
            save_data(data); st.rerun()
    with t3:
        new_d = st.text_input("New District Name")
        if st.button("Save District") and new_d.strip():
            directory.setdefault(new_d.strip(), ["Main Locale"])
            save_data(data); st.rerun()

h1, h2, h3 = st.columns((1.5, 4, 1.5))
h1.markdown("**Finance Form**<br>**F-10-A-1**", unsafe_allow_html=True)
h2.markdown("<h4 style='text-align:center;margin:0;'>Iglesia Ni Cristo</h4><p style='text-align:center;margin:0;'>(Church Of Christ)</p>", unsafe_allow_html=True)
h3.markdown("<p style='text-align:right;'><b>Transportation<br>Expenses</b></p>", unsafe_allow_html=True)
st.divider()

emp_opts = ("-- Select Employee (or enter manually) --",) + tuple(f"{e.get('last_name')}, {e.get('first_name')}" for e in employees)
sel_emp = st.selectbox("Employee Lookup", emp_opts)
d_fn, d_ln, d_di, d_lo = "", "", districts.index("Britain South") if "Britain South" in districts else 0, None
if sel_emp != "-- Select Employee (or enter manually) --":
    eo = employees[emp_opts.index(sel_emp) - 1]
    d_fn, d_ln, d_lo = eo.get("first_name", ""), eo.get("last_name", ""), eo.get("local")
    if eo.get("district") in districts:
        d_di = districts.index(eo.get("district"))

r1a, r1b, r1c = st.columns((2.5, 2.0, 2.0))
first_n = r1a.text_input("First Name", value=d_fn)
dist_n = r1b.selectbox("District", districts, index=d_di)
rep_dt = r1c.date_input("Date", value=datetime.date.today(), format="DD/MM/YYYY")

locs = tuple(sorted(directory.get(dist_n, ("Other",))))
r2a, r2b, r2c = st.columns((2.5, 2.0, 2.0))
last_n = r2a.text_input("Last Name", value=d_ln)
loc_n = r2b.selectbox("Local", locs, index=locs.index(d_lo) if d_lo in locs else 0)
wk_no = r2c.number_input("Week Number", 1, 53, value=int(rep_dt.isocalendar().week), step=1)

unit_c = st.radio("Distance Unit:", ("Miles", "Km"), horizontal=True)
st.divider()

cols_hdr = st.columns((0.4, 1.5, 3.1, 3.1, 1.4, 2.5))
for col, lbl in zip(cols_hdr, ("#", "Travel Date", "From", "To", f"Distance ({unit_c})", "Purpose")):
    col.markdown(f"**{lbl}**")

trips, tot_dist = [], 0.0
for i in range(1, st.session_state["num_rows"] + 1):
    c0, c1, c2, c3, c4, c5 = st.columns((0.4, 1.5, 3.1, 3.1, 1.4, 2.5))
    c0.write(f"**{i}**")
    tdt = c1.date_input("Date", value=rep_dt, format="DD/MM/YYYY", key=f"d_{i}", label_visibility="collapsed")
    tfr = c2.text_input("From", key=f"f_{i}", label_visibility="collapsed")
    tto = c3.text_input("To", key=f"t_{i}", label_visibility="collapsed")
    tds = c4.number_input("Dist", min_value=0.0, format="%.2f", key=f"m_{i}", label_visibility="collapsed")
    tpu = c5.text_input("Purpose", key=f"p_{i}", label_visibility="collapsed")
    tot_dist += tds
    has = bool(tfr or tto or tds > 0 or tpu)
    trips.append({"date": tdt.strftime("%d/%m/%Y") if has else "", "from": tfr, "to": tto, "distance": tds, "purpose": tpu})

btn_add, btn_rem, _ = st.columns((1.5, 1.8, 8.7))
with btn_add:
    if st.session_state["num_rows"] < 15:
        if st.button("+ Add Trip Row"):
            st.session_state["num_rows"] += 1
            st.rerun()
with btn_rem:
    if st.session_state["num_rows"] > 1:
        if st.button("- Remove Last Row"):
            st.session_state["num_rows"] -= 1
            st.rerun()

st.divider()
tc1, tc2, tc3 = st.columns((1.0, 2.0, 3.0))
curr_s = tc1.selectbox("Currency", ("£", "€", "CHF", "kr", "zł", "₱", "$"))
tot_amt = tc2.number_input(f"Total Amount ({curr_s})", min_value=0.0, format="%.2f")
tc3.markdown(f"### Total Distance: `{tot_dist:.2f} {unit_c}`")
st.divider()

up_file = st.file_uploader("Upload Receipt / Attachment (include English translation if necessary)", type=("png", "jpg", "jpeg", "pdf"))
st.markdown("**Certified by:**")
s1, s2 = st.columns(2)
tr_n = s1.text_input("Local Treasurer")
ch_n = s1.text_input("Committee Chairman")
au_n = s2.text_input("Local Auditor")
de_n = s2.text_input("Head Deacon")

pay_col, sig_col = st.columns(2)
with pay_col:
    payee_str = f"{last_n}, {first_n}".strip() if (last_n or first_n) else ""
    st.text_input("Payee (Last Name, First Name)", value=payee_str, disabled=True)

with sig_col:
    sig_upload = st.file_uploader("Payee Signature (Upload PNG/JPG or leave blank to sign printed copy)", type=("png", "jpg", "jpeg"), key="payee_sig_upload")

st.info("1. This form should be accomplished and be submitted no later than 1 week after reporting date.\n2. Complete the information needed.\n3. It is important to put the exact address (house number, street, postcode or zipcode).\n4. Upload receipt or needed attachment and include translation in English (if necessary).\n5. Printed copy should be signed for certification and should be filed in the local.\n6. Payee should sign the form before submission.")

def save_to_private_sheet(row_data):
    if "private_sheet_url" not in st.secrets:
        return False
    gc = gspread.service_account_from_dict(st.secrets["gcp_service_account"])
    sh = gc.open_by_url(st.secrets["private_sheet_url"])
    ws = sh.sheet1
    if not ws.get_all_values():
        ws.append_row([
            "Submitted At", "First Name", "Last Name", "District", "Local",
            "Report Date", "Week Number", "Unit", "Total Distance",
            "Currency", "Total Amount", "Trip Details", "Treasurer",
            "Auditor", "Committee Chairman", "Head Deacon"
        ])
    ws.append_row(row_data)
    return True


if st.button("Submit & Generate Official Form F-10-A-1 PDF", type="primary"):
    if not first_n or not last_n:
        st.error("Please enter First Name and Last Name.")
    else:
        pdf_out = build_pdf(first_n, last_n, dist_n, loc_n, rep_dt, wk_no, curr_s, tot_amt, unit_c, trips, tot_dist, tr_n, au_n, ch_n, de_n, sig_upload)
        st.session_state["last_pdf"] = pdf_out
        st.session_state["last_pdf_name"] = f"Form_F-10-A-1_{last_n}_{first_n}.pdf".replace(" ", "_")

        trip_summary = " | ".join(
            f"{t['date']}: {t['from']} -> {t['to']} ({t['distance']} {unit_c}, {t['purpose']})"
            for t in trips if any((t["from"], t["to"], t["distance"], t["purpose"]))
        )
        try:
            save_to_private_sheet([
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                first_n, last_n, dist_n, loc_n,
                rep_dt.strftime("%d/%m/%Y"), int(wk_no), unit_c, round(tot_dist, 2),
                curr_s, round(tot_amt, 2), trip_summary, tr_n, au_n, ch_n, de_n
            ])
        except Exception as e:
            st.warning(f"PDF generated, but cloud save skipped: {e}")

if "last_pdf" in st.session_state:
    st.success("Report submitted and saved! Download your PDF copy below, then click 'Clear / Start New Form'.")
    dl_col, clr_col = st.columns((2, 2))
    with dl_col:
        st.download_button(
            "Download Finance Form F-10-A-1 (PDF)",
            data=st.session_state["last_pdf"],
            file_name=st.session_state["last_pdf_name"],
            mime="application/pdf",
        )
    with clr_col:
        if st.button("Clear / Start New Form"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()
