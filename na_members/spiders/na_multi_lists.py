import re
import scrapy

class NAMultiListsSpider(scrapy.Spider):
    name = "na_multi_lists"
    allowed_domains = ["na.gov.pk"]

    start_urls = [
        "https://na.gov.pk/en/all_members_print.php",
        "https://na.gov.pk/en/all-members.php",
        "https://na.gov.pk/en/members_listing.php?party=135",
        "https://na.gov.pk/en/members_listing.php?party=136",
        "https://na.gov.pk/en/index.php",
        "https://na.gov.pk/en/members_listing.php?party=140",
        "https://na.gov.pk/en/members_listing.php?party=143",
        "https://na.gov.pk/en/members_listing.php?party=142",
        "https://na.gov.pk/en/members_listing.php?party=148",
        "https://na.gov.pk/en/members_listing.php?party=135",
        "https://na.gov.pk/en/members_listing.php?party=136",
        "https://na.gov.pk/en/members_listing.php?party=137",
        "https://na.gov.pk/en/members_listing.php?party=139",
        "https://na.gov.pk/en/members_listing.php?party=141",
        "https://na.gov.pk/en/members_listing.php?party=144",
        "https://na.gov.pk/en/members_listing.php?party=146",
        "https://na.gov.pk/en/members_listing.php?party=147",
        "https://na.gov.pk/en/mna_list.php?list=khyber",
        "https://na.gov.pk/en/cmen.php?type=2",
    ]

    def parse(self, response):
        url = response.url
        if url.endswith("/index.php"):
            yield response.follow(
                "https://na.gov.pk/en/all-members.php",
                callback=self.parse_standard,
                cb_kwargs={"list_type": "all_members"},
            ); return

        if "all_members_print.php" in url:
            yield from self.parse_print(response, list_type="all_members"); return
        if "all-members.php" in url:
            yield from self.parse_standard(response, list_type="all_members"); return
        if "members_listing.php" in url and "party=135" in url:
            yield from self.parse_party_listing(response, list_type="party_135"); return
        if "members_listing.php" in url and "party=136" in url:
            yield from self.parse_party_listing(response, list_type="party_136"); return

        rows = response.xpath("//table//tr[td]")
        if rows:
            yield from self._parse_rows_like_print(rows, list_type="all_members")
        else:
            yield from self._parse_rows_like_standard(response, list_type="all_members")

    def parse_print(self, response, list_type):
        rows = response.xpath("//table//tr[td]")
        if not rows:
            yield from self.parse_standard(response, list_type=list_type); return
        yield from self._parse_rows_like_print(rows, list_type=list_type)

    def parse_standard(self, response, list_type):
        yield from self._parse_rows_like_standard(response, list_type=list_type)

    def parse_party_listing(self, response, list_type):
        rows = response.xpath("//table//tr[td]")
        if rows:
            yield from self._parse_rows_like_print(rows, list_type=list_type); return
        yield from self._parse_rows_like_standard(response, list_type=list_type)

    def _parse_rows_like_print(self, rows, list_type):
        for tr in rows:
            tds = tr.xpath("./td")
            if len(tds) < 6:
                continue
            constituency = self._clean(tds[1].xpath(".//text()").getall())
            name = self._clean(tds[2].xpath(".//text()").getall())
            party = self._clean(tds[3].xpath(".//text()").getall())
            address = self._clean(tds[4].xpath(".//text()").getall())
            phone = self._extract_phone(self._clean(tds[5].xpath(".//text()").getall()))
            if not (constituency or name or party):
                continue
            yield {
                "list_type": list_type,
                "Constituency": constituency,
                "Name": name,
                "Party": party,
                "Address (Permanent/Local)": address,
                "Phone": phone,
            }

    def _parse_rows_like_standard(self, response, list_type):
        blocks = response.xpath("//table//tr[td] | //div[contains(@class,'table') or contains(@class,'row')]")
        for blk in blocks:
            texts = self._clean(blk.xpath(".//text()").getall())
            if not texts:
                continue
            constituency = self._match_constituency(texts)
            name = self._match_name(texts)
            party = self._match_party(texts)
            phone = self._extract_phone(" ".join(texts))
            address = self._guess_address(texts)
            if constituency and name:
                yield {
                    "list_type": list_type,
                    "Constituency": constituency,
                    "Name": name,
                    "Party": party,
                    "Address (Permanent/Local)": address,
                    "Phone": phone,
                }

    # --- text utils ---
    def _clean(self, parts):
        txt = " ".join(p.strip() for p in parts if p and p.strip())
        return re.sub(r"\s{2,}", " ", txt).strip()

    def _extract_phone(self, txt):
        cand = re.findall(r"(?:\+?92[-\s]?)?(?:\(?0?\d{2,3}\)?[-\s]?)?\d{3}[-\s]?\d{4,}", txt)
        return cand[0] if cand else ""

    def _match_constituency(self, texts):
        joined = " ".join(texts)
        m = re.search(r"\bNA-\d+\s*[A-Za-z-]*\b", joined, re.I)
        return m.group(0).strip() if m else ""

    def _match_name(self, texts):
        joined = " ".join(texts)
        m = re.search(r"\b(Mr|Ms|Mrs|M/s|Dr|Mian|Syed|Sardar|Malik|Ch\.)\.?\s+[A-Z][^\d|,;]+", joined)
        return m.group(0).strip() if m else ""

    def _match_party(self, texts):
        joined = " ".join(texts)
        m = re.search(r"\b(PPP|PML\(N\)|PML\(Q\)|PTI|SIC|MQM-P|JUI-F|ANP|BNP|IND|[A-Z]{2,}(?:\([A-Z-]+\))?)\b", joined)
        return m.group(0) if m else ""

    def _guess_address(self, texts):
        joined = " ".join(texts)
        joined = re.sub(r"\bNA-\d+\s*[A-Za-z-]*\b", " ", joined)
        joined = re.sub(r"\b(Mr|Ms|Mrs|M/s|Dr|Mian|Syed|Sardar|Malik|Ch\.)\.?\s+[A-Z][^\d|,;]+", " ", joined)
        joined = re.sub(r"\b(PPP|PML\(N\)|PML\(Q\)|PTI|SIC|MQM-P|JUI-F|ANP|BNP|IND|[A-Z]{2,}(?:\([A-Z-]+\))?)\b", " ", joined)
        joined = re.sub(r"(?:\+?92[-\s]?)?(?:\(?0?\d{2,3}\)?[-\s]?)?\d{3}[-\s]?\d{4,}", " ", joined)
        return re.sub(r"\s{2,}", " ", joined).strip()
