import os
import httpx
import logging
import asyncio

logger = logging.getLogger("pysma")

class AsyncDmarcianClient:
    def __init__(self):
        self.api_token: str | None = os.getenv("API_KEY") 
        self.base_url: str = "https://ap.dmarcian.com/api/v1"
        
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
            _ = response.raise_for_status()

            data: dict[str, object] = response.json()
            return data
            
        except httpx.HTTPStatusError as e:
            logger.error(f"Dmarcian API returned {e.response.status_code} for {query_type} on {domain}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Network error querying Dmarcian for {query_type} on {domain}: {e}")
            return None

    async def run_all(self, domain: str):
        dmarc_result, spf_result = await asyncio.gather(
            self.query("dmarc", domain),
            self.query("spf", domain)
        )
        logger.info(dmarc_result)
        return dmarc_result, spf_result

    async def close(self):
        # It is best practice to cleanly close the client when the server shuts down
        await self.client.aclose()