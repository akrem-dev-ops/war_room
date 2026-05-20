# 🕵️ war_room

**Developed by Akrem Chikhaoui**

> An advanced, cinematic open-source intelligence (OSINT) investigation platform that turns raw usernames, emails, phone numbers, social links, and even images into a full interactive classified dossier — complete with live radar, sound effects, world map, and automatic PDF report generation.

---

## 📖 Overview

war_room is not just another username checker. It's a **fully interactive command center** that combines a powerful OSINT engine with a Hollywood-style visual dashboard. The tool scans over **480 websites**, validates emails with **Holehe** and **Have I Been Pwned**, performs deep **Google Dorking**, extracts metadata from public pages, and even runs **face searches** using specialized engines (Search4Faces, Yandex, Google Lens).

The moment you press "INITIATE SCAN", the War Room comes alive:

- A rotating radar overlays a dark world map.
- Red blips appear in real-time as accounts are discovered.
- Sound alerts play for every new find.
- A professional PDF dossier is generated automatically at the end.

---

## ✨ Key Features

### 🔍 Intelligence Gathering
- **Username Enumeration** – Scan 480+ websites (powered by Sherlock's data) to find where a target username exists.
- **Email Verification** – Generate intelligent email permutations from the username (including reversed names and initials) and verify them with Holehe.
- **Breach Detection** – Check every discovered email against Have I Been Pwned to reveal past data breaches.
- **Phone Intelligence** – Parse phone numbers to extract country, carrier, and geographical location.
- **Google Dorking** – Automatically run advanced search queries to uncover hidden documents and profiles.
- **Social Link Extraction** – Provided an Instagram, Facebook, or TikTok URL, the engine will attempt to extract public profile pictures, names, and locations.
- **Face Search (Deep Mode)** – Use Search4Faces, Yandex Images, or Google Lens to find where a target face appears online.

### 🎮 Cinematic Interface
- **Live Radar & World Map** – A spinning radar scans the globe. Each discovered profile appears as a pulsing red dot with its country flag.
- **Real-time Updates** – The dashboard updates instantly as the scan progresses; no waiting until the end.
- **Sound Effects** – Configurable `ping.wav` on every discovery and `alert.wav` when the scan completes.
- **Toggle Fullscreen** – Press `F` to switch between windowed and fullscreen modes.
- **Cyberpunk Aesthetic** – Green-on-black terminal style with neon accents, designed for a true cybersecurity feel.

### 📄 Professional Reporting
- **Classified PDF Dossier** – Automatically generated at the end of each scan.
- **Structured Sections** – Executive Summary, Digital Footprint, Contact Information, Face Search Results.
- **Black & White** – Clean, printer-friendly design.
- **Ready for Sharing** – The PDF can be opened directly from the control panel.

### 🧪 Scan Modes
- **Quick Mode** – Runs the username scan and email verification only. Ideal for a fast overview.
- **Deep Mode** – Adds Google Dorking, public source email mining (GitHub, Pastebin), and face search. Takes longer but delivers maximum intelligence.

---

## 📸 Screenshots

Here's a preview of the tool in action:

| Input & Configuration | War Room Dashboard |
| :---: | :---: |
| ![Input Screen](screenshots/Screenshot%201.png) | ![War Room](screenshots/Screenshot%202.png) |

| Deep Scan Results | PDF Dossier |
| :---: | :---: |
| ![Results](screenshots/Screenshot%203.png) | ![PDF Report](screenshots/Screenshot%204.png) |

| Fullscreen Mode |
| :---: |
| ![Fullscreen](screenshots/Screenshot%205.png) |

*Tip: click on any image to view it in full size.*

---

## 🛠️ Technologies & Libraries

| Category | Tools |
|---|---|
| **Core Language** | Python 3.10+ |
| **Async Engine** | aiohttp, asyncio |
| **Visual Dashboard** | Pygame 2 |
| **PDF Generation** | fpdf2 |
| **Email Verification** | Holehe, Have I Been Pwned API |
| **Phone Parsing** | phonenumbers |
| **Web Scraping** | BeautifulSoup4, Playwright |
| **Search** | googlesearch-python, Search4Faces |
| **Geolocation** | pycountry, geopy |
| **GUI** | Tkinter (ttk) |

---

## 📦 Installation

### 1. Clone the repository
```bash
git clone https://github.com/akremchikhaoui/war_room.git
cd war_room
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```
(Make sure you have the `requirements.txt` file provided in this repo.)

### 3. Install Playwright browsers
```bash
playwright install chromium
```

### 4. (Optional) Face Search
```bash
pip install search4faces
```

### 5. Prepare assets
Place the following files in the project folder:

- `data.json` – Sherlock's site list (download from the Sherlock repository).
- `alert.wav` and `ping.wav` – Sound effects (any short `.wav` files you like).
- `world_map.png` – A high-quality equirectangular world map (1400×900 recommended).

---

## 🚀 Quick Start

```bash
python main.py
```

1. Fill in the **Basic Info** tab with a username, email, or phone number.
2. (Optional) Provide social links or an image for face search in the other tabs.
3. Choose **Quick** or **Deep** scan mode.
4. Press **INITIATE SCAN**.
5. Watch the War Room come alive.
6. When the scan finishes, press **Open PDF** to view the dossier.

---

## 📂 Project Structure

```
war_room/
├── main.py            # Modern Tkinter input interface
├── engine.py          # Core OSINT engine (async scanner, email gen, holehe, etc.)
├── war_room.py        # Pygame cinematic dashboard
├── data.json          # 480+ websites to scan (from Sherlock)
├── alert.wav          # Sound effect (optional)
├── ping.wav           # Sound effect (optional)
├── world_map.png      # Background map (optional)
├── screenshots/       # Project screenshots
├── README.md
└── requirements.txt
```

---

## ⚠️ Disclaimer

This tool is intended for ethical and educational purposes only.

- Only scan targets you own or have explicit permission to investigate.
- Respect the privacy of others and the terms of service of the platforms you query.
- The developer assumes no liability for any misuse of this software.

---

## 🤝 Contributing

Pull requests are welcome! If you have ideas for new modules, UI improvements, or additional data sources, feel free to open an issue or submit a PR.

---

## 📜 License

This project is licensed under the MIT License – see the `LICENSE` file for details.

---

## 👤 Author

**Akrem Chikhaoui**  
Cybersecurity Enthusiast & OSINT Developer

If you find this project useful, please give it a ⭐ on GitHub – it fuels the radar!
