import dns.resolver
import asyncio
import dns.asyncresolver
import dns.exception
from dkim_selectors import SELECTORS

def resolve(domain, type):
    try:
        return dns.resolver.resolve(domain, type)
    except Exception as e:
        return "Error"
def resolve_a(domain):
    try:
        resolver = dns.resolver.Resolver()
        resolver.timeout = 3.0
        resolver.lifetime = 5.0
        answer = resolver.resolve(domain, "A")
        address = [rdata.address for rdata in answer]
        data = {"name": str(answer.rrset.name), "rdtype": str(answer.rrset.rdtype), "ttl": answer.rrset.ttl, "address": address}
        return data

    except dns.resolver.NXDOMAIN:
        data = {"name": domain, "rdtype": "NXDOMAIN", "ttl": "NXDOMAIN", "address": ["NXDOMAIN"]}
        return data

    except dns.resolver.Timeout:
        return print("Query timed out.")

    except dns.resolver.NoAnswer:
        data = {"name": domain, "rdtype": "None", "ttl": "None", "address": ["None"]}
        return data

    except dns.resolver.NoNameservers:
        return print("No nameservers available.")

    except dns.exception.DNSException as e:
        return f"DNS error occurred: {e}"

def resolve_aaaa(domain):
    try:
        resolver = dns.resolver.Resolver()
        resolver.timeout = 3.0
        resolver.lifetime = 5.0
        answer = resolver.resolve(domain, "AAAA")
        address = [rdata.address for rdata in answer]
        data = {"name": str(answer.rrset.name), "rdtype": str(answer.rrset.rdtype), "ttl": answer.rrset.ttl, "address": address}
        return data

    except dns.resolver.NXDOMAIN:
        data = {"name": domain, "rdtype": "NXDOMAIN", "ttl": "NXDOMAIN", "address": ["NXDOMAIN"]}
        return data

    except dns.resolver.Timeout:
        return print("Query timed out.")

    except dns.resolver.NoAnswer:
        data = {"name": domain, "rdtype": "None", "ttl": "None", "address": ["None"]}
        return data

    except dns.resolver.NoNameservers:
        return print("No nameservers available.")

    except dns.exception.DNSException as e:
        return f"DNS error occurred: {e}"


async def resolve(domain, rdtype):
    try:

        resolver = dns.asyncresolver.Resolver()

        answers = await resolver.resolve(domain, rdtype)
        strings = [str(rdata) for rdata in answers]
        return domain, rdtype, strings
     
    except dns.exception.Timeout:
        return domain, rdtype, ["Timeout"]

    except dns.resolver.NXDOMAIN:
        return domain, rdtype, [None]

    except Exception as e:
        return domain, rdtype, [None]

async def query_records(domain):
    rdtypes = ["MX","NS","A","AAAA","SOA","DNSKEY","TXT"]

    tasks = [
        resolve(domain, rdtype)
        for rdtype in rdtypes
    ]

    results = await asyncio.gather(*tasks)
    data = {"domain": domain}
    for item in results:
        match item[1]:
            case "A":
                data["A Record"] = item[2]
            case "AAAA":
                data["AAAA Record"] = item[2]
            case "MX":
                data["MX Record"] = item[2]
            case "NS":
                data["NS Record"] = item[2]
            case "SOA":
                data["SOA Record"] = item[2]
            case "TXT":
                data["TXT Records"] = item[2]
            case "DNSKEY":
                data["DNSKEY"] = item[2]

    return data

def searchTXT(domain):
    txt_records = []
    try:
        answers = dns.resolver.resolve(domain, 'TXT')
        for rdata in answers:
            txt_records.append(rdata.to_text()[1:-1])
        return txt_records
    except Exception as e:
        return None


