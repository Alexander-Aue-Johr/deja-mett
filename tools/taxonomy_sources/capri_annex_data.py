"""Transcription of the official CAPRI annex (tables 1–9), CC0.
Namespaces preserve the original tables' distinct meanings. Table/group edges
are display organisation, NOT inferred taxonomic subsumption.
"""
SOURCE='https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists'
def entries(text):
    return [line.split('=',1) for line in text.strip().splitlines() if line.strip()]

def get_tables():
    tables=[]
    def add(n,ns,title,text,group=None):
        tables.append(dict(table=n,namespace=ns,title=title,group=group,entries=entries(text)))
    add(1,'regio_row','REGIO rows', '''TOTL=Territorial area
FORE=Forest land
AGRI=Utilized agricultural area
GARD=Private gardens
GRAS=Permanent grassland
PERM=Permanent crops
VINE=Vineyards
OLIV=Olive plantations
ARAB=Arable land
GREF=Green fodder on arable land
CERE=Cereals (including rice)
WHEA=Soft and durum wheat and spelt
BARL=Barley
MAIZ=Grain maize
RICE=Rice
POTA=Potatoes
SUGA=Sugar beet
OILS=Oilseeds (total)
RAPE=Rape
SUNF=Sunflower
TOBA=Tobacco
MAIF=Fodder maize
CATT=Cattle (total)
COWT=Cows (total)
DCOW=Dairy cows
CALV=Other cows
CAT1=Total cattle under one year
CALF=Slaughter calves
CABM=Male breeding calves (<1 year)
CABF=Female breeding calves (<1 year)
BUL2=Male cattle (1-2 years)
H2SL=Slaughter heifers (1-2 years)
H2BR=Female cattle (1-2 years)
BUL3=Male cattle (2 years and above)
H3SL=Slaughter heifers (2 years and above)
H3BR=Breeding heifers
BUFF=Total buffaloes
PIGS=Total pigs (total)
PIG1=Piglets under 20 kg
PIG2=Piglets under 50 kg and over 20 kg
PIG3=Fattening pigs over 50 kg
BOAR=Breeding boars
SOW2=Total breeding sows
SOW1=Sows having farrowed
GILT=Gilts having farrowed for the first time
SOWM=Maiden sows
GILM=Maiden gilts
SHEP=Sheep total)
GOAT=Goats (total)
EUQI=Equidae (total)
POUL=Poultry (total)
OUTP=Final production
CROP=Total crops production
DWHE=Durum wheat
PULS=Pulses
ROOT=Roots and tubers
INDU=Industrial crops
TEXT=Textile fibre plants
HOPS=Hops
VEGE=Fresh vegetables
TOMA=Tomatoes
CAUL=Cauliflowers
FRUI=Fresh fruit
APPL=Apples
PEAR=Pears
PEAC=Peaches
CITR=Citrus fruit (total)
ORAN=Oranges
LEMN=Lemons
MAND=Mandarins
GRAP=Table grapes
WINE=Wine
TABO=Table olives
OLIO=Olive oil
NURS=Nursery plants
FLOW=Flowers and ornamental plants
OCRO=Other crops
ANIT=Total animal production
ANIM=Animal
SHGO=Sheep and goats
ANIP=Animal products
MILK=Milk
EGGS=Eggs
INPU=Intermediate consumption (total)
FEED=Animal feedingstuffs
FDGR=Animal compounds for grazing livestock
FDPI=Animal compounds for pigs
FDPO=Animal compounds for poultry
FODD=Straight feedingstuffs
FERT=Fertilizers and enrichments
ENER=Energy and lubricants
INPO=Other inputs
GVAM=Gross value added at market prices
SUBS=Subsidies
TAXS=Taxes linked to production (including VAT balance)
GVAF=Gross value added at factor costs
DEPM=Depreciation
LABO=Compensation and social security contributions of employees
RENT=Rent and other payments
INTE=Interests
GFCF=Total of gross fixed capital formation
BUIL=Buildings and other structures
MACH=Transport equipment and machinery
GFCO=Other gross fixed capital formation''')
    add(2,'regio_column','REGIO columns','''LEVL=Herd size / Area / # of persons
LSUN=Live stock units
PROP=Physical production
YILD=Yield
VALE=EAA position in ECU
VALN=EAA position in NC''')
    crops={
      'Cereals':'''SWHE=Soft wheat
DWHE=Durum wheat
RYEM=Rye and Meslin
BARL=Barley
OATS=Oats
PARI=Paddy rice
MAIZ=Maize
OCER=Other cereals''',
      'Oilseeds':'''RAPE=Rape
SUNF=Sunflower
SOYA=Soya
OLIV=Olives for oil
OOIL=Other oilseeds''',
      'Other annual crops':'''PULS=Pulses
POTA=Potatoes
SUGB=Sugar beet
TEXT=Flax and hemp
TOBA=Tobacco
OIND=Other industrial crops''',
      'Vegetables & Fruits & Other perennials':'''TOMA=Tomatoes
OVEG=Other vegetables
APPL=Apples, pear & peaches
CITR=Citrus fruits
OFRU=Other fruits
TAGR=Table grapes
TABO=Table olives
TWIN=Table wine
NURS=Nurseries
FLOW=Flowers
OCRO=Other marketable crops'''}
    for group,text in crops.items(): add(4,'supply_activity','Activities in the supply model',text,group)
    add(4,'supply_activity','Activities in the supply model','''MAIF=Fodder maize
ROOF=Fodder root crops
OFAR=Other fodder on arable land
GRAS=Graze and grazing''','Fodder production')
    add(4,'supply_activity','Activities in the supply model','''SETA=Set-aside idling
NONF=Non food production on set-aside
FALL=Fallow land''','Fallow land and set-aside')
    add(4,'supply_activity','Activities in the supply model','''DCOW=Dairy cows
SCOW=Sucker cows
BULF=Male adult cattle fattening
HEIR=Heifers fattening
HEIF=Heifers raising
CAMF=Fattening of male calves
CAFF=Fattening of female calves
CAMR=Raising of male calves
CAFR=Raising of female calves''','Cattle')
    add(4,'supply_activity','Activities in the supply model','''PIGF=Pig fattening
SOWS=Pig breeding
POUF=Poultry fattening
HENS=Laying hens
SHGF=Sheep and goat fattening
SHGM=Sheep and goat for milk
OANI=Other animals''','Pigs, poultry and other animals')
    for group,text in crops.items(): add(5,'database_item','Outputs, inputs, indicators and policy variables',text,'Outputs: '+group)
    extras={
    'Outputs: Fodder':'''GRAS=Gras
MAIF=Fodder maize
OFAR=Other fodder from arable land
ROOF=Fodder root crops
STRA=Straw''',
    'Marketable products from animal product':'''COMI=Milk from cows
BEEF=Beef
PORK=Pork meat
SGMT=Sheep and goat meat
SGMI=Sheep and goat milk
POUM=Poultry meat
OANI=Other marketable animal products''',
    'Intermediate products from animal production':'''COMF=Milk from cows for feeding
SGMF=Milk from sheep and goat cows for feeding
YCOW=Young cows
YBUL=Young bulls
YHEI=Young heifers
YCAM=Young male calves
YCAF=Young female calves
YPIG=Piglets
YLAM=Lambs
YCHI=Chicken
MANN=Nitrogen from manure
MANP=Phosphate from manure
MANK=Potassium from manure''',
    'Other Output from EAA':'''RQUO=Renting of milk quota
SERO=Agricultural services''',
    'Inputs: Mineral and organic fertiliser & Seed and plant protection':'''NITF=Nitrogen fertiliser
PHOF=Phosphate fertiliser
POTF=Potassium fertiliser
CAOF=Calcium fertiliser
SEED=Seed
PLAP=Plant protection''',
    'Inputs: Feedings tuff':'''FCER=Feed cereals
FPRO=Feed rich protein
FENE=Feed rich energy
FMIL=Feed based on milk products
FGRA=Gras
FMAI=Fodder maize
FOFA=Other Feed from arable land
FROO=Fodder root crops
FOTH=Feed other
FSTRA=Straw''',
    'Inputs: Young animal & Other animal specific inputs':'''ICOW=Young cow
IBUL=Young bull
IHEI=Young heifer
ICAM=Young male calf
ICAF=Young female calf
IPIG=Piglet
ILAM=Lamb
ICHI=Chicken
IPHA=Pharmaceutical inputs''',
    'General inputs':'''REPM=Maintennce machinery
REPB=Maintennce buildings
ELEC=Electricity
EGAS=Heating gas and oil
EFUL=Fuels
ELUB=Lubricants
WATR=Water
SERI=Agricultural services input
INPO=Other inputs''',
    'Income indicators':'''TOOU=Production value
TOIN=Total input costs
GVAP=Gross value added at producer prices
GVAB=Gross value added at basic prices
MGVA=Gross value added at market prices plus CAP premiums''',
    'Activity level':'''LEVL=Cropped area, slaughtered heads or herd size''',
    'Policy variables Relating to activities':'''PRMC=Premium ceiling
HSTY=Historic yield
PRET=Premium per ton historic yield
SETR=Set-aside rate
PRMD=Premium declared below base area/herd
PRME=Premium effectively paid
PRMR=Premium amount in regulation
APPTYPE=Type of premium application
APPFACT=Factor converting PRMR into PRMD
CEILCUT=Ceiling cut factor''',
    'Processed products':'''RICE=Rice milled
MOLA=Molasse
STAR=Starch
SUGA=Sugar
RAPO=Rape seed oil
SUNO=Sunflower seed oil
SOYO=Soya oil
OLIO=Olive oil
OTHO=Other oil
RAPC=Rape seed cake
SUNC=Sunflower seed cake
SOYC=Soya cake
OLIC=Olive cakes
OTHC=Other cakes
GLUE=Gluten feed from ethanol production
BIOD=Biodiesel
BIOE=Bioethanol
PLMO=Palm oil
BUTT=Butter
SMIP=Skimmed milk powder
CHES=Cheese
FRMI=Fresh milk products
CREM=Creams
COCM=Concentrated milk
WMIO=Whole milk powder
WHEP=Whey powder
CASE=Casein and caseinates
FPRI=Feed rich protein imports or byproducts
FENI=Feed rich energy imports or byproducts'''}
    for group,text in extras.items():add(5,'database_item','Outputs, inputs, indicators and policy variables',text,group)
    add(6,'fadn_input','Input allocation estimation – FADN (FI)','''TOIN=total inputs
COSA=animal specific inputs
FEDG=self grown feedings
ANIO=other animal inputs
FEDP=purchased feedings
COSC=crop specific inputs
SEED=seeds
PLAP=plant protection
FERT=fertilisers
TOIX=other inputs (overheads)''')
    add(6,'input_allocation','Input allocation estimation – CAPRI (CI)','''TOIN=total inputs
FEED=feedings
IPHA=other animal inputs
COSC=crop specific inputs
SEED=seeds
PLAP=plant protection
FERT=fertilisers
REPA=repairs
ENER=energy
SERI=agricultural services input
INPO=other inputs''')
    add(6,'activity_group','Groups in input allocation estimation','\n'.join(c+'='+c for c in 'YOUNG VEGE SETT PULS PIG OILS MILK MEAT INDS HORSE GOAT FRU FOD FLOWER DENNY COW CHICK1 CHICK2 CHICK3 CERE ARAB OTHER'.split()))
    add(6,'region_group','Country groups in input allocation estimation','NEUR=Northern European countries\nSEUR=Southern European countries')
    add(7,'landuse','Land use classes (Set LandUse)','''OART=artificial
ARAO=(other) arable crops - all arable crops excluding rice and fallow (see also definition of ARAC below)
PARI=paddy rice (already defined)
GRAT=temporary grassland (alternative code used for CORINE data, definition identical to TGRA
FRCT=fruit and citrus
OLIVGR=Olive Groves
VINY=vineyard (already defined)
NUPC=nursery and permanent crops (Note: the aggregate PERM also includes flowers and other vegetables
BLWO=board leaved wood
COWO=coniferous wood
MIWO=mixed wood
POEU=plantations (wood) and eucalyptus
SHRUNTC=shrub land - no tree cover
SHRUTC=shrub land - tree cover
GRANTC=Grassland - no tree cover
GRATC=Grassland - tree cover
FALL=fallow land (already defined)
OSPA=other sparsely vegetated or bare
INLW=inland waters
MARW=marine waters
KITC=kitchen garden''')
    add(8,'landuse_aggregate','Land use aggregates (Set LandUseAgg)','''OLND=other land - shrub, sparsely vegetated or bare
ARAC=arable crops
FRUN=fruits, nursery and (other) permanent crops
WATER=inland or marine waters
ARTIF=artificial - buildings or roads
OWL=other wooded land - shrub or grassland with tree cover (definition to be discussed)
TWL=total wooded land - forest + other wooded land
SHRU=shrub land
FORE=forest (already defined)
GRAS=grassland (already defined)
ARAB=arable (already defined)
PERM=permanent crops (already defined)
UAAR=utilizable agricultural area (already defined)
ARTO=total area - total land and inland waters
ARTM=total area including marine waters
CROP=crop area - arable and permanent''')
    add(9,'landuse_arto','Mutually exclusive subset adding up to ARTO (Set LandUseARTO)','''OLND=other land - shrub, sparsely vegetated or bare
ARTIF=artificial - buildings or roads
FORE=forest
UAAR=utilizable agricultural area
INLW=Inland waters''')
    # Table 3 links are recorded as a crosswalk, not as parent/child categories.
    crosswalk='''SWHE|WHEA|CERE|ARAB||Soft wheat
DWHE|WHEA|CERE|ARAB||Durum wheat
RYE||CERE|ARAB||Rye
BARL|BARL|CERE|ARAB||Barley
OATS||CERE|ARAB||Oats
MAIZ|MAIZ|CERE|ARAB||Maize
PARI|RICE|CERE|ARAB||Paddy rice
OCER||CERE|ARAB||Other cereals (excl. rice)
POTA|POTA||ARAB||Potatoes
SUGB|SUGA||ARAB||Sugar beet
PULS|||ARAB||Pulses
RAPE|RAPE|OILS|ARAB||Rape and turnip rape
SUNF|SUNF|OILS|ARAB||Sunflower seed
SOYA||OILS|ARAB||Soya beans
OLIV||OLIV|PERM||Olives for oil
OOIL||OILS|ARAB||Other oil seeds and oleaginous fruits
FLAX|||ARAB||Flax and hemp (faser)
TOBA|TOBA||ARAB||Tobacco, unmanufactured, incl. dried
OIND|||ARAB||Other industrial crops
CAUL|||ARAB||Cauliflowers
TOMA|||ARAB||Tomatoes
OVEG|||ARAB||Other vegetables
APPL|||PERM||Apples, pears and peaches
OFRU|||PERM||Other fresh fruits
CITR|||PERM||Citrus fruits
TAGR||VINE|PERM||Table grapes
TABO||OLIV|PERM||Table olives
TWIN||VINE|PERM||Table wine
OWIN||VINE|PERM||Other wine
NURS|||PERM||Nursery plants
FLOW|||ARAB||Flowers,ornamental plants, etc.
OCRO|||ARAB||Other final crop products
MILK|DCOW||||Dairy cows
BEEF|BUL2|BUL3|||Bulls fattening
CALF|CALF||||Calves fattening (old VEAL)
PORK|PIG3|PIG2|PIG1||Pig fattening
MUTM|GOAT|HEP|||Ewes and goats
MUTT|GOAT|SHEP|||Sheep and goat fattening
EGGS|POUL||||Laying hens
POUL|POUL||||Poultry fattening
OANI|||||Other animals
OROO|||ARAB||Other root crops
GRAS|GRAS||||Green fodder
SILA|GREF||ARAB||Silage
CALV|CALV||||Suckler cows
RCAL|CABM|CABF|||Calves, raising
HEIF|H2SL|H2BR|H3SL|H3BR|Heifers
PIGL|SOW2||||Pig breeding
FALL|||FALL||Fallow land'''
    add(3,'spel_activity','Connection between CAPRI and REGIO', '\n'.join(l.split('|')[0]+'='+l.split('|')[-1] for l in crosswalk.splitlines()))
    return tables,{l.split('|')[0]:[x for x in l.split('|')[1:-1] if x] for l in crosswalk.splitlines()}

MEMBERS={
'YOUNG':'YBUL YCOW','VEGE':'TOMA','SETT':'SETA NONF FALL GRAS','PULS':'PULS','PIG':'PIGF SOWS','OILS':'RAPE SOYA SUNF PARI OLIV','INDS':'TOBA TEXT TABO','GOAT':'SHGM SHGF','FRU':'APPL CITR TAGR TWIN','FOD':'ROOF MAIF','FLOWER':'FLOW NURS','DENNY':'PORK SOWS','COW':'DCOW SCOW HEIF HEIR CAMF CAFF BULF CAMR CAFR','CHICK1':'HENS POUF','CERE':'SWHE DWHE BARL OATS RYEM MAIZ','ARAB':'POTA SUGB','OTHER':'OCER OFRU OVEG OCRO OWIN OIND OOIL OFAR OANI',
'NEUR':'NL000 UK000 AT000 BL000 DE000 DK000 FI000 FR000 SE000','SEUR':'El000 ES000 PT000 IT000 IR000'}
