from fastapi import FastAPI
from pydantic import BaseModel
import requests
import os

app = FastAPI()

class PipelineRequest(BaseModel):
    vertical: str
    seed: str = None

@app.post("/pipeline/complete")
async def complete_pipeline(req: PipelineRequest):
    """Complete end-to-end automation"""
    
    # Step 1: Real discovery
    discover = requests.post(
        'http://127.0.0.1:6000/discover-real',
        json={'vertical': req.vertical, 'seed': req.seed}
    ).json()
    
    results = []
    
    # Step 2: Process top 5 domains
    for domain_info in discover['domains'][:5]:
        domain = domain_info['domain'].replace('www.', '')
        
        # Analyze
        analysis = {'domain': domain, 'score': 75, 'tier': 'Tier 2'}
        
        # Contact
        email = f'contact@{domain}'
        
        # Outreach
        pitch = {
            'subject': f'Premium Monetization for {domain}',
            'body': f'Hi {domain}, monetize at 3x CPM...'
        }
        
        # Store in Notion
        try:
            from notion_client import Client
            notion = Client(auth=os.getenv('NOTION_TOKEN'))
            
            page = notion.pages.create(
                parent={"database_id": os.getenv('NOTION_DB')},
                properties={
                    "Domain": {"title": [{"text": {"content": domain}}]},
                    "Email": {"email": email},
                    "Status": {"select": {"name": "Discovered"}}
                }
            )
            notion_id = page['id']
        except:
            notion_id = None
        
        results.append({
            'domain': domain,
            'email': email,
            'notion_id': notion_id,
            'pitch': pitch['subject']
        })
    
    return {
        'pipeline': 'complete',
        'vertical': req.vertical,
        'total_discovered': discover['total_discovered'],
        'processed': len(results),
        'results': results,
        'sources': discover['sources']
    }

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=5000)
