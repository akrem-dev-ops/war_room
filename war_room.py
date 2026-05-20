import pygame
import math
import sys
import threading
import asyncio
import os
import queue
import random
from engine import AdvancedOsintEngine

SCREEN_W, SCREEN_H = 1400, 900
BG = (0,0,0)
GREEN = (0,255,0)
RED = (255,0,0)
WHITE = (255,255,255)
CYAN = (0,255,255)
YELLOW = (255,255,0)

class WarRoomUI:
    def __init__(self, target_data):
        pygame.init()
        self.fullscreen = target_data.get("fullscreen", False)
        if self.fullscreen:
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.RESIZABLE)
        pygame.display.set_caption("OSINT Digital War Room - Developed by Akrem Chikhaoui")
        self.clock = pygame.time.Clock()
        self.target_data = target_data
        self.result_queue = queue.Queue()
        self.engine = AdvancedOsintEngine(target_data, result_queue=self.result_queue)
        self.scan_running = False
        self.scan_finished = False
        self.found_profiles = []
        self.map_points = []
        self.font_s = pygame.font.SysFont("courier", 14)
        self.font_m = pygame.font.SysFont("courier", 18)
        self.font_l = pygame.font.SysFont("courier", 28, bold=True)
        # Sound
        self.ping_sound = None
        self.alert_sound = None
        try:
            pygame.mixer.init()
            ping_path = os.path.join(os.path.dirname(__file__), "ping.wav")
            alert_path = os.path.join(os.path.dirname(__file__), "alert.wav")
            if os.path.exists(ping_path): self.ping_sound = pygame.mixer.Sound(ping_path)
            if os.path.exists(alert_path): self.alert_sound = pygame.mixer.Sound(alert_path)
        except: pass
        # Map
        self.map_img = None
        try:
            mp = os.path.join(os.path.dirname(__file__), "world_map.png")
            if os.path.exists(mp):
                self.map_img = pygame.image.load(mp)
                self.map_img = pygame.transform.scale(self.map_img, (SCREEN_W, SCREEN_H))
        except: pass
        self.radar_c = (SCREEN_W//2, SCREEN_H//2)
        self.radar_r = 250
        self.angle = 0
        self.recent_sites = []
        self.verified_emails_display = []
        self.phone_info = ""

    def draw_bg(self):
        if self.map_img: self.screen.blit(self.map_img, (0,0))
        else: self.screen.fill(BG)

    def latlon_to_xy(self, lat, lon):
        min_lat,max_lat = -60,80; min_lon,max_lon = -170,180
        x = (lon-min_lon)/(max_lon-min_lon)*SCREEN_W
        y = SCREEN_H - (lat-min_lat)/(max_lat-min_lat)*SCREEN_H
        return int(x),int(y)

    def draw_map_points(self):
        for lat,lon,cc,name in self.map_points:
            x,y = self.latlon_to_xy(lat,lon)
            pygame.draw.circle(self.screen, RED, (x,y), 6)
            pulse = int(10+4*math.sin(self.angle*5))
            pygame.draw.circle(self.screen, RED, (x,y), pulse, 1)
            flag = self.engine.get_country_flag(cc) if cc else "🏳️"
            self.screen.blit(self.font_s.render(flag,True,WHITE),(x+10,y-10))
            self.screen.blit(self.font_s.render(name[:15],True,WHITE),(x+10,y+5))

    def draw_radar(self):
        cx,cy = self.radar_c
        for r in range(50, self.radar_r+1,50):
            pygame.draw.circle(self.screen,(0,50,0),(cx,cy),r,1)
        ex = cx + self.radar_r*math.cos(self.angle)
        ey = cy + self.radar_r*math.sin(self.angle)
        pygame.draw.line(self.screen,GREEN,(cx,cy),(ex,ey),2)

    def draw_status(self):
        y=20
        display = self.target_data.get("username") or self.target_data.get("email") or "Target"
        self.screen.blit(self.font_l.render(f"TARGET: {display}",True,CYAN),(20,y)); y+=40
        self.screen.blit(self.font_m.render("Developed by Akrem Chikhaoui",True,YELLOW),(20,y)); y+=30
        state = "IDLE"
        if self.scan_running and not self.scan_finished: state = "SCANNING..."
        elif self.scan_finished: state = f"SCAN COMPLETE - {len(self.found_profiles)} profiles"
        self.screen.blit(self.font_l.render(state,True,GREEN if self.scan_running else WHITE),(20,y)); y+=40
        for lbl,val in [("Profiles",len(self.found_profiles)),("Emails",len(self.engine.all_emails)),
                        ("Phones",len(self.engine.all_phones)),("Google Dorks",len(self.engine.google_results)),
                        ("Verified Emails",len(self.engine.verified_emails))]:
            self.screen.blit(self.font_m.render(f"{lbl}: {val}",True,WHITE),(20,y)); y+=25
        if self.phone_info:
            self.screen.blit(self.font_m.render(f"Phone: {self.phone_info}",True,WHITE),(20,y)); y+=25
        y+=10
        self.screen.blit(self.font_m.render("Recent Finds:",True,CYAN),(20,y)); y+=25
        for site in self.recent_sites[-10:]:
            self.screen.blit(self.font_s.render(f"  [+] {site}",True,(200,200,200)),(20,y)); y+=18
        if self.verified_emails_display:
            y+=5
            self.screen.blit(self.font_m.render("Email Discoveries:",True,CYAN),(20,y)); y+=25
            for email,cnt,sites in self.verified_emails_display[-6:]:
                site_list = sites if isinstance(sites,list) else []
                site_str = ", ".join(site_list[:5]) if site_list else "unknown"
                self.screen.blit(self.font_s.render(f"  {email} ({cnt}): {site_str}",True,(150,255,150)),(20,y)); y+=18

    def process_queue(self):
        try:
            while True:
                msg = self.result_queue.get_nowait()
                if msg[0] == "found":
                    p = msg[1]
                    lat,lon,cc,cn = 0,0,None,None
                    f = self.engine.country_from_url(p['url'])
                    if f: lat,lon,cc,cn = f
                    if lat==0 and lon==0: lat,lon = self.engine.get_spread_coordinates(p['site'])
                    self.map_points.append((lat,lon,cc,p['site']))
                    self.recent_sites.append(p['site'])
                    if self.ping_sound: self.ping_sound.play()
                elif msg[0] == "email_found":
                    d = msg[1]
                    sites = d.get("sites",[])
                    if not isinstance(sites,list): sites = []
                    self.verified_emails_display.append((d["email"], len(sites), sites))
                    if self.ping_sound: self.ping_sound.play()
                elif msg[0] == "phone_info":
                    self.phone_info = msg[1]["info"]
        except queue.Empty:
            pass

    def start_scan(self):
        if self.scan_running: return
        self.scan_running = True
        def bg():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.engine.run_scan())
            self.scan_finished = True
            if self.alert_sound: self.alert_sound.play()
            self.generate_pdf()
        threading.Thread(target=bg, daemon=True).start()

    def generate_pdf(self):
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page(); pdf.set_auto_page_break(1,15)
        pdf.set_text_color(0,0,0)
        pdf.set_font("Helvetica","B",18)
        pdf.cell(0,10,f"CLASSIFIED DOSSIER - {self.target_data.get('username', 'Target')}", ln=1, align="C")
        pdf.set_font("Helvetica","I",12)
        pdf.cell(0,10,"Developed by Akrem Chikhaoui", ln=1, align="C"); pdf.ln(5)
        pdf.set_font("Helvetica","B",14)
        pdf.cell(0,10,"1. EXECUTIVE SUMMARY", ln=1)
        pdf.set_font("Helvetica","",10)
        pdf.cell(0,6,f"Profiles found: {len(self.found_profiles)}", ln=1)
        pdf.cell(0,6,f"Emails discovered: {len(self.engine.all_emails)}", ln=1)
        pdf.cell(0,6,f"Phone info: {self.phone_info or 'N/A'}", ln=1)
        pdf.ln(5)
        pdf.set_font("Helvetica","B",14)
        pdf.cell(0,10,"2. DIGITAL FOOTPRINT", ln=1)
        pdf.set_font("Helvetica","",10)
        for p in self.found_profiles:
            pdf.cell(0,6,f"{p['site']}: {p['url']}", ln=1)
            if p.get('real_name'): pdf.cell(0,6,f"   Name: {p['real_name']}", ln=1)
            if p.get('location'): pdf.cell(0,6,f"   Location: {p['location']}", ln=1)
            pdf.ln(2)
        if self.engine.verified_emails:
            pdf.ln(5)
            pdf.set_font("Helvetica","B",14)
            pdf.cell(0,10,"3. CONTACT INFORMATION", ln=1)
            pdf.set_font("Helvetica","",10)
            for email, sites in self.engine.verified_emails:
                site_list = sites if isinstance(sites,list) else []
                pdf.cell(0,6,f"Email: {email} found on: {', '.join(site_list[:10])}", ln=1)
        pdf.output("CLASSIFIED_DOSSIER.pdf")

    def run(self):
        running = True
        while running:
            self.draw_bg()
            for e in pygame.event.get():
                if e.type == pygame.QUIT: running=False
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE: running=False
                    elif e.key == pygame.K_f:   # toggle fullscreen
                        self.fullscreen = not self.fullscreen
                        if self.fullscreen:
                            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
                        else:
                            self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.RESIZABLE)
            if self.scan_running: self.process_queue()
            self.angle += 0.03
            self.draw_radar()
            self.draw_map_points()
            self.draw_status()
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()