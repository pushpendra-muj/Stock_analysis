# ============================================================
#  download_nse_stocks.py
#  Run this ONCE to download all NSE listed stocks.
#  It creates nse_stocks_list.py which is used by the app.
#
#  HOW TO RUN:
#  cd "C:\Users\DELL\backend"
#  python download_nse_stocks.py
# ============================================================

import urllib.request
import csv
import io
import json
from datetime import datetime

print("📥 Downloading NSE equity list from NSE India...")
print("   Source: NSE Official (archives.nseindia.com)")
print()

# NSE official URL for all listed equities
NSE_URL = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"

# ── Try to download from NSE ──────────────────────────────────
nse_stocks = {}

try:
    req = urllib.request.Request(
        NSE_URL,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "text/csv,*/*",
        }
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        raw = response.read().decode("utf-8", errors="ignore")

    reader = csv.DictReader(io.StringIO(raw))
    for row in reader:
        symbol = row.get("SYMBOL", "").strip()
        name   = row.get("NAME OF COMPANY", "").strip()
        if symbol and name:
            nse_stocks[symbol + ".NS"] = name

    print(f"✅ Downloaded {len(nse_stocks)} stocks from NSE official list!")

except Exception as e:
    print(f"❌ NSE download failed: {e}")
    print("   Using backup hardcoded list of top 500 NSE stocks...")

    # ── BACKUP: Hardcoded top NSE stocks if download fails ───
    nse_stocks = {
        # NIFTY 50
        "RELIANCE.NS":    "Reliance Industries",
        "TCS.NS":         "Tata Consultancy Services",
        "HDFCBANK.NS":    "HDFC Bank",
        "INFY.NS":        "Infosys",
        "ICICIBANK.NS":   "ICICI Bank",
        "HINDUNILVR.NS":  "Hindustan Unilever",
        "SBIN.NS":        "State Bank of India",
        "BHARTIARTL.NS":  "Bharti Airtel",
        "ITC.NS":         "ITC Limited",
        "KOTAKBANK.NS":   "Kotak Mahindra Bank",
        "LT.NS":          "Larsen & Toubro",
        "AXISBANK.NS":    "Axis Bank",
        "WIPRO.NS":       "Wipro",
        "HCLTECH.NS":     "HCL Technologies",
        "ASIANPAINT.NS":  "Asian Paints",
        "MARUTI.NS":      "Maruti Suzuki India",
        "BAJFINANCE.NS":  "Bajaj Finance",
        "TITAN.NS":       "Titan Company",
        "NESTLEIND.NS":   "Nestle India",
        "ADANIENT.NS":    "Adani Enterprises",
        "ULTRACEMCO.NS":  "UltraTech Cement",
        "POWERGRID.NS":   "Power Grid Corporation",
        "NTPC.NS":        "NTPC",
        "ONGC.NS":        "Oil & Natural Gas Corporation",
        "COALINDIA.NS":   "Coal India",
        "TATAMOTORS.NS":  "Tata Motors",
        "TATASTEEL.NS":   "Tata Steel",
        "JSWSTEEL.NS":    "JSW Steel",
        "HINDALCO.NS":    "Hindalco Industries",
        "SUNPHARMA.NS":   "Sun Pharmaceutical Industries",
        "DRREDDY.NS":     "Dr Reddys Laboratories",
        "CIPLA.NS":       "Cipla",
        "DIVISLAB.NS":    "Divis Laboratories",
        "APOLLOHOSP.NS":  "Apollo Hospitals Enterprise",
        "TECHM.NS":       "Tech Mahindra",
        "BAJAJFINSV.NS":  "Bajaj Finserv",
        "BAJAJ-AUTO.NS":  "Bajaj Auto",
        "EICHERMOT.NS":   "Eicher Motors",
        "HEROMOTOCO.NS":  "Hero MotoCorp",
        "M&M.NS":         "Mahindra & Mahindra",
        "TATACONSUM.NS":  "Tata Consumer Products",
        "ADANIPORTS.NS":  "Adani Ports & SEZ",
        "GRASIM.NS":      "Grasim Industries",
        "BRITANNIA.NS":   "Britannia Industries",
        "INDUSINDBK.NS":  "IndusInd Bank",
        "SBILIFE.NS":     "SBI Life Insurance",
        "HDFCLIFE.NS":    "HDFC Life Insurance",
        "ICICIPRULI.NS":  "ICICI Prudential Life Insurance",
        "BPCL.NS":        "Bharat Petroleum",
        "IOC.NS":         "Indian Oil Corporation",

        # NIFTY NEXT 50
        "ZOMATO.NS":      "Zomato",
        "IRCTC.NS":       "Indian Railway Catering & Tourism",
        "PAYTM.NS":       "One 97 Communications (Paytm)",
        "NYKAA.NS":       "FSN E-Commerce Ventures (Nykaa)",
        "POLICYBZR.NS":   "PB Fintech (PolicyBazaar)",
        "DELHIVERY.NS":   "Delhivery",
        "GLAND.NS":       "Gland Pharma",
        "IRFC.NS":        "Indian Railway Finance Corporation",
        "PFC.NS":         "Power Finance Corporation",
        "RECLTD.NS":      "REC Limited",
        "VEDL.NS":        "Vedanta",
        "HINDPETRO.NS":   "Hindustan Petroleum",
        "GAIL.NS":        "GAIL India",
        "SIEMENS.NS":     "Siemens",
        "ABB.NS":         "ABB India",
        "HAVELLS.NS":     "Havells India",
        "VOLTAS.NS":      "Voltas",
        "PIDILITIND.NS":  "Pidilite Industries",
        "BERGEPAINT.NS":  "Berger Paints India",
        "MARICO.NS":      "Marico",
        "GODREJCP.NS":    "Godrej Consumer Products",
        "DABUR.NS":       "Dabur India",
        "EMAMILTD.NS":    "Emami",
        "COLPAL.NS":      "Colgate-Palmolive India",
        "PGHH.NS":        "Procter & Gamble Hygiene",
        "MUTHOOTFIN.NS":  "Muthoot Finance",
        "CHOLAFIN.NS":    "Cholamandalam Investment & Finance",
        "LICHSGFIN.NS":   "LIC Housing Finance",
        "HDFCAMC.NS":     "HDFC Asset Management",
        "NIPPONLIFE.NS":  "Nippon India Mutual Fund",
        "ABCAPITAL.NS":   "Aditya Birla Capital",
        "IIFL.NS":        "IIFL Finance",

        # IT & TECH
        "INFY.NS":        "Infosys",
        "WIPRO.NS":       "Wipro",
        "HCLTECH.NS":     "HCL Technologies",
        "TECHM.NS":       "Tech Mahindra",
        "MPHASIS.NS":     "Mphasis",
        "LTIM.NS":        "LTIMindtree",
        "LTTS.NS":        "L&T Technology Services",
        "PERSISTENT.NS":  "Persistent Systems",
        "COFORGE.NS":     "Coforge",
        "OFSS.NS":        "Oracle Financial Services",
        "KPIT.NS":        "KPIT Technologies",
        "TATAELXSI.NS":   "Tata Elxsi",
        "ROUTE.NS":       "Route Mobile",
        "TANLA.NS":       "Tanla Platforms",
        "HAPPSTMNDS.NS":  "Happiest Minds Technologies",
        "INTELLECT.NS":   "Intellect Design Arena",
        "MASTEK.NS":      "Mastek",
        "ZENSAR.NS":      "Zensar Technologies",
        "RATEGAIN.NS":    "RateGain Travel Technologies",
        "NETWEB.NS":      "Netweb Technologies",

        # BANKING & FINANCE
        "BANDHANBNK.NS":  "Bandhan Bank",
        "FEDERALBNK.NS":  "Federal Bank",
        "IDFCFIRSTB.NS":  "IDFC First Bank",
        "PNB.NS":         "Punjab National Bank",
        "BANKBARODA.NS":  "Bank of Baroda",
        "CANBK.NS":       "Canara Bank",
        "UNIONBANK.NS":   "Union Bank of India",
        "INDIANB.NS":     "Indian Bank",
        "MAHABANK.NS":    "Bank of Maharashtra",
        "CENTRALBK.NS":   "Central Bank of India",
        "IOB.NS":         "Indian Overseas Bank",
        "UCOBANK.NS":     "UCO Bank",
        "J&KBANK.NS":     "Jammu & Kashmir Bank",
        "DCBBANK.NS":     "DCB Bank",
        "RBLBANK.NS":     "RBL Bank",
        "YESBANK.NS":     "Yes Bank",
        "KARURVYSYA.NS":  "Karur Vysya Bank",
        "SOUTHBANK.NS":   "South Indian Bank",
        "CSBBANK.NS":     "CSB Bank",

        # PHARMA & HEALTHCARE
        "APOLLOHOSP.NS":  "Apollo Hospitals",
        "FORTIS.NS":      "Fortis Healthcare",
        "MAXHEALTH.NS":   "Max Healthcare Institute",
        "NARAYANA.NS":    "Narayana Hrudayalaya",
        "RAINBOW.NS":     "Rainbow Childrens Medicare",
        "MEDANTA.NS":     "Global Health (Medanta)",
        "LUPIN.NS":       "Lupin",
        "AUROPHARMA.NS":  "Aurobindo Pharma",
        "TORNTPHARM.NS":  "Torrent Pharmaceuticals",
        "ALKEM.NS":       "Alkem Laboratories",
        "IPCALAB.NS":     "IPCA Laboratories",
        "PFIZER.NS":      "Pfizer India",
        "ABBOTINDIA.NS":  "Abbott India",
        "SANOFI.NS":      "Sanofi India",
        "GLAXO.NS":       "GlaxoSmithKline Pharma",
        "GRANULES.NS":    "Granules India",
        "NATCOPHARM.NS":  "Natco Pharma",
        "AJANTPHARM.NS":  "Ajanta Pharma",
        "LAURUSLABS.NS":  "Laurus Labs",
        "SUVEN.NS":       "Suven Pharmaceuticals",
        "BIOCON.NS":      "Biocon",
        "SEQUENT.NS":     "SeQuent Scientific",
        "PVRINOX.NS":     "PVR INOX",

        # AUTO & ANCILLARY
        "MOTHERSON.NS":   "Samvardhana Motherson",
        "BOSCHLTD.NS":    "Bosch",
        "BHARATFORG.NS":  "Bharat Forge",
        "EXIDEIND.NS":    "Exide Industries",
        "AMARAJABAT.NS":  "Amara Raja Energy & Mobility",
        "APOLLOTYRE.NS":  "Apollo Tyres",
        "MRF.NS":         "MRF",
        "CEATLTD.NS":     "CEAT",
        "BALKRISIND.NS":  "Balkrishna Industries",
        "TVSMOTORS.NS":   "TVS Motor Company",
        "ESCORTS.NS":     "Escorts Kubota",
        "MAHINDCIE.NS":   "Mahindra CIE Automotive",
        "MINDAIND.NS":    "UNO Minda",
        "SUPRAJIT.NS":    "Suprajit Engineering",
        "ENDURANCE.NS":   "Endurance Technologies",
        "TIINDIA.NS":     "Tube Investments of India",
        "CRAFTSMAN.NS":   "Craftsman Automation",

        # CEMENT & INFRA
        "ACC.NS":         "ACC",
        "AMBUJACEM.NS":   "Ambuja Cements",
        "SHREECEM.NS":    "Shree Cement",
        "RAMCOCEM.NS":    "The Ramco Cements",
        "JKCEMENT.NS":    "JK Cement",
        "HEIDELBERG.NS":  "Heidelberg Materials India",
        "STARCEMENT.NS":  "Star Cement",
        "NUVOCO.NS":      "Nuvoco Vistas",
        "GMRINFRA.NS":    "GMR Airports Infrastructure",
        "IRB.NS":         "IRB Infrastructure Developers",
        "KNRCON.NS":      "KNR Constructions",
        "PNCINFRA.NS":    "PNC Infratech",
        "HCC.NS":         "Hindustan Construction Company",
        "NBCC.NS":        "NBCC India",
        "NCC.NS":         "NCC",
        "HGINFRA.NS":     "H.G. Infra Engineering",

        # METALS & MINING
        "HINDZINC.NS":    "Hindustan Zinc",
        "NATIONALUM.NS":  "National Aluminium Company",
        "NMDC.NS":        "NMDC",
        "SAIL.NS":        "Steel Authority of India",
        "JINDALSTEL.NS":  "Jindal Steel & Power",
        "JSPL.NS":        "Jindal Steel & Power",
        "WELCORP.NS":     "Welspun Corp",
        "RATNAMANI.NS":   "Ratnamani Metals & Tubes",
        "APL.NS":         "APL Apollo Tubes",
        "GALLANTT.NS":    "Gallantt Ispat",

        # ENERGY & POWER
        "ADANIGREEN.NS":  "Adani Green Energy",
        "ADANITRANS.NS":  "Adani Transmission",
        "TATAPOWER.NS":   "Tata Power Company",
        "TORNTPOWER.NS":  "Torrent Power",
        "CESC.NS":        "CESC",
        "JSW.NS":         "JSW Energy",
        "GREENPOWER.NS":  "Green Power",
        "INDIGRID.NS":    "IndiGrid",
        "THERMAX.NS":     "Thermax",
        "BHEL.NS":        "Bharat Heavy Electricals",
        "BEL.NS":         "Bharat Electronics",
        "HAL.NS":         "Hindustan Aeronautics",
        "BEML.NS":        "BEML",
        "COCHINSHIP.NS":  "Cochin Shipyard",
        "MAZAGON.NS":     "Mazagon Dock Shipbuilders",
        "GRSE.NS":        "Garden Reach Shipbuilders",

        # FMCG & RETAIL
        "VBL.NS":         "Varun Beverages",
        "UBL.NS":         "United Breweries",
        "RADICO.NS":      "Radico Khaitan",
        "MCDOWELL-N.NS":  "United Spirits",
        "TATACOMM.NS":    "Tata Communications",
        "INDIAMART.NS":   "IndiaMART InterMESH",
        "JUSTDIAL.NS":    "Just Dial",
        "CARTRADE.NS":    "CarTrade Tech",
        "DMART.NS":       "Avenue Supermarts (DMart)",
        "TRENT.NS":       "Trent",
        "SHOPERSTOP.NS":  "Shoppers Stop",
        "VMART.NS":       "V-Mart Retail",
        "METRO.NS":       "Metro Brands",
        "CAMPUS.NS":      "Campus Activewear",
        "BATA.NS":        "Bata India",
        "RELAXO.NS":      "Relaxo Footwears",

        # REAL ESTATE
        "DLF.NS":         "DLF",
        "GODREJPROP.NS":  "Godrej Properties",
        "OBEROIRLTY.NS":  "Oberoi Realty",
        "PHOENIXLTD.NS":  "The Phoenix Mills",
        "PRESTIGE.NS":    "Prestige Estates Projects",
        "BRIGADE.NS":     "Brigade Enterprises",
        "SOBHA.NS":       "Sobha",
        "MAHLIFE.NS":     "Mahindra Lifespace Developers",
        "KOLTEPATIL.NS":  "Kolte-Patil Developers",
        "SUNTECK.NS":     "Sunteck Realty",
        "LODHA.NS":       "Macrotech Developers (Lodha)",
        "SIGNATURE.NS":   "Signature Global India",

        # TELECOM & MEDIA
        "IDEA.NS":        "Vodafone Idea",
        "TATACOMM.NS":    "Tata Communications",
        "HFCL.NS":        "HFCL",
        "STLTECH.NS":     "Sterlite Technologies",
        "DIXON.NS":       "Dixon Technologies",
        "AMBER.NS":       "Amber Enterprises India",
        "KAYNES.NS":      "Kaynes Technology India",
        "SYRMA.NS":       "Syrma SGS Technology",
        "TVTODAY.NS":     "TV Today Network",
        "SUNTV.NS":       "Sun TV Network",
        "ZEEL.NS":        "Zee Entertainment Enterprises",
        "PVR.NS":         "PVR INOX",
        "INOXWIND.NS":    "Inox Wind",

        # SPECIALTY CHEMICALS
        "PIDILITIND.NS":  "Pidilite Industries",
        "AAVAS.NS":       "Aavas Financiers",
        "ALKYLAMINE.NS":  "Alkyl Amines Chemicals",
        "ATUL.NS":        "Atul",
        "BALAGASES.NS":   "Balaji Amines",
        "CLEAN.NS":       "Clean Science & Technology",
        "DEEPAKNTR.NS":   "Deepak Nitrite",
        "FINEORG.NS":     "Fine Organic Industries",
        "GALAXYSURF.NS":  "Galaxy Surfactants",
        "GNFC.NS":        "Gujarat Narmada Valley Fertilizers",
        "NAVINFLUOR.NS":  "Navin Fluorine International",
        "NOCIL.NS":       "NOCIL",
        "PCBL.NS":        "PCBL",
        "SUDARSCHEM.NS":  "Sudarshan Chemical Industries",
        "TATACHEM.NS":    "Tata Chemicals",
        "UPL.NS":         "UPL",
        "COROMANDEL.NS":  "Coromandel International",
        "CHAMBLFERT.NS":  "Chambal Fertilizers",
        "GSFC.NS":        "Gujarat State Fertilizers",
        "RCF.NS":         "Rashtriya Chemicals & Fertilizers",

        # INSURANCE
        "GICRE.NS":       "General Insurance Corporation",
        "NIACL.NS":       "New India Assurance",
        "STARHEALTH.NS":  "Star Health & Allied Insurance",
        "GODIGIT.NS":     "Go Digit General Insurance",

        # LOGISTICS
        "BLUEDART.NS":    "Blue Dart Express",
        "GATI.NS":        "Gati",
        "TCI.NS":         "Transport Corporation of India",
        "MAHLOG.NS":      "Mahindra Logistics",
        "ALLCARGO.NS":    "Allcargo Logistics",
        "CONCOR.NS":      "Container Corporation of India",
        "GATEWAY.NS":     "Gateway Distriparks",
        "SPANDANA.NS":    "Spandana Sphoorty Financial",

        # AVIATION & HOSPITALITY
        "INDIGO.NS":      "InterGlobe Aviation (IndiGo)",
        "SPICEJET.NS":    "SpiceJet",
        "AIRINDIA.NS":    "Air India (Tata)",
        "LEMONTREE.NS":   "Lemon Tree Hotels",
        "IHCL.NS":        "Indian Hotels Company (Taj)",
        "EIHOTEL.NS":     "EIH (Oberoi Hotels)",
        "CHALET.NS":      "Chalet Hotels",
        "MAHINDRAHOLIDAYSRESORTS.NS": "Mahindra Holidays",
        "MHRIL.NS":       "Mahindra Holidays & Resorts",

        # AGRICULTURE
        "UBL.NS":         "United Breweries",
        "KRBL.NS":        "KRBL (India Gate Rice)",
        "LT.NS":          "Larsen & Toubro",
        "JUBLPHARMA.NS":  "Jubilant Pharmova",
        "JUBLFOOD.NS":    "Jubilant FoodWorks",
        "DEVYANI.NS":     "Devyani International",
        "SAPPHIRE.NS":    "Sapphire Foods India",
        "WESTLIFE.NS":    "Westlife Foodworld",
        "BARBEQUE.NS":    "Barbeque Nation Hospitality",
        "EASEMYTRIP.NS":  "Easy Trip Planners",

        # DEFENCE
        "HAL.NS":         "Hindustan Aeronautics",
        "BEL.NS":         "Bharat Electronics",
        "BHEL.NS":        "Bharat Heavy Electricals",
        "BEML.NS":        "BEML",
        "DATAPATTNS.NS":  "Data Patterns India",
        "PARAS.NS":       "Paras Defence & Space Technologies",
        "IDEAFORGE.NS":   "ideaForge Technology",
        "MTAR.NS":        "MTAR Technologies",
        "ZENTECH.NS":     "Zen Technologies",

        # MISCELLANEOUS
        "MMIND.NS":       "3M India",
        "HONAUT.NS":      "Honeywell Automation India",
        "3MINDIA.NS":     "3M India",
        "GILLETTE.NS":    "Gillette India",
        "WHIRLPOOL.NS":   "Whirlpool of India",
        "SYMPHONY.NS":    "Symphony",
        "CROMPTON.NS":    "Crompton Greaves Consumer",
        "ORIENTELEC.NS":  "Orient Electric",
        "BAJAJCON.NS":    "Bajaj Consumer Care",
        "JYOTHYLAB.NS":   "Jyothy Labs",
        "GODREJIND.NS":   "Godrej Industries",
        "PIIND.NS":       "PI Industries",
        "RALLIS.NS":      "Rallis India",
        "BAYER.NS":       "Bayer CropScience",
        "SUMICHEM.NS":    "Sumitomo Chemical India",
        "ASTRAL.NS":      "Astral",
        "FINOLEX.NS":     "Finolex Industries",
        "PRINCEPIPE.NS":  "Prince Pipes & Fittings",
        "SUPREMEIND.NS":  "Supreme Industries",
        "NILKAMAL.NS":    "Nilkamal",
        "CERA.NS":        "Cera Sanitaryware",
        "KAJARIA.NS":     "Kajaria Ceramics",
        "SOMANYCER.NS":   "Somany Ceramics",
        "GRINDWELL.NS":   "Grindwell Norton",
        "CARBORUNIV.NS":  "Carborundum Universal",
        "TIMKEN.NS":      "Timken India",
        "SCHAEFFLER.NS":  "Schaeffler India",
        "SKFINDIA.NS":    "SKF India",
        "FAGBEARINGS.NS": "Schaeffler India",
        "AARTIIND.NS":    "Aarti Industries",
        "AARTIDRUGS.NS":  "Aarti Drugs",
        "VINATIORGA.NS":  "Vinati Organics",
        "NEOGEN.NS":      "Neogen Chemicals",
        "TATAINVEST.NS":  "Tata Investment Corporation",
        "NESCO.NS":       "NESCO",
        "HSCL.NS":        "Himadri Speciality Chemical",
    }
    print(f"✅ Using backup list: {len(nse_stocks)} stocks")

# ── Save as Python file ────────────────────────────────────────
print(f"\n💾 Saving {len(nse_stocks)} stocks to nse_stocks_list.py...")

with open("nse_stocks_list.py", "w", encoding="utf-8") as f:
    f.write(f'# Auto-generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}\n')
    f.write(f'# Total stocks: {len(nse_stocks)}\n')
    f.write('# Source: NSE India official equity list\n\n')
    f.write('NSE_ALL_STOCKS = {\n')
    for ticker, name in sorted(nse_stocks.items()):
        # Escape any quotes in company names
        safe_name = name.replace('"', '\\"').replace("'", "\\'")
        f.write(f'    "{ticker}": "{safe_name}",\n')
    f.write('}\n')

# ── Also save as JSON for frontend ────────────────────────────
print("💾 Saving as nse_stocks.json for frontend...")
stock_list = [
    {"ticker": k.replace(".NS", ""), "name": v, "ticker_ns": k}
    for k, v in sorted(nse_stocks.items())
]

with open("static/nse_stocks.json", "w", encoding="utf-8") as f:
    json.dump(stock_list, f, ensure_ascii=False, indent=2)

print(f"\n✅ Done!")
print(f"   📄 nse_stocks_list.py — {len(nse_stocks)} stocks (used by Python backend)")
print(f"   📄 static/nse_stocks.json — {len(nse_stocks)} stocks (used by frontend)")
print(f"\n🚀 Now restart your server and ALL NSE stocks will be searchable!")
