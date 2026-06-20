import os
import httpx
import logging
import asyncio

logger = logging.getLogger("pysma")

class AsyncDmarcianClient:
    def __init__(self):
        self.api_token = os.getenv("API_KEY") 
        self.base_url = "https://ap.dmarcian.com/api/v1"
        
        # httpx.AsyncClient is the async equivalent of requests.Session()
        self.client = httpx.AsyncClient(
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Token {self.api_token}"
            }
        )
        
    async def query(self, query_type: str, domain: str):
        
        url = f"{self.base_url}/{query_type}/inspect/"
        
        try:
            # Note the 'await' keyword here
            response = await self.client.post(url, json={"domain": domain})
            response.raise_for_status()
            
            return response.json()
            
        except httpx.HTTPStatusError as e:
            logger.error(f"Dmarcian API returned {e.response.status_code} for {query_type} on {domain}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Network error querying Dmarcian for {query_type} on {domain}: {e}")
            return None

    async def run_all(self, domain: str):
        # PERFORMANCE BOOST: asyncio.gather runs both network requests concurrently.
        # The total time taken will only be as long as the slowest query, not both combined!
        dmarc_result, spf_result = await asyncio.gather(
            self.query("dmarc", domain),
            self.query("spf", domain)
        )
        
        return dmarc_result, spf_result

    async def close(self):
        # It is best practice to cleanly close the client when the server shuts down
        await self.client.aclose()