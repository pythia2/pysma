import logging
import sys
from contextlib import asynccontextmanager

import dkim as dkim
import queries as query
from dmarcian_client import AsyncDmarcianClient
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

""" add - tags to jinja templating to remove whitepace on html output"""
logging.basicConfig(
    stream=sys.stdout, level=logging.INFO, format="%(levelname)s:     %(message)s"
)
logger = logging.getLogger("pysma")

dmarcian_api = None

@asynccontextmanager
async def lifespan(app: FastAPI):

    global dmarcian_api 

    dmarcian_api = AsyncDmarcianClient() 
    logger.info("Dmarcian Async Client started.")
    yield

    await dmarcian_api.close()
    logger.info("Dmarcian Async Client closed.")


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def home(request: Request, domain: str | None = None):
    dmarc_data = None
    spf_data = None
    dkim_data = None
    query_data = None
    tls_rpt = None
    mta_sts = None
    tls_policy = None
    bimi = None
    
    
    if domain and dmarcian_api:
        """TODO need to strip domain"""
        dkim_data = await dkim.run_dkim_query(domain)
        dmarc_data, spf_data, dkim_inspector_data, tls_rpt, mta_sts, tls_policy, bimi = await dmarcian_api.run_all(domain, dkim_data.data)
        query_data = await query.query_records(domain)        

        """ TODO this needs its own function"""
        if dkim_inspector_data:
            for item in dkim_inspector_data:
                for dkim_record in dkim_data.data:
                    if item.get("selector") == dkim_record.get("selector"):
                        dkim_record["messages"] = item["messages"]
                        dkim_record["record"] = item["records"]
        
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "domain": domain,
            "dmarc": dmarc_data,
            "spf": spf_data,
            "dkim": dkim_data,
            "other": query_data,
            "tlsrpt": tls_rpt,
            "mtasts": mta_sts,
            "tlspolicy": tls_policy,
            "bimi": bimi
            
        },
    )

@app.get("/api/dkim/{domain}")
async def read_api_data(domain: str):
    dkim_data = await dkim.run_dkim_query(domain)
    
    return dkim_data
    