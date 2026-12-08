# DNS Record Scanner

A Python command-line utility for querying DNS records and exporting results. Built with dnspython.

## Installation

Requires Python 3.9 or newer and network access to a DNS resolver.

```sh
python -m pip install -r requirements.txt
```

## Usage

```sh
python scanner.py example.com
python scanner.py example.com --resolver 1.1.1.1
python scanner.py example.com --json results.json
```

Queries A, AAAA, MX, NS, TXT, CNAME, SOA, CAA and TXT at `_dmarc.<domain>`. Displays record values, TTLs and query status. Distinguishes missing records, nonexistent names, timeouts and other DNS errors.

## Limitations

This tool performs recursive DNS lookups, not zone transfers or subdomain enumeration. Results depend on the selected resolver and its cache. DMARC output is a raw TXT lookup, not policy validation; SPF records appear under TXT. TTLs may reflect remaining cache lifetime.

## Skills demonstrated

DNS record types, recursive resolution, Python CLI development, exception handling and JSON serialization.

## Example Output

Successful DNS record scan of google.com.

![DNS Scanner Demo](./dns-scanner-demo.png.png)
