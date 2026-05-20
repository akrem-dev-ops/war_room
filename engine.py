import asyncio
import aiohttp
import json
import os
import re
import random
import time
import queue
import subprocess
import hashlib
from typing import List, Tuple, Optional, Dict
from bs4 import BeautifulSoup
from urllib.parse import urlparse

class AdvancedOsintEngine:
    def __init__(self, target_data: dict, result_queue: queue.Queue = None):
        self.username = target_data.get("username", "")
        self.email_input = target_data.get("email", "")
        self.phone = target_data.get("phone", "")
        self.social_urls = [url for url in [target_data.get("instagram"), target_data.get("facebook"), target_data.get("tiktok")] if url]
        self.image_path = target_data.get("image_path", "")
        self.image_url = target_data.get("image_url", "")
        self.face_engine = target_data.get("face_engine", "search4faces")
        self.scan_mode = target_data.get("scan_mode", "quick")
        self.extra_dorks = target_data.get("extra_dorks", [])
        self.result_queue = result_queue
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15"
        ]
        self.sites = self.load_sites()
        self.found_profiles = []
        self.all_emails = set()
        self.all_phones = set()
        self.all_locations = []
        self.all_images = []
        self.google_results = []
        self.email_breaches = {}
        self.holehe_results = {}
        self.verified_emails = []

    def load_sites(self):
        json_path = os.path.join(os.path.dirname(__file__), "data.json")
        if not os.path.exists(json_path):
            raise FileNotFoundError("data.json not found.")
        with open(json_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        sites = []
        for name, info in raw.items():
            if "urlMain" not in info:
                continue
            url_tpl = info["urlMain"]
            if "{}" not in url_tpl:
                url_tpl = url_tpl.rstrip("/") + "/{}"
            error_msg = info.get("errorMsg", "Not Found")
            if isinstance(error_msg, dict):
                error_msg = error_msg.get("errorMsg", "Not Found")
            if isinstance(error_msg, list):
                error_msg = error_msg[0] if error_msg else "Not Found"
            sites.append((name, url_tpl, error_msg))
        return sites

    async def fetch(self, session, url, timeout=5):
        headers = {"User-Agent": random.choice(self.user_agents)}
        try:
            async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=timeout)) as resp:
                if resp.status == 200:
                    return await resp.text()
        except:
            pass
        return None

    async def extract_meta(self, html, base_url):
        data = {"emails": [], "phones": [], "location": None, "image": None, "real_name": None}
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        raw_emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", html)
        personal = [e for e in raw_emails if not any(x in e.lower() for x in ['noreply','no-reply','feedback','sentry','example','test','ingest'])]
        data["emails"] = list(set(personal))[:2]
        phones = re.findall(r"\+[\d]{1,3}[\d\s\-\(\)]{6,14}\d", html)
        data["phones"] = [p.strip() for p in phones][:2]
        loc_patterns = [r"(?:location|from|lives in)\s*[:\-]?\s*([A-Za-z\s,]+?)(?:<|\.|\,|\n)"]
        for pat in loc_patterns:
            match = re.search(pat, text, re.IGNORECASE)
            if match:
                loc = match.group(1).strip()
                if 3 < len(loc) < 30 and not any(kw in loc.lower() for kw in ['api','script','prototype','local','pathname','href']):
                    data["location"] = loc
                    break
        title_tag = soup.find("title")
        if title_tag:
            title = title_tag.get_text(strip=True)
            name_match = re.search(r"([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)", title)
            if name_match:
                data["real_name"] = name_match.group(1)
        og_image = soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            img_url = og_image["content"]
            if img_url.startswith("//"):
                img_url = "https:" + img_url
            elif img_url.startswith("/"):
                parsed = urlparse(base_url)
                img_url = f"{parsed.scheme}://{parsed.netloc}{img_url}"
            data["image"] = img_url
        if not data["image"]:
            imgs = soup.find_all("img")
            for img in imgs:
                src = img.get("src")
                if src and ("avatar" in src.lower() or "profile" in src.lower()):
                    if src.startswith("//"):
                        src = "https:" + src
                    elif src.startswith("/"):
                        parsed = urlparse(base_url)
                        src = f"{parsed.scheme}://{parsed.netloc}{src}"
                    data["image"] = src
                    break
        return data

    async def check_site(self, session, sem, name, url_tpl, nf_text):
        url = url_tpl.format(self.username) if self.username else ""
        if not url:
            return None
        async with sem:
            html = await self.fetch(session, url)
            if not html:
                return None
            if nf_text.lower() in html.lower():
                return None
            extra = await self.extract_meta(html, url)
            return {"site": name, "url": url, **extra}

    # ------------------- Email Permutation Genius -------------------
    def generate_all_email_permutations(self):
        """
        Generate extensive email candidates from username.
        Handles reversed names, initials, separators.
        """
        if not self.username:
            return []
        # Split username into parts (space, dot, underscore)
        raw_parts = re.split(r'[\s._\-]+', self.username)
        parts = [p.lower() for p in raw_parts if p]
        if not parts:
            return [self.username.lower() + "@gmail.com"]
        candidates = set()
        domains = ["gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "protonmail.com", "icloud.com", "mail.com", "yandex.com"]
        # Basic: first part alone
        first = parts[0]
        last = parts[-1] if len(parts) >= 2 else ""
        # Add all parts concatenated in different orders
        for dom in domains:
            # direct: first.last, first_last, firstlast, lastfirst, etc.
            if last:
                candidates.add(f"{first}.{last}@{dom}")
                candidates.add(f"{first}_{last}@{dom}")
                candidates.add(f"{first}{last}@{dom}")
                candidates.add(f"{last}.{first}@{dom}")
                candidates.add(f"{last}_{first}@{dom}")
                candidates.add(f"{last}{first}@{dom}")
                # initials
                candidates.add(f"{first[0]}.{last}@{dom}")
                candidates.add(f"{first}.{last[0]}@{dom}")
                candidates.add(f"{last}.{first[0]}@{dom}")
                candidates.add(f"{last[0]}.{first}@{dom}")
            # only first name
            candidates.add(f"{first}@{dom}")
            # all parts joined without separator
            joined = "".join(parts)
            candidates.add(f"{joined}@{dom}")
            # reversed joined
            if len(parts) > 1:
                rev_joined = "".join(reversed(parts))
                candidates.add(f"{rev_joined}@{dom}")
        # Add numeric variations (minimal)
        base_list = list(candidates)
        for email in base_list[:5]:
            user, domain = email.split('@')
            candidates.add(f"{user}123@{domain}")
            candidates.add(f"{user}1@{domain}")
        return list(candidates)[:25]   # Limit to 25 smart guesses

    def run_holehe_sync(self, email):
        try:
            result = subprocess.run(["holehe", email, "--only-used"], capture_output=True, text=True, timeout=20)
            if result.returncode != 0:
                return []
            sites = []
            for line in result.stdout.splitlines():
                if "[+]" in line:
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        sites.append(parts[1])
            return sites
        except:
            return []

    def check_email_permutations_sync(self):
        emails_to_check = set()
        if self.email_input:
            emails_to_check.add(self.email_input)
        if self.username:
            emails_to_check.update(self.generate_all_email_permutations())
        # Also add any emails found in profiles
        emails_to_check.update(self.all_emails)
        emails_to_check = list(emails_to_check)[:20]   # Max 20
        for email in emails_to_check:
            sites = self.run_holehe_sync(email)
            if sites:
                self.verified_emails.append((email, sites))
                self.holehe_results[email] = sites
                if self.result_queue:
                    self.result_queue.put(("email_found", {"email": email, "sites": sites}))

    async def run_scan(self, concurrency=20):
        # Phase 1: Username scan
        if self.username:
            sem = asyncio.Semaphore(concurrency)
            async with aiohttp.ClientSession() as session:
                tasks = [self.check_site(session, sem, n, tpl, nf) for n, tpl, nf in self.sites]
                for coro in asyncio.as_completed(tasks):
                    res = await coro
                    if res:
                        self.found_profiles.append(res)
                        self.all_emails.update(res["emails"])
                        self.all_phones.update(res["phones"])
                        if res["location"]: self.all_locations.append(res["location"])
                        if res["image"]: self.all_images.append(res["image"])
                        if self.result_queue: self.result_queue.put(("found", res))
        # Phase 2: Email verification
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, self.check_email_permutations_sync)
        # Phase 3: Phone lookup
        if self.phone:
            await self.lookup_phone(self.phone)
        # Phase 4: Google Dorks + extra dorks
        await self.run_google_dorks()
        # Phase 5: Face search (deep mode only)
        if self.scan_mode == "deep" and (self.image_path or self.image_url):
            await loop.run_in_executor(None, self.face_search)
        return self.found_profiles

    async def lookup_phone(self, phone):
        try:
            import phonenumbers
            x = phonenumbers.parse(phone, None)
            country = phonenumbers.region_code_for_number(x)
            carrier = phonenumbers.carrier.name_for_number(x, "en") or "Unknown"
            location = phonenumbers.geocoder.description_for_number(x, "en") or "Unknown"
            info = f"Country: {country}, Carrier: {carrier}, Location: {location}"
            if self.result_queue: self.result_queue.put(("phone_info", {"phone": phone, "info": info}))
        except: pass

    async def run_google_dorks(self):
        term = self.username or self.email_input
        if not term: return
        try:
            from googlesearch import search
            for url in search(f'"{term}"', num_results=5, lang="en", sleep_interval=1):
                self.google_results.append(url)
        except: pass

    def face_search(self):
        # Placeholder for face search (uses search4faces if installed)
        if not self.image_path and not self.image_url:
            return
        try:
            from search4faces import Search4Faces
            s = Search4Faces()
            res = None
            if self.image_url:
                res = s.by_url(self.image_url)
            elif self.image_path:
                res = s.by_file(self.image_path)
            if res and res.get("results"):
                for r in res["results"][:5]:
                    self.google_results.append(str(r))
        except ImportError:
            pass

    def check_hibp(self, email):
        try:
            import requests as req
            resp = req.get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}", headers={"User-Agent":"WarRoom"}, timeout=5)
            if resp.status_code == 200:
                return resp.json()
        except: pass
        return []

    # ---- Geo / Visualization helpers ----
    def get_spread_coordinates(self, site_name):
        hash_bytes = hashlib.md5(site_name.encode()).digest()
        lat = 20 + (hash_bytes[0] / 255.0) * 50
        lon = -120 + (hash_bytes[1] / 255.0) * 180
        return lat, lon

    def country_from_url(self, url):
        try:
            domain = urlparse(url).netloc
            tld = domain.split('.')[-1].lower()
            tld_map = {'de':'DE','fr':'FR','uk':'GB','ru':'RU','jp':'JP','br':'BR','it':'IT','es':'ES','pl':'PL','cz':'CZ','in':'IN','ca':'CA','au':'AU','nl':'NL','se':'SE'}
            code = tld_map.get(tld)
            if not code:
                import pycountry
                try: code = pycountry.countries.lookup(f".{tld}").alpha_2
                except: pass
            if code:
                c = pycountry.countries.get(alpha_2=code)
                return (0.0, 0.0, code, c.name if c else tld.upper())
        except: pass
        return None

    def get_country_flag(self, code):
        if not code: return "🏳️"
        return "".join(chr(ord(c)+127397) for c in code.upper())