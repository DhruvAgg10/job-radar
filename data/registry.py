# name | sector | home | slug guesses (comma) | workday "tenant:site1/site2" guesses (;) | careers URL fallback
R = """
Razorpay|Fintech|India|razorpaysoftwareprivatelimited,razorpay||https://razorpay.com/jobs
CRED|Fintech|India|cred,dreamplug||https://careers.cred.club
Groww|Fintech|India|groww||https://groww.in/careers
Slice|Fintech|India|slice,sliceit||https://www.sliceit.com/careers
Navi|Fintech|India|navi||https://navi.com/careers
Cleartax|Fintech|India|clear,cleartax||https://cleartax.in/s/careers
Paytm|Fintech|India|paytm||https://paytm.com/careers
PhonePe|Fintech|India|phonepe||https://www.phonepe.com/careers
Jupiter|Fintech|India|keka:jupiter||https://jupiter.money/careers
Fi Money|Fintech|India|fi,epifi||https://fi.money/careers
Pine Labs|Fintech|India|pinelabs||https://www.pinelabs.com/careers
Juspay|Fintech|India|juspay,juspaytechnologies||https://juspay.in/careers
Zerodha|Fintech|India|zerodha||https://zerodha.com/careers
Upstox|Fintech|India|upstox,rksv||https://upstox.com/careers
Smallcase|Fintech|India|smallcase,smallcasetechnologies||https://www.smallcase.com/careers
Jar|Fintech|India|jar,jarapp,changejar||https://www.myjar.app/careers
Dezerv|Fintech|India|dezerv||https://www.dezerv.in/careers
INDmoney|Fintech|India|indmoney,finzoom||https://www.indmoney.com/careers
Kotak Securities|Banking|India|||https://www.kotak.com/en/careers.html
Cashfree|Fintech|India|cashfree,cashfreepayments||https://www.cashfree.com/careers
Perfios|Fintech|India|perfios||https://www.perfios.com/careers
M2P Fintech|Fintech|India|m2p,m2pfintech||https://m2pfintech.com/careers
Stripe|Fintech|Global|stripe||
Coinbase|Fintech|Global|coinbase||
Brex|Fintech|Global|brex||
Ramp|Fintech|Global|ramp||
Plaid|Fintech|Global|plaid||
Wise|Fintech|Global|wise||
Monzo|Fintech|Global|monzo||
Robinhood|Fintech|Global|robinhood||
Chime|Fintech|Global|chime||
Affirm|Fintech|Global|affirm||
SoFi|Fintech|Global|sofi||
Mercury|Fintech|Global|mercury||
Checkout.com|Fintech|Global|checkoutcom,checkout||
Nubank|Fintech|Global|nubank||
Klarna|Fintech|Global|klarna||https://www.klarna.com/careers
Revolut|Fintech|Global|revolut||https://www.revolut.com/careers
Adyen|Fintech|Global|adyen||https://careers.adyen.com
Airwallex|Fintech|Global|airwallex||
Rapyd|Fintech|Global|rapyd||
Payoneer|Fintech|Global|payoneer||
Marqeta|Fintech|Global|marqeta||
Toast|Fintech|Global|toast||
Deel|Fintech|Global|deel||
Rippling|Fintech|Global|rippling||
Gusto|Fintech|Global|gusto||
Mastercard|Fintech|Global||mastercard:CorporateCareers|
PayPal|Fintech|Global||paypal:jobs|
Visa|Fintech|Global|visa||https://corporate.visa.com/en/jobs
American Express|Banking|Global|||https://www.americanexpress.com/en-us/careers
Barclays|Banking|Global||barclays:External_Career_Site_Barclays|
Citi|Banking|Global||citi:2|
Morgan Stanley|Banking|Global||ms:External|
Bank of America|Banking|Global||ghr:Lateral-US;ghr:campus|
Wells Fargo|Banking|Global||wf:WellsFargoJobs|
State Street|Banking|Global||statestreet:Global|
BlackRock|Banking|Global||blackrock:BlackRock_Professional|
Fidelity|Banking|Global||fmr:FidelityCareers|
Goldman Sachs|Banking|Global|||https://higher.gs.com
JPMorgan Chase|Banking|Global|||https://careers.jpmorgan.com
HDFC Bank|Banking|India|||https://www.hdfcbank.com/personal/about-us/careers
ICICI Bank|Banking|India|||https://www.icicicareers.com
Axis Bank|Banking|India|||https://www.axisbank.com/careers
Bajaj Finserv|Banking|India|||https://www.bajajfinserv.in/careers
McKinsey|Consulting|Global|||https://www.mckinsey.com/careers/search-jobs
BCG|Consulting|Global|||https://careers.bcg.com
Bain|Consulting|Global|bain,bainandcompany||https://www.bain.com/careers/find-a-role
Kearney|Consulting|Global|kearney||https://www.kearney.com/careers
Oliver Wyman|Consulting|Global||mmc:MMC|https://careers.oliverwyman.com
Accenture|Consulting|Global|||https://www.accenture.com/in-en/careers
Deloitte|Consulting|Global|||https://www.deloitte.com/global/en/careers.html
PwC|Consulting|Global||pwc:Global_Experienced_Careers;pwc:Global_Campus_Careers|
EY|Consulting|Global|||https://careers.ey.com
KPMG|Consulting|Global|||https://kpmg.com/xx/en/careers.html
ZS Associates|Consulting|Global|zs,zsassociates||https://jobs.zs.com
Alvarez & Marsal|Consulting|Global|alvarezandmarsal||https://www.alvarezandmarsal.com/careers
L.E.K. Consulting|Consulting|Global|lekconsulting,lek||https://www.lek.com/careers
Roland Berger|Consulting|Global|rolandberger||https://www.rolandberger.com/en/Join
Simon-Kucher|Consulting|Global|simonkucher,simonkucherpartners||https://www.simon-kucher.com/en/careers
Strategy&|Consulting|Global|||https://www.strategyand.pwc.com/gx/en/careers.html
Redseer|Consulting|India|redseer,redseerstrategy||https://redseer.com/careers
Praxis Global Alliance|Consulting|India|praxis,praxisglobalalliance||https://www.praxisga.com/careers
Unilever / HUL|FMCG & Consumer|Global|||https://careers.unilever.com
Nestle|FMCG & Consumer|Global|||https://www.nestle.com/jobs
P&G|FMCG & Consumer|Global||pg:1000|https://www.pgcareers.com
L'Oreal|FMCG & Consumer|Global|||https://careers.loreal.com
PepsiCo|FMCG & Consumer|Global||pepsico:External;pepsico:PepsiCoCareers|https://www.pepsicojobs.com
Coca-Cola|FMCG & Consumer|Global||coke:coca-cola-careers|https://careers.coca-colacompany.com
AB InBev|FMCG & Consumer|Global|abinbev||
Diageo|FMCG & Consumer|Global||diageo:Diageo_Careers|
Mondelez|FMCG & Consumer|Global||mdlz:External|
Kenvue|FMCG & Consumer|Global||kenvue:KenvueCareers|
Kimberly-Clark|FMCG & Consumer|Global||kimberlyclark:GLOBAL|
Kraft Heinz|FMCG & Consumer|Global||heinz:KraftHeinz_Careers|
Colgate-Palmolive|FMCG & Consumer|Global|successfactors:jobs.colgate.com||https://jobs.colgate.com
Reckitt|FMCG & Consumer|Global|successfactors:careers.reckitt.com||https://careers.reckitt.com
Mars|FMCG & Consumer|Global|||https://careers.mars.com
Nike|FMCG & Consumer|Global||nike:nke|
Adidas|FMCG & Consumer|Global|||https://careers.adidas-group.com
Estee Lauder|FMCG & Consumer|Global||elcompanies:ELC|
Haleon|FMCG & Consumer|Global||haleon:Haleon_Careers|
ITC|FMCG & Consumer|India|||https://www.itcportal.com/careers
Dabur|FMCG & Consumer|India|||https://www.dabur.com/careers
Marico|FMCG & Consumer|India|||https://marico.com/india/careers
Tata Consumer|FMCG & Consumer|India|successfactors:careers.tataconsumer.com||https://www.tataconsumer.com/careers
Asian Paints|FMCG & Consumer|India|successfactors:careers.asianpaints.com||https://www.asianpaints.com/more/careers.html
Godrej Consumer|FMCG & Consumer|India|||https://www.godrejcp.com/careers
Mamaearth (Honasa)|FMCG & Consumer|India|honasa,mamaearth||https://honasa.in/careers
boAt|FMCG & Consumer|India|boat,imaginemarketing||https://www.boat-lifestyle.com/pages/careers
Sugar Cosmetics|FMCG & Consumer|India|sugarcosmetics||
Lenskart|FMCG & Consumer|India|lenskart||https://www.lenskart.com/careers
Licious|FMCG & Consumer|India|licious||https://www.licious.in/careers
The Whole Truth|FMCG & Consumer|India|thewholetruth,wholetruth||
Minimalist|FMCG & Consumer|India|minimalist,beminimalist||
Glossier|FMCG & Consumer|Global|glossier||
Warby Parker|FMCG & Consumer|Global|warbyparker||
Allbirds|FMCG & Consumer|Global|allbirds||
Gymshark|FMCG & Consumer|Global|gymshark||
Swiggy|E-commerce & Quick commerce|India|swiggy||
Zomato (Eternal)|E-commerce & Quick commerce|India|eternal,zomato||https://www.zomato.com/careers
Zepto|E-commerce & Quick commerce|India|zepto,zeptonow||https://www.zeptonow.com/careers
Meesho|E-commerce & Quick commerce|India|meesho||https://www.meesho.io/jobs
Flipkart|E-commerce & Quick commerce|India|flipkart||https://www.flipkartcareers.com
Myntra|E-commerce & Quick commerce|India|myntra||https://careers.myntra.com
Nykaa|E-commerce & Quick commerce|India|nykaa||https://www.nykaa.com/careers
Urban Company|E-commerce & Quick commerce|India|urbancompany,urbanclap||https://careers.urbancompany.com
Cars24|E-commerce & Quick commerce|India|keka:cars24||
Spinny|E-commerce & Quick commerce|India|spinny||
Udaan|E-commerce & Quick commerce|India|udaan||
Amazon|E-commerce & Quick commerce|Global|||https://www.amazon.jobs/en/search?base_query=&loc_query=India
Walmart|E-commerce & Quick commerce|Global||walmart:WalmartExternal|
Target|E-commerce & Quick commerce|Global||target:targetcareers|
Instacart|E-commerce & Quick commerce|Global|instacart||
DoorDash|E-commerce & Quick commerce|Global|doordashusa||
Deliveroo|E-commerce & Quick commerce|Global|deliveroo||
Grab|E-commerce & Quick commerce|Global|grab||
Careem|E-commerce & Quick commerce|Global|careem||
Etsy|E-commerce & Quick commerce|Global|etsy||
Airbnb|Tech & Product|Global|airbnb||
Uber|Tech & Product|Global|uber||https://www.uber.com/careers
OpenAI|Tech & Product|Global|openai||
Anthropic|Tech & Product|Global|anthropic||
Databricks|Tech & Product|Global|databricks||
Notion|Tech & Product|Global|notion||
Figma|Tech & Product|Global|figma||
Canva|Tech & Product|Global|canva||
Duolingo|Tech & Product|Global|duolingo||
Linear|Tech & Product|Global|linear||
Vercel|Tech & Product|Global|vercel||
Airtable|Tech & Product|Global|airtable||
Asana|Tech & Product|Global|asana||
Dropbox|Tech & Product|Global|dropbox||
Pinterest|Tech & Product|Global|pinterest||
Reddit|Tech & Product|Global|reddit||
Discord|Tech & Product|Global|discord||
Lyft|Tech & Product|Global|lyft||
Spotify|Tech & Product|Global|spotify||
Miro|Tech & Product|Global|miro,realtimeboard||
Intercom|Tech & Product|Global|intercom||
Atlassian|Tech & Product|Global|atlassian||https://www.atlassian.com/company/careers
HubSpot|Tech & Product|Global|hubspot,hubspotjobs||
Twilio|Tech & Product|Global|twilio||
Datadog|Tech & Product|Global|datadog||
MongoDB|Tech & Product|Global|mongodb||
Cloudflare|Tech & Product|Global|cloudflare||
Okta|Tech & Product|Global|okta||
Zscaler|Tech & Product|Global|zscaler||
Salesforce|Tech & Product|Global||salesforce:External_Career_Site|
Adobe|Tech & Product|Global||adobe:external_experienced|
NVIDIA|Tech & Product|Global||nvidia:NVIDIAExternalCareerSite|
Dell|Tech & Product|Global||dell:External|
HP|Tech & Product|Global||hp:ExternalCareerSite|
Intel|Tech & Product|Global||intel:External|
Expedia|Tech & Product|Global||expedia:search|
Google|Tech & Product|Global|||https://www.google.com/about/careers/applications/jobs/results?location=India
Microsoft|Tech & Product|Global|||https://jobs.careers.microsoft.com/global/en/search?lc=India
Freshworks|Tech & Product|India|freshworks||
InMobi|Tech & Product|India|inmobi||
Postman|Tech & Product|India|postman||
Chargebee|Tech & Product|India|chargebee||
BrowserStack|Tech & Product|India|browserstack||
Sprinklr|Tech & Product|India|sprinklr||
Zoho|Tech & Product|India|||https://www.zoho.com/careers
Dream11|Tech & Product|India|dream11,dreamsports||https://www.dreamsports.group/careers
MakeMyTrip|Tech & Product|India|makemytrip||https://careers.makemytrip.com
ShareChat|Tech & Product|India|sharechat,mohalla||
Ather Energy|Mobility & Logistics|India|atherenergy,ather||https://www.atherenergy.com/careers
Ola|Mobility & Logistics|India|ola,olaelectric||
Rapido|Mobility & Logistics|India|rapido||
Porter|Mobility & Logistics|India|porter,smartshift||
Delhivery|Mobility & Logistics|India|delhivery||https://www.delhivery.com/careers
Shiprocket|Mobility & Logistics|India|shiprocket||
Zetwerk|Mobility & Logistics|India|zetwerk||
Flexport|Mobility & Logistics|Global|flexport||
Maersk|Mobility & Logistics|Global||maersk:Maersk_Careers|
DHL|Mobility & Logistics|Global|||https://careers.dhl.com
Bosch|Mobility & Logistics|Global|boschgroup@in||
Mahindra|Mobility & Logistics|India|||https://www.mahindra.com/careers
Unacademy|Edtech|India|unacademy||
upGrad|Edtech|India|upgrad||
PhysicsWallah|Edtech|India|physicswallah,pw||
Scaler|Edtech|India|scaler||
Coursera|Edtech|Global|coursera||
Pfizer|Healthcare & Pharma|Global||pfizer:PfizerCareers|
Sanofi|Healthcare & Pharma|Global||sanofi:SanofiCareers|
Philips|Healthcare & Pharma|Global||philips:jobs-and-careers|
GE HealthCare|Healthcare & Pharma|Global||gehc:GEHC_ExternalSite|
Medtronic|Healthcare & Pharma|Global||medtronic:MedtronicCareers|
Pristyn Care|Healthcare & Pharma|India|pristyncare||
Tata 1mg|Healthcare & Pharma|India|1mg,tata1mg||
WPP|Media & Marketing|Global|||https://www.wpp.com/careers
Ogilvy|Media & Marketing|Global|||https://www.ogilvy.com/careers
Publicis Sapient|Media & Marketing|Global|||https://careers.publicissapient.com
Netflix|Media & Marketing|Global|netflix||https://jobs.netflix.com
Disney|Media & Marketing|Global||disney:disneycareer|
Ubisoft|Media & Marketing|Global|ubisoft2||
Tata Motors|Mobility & Logistics|India|successfactors:careers.tatamotors.com||
Tata Power|Industrial & Energy|India|successfactors:careers.tatapower.com||
Bajaj Auto|Mobility & Logistics|India|successfactors:careers.bajajauto.com||
SAP|Tech & Product|Global|successfactors:careers.sap.com||
Niyo|Fintech|India|keka:niyo||
Signzy|Fintech|India|keka:signzy||
Loop Health|Healthcare & Pharma|India|keka:loop||
Bijak|E-commerce & Quick commerce|India|keka:bijak||
WorkIndia|Tech & Product|India|keka:workindia||
Teachmint|Edtech|India|keka:teachmint||
Adda247|Edtech|India|keka:adda247||
Kuku FM|Media & Marketing|India|keka:kukufm||
WinZO|Media & Marketing|India|keka:winzo||
Snitch|FMCG & Consumer|India|keka:snitch||
Slurrp Farm (Wholsum Foods)|FMCG & Consumer|India|keka:slurrp||
Furlenco|E-commerce & Quick commerce|India|keka:furlenco||
Clickpost|Mobility & Logistics|India|keka:clickpost||
Unicommerce|Tech & Product|India|keka:unicommerce||
GoKwik|Fintech|India|keka:gokwik||
Shopflo|Fintech|India|keka:shopflo||
Times Internet|Media & Marketing|India|timesinternet||
"""
