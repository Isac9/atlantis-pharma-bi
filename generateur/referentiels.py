"""Référentiels de l'entreprise fictive Atlantis Pharma : pays, zones, localités, produits,
grossistes et délégués. Tout est inventé ; seuls les noms de villes sont réels."""

PAYS = [
    # code, nom, devise (XOF et XAF valent tous deux 1/655,957 euro : même valeur, devises différentes)
    ("CI", "Côte d'Ivoire", "XOF"),
    ("BF", "Burkina Faso", "XOF"),
    ("CM", "Cameroun", "XAF"),
]

# zone -> (pays, liste de localités). Les grandes villes sont découpées en quartiers.
ZONES = {
    "CI-ABN": ("CI", "Abidjan Nord", ["Abobo Gare", "Abobo Baoulé", "Abobo PK18", "Abobo Avocatier", "Anyama", "Adjamé Liberté", "Adjamé 220 Logements", "Attécoubé", "Williamsville"]),
    "CI-ABS": ("CI", "Abidjan Sud", ["Plateau", "Treichville", "Marcory Zone 4", "Marcory Anoumabo", "Koumassi Remblais", "Koumassi Grand Campement", "Port-Bouët Gonzagueville", "Port-Bouët Vridi"]),
    "CI-ABE": ("CI", "Abidjan Est", ["Cocody Angré", "Cocody Riviera 2", "Cocody Riviera 3", "Cocody II Plateaux", "Cocody Blockhauss", "Bingerville", "Cocody Faya"]),
    "CI-ABO": ("CI", "Abidjan Ouest", ["Yopougon Niangon", "Yopougon Selmer", "Yopougon Sicogi", "Yopougon Toits Rouges", "Yopougon Port-Bouët 2", "Songon", "Dabou"]),
    "CI-CEN": ("CI", "Centre", ["Bouaké Commerce", "Bouaké Dar-es-Salam", "Bouaké Air France", "Yamoussoukro", "Dimbokro", "Toumodi", "Katiola", "Béoumi", "Tiébissou"]),
    "CI-COU": ("CI", "Centre-Ouest", ["Daloa", "Gagnoa", "Issia", "Sinfra", "Bouaflé", "Vavoua", "Oumé"]),
    "CI-OUE": ("CI", "Ouest", ["Man", "Duékoué", "Guiglo", "Danané", "Biankouma", "Bangolo"]),
    "CI-SUO": ("CI", "Sud-Ouest", ["San-Pédro", "Soubré", "Sassandra", "Tabou", "Méagui", "Divo", "Lakota"]),
    "CI-NEE": ("CI", "Nord et Est", ["Korhogo", "Ferkessédougou", "Boundiali", "Odienné", "Abengourou", "Bondoukou", "Agnibilékrou", "Aboisso", "Adzopé", "Agboville"]),
    "BF-OUC": ("BF", "Ouagadougou Centre", ["Ouaga Koulouba", "Ouaga Gounghin", "Ouaga Dapoya", "Ouaga Zogona", "Ouaga Ouaga 2000", "Ouaga Pissy", "Ouaga Tampouy", "Ouaga Dassasgho"]),
    "BF-OUP": ("BF", "Ouagadougou Périphérie", ["Saaba", "Komsilga", "Pabré", "Koubri", "Tanghin-Dassouri", "Ziniaré"]),
    "BF-HBA": ("BF", "Hauts-Bassins", ["Bobo Sya", "Bobo Konsa", "Bobo Dô", "Banfora", "Orodara", "Houndé", "Dédougou", "Gaoua", "Diébougou"]),
    "BF-NOR": ("BF", "Centre-Nord et Nord", ["Kaya", "Ouahigouya", "Kongoussi", "Yako", "Djibo", "Gourcy", "Titao"]),
    "BF-EST": ("BF", "Est et Centre", ["Fada N'Gourma", "Tenkodogo", "Koupéla", "Koudougou", "Manga", "Pô", "Léo", "Réo", "Kombissiri"]),
    "CM-DLA": ("CM", "Douala", ["Douala 1er Akwa", "Douala 2e New Bell", "Douala 3e Logbaba", "Douala 3e Ndokoti", "Douala 4e Bonabéri", "Douala 5e Bonamoussadi", "Douala 5e Makepe", "Douala 5e Kotto", "Douala 1er Bonanjo", "Douala 2e Deido"]),
    "CM-YDE": ("CM", "Yaoundé", ["Yaoundé 1er Bastos", "Yaoundé 2e Tsinga", "Yaoundé 3e Mvog-Mbi", "Yaoundé 4e Kondengui", "Yaoundé 5e Essos", "Yaoundé 6e Biyem-Assi", "Yaoundé 6e Mendong", "Yaoundé 7e Nkolbisson", "Yaoundé 1er Emana"]),
    "CM-LOU": ("CM", "Littoral et Ouest", ["Bafoussam", "Dschang", "Nkongsamba", "Limbé", "Buéa", "Kribi", "Edéa", "Mbouda", "Foumban"]),
    "CM-NOR": ("CM", "Grand Nord", ["Garoua", "Maroua", "Ngaoundéré", "Kousséri", "Guider", "Meiganga", "Mokolo"]),
    "CM-CSE": ("CM", "Centre, Sud et Est", ["Bertoua", "Ebolowa", "Mbalmayo", "Sangmélima", "Bafia", "Obala", "Batouri", "Abong-Mbang"]),
}

# Poids de population relatif par zone (sert à générer la demande).
POIDS_ZONE = {
    "CI-ABN": 1.5, "CI-ABS": 1.3, "CI-ABE": 1.4, "CI-ABO": 1.5, "CI-CEN": 0.9, "CI-COU": 0.7,
    "CI-OUE": 0.5, "CI-SUO": 0.6, "CI-NEE": 0.5,
    "BF-OUC": 1.1, "BF-OUP": 0.5, "BF-HBA": 0.7, "BF-NOR": 0.4, "BF-EST": 0.4,
    "CM-DLA": 1.3, "CM-YDE": 1.2, "CM-LOU": 0.6, "CM-NOR": 0.5, "CM-CSE": 0.4,
}

# code, libellé, classe thérapeutique, prix de cession labo HT (FCFA), popularité, saisonnier (paludisme)
PRODUITS = [
    ("ATL-001", "Artéméther/Luméfantrine 20/120 mg cp B/24", "Antipaludéens", 1850, 3.0, True),
    ("ATL-002", "Artéméther/Luméfantrine 80/480 mg cp B/6", "Antipaludéens", 2100, 2.6, True),
    ("ATL-003", "Artésunate/Amodiaquine 100/270 mg cp B/6", "Antipaludéens", 1650, 1.8, True),
    ("ATL-004", "Artéméther/Luméfantrine susp. buv. 60 ml", "Antipaludéens", 2400, 1.6, True),
    ("ATL-005", "Quinine 300 mg cp B/20", "Antipaludéens", 1200, 0.8, True),
    ("ATL-006", "Dihydroartémisinine/Pipéraquine cp B/9", "Antipaludéens", 3200, 0.9, True),
    ("ATL-007", "Amoxicilline 500 mg gél. B/12", "Antibiotiques", 1100, 2.8, False),
    ("ATL-008", "Amoxicilline 250 mg/5 ml susp. 60 ml", "Antibiotiques", 1250, 1.9, False),
    ("ATL-009", "Amoxicilline/Ac. clavulanique 1 g cp B/14", "Antibiotiques", 4300, 1.6, False),
    ("ATL-010", "Azithromycine 500 mg cp B/3", "Antibiotiques", 2600, 1.4, False),
    ("ATL-011", "Ciprofloxacine 500 mg cp B/10", "Antibiotiques", 1900, 1.2, False),
    ("ATL-012", "Métronidazole 250 mg cp B/20", "Antibiotiques", 750, 1.7, False),
    ("ATL-013", "Cotrimoxazole 480 mg cp B/20", "Antibiotiques", 650, 1.3, False),
    ("ATL-014", "Ceftriaxone 1 g inj. fl.", "Antibiotiques", 1500, 1.0, False),
    ("ATL-015", "Paracétamol 500 mg cp B/20", "Antalgiques", 450, 4.0, False),
    ("ATL-016", "Paracétamol 1 g cp B/8", "Antalgiques", 900, 2.2, False),
    ("ATL-017", "Paracétamol sirop enfant 100 ml", "Antalgiques", 950, 1.9, False),
    ("ATL-018", "Ibuprofène 400 mg cp B/20", "Antalgiques", 1050, 2.0, False),
    ("ATL-019", "Diclofénac 50 mg cp B/30", "Antalgiques", 1150, 1.3, False),
    ("ATL-020", "Tramadol 50 mg gél. B/10", "Antalgiques", 1700, 0.7, False),
    ("ATL-021", "Amlodipine 5 mg cp B/30", "Cardiologie", 2300, 1.5, False),
    ("ATL-022", "Amlodipine 10 mg cp B/30", "Cardiologie", 2900, 1.0, False),
    ("ATL-023", "Losartan 50 mg cp B/28", "Cardiologie", 3400, 0.9, False),
    ("ATL-024", "Hydrochlorothiazide 25 mg cp B/30", "Cardiologie", 1400, 0.8, False),
    ("ATL-025", "Nifédipine LP 20 mg cp B/30", "Cardiologie", 2700, 0.7, False),
    ("ATL-026", "Metformine 500 mg cp B/30", "Diabétologie", 1300, 1.4, False),
    ("ATL-027", "Metformine 850 mg cp B/30", "Diabétologie", 1600, 1.1, False),
    ("ATL-028", "Glibenclamide 5 mg cp B/30", "Diabétologie", 1000, 0.9, False),
    ("ATL-029", "Gliclazide LM 30 mg cp B/30", "Diabétologie", 2800, 0.6, False),
    ("ATL-030", "Oméprazole 20 mg gél. B/14", "Gastro-entérologie", 1500, 1.8, False),
    ("ATL-031", "Hydroxyde d'alu./magnésium susp. 250 ml", "Gastro-entérologie", 1600, 1.2, False),
    ("ATL-032", "SRO sachets B/10", "Gastro-entérologie", 800, 1.5, False),
    ("ATL-033", "Zinc 20 mg cp disp. B/10", "Gastro-entérologie", 700, 1.0, False),
    ("ATL-034", "Lopéramide 2 mg gél. B/20", "Gastro-entérologie", 900, 0.8, False),
    ("ATL-035", "Albendazole 400 mg cp B/1", "Gastro-entérologie", 350, 1.6, False),
    ("ATL-036", "Fer/Acide folique cp B/30", "Vitamines et compléments", 900, 1.5, False),
    ("ATL-037", "Vitamine C 500 mg cp à croquer B/20", "Vitamines et compléments", 1100, 1.7, False),
    ("ATL-038", "Multivitamines sirop 200 ml", "Vitamines et compléments", 1900, 1.0, False),
    ("ATL-039", "Calcium/Vitamine D3 cp B/30", "Vitamines et compléments", 2500, 0.7, False),
    ("ATL-040", "Cétirizine 10 mg cp B/10", "Respiratoire et allergie", 800, 1.3, False),
    ("ATL-041", "Salbutamol aérosol 100 µg", "Respiratoire et allergie", 2200, 0.8, False),
    ("ATL-042", "Carbocistéine sirop adulte 200 ml", "Respiratoire et allergie", 1400, 1.1, False),
]

# Nouveau produit lancé en juin 2026 : son code chez MedNova n'est pas encore dans la table de correspondance
# quand les premiers fichiers arrivent (anomalie volontaire, détectée par un test dbt).
PRODUIT_NOUVEAU = ("ATL-043", "Artésunate 60 mg inj. fl.", "Antipaludéens", 3600, 0.9, True)
DATE_LANCEMENT_NOUVEAU = "2026-06"

# code, nom, pays, zones couvertes, format des fichiers
GROSSISTES = [
    ("G01", "MedNova CI", "CI", ["CI-ABN", "CI-ABS", "CI-ABE", "CI-ABO", "CI-CEN", "CI-SUO", "CI-COU"], "CSV ; décimale virgule"),
    ("G02", "Pharmaflux CI", "CI", ["CI-ABN", "CI-ABS", "CI-ABE", "CI-ABO", "CI-OUE", "CI-NEE", "CI-CEN"], "Excel, codes EAN"),
    ("G03", "SahelMed BF", "BF", ["BF-OUC", "BF-OUP", "BF-HBA", "BF-NOR", "BF-EST"], "CSV , UTF-8, un fichier par mois"),
    ("G04", "CamSanté CM", "CM", ["CM-DLA", "CM-YDE", "CM-LOU", "CM-NOR", "CM-CSE"], "CSV latin-1, noms de localités"),
]

# Délégués médicaux (visites terrain) : matricule, nom fictif, zones
DELEGUES = [
    ("DM01", "Koffi A.", ["CI-ABN", "CI-ABO"]),
    ("DM02", "Traoré M.", ["CI-ABS", "CI-ABE"]),
    ("DM03", "Yao K.", ["CI-ABE", "CI-ABS"]),
    ("DM04", "Konan E.", ["CI-CEN"]),
    ("DM05", "Bamba S.", ["CI-COU", "CI-OUE"]),
    ("DM06", "Kouassi J.", ["CI-SUO"]),
    ("DM07", "Ouattara L.", ["CI-NEE"]),
    ("DM08", "Ouédraogo R.", ["BF-OUC", "BF-OUP"]),
    ("DM09", "Sawadogo H.", ["BF-HBA"]),
    ("DM10", "Kaboré F.", ["BF-NOR", "BF-EST"]),
    ("DM11", "Nkemdirim P.", ["CM-DLA"]),
    ("DM12", "Mballa C.", ["CM-YDE"]),
    ("DM13", "Fotso B.", ["CM-LOU"]),
    ("DM14", "Abdoulaye I.", ["CM-NOR", "CM-CSE"]),
]
