"""
Fixed COA template definitions.
Test names, units, descriptions, section headers, and standard limits
are kept here as fixed reference data so users only edit dynamic values.
"""

TEMPLATES = {
    "cooking_oil": {
        "id": "cooking_oil",
        "name": "Cooking Oil (PSQCA PS: 2858-2023 R)",
        "description": "4-column certificate matching the APAG Cooking Oil reference PDF.",
        "columns": [
            {"key": "sn", "label": "S.N", "width_pct": 7, "align": "center"},
            {"key": "test", "label": "TESTS", "width_pct": 39, "align": "left"},
            {"key": "result", "label": "RESULTS", "width_pct": 28, "align": "center"},
            {"key": "limit", "label": "PSQCA LIMITS", "width_pct": 26, "align": "center"},
        ],
        "defaults": {
            "companyName": "Agro Processors & Atmospheric Gases Ltd.",
            "companyCertLine": "ISO 9001, 14001 & FSSC 22000 V6 Certified Company",
            "title": "CERTIFICATE OF ANALYSIS",
            "productName": "Cooking Oil",
            "brandName": "Suprem'O",
            "subtitleSuffix": "Brand",
            "signatoryName": "Muhammad Umer",
            "signatoryTitle": "Sr. Manager Quality Assurance",
            "office1Title": "Registered Office & Factory:",
            "office1Line1": "F-392, S.I.T.E, Karachi-75700, Pakistan",
            "office1Phone": "(92-21) 32575791, 32582855 & 32581307",
            "office1Fax": "(92-21) 32562487, 32560241",
            "office1Email": "info@apag.com.pk",
            "office2Title": "Sales & Marketing Office:",
            "office2Line1": "2nd Floor, C.G. House, 7-C, 21st Commercial Street,",
            "office2Line2": "Phase-II Ext., D.H.A., Karachi-75500 Pakistan.",
            "office2Phone": "(92-21) 35882182, 35882138, 35889046",
            "office2Fax": "(92-21) 35803716",
            "website": "www.apag.com.pk",
        },
        "sections": [
            {
                "code": "A",
                "title": "Physical Analysis",
                "limitHeader": "PS: 2858-2023 R",
                "rows": [
                    {"key": "origin", "sn": "1", "label": "Origin", "limit": "", "type": "text", "fixedValue": "APAG Ltd.", "placeholder": "APAG Ltd."},
                    {"key": "content_marked", "sn": "2", "label": "Content Marked", "limit": "", "type": "text", "fixedValue": "PS: 2858-2023 R", "placeholder": "PS: 2858-2023 R"},
                    {"key": "pack_size", "sn": "3", "label": "Pack Size / Type", "limit": "", "type": "text", "placeholder": "e.g. 16.0 L Tin"},
                    {"key": "physical_appearance", "sn": "4", "label": "Physical Appearance", "limit": "Clear", "type": "text", "defaultValue": "Clear, Shiny", "placeholder": "e.g. Clear, Shiny"},
                    {"key": "odour_taste", "sn": "5", "label": "Odour & Taste", "limit": "Pleasant", "type": "text", "defaultValue": "Bland", "placeholder": "e.g. Bland"},
                    {"key": "moisture_volatile", "sn": "6", "label": "Moisture & Volatile matters %", "limit": "0.15 Max", "type": "number", "max": 0.15, "defaultValue": "0.01", "placeholder": "e.g. 0.01"},
                    {"key": "colour_lovibond", "sn": "7", "label": "Colour 5.25 \u201cCell (Lovibond)", "limit": "Red 5.0, Yellow 50 Max", "type": "text", "placeholder": "e.g. Red 1.6 + 10 Yellow"},
                    {"key": "cloud_point", "sn": "8", "label": "Cloud Point", "limit": "+ 10 \u00b0C", "type": "text", "defaultValue": "0 \u00b0C", "placeholder": "e.g. 0 \u00b0C"},
                ],
            },
            {
                "code": "B",
                "title": "Chemical Analysis",
                "limitHeader": "",
                "rows": [
                    {"key": "ffa", "sn": "1", "label": "F.F.A% (as Oleic acid)", "limit": "0.20 Max", "type": "number", "max": 0.20, "placeholder": "e.g. 0.08"},
                    {"key": "pv", "sn": "2", "label": "P.V (meq.O\u2082/kg)", "limit": "10 Max", "type": "number", "max": 10.0, "placeholder": "e.g. 0.6"},
                    {"key": "rancidity", "sn": "3", "label": "Rancidity 1\u201d Cell", "limit": "3.0 R Max", "type": "text", "defaultValue": "Negative", "placeholder": "e.g. Negative"},
                    {"key": "vitamin_a", "sn": "4", "label": "Vitamin A (IU/Kg)", "limit": "33000 \u2013 45000", "type": "number", "min": 33000.0, "max": 45000.0, "defaultValue": "37000", "placeholder": "e.g. 37000"},
                    {"key": "iodine_value", "sn": "5", "label": "Iodine Value (wij\u2019s)", "limit": "80 Min", "type": "number", "min": 80.0, "defaultValue": "129.1", "placeholder": "e.g. 129.1"},
                    {"key": "soap_content", "sn": "6", "label": "Soap Content (ppm)", "limit": "50 Max", "type": "text", "defaultValue": "NIL", "placeholder": "e.g. NIL"},
                    {"key": "unsaponifiable_matter", "sn": "7", "label": "Unsaponifiable matter %", "limit": "1.5 Max", "type": "number", "max": 1.5, "defaultValue": "0.64", "placeholder": "e.g. 0.64"},
                ],
            },
        ],
    },
    "butter_chips": {
        "id": "butter_chips",
        "name": "Butter Chips (AOCS Methods)",
        "description": "3-column certificate matching the legacy COA.pdf in the project folder.",
        "columns": [
            {"key": "test", "label": "TEST PARAMETERS", "width_pct": 42, "align": "left"},
            {"key": "result", "label": "RESULTS", "width_pct": 28, "align": "center"},
            {"key": "limit", "label": "METHOD REFERENCE", "width_pct": 30, "align": "center"},
        ],
        "defaults": {
            "companyName": "Agro Processors & Atmospheric Gases Ltd.",
            "companyCertLine": "ISO 9001, 14001 & FSSC 22000 V6 Certified Company",
            "title": "CERTIFICATE OF ANALYSIS",
            "productName": "Butter Chips",
            "brandName": "",
            "subtitleSuffix": "",
            "signatoryName": "Muhammad Umer",
            "signatoryTitle": "Sr. Manager Quality Assurance",
            "office1Title": "Registered Office & Factory:",
            "office1Line1": "F-392, S.I.T.E, Karachi-75700, Pakistan",
            "office1Phone": "(92-21) 32575791, 32582855 & 32581307",
            "office1Fax": "(92-21) 32562487, 32560241",
            "office1Email": "info@apag.com.pk",
            "office2Title": "Sales & Marketing Office:",
            "office2Line1": "2nd Floor, C.G. House, 7-C, 21st Commercial Street,",
            "office2Line2": "Phase-II Ext., D.H.A., Karachi-75500 Pakistan.",
            "office2Phone": "(92-21) 35882182, 35882138, 35889046",
            "office2Fax": "(92-21) 35803716",
            "website": "www.apag.com.pk",
        },
        "sections": [
            {
                "code": "",
                "title": "Physical Analysis",
                "limitHeader": "---",
                "rows": [
                    {"key": "appearance", "sn": "", "label": "Appearance", "limit": "Visual", "type": "text", "defaultValue": "Creamy yellow flakes", "placeholder": "e.g. Creamy yellow flakes"},
                    {"key": "odour_taste", "sn": "", "label": "Odour & Taste", "limit": "Organoleptic", "type": "text", "defaultValue": "Characteristic", "placeholder": "e.g. Characteristic"},
                    {"key": "moisture_impurities", "sn": "", "label": "Moisture & Insoluble Impurities %", "limit": "AOCS Ca 2c \u2013 25", "type": "text", "defaultValue": "< 0.01", "placeholder": "e.g. < 0.01"},
                    {"key": "colour_1in", "sn": "", "label": "Color in 1\u201d Cell (Lovibond)", "limit": "AOCS Cc 13b \u2013 45", "type": "text", "defaultValue": "R 3.8 + 35 Y", "placeholder": "e.g. R 3.8 + 35 Y"},
                    {"key": "slip_melting", "sn": "", "label": "Slip Melting Point (\u00b0C)", "limit": "AOCS Cc 6 \u2013 25", "type": "number", "defaultValue": "49.5", "placeholder": "e.g. 49.5"},
                    {"key": "dilatation_20", "sn": "", "label": "Dilatation @ 20 \u00b0C", "limit": "AOCS Cd 10 \u2013 57", "type": "number", "defaultValue": "1706", "placeholder": "e.g. 1706"},
                ],
            },
            {
                "code": "",
                "title": "Chemical Analysis",
                "limitHeader": "",
                "rows": [
                    {"key": "ffa", "sn": "", "label": "F.F.A % (as Oleic acid)", "limit": "AOCS Cd 3a \u2013 63", "type": "number", "defaultValue": "0.08", "placeholder": "e.g. 0.08"},
                    {"key": "peroxide", "sn": "", "label": "Peroxide Value (Meq.O\u2082/kg)", "limit": "AOCS Cd 8 \u2013 53", "type": "number", "defaultValue": "1.0", "placeholder": "e.g. 1.0"},
                    {"key": "unsaponifiable_matter", "sn": "", "label": "Unsaponifiable Matter %", "limit": "AOCS Ca 6a \u2013 40", "type": "number", "defaultValue": "0.63", "placeholder": "e.g. 0.63"},
                    {"key": "antioxidant_tbhq", "sn": "", "label": "Antioxidant (TBHQ) ppm", "limit": "Product Catalog", "type": "number", "defaultValue": "100", "placeholder": "e.g. 100"},
                ],
            },
        ],
    },
}


def get_template(template_id: str):
    if template_id not in TEMPLATES:
        return TEMPLATES["cooking_oil"]
    return TEMPLATES[template_id]
