"""Transform the minimized Florida lead/referral inventory into ordinary guide records."""
import json,hashlib
from pathlib import Path
TOPICS={
 "food":("Find food",["food"],"Search for a nearby pantry. Confirm pickup times before traveling.","https://www.feedingflorida.org/our-network/find-your-food-bank/"),
 "wic":("WIC nutrition support",["food","health","family"],"Find the county WIC office and ask about an appointment. Confirm eligibility.","https://www.floridahealth.gov/individual-family-health/womens-health/wic/"),
 "elder":("Help for older adults",["family","health"],"Find the county helpline for referrals to local services.","https://elderaffairs.org/about-us/elder-helpline-1-800-963-5337/"),
 "child":("Childcare and preschool",["family","education"],"Find the local coalition for School Readiness or voluntary prekindergarten. Ask about eligibility and openings.","https://www.fldoe.org/schools/early-learning/directory/"),
 "legal":("Civil legal aid",["legal"],"Search by county and legal issue. Confirm intake requirements and whether the provider can take the case.","https://www.floridalawhelp.org/find-provider")
}
def create_editions(directory,county_index):
    counties=json.loads(county_index.split('window.SSFCountyIndex = ',1)[1].strip().removesuffix(';'))['states']['FL']['counties']
    areas={}
    for geoid,d in directory.items():
        assert geoid in counties
        name=counties[geoid]; aid='fl-'+geoid; resources=[]
        for kind,org in d['routes']:
            label,cats,nextstep,url=TOPICS[kind]
            resources.append(dict(id=kind,title=org,categories=cats,keywords=[label],source="Directory referral",scope="County coverage unconfirmed",summary=label+". Use the shared directory to locate providers. Confirm county coverage directly.",next=nextstep,url=url,featured=True,priority=len(resources)+1,pending=True))
        for i,org in enumerate(d['names'],1):
            # Preserve a name without inventing the program, contact or service category.
            resources.append(dict(id='lead-'+hashlib.sha256(org.encode()).hexdigest()[:16],title=org,categories=['local'],keywords=[org],source="Research lead",scope="County coverage unconfirmed",summary="Organization name collected for research. Its service area and current services remain unconfirmed.",next="Find the organization's official public program page and confirm service area. No provider contact or website has been confirmed for this listing.",featured=False,priority=100+i,pending=True))
        areas[aid]=dict(id=aid,name=name,state='Florida',stateCode='FL',label=name+', Florida',shortLabel=name+', FL',reviewed='Individual checks pending',country='US',pendingCounty=True,coverageNote='Confirm each listing independently. Gold map coverage means a guide is available. The warning icon identifies an unverified listing.',resources=resources,routing=dict(emergency=[],suicide=[],violence=[],fallback=[],violenceText='For immediate danger, use the emergency contact shown for the selected jurisdiction. If safe, seek local professional support.',fallbackText='Browse a topic or confirm local services through an official directory. Availability is unconfirmed.'))
    assert len(areas)==67 and sum(len(a['resources']) for a in areas.values())==556
    return areas
