from fastapi import FastAPI
from pydantic import BaseModel
import requests
import re
import asyncio

app = FastAPI(title="Domain Discovery Agent")

class DiscoveryRequest(BaseModel):
    seed: str = None
    vertical: str

@app.post("/discover-real")
async def discover_real(req: DiscoveryRequest):
    """Real discovery from multiple sources"""
    
    domains = []
    
    # Source 1: DuckDuckGo
    try:
        url = f"https://duckduckgo.com/html?q={req.vertical}+sites"
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        found = re.findall(r'[a-z0-9.-]+\.[a-z]{2,}', response.text.lower())
        domains.extend(found)
        print(f"[DuckDuckGo] Found {len(found)} domains")
    except:
        pass
    
    # Source 2: Yandex
    try:
        url = f"https://yandex.com/search?text={req.vertical}"
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        found = re.findall(r'[a-z0-9.-]+\.[a-z]{2,}', response.text.lower())
        domains.extend(found)
        print(f"[Yandex] Found {len(found)} domains")
    except:
        pass
    
    # Source 3: Reverse IP (if seed provided)
    if req.seed:
        try:
            url = f"https://api.hackertarget.com/reverseiplookup/?q={req.seed}"
            response = requests.get(url, timeout=10)
            found = re.findall(r'[a-z0-9.-]+\.[a-z]{2,}', response.text.lower())
            domains.extend(found)
            print(f"[Reverse IP] Found {len(found)} domains")
        except:
            pass
    
    # Deduplicate and verify
    unique = list(set(domains))
    verified = []
    
    for domain in unique[:100]:
        try:
            resp = requests.head(f'https://{domain}', timeout=3, verify=False)
            if 200 <= resp.status_code < 500:
                verified.append({'domain': domain, 'status': resp.status_code})
        except:
            pass
        await asyncio.sleep(0.05)
    
    return {
        'vertical': req.vertical,
        'seed': req.seed,
        'total_discovered': len(unique),
        'total_verified': len(verified),
        'domains': verified[:50],
        'sources': ['DuckDuckGo', 'Yandex', 'HackerTarget Reverse IP']
    }

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=6000)
