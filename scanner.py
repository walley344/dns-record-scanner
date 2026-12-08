import argparse
import json
import ipaddress
import dns.name
import dns.resolver
import dns.exception

RECORD_TYPES = ('A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA', 'CAA')


def scan(domain, resolver):
    results = {}
    queries = [(kind, domain, kind) for kind in RECORD_TYPES]
    queries.append(('DMARC', '_dmarc.' + domain, 'TXT'))
    for label, name, kind in queries:
        try:
            answer = resolver.resolve(name, kind, search=False)
            results[label] = {
                'status': 'OK', 'ttl': answer.rrset.ttl,
                'records': [record.to_text() for record in answer]
            }
        except dns.resolver.NXDOMAIN:
            results[label] = {'status': 'NXDOMAIN', 'records': []}
        except dns.resolver.NoAnswer:
            results[label] = {'status': 'NO_RECORD', 'records': []}
        except dns.exception.Timeout:
            results[label] = {'status': 'TIMEOUT', 'records': []}
        except dns.exception.DNSException as exc:
            results[label] = {'status': 'ERROR', 'records': [], 'error': str(exc)}
    return results


def main():
    parser = argparse.ArgumentParser(description='Scan public DNS records.')
    parser.add_argument('domain', help='Domain name, e.g. example.com')
    parser.add_argument('--resolver', help='Custom DNS resolver IP address')
    parser.add_argument('--json', metavar='FILE', help='Export results to JSON')
    args = parser.parse_args()
    try:
        domain = dns.name.from_text(args.domain.strip()).to_text()
        if domain == '.' or any(c in args.domain for c in '/:@ '):
            raise ValueError('Enter a domain name, not a URL.')
        resolver = dns.resolver.Resolver()
        if args.resolver:
            resolver.nameservers = [str(ipaddress.ip_address(args.resolver))]
    except (ValueError, dns.exception.DNSException) as exc:
        parser.error(str(exc))
    resolver.timeout = 2
    resolver.lifetime = 5
    results = scan(domain, resolver)
    print(f'DNS scan: {domain}')
    for kind, result in results.items():
        print(f'\n[{kind}] {result["status"]}')
        if 'ttl' in result:
            print(f'  TTL: {result["ttl"]} seconds')
        for record in result['records']:
            print(f'  {record}')
        if 'error' in result:
            print(f'  {result["error"]}')
    if args.json:
        try:
            with open(args.json, 'w', encoding='utf-8') as file:
                json.dump({'domain': domain, 'records': results}, file, indent=2)
        except OSError as exc:
            parser.exit(1, f'Export failed: {exc}\n')
        print(f'\nSaved to {args.json}')


if __name__ == '__main__':
    main()
