import asyncio
import logging
import os

import httpx

logger = logging.getLogger("pysma")

class AsyncDmarcianClient:
    def __init__(self):
        self.api_token: str | None = os.getenv("API_KEY") 
        self.BASE_URL: str = "https://ap.dmarcian.com/api"
        self.URL_DMARC: str = f"{self.BASE_URL}/v1/dmarc/inspect/"
        self.URL_SPF: str = f"{self.BASE_URL}/v1/spf/inspect/"
        self.URL_DKIM: str = f"{self.BASE_URL}/dkim/inspect/"
        self.URL_TLS_RPT: str = f"{self.BASE_URL}/v1/tls-inspector-rpt"
        self.URL_MTA_STS: str = f"{self.BASE_URL}/v1/tls-inspector-sts"
        self.URL_TLS_POLICY: str = f"{self.BASE_URL}/v1/tls-inspector-policy"
        self.URL_BIMI: str = f"{self.BASE_URL}/v1/bimi/inspect/"
        
        self.client = httpx.AsyncClient(
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Token {self.api_token}"
            }
        )

    async def dmarcian_request(self, query_type: str, domain: str, url: str, dkim_data=None):
        payload = {"domain": domain}
        found_selectors = []
        match query_type:
            case "bimi":
                payload["selector"] = "default"
            case "dkim":
                if dkim_data:
                    found_selectors = [item.get("selector") for item in dkim_data if item.get("selector")]
                    logger.info(found_selectors)
                    

        try:
            if found_selectors:
                responses = await asyncio.gather(
                    *(
                        self.client.post(url, json={"domain": domain, "selector": selector})
                        for selector in found_selectors
                    )
                )
                
                json_results = [response.json() for response in responses]
                
                
                return json_results
            elif query_type == "bimi":
                response = await self.client.post(url, json=payload)
                _ = response.raise_for_status()
    
                data: dict[str, object] = response.json()
                return data["bimi"]
            else:
                response = await self.client.post(url, json=payload)
                _ = response.raise_for_status()
    
                data: dict[str, object] = response.json()
                return data
            
        except httpx.HTTPStatusError as e:
            logger.error(f"Dmarcian API returned {e.response.status_code} for {query_type} on {domain}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Network error querying Dmarcian for {query_type} on {domain}: {e}")
            return None

    async def run_all(self, domain: str, dkim_data):
        dmarc_result, spf_result, dkim_inspector_data, tls_rpt, mta_sts, tls_policy, bimi = await asyncio.gather(
            self.dmarcian_request("dmarc", domain, self.URL_DMARC),
            self.dmarcian_request("spf", domain, self.URL_SPF),
            self.dmarcian_request("dkim", domain, self.URL_DKIM, dkim_data=dkim_data),
            self.dmarcian_request("tls_rpt", domain, self.URL_TLS_RPT),
            self.dmarcian_request("mta_sts", domain, self.URL_MTA_STS),
            self.dmarcian_request("tls_policy", domain, self.URL_TLS_POLICY),
            self.dmarcian_request("bimi", domain, self.URL_BIMI)
        )
        
        return dmarc_result, spf_result, dkim_inspector_data, tls_rpt, mta_sts, tls_policy, bimi
    
    async def close(self):
        await self.client.aclose()

