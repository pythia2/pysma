import asyncio
import logging
import re
import sys

from dataclasses import dataclass
from typing import List, Optional
from dkim_selectors import SELECTORS
from dns.asyncresolver import Resolver


logging.basicConfig(
    stream=sys.stdout, level=logging.INFO, format="%(levelname)s:     %(message)s"
)
logger = logging.getLogger("pysma")

NAMESERVERS = ["8.8.8.8", "1.1.1.1"]
TIMEOUT = 2

@dataclass
class DKIMRecord:
    selector: str
    rdtype: str
    query_name: str
    canonical_name: str
    record: List[str]
    messages: Optional[str] = None

@dataclass
class DKIMResponse:
    status: str
    code: int
    keys_found: int
    domain: str
    data: DKIMRecord


async def run_dkim_query(domain: str):
    data: list[dict[str, str | list[str]] | None] = []
    try:
        results = await gather_dns_results(domain)
        for result in results:
            if result:
                data.append(result)
        keys_found = len(data)
        response = DKIMResponse("success", 200, keys_found, domain, data)
        return response
    except Exception:
        response = DKIMResponse("fail", 500, 0, domain, data)
        return response


async def gather_dns_results(domain: str):
    resolver = Resolver(configure=False)
    resolver.nameservers = NAMESERVERS
    resolver.timeout = TIMEOUT

    tasks = [async_resolve_dkim(selector, domain, resolver) for selector in SELECTORS]
    results = await asyncio.gather(*tasks)

    return results


async def async_resolve_dkim(selector: str, domain: str, resolver: Resolver):
    qname = f"{selector}._domainkey.{domain}"
    try:
        answer = await resolver.resolve(qname, "TXT")
        if answer:
            record: list[str] = []
            if answer.chaining_result.cnames:
                for item in answer:
                    p_equals = re.search(r"\bp=", item.to_text())
                    if p_equals:
                        remove_quotes = item.to_text().replace('" "', "")
                        remove_space = remove_quotes.replace('"', "")
                        record.append(remove_space)
                        return {
                            "selector": selector,
                            "rdtype": "CNAME",
                            "query_name": qname,
                            "canonical_name": answer.canonical_name.to_text(),
                            "record": record,
                        }
                    else:
                        pass
                          
            else:
                remove_quotes = answer[0].to_text().replace('" "', "")
                remove_space = remove_quotes.replace('"', "")
                record.append(remove_space)

                for item in answer:
                    p_equals = re.search(r"\bp=", item.to_text())
                    if p_equals:
                        remove_quotes = item.to_text().replace('" "', "")
                        remove_space = remove_quotes.replace('"', "")
                        record.append(remove_space)

                        return {
                            "selector": selector,
                            "rdtype": "TXT",
                            "query_name": qname,
                            "canonical_name": answer.canonical_name.to_text(),
                            "record": record,
                        }
                    else:
                        pass


    except Exception:
        return None
