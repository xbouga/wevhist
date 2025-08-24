import smtplib
import dns.resolver
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, make_msgid, formatdate
from email.mime.base import MIMEBase
from email import encoders
import mimetypes
import socks
import socket
import requests
import os
import time
import re
import sys
import hashlib
import random
import string
import threading
import queue
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

# Codes couleurs ANSI
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'

# Global variables
SERVER_RDNS = None
MX_CACHE = {}
CONFIG = {}
FIXED_USERS = []
SENDER_DOMAINS = []
SMTP_ACCOUNTS = []  # Liste des comptes SMTP (email:password:smtp_server)
VALID_SMTP_ACCOUNTS = []  # Liste des comptes SMTP validés

# Pool de connexions SMTP optimisé avec ROTATION FORCÉE ET PERSISTANCE
SMTP_CONNECTIONS = {}  # Dictionnaire des connexions SMTP actives {email: server_object}
SMTP_CONNECTION_USAGE = {}  # Compteur d'utilisation par connexion {email: count}
SMTP_LOCK = threading.Lock()  # Verrou pour la gestion thread-safe des comptes SMTP
CONNECTION_STATS = {
    'total_connections_created': 0,
    'connections_reused': 0,
    'connections_saved': 0,
    'active_connections': 0,
    'connections_rotated': 0
}

# Connexion SMTP pour le mode normal (non-AUTH)
NORMAL_MODE_CONNECTION = None
NORMAL_MODE_CONNECTION_LOCK = threading.Lock()

# Variables globales pour le comptage
email_counter = 0
success_counter = 0
error_counter = 0
start_time = None
EMAILS_PER_DELAY = 300
DELAY_SECONDS = 1
BCC_BATCHES_BEFORE_PAUSE = 50
BCC_PAUSE_SECONDS = 10

# Variables globales pour la rotation des ports (CORRIGÉES)
current_port_index = 0
port_email_counter = 0
port_error_counter = 0
consecutive_errors = 0
PORT_RANGE_START = 30000
PORT_RANGE_END = 30005
EMAILS_PER_PORT_ROTATION = 50
ERRORS_PER_PORT_ROTATION = 20
max_consecutive_errors = 2000

# Variables globales pour la rotation des domaines
current_domain_index = 0
domain_email_counter = 0

# Variables globales pour le mode AUTH
auth_email_counter = 0
auth_success_counter = 0
auth_error_counter = 0

# Variables globales pour les modes séquentiel et simultané (CORRIGÉES POUR VRAIE ROTATION)
current_smtp_index = 0
smtp_rotation_counter = 0
SMTP_ROTATION_LOCK = threading.Lock()
MAX_CONNECTION_REUSE = 10  # NOUVEAU: Nombre max d'utilisations par connexion avant fermeture forcée

# Variables globales pour la rotation des IPs et headers dynamiques (RENFORCÉES)
IP_POOLS = []
current_ip_index = 0
MAIL_SERVERS_POOL = []
USER_AGENTS_POOL = []
SPAM_ASSASSIN_VERSIONS = []
ANTIVIRUS_ENGINES = []
MTA_VERSIONS = []
CLOUDFLARE_IPS = []
GOOGLE_IPS = []
AMAZON_IPS = []
MICROSOFT_IPS = []
ENTERPRISE_DOMAINS = []

def print_colored(message, color=Colors.WHITE):
    """Affiche un message avec une couleur spécifique"""
    print(f"{color}{message}{Colors.RESET}")

def print_banner():
    """Affiche une bannière de démarrage"""
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════╗
║                   YODA SEND MIX SMTP V4.3                    ║
║      🔄 CONNEXIONS PERSISTANTES + ROTATION INTELLIGENTE     ║
║         Enhanced with MAXIMUM HEADERS & IP Rotation         ║
║            🚀 RÉUTILISATION OPTIMALE DES CONNEXIONS 🚀      ║
║            🛡️ MAXIMUM ANTI-SPAM HEADERS PROTECTION 🛡️       ║
║          📧 MODE PERSISTANT POUR PERFORMANCE MAXIMALE      ║
╚══════════════════════════════════════════════════════════════╝
{Colors.RESET}
    """
    print(banner)

def print_connection_pool_stats():
    """Affiche les statistiques du pool de connexions SMTP avec rotation"""
    with SMTP_LOCK:
        stats = f"""
{Colors.BOLD}{Colors.GREEN}┌─ STATISTIQUES POOL DE CONNEXIONS SMTP (PERSISTANTES) ───────┐{Colors.RESET}
{Colors.CYAN}│ 🔗 Connexions totales créées     : {CONNECTION_STATS['total_connections_created']:>6}                    │{Colors.RESET}
{Colors.GREEN}│ ♻️  Connexions réutilisées       : {CONNECTION_STATS['connections_reused']:>6}                    │{Colors.RESET}
{Colors.MAGENTA}│ 🔄 Connexions avec rotation      : {CONNECTION_STATS['connections_rotated']:>6}                    │{Colors.RESET}
{Colors.YELLOW}│ 📡 Connexions actives            : {CONNECTION_STATS['active_connections']:>6}                    │{Colors.RESET}
{Colors.RED}│ 🚫 Limite d'usage par connexion  : {MAX_CONNECTION_REUSE:>6}                    │{Colors.RESET}
{Colors.CYAN}│ 💾 Mode persistant               : {'ACTIVÉ' if not CONFIG.get('USE_BCC_MODE', False) else 'BCC MODE':>6}                    │{Colors.RESET}
{Colors.BOLD}{Colors.GREEN}└──────────────────────────────────────────────────────────────┘{Colors.RESET}
        """
        print(stats)

def initialize_enhanced_ip_pools():
    """Initialise les pools d'IPs et autres données avec des informations ultra-réalistes"""
    global IP_POOLS, MAIL_SERVERS_POOL, USER_AGENTS_POOL
    global SPAM_ASSASSIN_VERSIONS, ANTIVIRUS_ENGINES, MTA_VERSIONS
    global CLOUDFLARE_IPS, GOOGLE_IPS, AMAZON_IPS, MICROSOFT_IPS, ENTERPRISE_DOMAINS
    
    # IPs CloudFlare ultra-réalistes
    CLOUDFLARE_IPS = [
        "104.16.0.0", "104.17.0.0", "104.18.0.0", "104.19.0.0", "104.20.0.0",
        "104.21.0.0", "104.22.0.0", "104.23.0.0", "104.24.0.0", "104.25.0.0",
        "172.64.0.0", "172.65.0.0", "172.66.0.0", "172.67.0.0", "172.68.0.0",
        "108.162.192.0", "108.162.193.0", "108.162.194.0", "108.162.195.0",
        "141.101.64.0", "141.101.65.0", "141.101.66.0", "141.101.67.0"
    ]
    
    # IPs Google ultra-réalistes
    GOOGLE_IPS = [
        "74.125.224.0", "74.125.225.0", "74.125.226.0", "74.125.227.0",
        "209.85.128.0", "209.85.129.0", "209.85.130.0", "209.85.131.0",
        "216.58.192.0", "216.58.193.0", "216.58.194.0", "216.58.195.0",
        "172.217.0.0", "172.217.1.0", "172.217.2.0", "172.217.3.0",
        "142.250.0.0", "142.250.1.0", "142.250.2.0", "142.250.3.0"
    ]
    
    # IPs Amazon AWS ultra-réalistes
    AMAZON_IPS = [
        "52.0.0.0", "52.1.0.0", "52.2.0.0", "52.3.0.0", "52.4.0.0",
        "54.0.0.0", "54.1.0.0", "54.2.0.0", "54.3.0.0", "54.4.0.0",
        "3.0.0.0", "3.1.0.0", "3.2.0.0", "3.3.0.0", "3.4.0.0",
        "13.0.0.0", "13.1.0.0", "13.2.0.0", "13.3.0.0", "13.4.0.0",
        "34.0.0.0", "34.1.0.0", "34.2.0.0", "34.3.0.0", "34.4.0.0"
    ]
    
    # IPs Microsoft ultra-réalistes
    MICROSOFT_IPS = [
        "40.76.0.0", "40.77.0.0", "40.78.0.0", "40.79.0.0", "40.80.0.0",
        "52.96.0.0", "52.97.0.0", "52.98.0.0", "52.99.0.0", "52.100.0.0",
        "104.40.0.0", "104.41.0.0", "104.42.0.0", "104.43.0.0", "104.44.0.0",
        "13.64.0.0", "13.65.0.0", "13.66.0.0", "13.67.0.0", "13.68.0.0",
        "20.36.0.0", "20.37.0.0", "20.38.0.0", "20.39.0.0", "20.40.0.0"
    ]
    
    # Pool d'IPs ultra-réalistes
    IP_POOLS = []
    
    # Ajouter des IPs de tous les grands fournisseurs
    for base_ip in CLOUDFLARE_IPS[:10]:
        base = base_ip.rsplit('.', 2)[0]
        for _ in range(5):
            third = random.randint(1, 254)
            fourth = random.randint(1, 254)
            IP_POOLS.append(f"{base}.{third}.{fourth}")
    
    for base_ip in GOOGLE_IPS[:10]:
        base = base_ip.rsplit('.', 2)[0]
        for _ in range(5):
            third = random.randint(1, 254)
            fourth = random.randint(1, 254)
            IP_POOLS.append(f"{base}.{third}.{fourth}")
    
    for base_ip in AMAZON_IPS[:10]:
        base = base_ip.rsplit('.', 2)[0]
        for _ in range(5):
            third = random.randint(1, 254)
            fourth = random.randint(1, 254)
            IP_POOLS.append(f"{base}.{third}.{fourth}")
    
    for base_ip in MICROSOFT_IPS[:10]:
        base = base_ip.rsplit('.', 2)[0]
        for _ in range(5):
            third = random.randint(1, 254)
            fourth = random.randint(1, 254)
            IP_POOLS.append(f"{base}.{third}.{fourth}")
    
    # Pool de serveurs de mail ultra-réalistes
    MAIL_SERVERS_POOL = [
        'mail.protection.outlook.com', 'smtp-relay.gmail.com', 'mailfence.com',
        'mx1.mailgun.org', 'mx2.mailgun.org', 'aspmx.l.google.com',
        'aspmx2.googlemail.com', 'mx1.improvmx.com', 'mx2.improvmx.com',
        'mail.protonmail.ch', 'mx.yandex.net', 'mx.zoho.com',
        'mx1.migadu.com', 'mx2.migadu.com', 'mail.tutanota.de',
        'mx.fastmail.com', 'mx1.hover.com.cust.hostedemail.com',
        'smtp.sendgrid.net', 'smtp.mailchimp.com', 'smtp.constantcontact.com',
        'relay.mailgun.org', 'smtp.mandrill.com', 'smtp.sparkpost.com',
        'mail.messagelabs.com', 'mail.eset.com', 'mail.symanteccloud.com',
        'mx.office365.com', 'mx1.aws.com', 'mx2.aws.com',
        'relay1.cloudflare.com', 'relay2.cloudflare.com'
    ]
    
    # Pool d'User-Agents ultra-réalistes
    USER_AGENTS_POOL = [
        'Microsoft Outlook 16.0.15601.20148', 'Microsoft Outlook 15.0.5495.1000',
        'Mozilla Thunderbird 102.15.1', 'Mozilla Thunderbird 91.13.0',
        'Apple Mail (16.0)', 'Apple Mail (15.0)', 'Apple Mail (14.0)',
        'Gmail Web Client 2023.10.16', 'Outlook Web App 16.0.15601',
        'Yahoo Mail 8.0.15', 'ProtonMail Web Client 4.0.11',
        'Zimbra 8.8.15_GA_4277', 'Roundcube Webmail 1.5.4',
        'SquirrelMail 1.4.23', 'Evolution 3.44.4', 'Mailbird 3.0.8.0',
        'eM Client 9.2.2157', 'Postbox 7.0.59', 'Claws Mail 4.1.1',
        'KMail 5.21.1', 'Mutt 2.2.9', 'Pine 4.64',
        'Microsoft Exchange Server 2019', 'Microsoft Exchange Server 2016',
        'Sendmail 8.17.1', 'Postfix 3.7.2', 'Exim 4.96'
    ]
    
    # Versions SpamAssassin réalistes
    SPAM_ASSASSIN_VERSIONS = [
        "3.4.6", "4.0.0", "4.0.1", "3.4.5", "3.4.4", "4.0.2"
    ]
    
    # Moteurs antivirus réalistes
    ANTIVIRUS_ENGINES = [
        "ClamAV 0.105.1", "ClamAV 0.104.4", "ClamAV 0.103.9",
        "Kaspersky Anti-Virus 21.0.13.481", "Norton AntiVirus 22.21.1.8",
        "McAfee VirusScan Enterprise 8.8.0.2024", "Bitdefender 7.90.4",
        "ESET NOD32 15.2.17.0", "Trend Micro 14.0.3065", "Sophos 4.87.0"
    ]
    
    # Versions MTA réalistes
    MTA_VERSIONS = [
        "Postfix 3.7.2", "Postfix 3.6.7", "Postfix 3.5.13",
        "Exim 4.96", "Exim 4.95", "Exim 4.94.2",
        "Sendmail 8.17.1", "Sendmail 8.16.1", "Sendmail 8.15.2",
        "Microsoft Exchange 2019 CU12", "Microsoft Exchange 2016 CU23",
        "Microsoft Exchange Online", "Zimbra 8.8.15", "Zimbra 9.0.0"
    ]
    
    # Domaines d'entreprise pour les headers
    ENTERPRISE_DOMAINS = [
        "corp.company.com", "mail.enterprise.org", "internal.business.net",
        "secure.organization.com", "private.company.net", "corporate.firm.org",
        "business.company.com", "enterprise.organization.net", "office.business.com"
    ]
    
    print_colored(f"[+] {len(IP_POOLS)} IPs ultra-réalistes initialisées (CloudFlare, Google, AWS, Microsoft)", Colors.GREEN)
    print_colored(f"[+] {len(MAIL_SERVERS_POOL)} serveurs mail dans le pool", Colors.GREEN)
    print_colored(f"[+] {len(USER_AGENTS_POOL)} User-Agents ultra-réalistes dans le pool", Colors.GREEN)
    print_colored(f"[+] {len(SPAM_ASSASSIN_VERSIONS)} versions SpamAssassin", Colors.GREEN)
    print_colored(f"[+] {len(ANTIVIRUS_ENGINES)} moteurs antivirus", Colors.GREEN)
    print_colored(f"[+] {len(MTA_VERSIONS)} versions MTA", Colors.GREEN)

def get_random_ip():
    """Retourne une IP aléatoire du pool avec rotation"""
    global current_ip_index
    if not IP_POOLS:
        initialize_enhanced_ip_pools()
    
    ip = IP_POOLS[current_ip_index % len(IP_POOLS)]
    current_ip_index += 1
    return ip

def generate_random_hostname():
    """Génère un hostname aléatoire ultra-crédible"""
    # Préfixes plus réalistes
    prefixes = ['mx', 'mail', 'smtp', 'relay', 'gateway', 'server', 'host', 'node', 
                'edge', 'filter', 'scanner', 'hub', 'bridge', 'proxy', 'router']
    
    # Suffixes d'entreprise plus crédibles
    suffixes = ['mailserver.com', 'relay.net', 'mx.org', 'gateway.net', 'mail.local', 
                'smtp.local', 'corporate.net', 'enterprise.com', 'business.org',
                'company.net', 'office365.net', 'cloud.com', 'azure.net']
    
    numbers = random.randint(1, 999)
    letters = ''.join(random.choices(string.ascii_lowercase, k=2))
    
    prefix = random.choice(prefixes)
    suffix = random.choice(suffixes)
    
    # Différents formats de hostname
    formats = [
        f"{prefix}{numbers}.{suffix}",
        f"{prefix}-{numbers}.{suffix}",
        f"{prefix}{letters}{numbers}.{suffix}",
        f"{prefix}-{letters}-{numbers}.{suffix}",
        f"{letters}{prefix}{numbers}.{suffix}"
    ]
    
    return random.choice(formats)

def generate_message_id_enhanced(domain):
    """Génère un Message-ID ultra-réaliste et unique"""
    timestamp = int(time.time())
    microseconds = int(time.time() * 1000000) % 1000000
    random_part = ''.join(random.choices(string.ascii_lowercase + string.digits, k=16))
    process_id = random.randint(1000, 99999)
    thread_id = random.randint(100, 999)
    
    # Formats ultra-réalistes utilisés par différents serveurs
    formats = [
        f"<{timestamp}.{microseconds}.{random_part}.{process_id}@{domain}>",
        f"<{random_part}-{timestamp}-{process_id}-{thread_id}@{domain}>",
        f"<{timestamp}{random_part}{process_id}@mail.{domain}>",
        f"<MSG_{timestamp}_{random_part}_{process_id}@{domain}>",
        f"<{random_part}.{timestamp}.{process_id}.{thread_id}@mx.{domain}>",
        f"<E{process_id}U{thread_id}P{timestamp}R{random_part[:8]}@{domain}>",
        f"<{timestamp:X}.{random_part[:12]}.{process_id:X}@{domain}>",
        f"<{random_part[:8]}{timestamp}{random_part[8:]}{process_id}@{domain}>"
    ]
    
    return random.choice(formats)

def generate_ultra_realistic_authentication_results(sender_domain, sender_ip):
    """Génère un header Authentication-Results ultra-réaliste et détaillé"""
    auth_results = []
    
    # SPF Result avec détails ultra-réalistes
    spf_results = [
        ('pass', f'domain of {sender_domain} designates {sender_ip} as permitted sender'),
        ('pass', f'{sender_domain}: {sender_ip} is authorized'),
        ('neutral', f'{sender_domain}: {sender_ip} is neither permitted nor denied'),
        ('softfail', f'{sender_domain}: transitioning {sender_ip}'),
        ('none', f'{sender_domain}: no SPF record found')
    ]
    spf_result, spf_reason = random.choice(spf_results)
    auth_results.append(f"spf={spf_result} ({spf_reason})")
    
    # DKIM Result ultra-détaillé
    if random.choice([True, True, False]):  # 66% de chance
        dkim_results = [
            ('pass', 'signature was verified', '2048-bit key'),
            ('pass', 'Good signature from domain', '1024-bit key'),
            ('neutral', 'unsigned message', 'no key'),
            ('fail', 'signature verification failed', 'invalid key'),
            ('none', 'no signature', 'not signed')
        ]
        dkim_result, dkim_reason, key_info = random.choice(dkim_results)
        selector = random.choice(['default', 'selector1', 'selector2', 's1', 's2', 'dkim'])
        auth_results.append(f"dkim={dkim_result} ({dkim_reason}) header.d={sender_domain} header.s={selector} header.b={random.choices(string.ascii_letters + string.digits, k=8)[0:8]}; {key_info}")
    
    # DMARC Result ultra-détaillé
    if random.choice([True, True, False]):  # 66% de chance
        dmarc_results = [
            ('pass', 'p=quarantine', 'alignment check passed'),
            ('pass', 'p=none', 'policy evaluation passed'),
            ('fail', 'p=reject', 'alignment check failed'),
            ('none', 'p=none', 'no DMARC record')
        ]
        dmarc_result, policy, reason = random.choice(dmarc_results)
        auth_results.append(f"dmarc={dmarc_result} ({reason}) header.from={sender_domain} policy.dmarc={policy}")
    
    # ARC (Authenticated Received Chain) - très réaliste
    if random.choice([True, False]):  # 50% de chance
        arc_results = ['none', 'pass', 'fail']
        arc_result = random.choice(arc_results)
        if arc_result != 'none':
            auth_results.append(f"arc={arc_result} (i=1 header.s=arc-{random.randint(2020, 2024)} header.d={sender_domain})")
    
    # BIMI (Brand Indicators for Message Identification)
    if random.choice([False, False, True]):  # 33% de chance
        bimi_results = ['pass', 'none', 'skipped']
        bimi_result = random.choice(bimi_results)
        auth_results.append(f"bimi={bimi_result} header.d={sender_domain}")
    
    # Serveur d'authentification réaliste
    auth_servers = [
        f"mx.{sender_domain}",
        f"mail-{random.choice(['relay', 'filter', 'scanner'])}.{sender_domain}",
        random.choice(MAIL_SERVERS_POOL),
        generate_random_hostname()
    ]
    
    return f"{random.choice(auth_servers)}; " + "; ".join(auth_results)

def generate_ultra_realistic_received_header(sender_ip, sender_domain, recipient_domain):
    """Génère un header Received ultra-réaliste et détaillé"""
    relay_server = random.choice(MAIL_SERVERS_POOL)
    relay_ip = get_random_ip()
    
    # ID de session réaliste
    session_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=random.randint(8, 16)))
    queue_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=random.randint(10, 15)))
    
    # Protocoles et chiffrements réalistes
    protocols = ['ESMTPS', 'ESMTP', 'SMTP']
    ciphers = [
        'TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384',
        'TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256', 
        'TLS_RSA_WITH_AES_256_CBC_SHA256',
        'TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384'
    ]
    tls_versions = ['TLSv1.3', 'TLSv1.2', 'TLSv1.1']
    
    protocol = random.choice(protocols)
    cipher = random.choice(ciphers)
    tls_version = random.choice(tls_versions)
    
    # Timestamps ultra-réalistes
    timestamp = formatdate(localtime=True)
    timestamp_utc = formatdate(localtime=False)
    
    # Différents formats de header Received ultra-réalistes
    formats = [
        f"from mail-{sender_ip.replace('.', '-')}.{sender_domain} ([{sender_ip}]) by {relay_server} ({relay_ip}) with {protocol} id {session_id} (version={tls_version}, cipher={cipher}) for <recipient@{recipient_domain}>; {timestamp}",
        
        f"from [{sender_ip}] (helo=mail.{sender_domain}) by {relay_server} with {protocol.lower()} (Exim 4.96) id {queue_id}-{session_id}-{random.randint(10, 99)} for recipient@{recipient_domain}; {timestamp}",
        
        f"from mail.{sender_domain} ([{sender_ip}]) by {relay_server} (8.17.1/8.17.1) with {protocol} id {session_id} (version={tls_version}, bits=256 verify=NOT) for <recipient@{recipient_domain}>; {timestamp}",
        
        f"by {relay_server} from mail.{sender_domain} ([{sender_ip}]:25) with Microsoft SMTP Server (version={tls_version}, cipher={cipher}) id 15.2.{random.randint(1000, 9999)}.{random.randint(10, 99)} via mailbox transport for <recipient@{recipient_domain}>; {timestamp}",
        
        f"from {sender_domain} (mail.{sender_domain} [{sender_ip}]) by {relay_server} (Postfix) with {protocol} id {queue_id} for <recipient@{recipient_domain}>; {timestamp} (UTC)",
        
        f"from mail-{sender_ip.replace('.', '')[:6]}.{sender_domain} ({sender_ip}) by {relay_server} with {protocol} (TLS encrypted); {timestamp_utc}"
    ]
    
    return random.choice(formats)

def generate_ultra_realistic_spam_headers(sender_email, recipient_email, token):
    """Génère des headers anti-spam ultra-réalistes et détaillés"""
    headers = {}
    
    # X-Spam-Status ultra-détaillé
    spam_scores = [
        f"No, score={random.uniform(-5.0, 0.9):.1f} required={random.uniform(5.0, 15.0):.1f} tests=BAYES_{random.randint(0, 99):02d},HTML_MESSAGE,RCVD_IN_DNSWL_LOW autolearn=ham autolearn_force=no version={random.choice(SPAM_ASSASSIN_VERSIONS)}",
        f"No, score={random.uniform(-2.0, 1.9):.1f} tagged_above=-999 required=5 tests=[BAYES_{random.randint(0, 99):02d}={random.uniform(-1.0, 1.0):.1f}, DKIM_SIGNED=0.1, DKIM_VALID=-0.1, HTML_MESSAGE=0.0, RCVD_IN_DNSWL_NONE=-0.0001, SPF_HELO_NONE=0.001, SPF_PASS=-0.001, URIBL_BLOCKED=0.001]",
        f"No, score={random.uniform(-3.0, 2.0):.1f}/5.0 (Debian SpamAssassin {random.choice(SPAM_ASSASSIN_VERSIONS)})"
    ]
    headers['X-Spam-Status'] = random.choice(spam_scores)
    
    # X-Spam-Level (étoiles représentant le score)
    spam_level = random.randint(0, 3)
    headers['X-Spam-Level'] = '*' * spam_level
    
    # X-Spam-Checker-Version ultra-réaliste
    headers['X-Spam-Checker-Version'] = f"SpamAssassin {random.choice(SPAM_ASSASSIN_VERSIONS)} ({random.choice(['Debian', 'RedHat', 'Ubuntu', 'CentOS'])}) on {generate_random_hostname()}"
    
    # X-Spam-Tests détaillés
    spam_tests = [
        'BAYES_00', 'BAYES_05', 'BAYES_20', 'BAYES_40', 'BAYES_50', 'BAYES_60',
        'DKIM_SIGNED', 'DKIM_VALID', 'DKIM_VALID_AU', 'DKIM_VALID_EF',
        'HTML_MESSAGE', 'MIME_HTML_ONLY', 'RCVD_IN_DNSWL_LOW', 'RCVD_IN_DNSWL_MED',
        'SPF_HELO_NONE', 'SPF_HELO_PASS', 'SPF_PASS', 'T_DKIM_INVALID',
        'URIBL_BLOCKED', 'T_SCC_BODY_TEXT_LINE', 'T_REMOTE_IMAGE'
    ]
    selected_tests = random.sample(spam_tests, random.randint(3, 8))
    headers['X-Spam-Tests'] = ','.join(selected_tests)
    
    return headers

def generate_ultra_realistic_security_headers(sender_email, recipient_email, sender_ip):
    """Génère des headers de sécurité ultra-réalistes"""
    headers = {}
    
    # Headers antivirus ultra-réalistes
    if random.choice([True, False, False]):  # 33% de chance
        antivirus = random.choice(ANTIVIRUS_ENGINES)
        scan_time = f"{random.uniform(0.1, 2.5):.3f}s"
        headers['X-Virus-Scanned'] = f"by {antivirus} on {generate_random_hostname()} ({scan_time})"
    
    # X-Content-Filtered-By ultra-détaillé
    scanner_info = [
        f"MailScanner on {generate_random_hostname()}",
        f"Symantec Email Security.cloud Protection Engine",
        f"Proofpoint on behalf of {generate_random_hostname()}",
        f"Mimecast Content Analysis on {generate_random_hostname()}",
        f"Barracuda Spam Firewall at {generate_random_hostname()}"
    ]
    headers['X-Content-Filtered-By'] = random.choice(scanner_info)
    
    # Headers de filtrage avancés
    headers['X-Scanned-By'] = f"MIMEDefang {random.uniform(2.80, 2.85):.2f} on {generate_random_hostname()}"
    
    # X-Originating-IP avec formats variés
    ip_formats = [
        f"[{sender_ip}]",
        f"{sender_ip}",
        f"[{sender_ip}] (Authenticated sender: {sender_email})"
    ]
    headers['X-Originating-IP'] = random.choice(ip_formats)
    
    # Headers de routage sécurisé
    headers['X-MS-Exchange-Organization-SCL'] = str(random.randint(-1, 1))
    headers['X-MS-Exchange-Organization-PCL'] = str(random.randint(1, 7))
    headers['X-MS-Exchange-Organization-Antispam-Report'] = f"DIT:SPF={random.choice(['Pass', 'None', 'Neutral'])};PCL:{random.randint(1,7)}"
    
    return headers

def generate_enterprise_headers(sender_email, recipient_email, token):
    """Génère des headers d'entreprise ultra-réalistes"""
    headers = {}
    
    # Headers de messagerie d'entreprise
    if random.choice([True, False]):  # 50% de chance
        exchange_versions = [
            "15.2.986.22", "15.1.2507.12", "15.0.1497.2", "16.0.15330.20",
            "15.2.1118.7", "16.0.15601.20148"
        ]
        headers['X-MS-Exchange-MessageSentRepresentingType'] = "1"
        headers['X-MS-Exchange-Organization-MessageDirectionality'] = "Outbound"
        headers['X-MS-Has-Attach'] = random.choice(['yes', 'no'])
        headers['X-MS-Exchange-Organization-AuthSource'] = f"exchange.{sender_email.split('@')[1]}"
        headers['X-MS-Exchange-Organization-AuthAs'] = "Internal"
        headers['X-MS-Exchange-CrossTenant-OriginalArrivalTime'] = formatdate(localtime=True)
        headers['X-MS-Exchange-Transport-CrossTenantHeadersStamped'] = f"exchange.{sender_email.split('@')[1]}"
    
    # Headers Google Workspace
    if random.choice([True, False]):  # 50% de chance
        headers['X-Google-DKIM-Signature'] = f"v=1; a=rsa-sha256; c=relaxed/relaxed; d=1e100.net; s={random.randint(2020, 2024)}{random.choice(['0101', '0201', '0301'])}; h=to:subject:message-id:date:from:mime-version; bh={''.join(random.choices(string.ascii_letters + string.digits + '+/', k=44))}=; b={''.join(random.choices(string.ascii_letters + string.digits + '+/', k=64))}="
        headers['X-Gm-Message-State'] = ''.join(random.choices(string.ascii_letters + string.digits, k=50))
    
    # Headers Office 365
    if random.choice([True, False]):  # 50% de chance
        headers['X-MS-Exchange-Organization-ExpirationStartTime'] = formatdate(localtime=True)
        headers['X-MS-Exchange-Organization-ExpirationStartTimeReason'] = "OriginalSubmit"
        headers['X-MS-Exchange-Organization-ExpirationInterval'] = "1:00:00:00.0000000"
        headers['X-MS-Exchange-Organization-ExpirationIntervalReason'] = "OriginalSubmit"
        headers['X-MS-Exchange-Organization-Network-Message-Id'] = f"{random.randint(10000000, 99999999)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}-{random.randint(100000000000, 999999999999)}"
    
    return headers

def generate_ultra_enhanced_headers(sender_email, recipient_email, token):
    """Génère des headers ultra-renforcés et ultra-réalistes pour chaque email"""
    sender_domain = sender_email.split('@')[1]
    recipient_domain = recipient_email.split('@')[1]
    sender_ip = get_random_ip()
    
    headers = {}
    
    # Headers de priorité (dynamiques)
    priority_configs = [
        ('1', 'High', 'High'),
        ('3', 'Normal', 'Normal'),
        ('5', 'Low', 'Low')
    ]
    priority, ms_priority, importance = random.choice(priority_configs)
    headers['X-Priority'] = priority
    headers['X-MSMail-Priority'] = ms_priority
    headers['Importance'] = importance
    
    # Headers de routing ultra-détaillés
    headers['Reply-To'] = sender_email
    headers['Return-Path'] = f"<{sender_email}>"
    headers['Sender'] = sender_email
    
    # MIME Version
    headers['MIME-Version'] = '1.0'
    
    # X-Mailer ultra-réaliste
    headers['X-Mailer'] = random.choice(USER_AGENTS_POOL)
    
    # Headers d'IP et authentification ultra-renforcés
    headers['X-Originating-IP'] = f'[{sender_ip}]'
    headers['Authentication-Results'] = generate_ultra_realistic_authentication_results(sender_domain, sender_ip)
    headers['Received'] = generate_ultra_realistic_received_header(sender_ip, sender_domain, recipient_domain)
    
    # Ajouter les headers anti-spam renforcés
    spam_headers = generate_ultra_realistic_spam_headers(sender_email, recipient_email, token)
    headers.update(spam_headers)
    
    # Ajouter les headers de sécurité renforcés
    security_headers = generate_ultra_realistic_security_headers(sender_email, recipient_email, sender_ip)
    headers.update(security_headers)
    
    # Ajouter les headers d'entreprise
    enterprise_headers = generate_enterprise_headers(sender_email, recipient_email, token)
    headers.update(enterprise_headers)
    
    # Headers de liste ultra-détaillés
    unsubscribe_methods = [
        f"<mailto:unsubscribe-{token}@{sender_domain}>, <https://unsubscribe.{sender_domain}/?token={token}&email={recipient_email}>",
        f"<https://{sender_domain}/unsubscribe?t={token}&u={hashlib.md5(recipient_email.encode()).hexdigest()[:20]}>",
        f"<mailto:remove-{token}@{sender_domain}?subject=unsubscribe>, <https://manage.{sender_domain}/opt-out/{token}/{hashlib.md5(recipient_email.encode()).hexdigest()[:8]}>"
    ]
    headers['List-Unsubscribe'] = random.choice(unsubscribe_methods)
    headers['List-Unsubscribe-Post'] = 'List-Unsubscribe=One-Click'
    headers['List-Id'] = f"<etudes-{token}@notaire.fr>"
    headers['List-Owner'] = f"<mailto:owner@{sender_domain}>"
    
    # Headers anti-spam ultra-détaillés
    headers['X-Auto-Response-Suppress'] = random.choice(['All', 'AutoReply', 'OOF', 'DR', 'RN', 'NRN'])
    headers['Auto-Submitted'] = random.choice(['auto-generated', 'auto-replied', 'auto-notified'])
    headers['Precedence'] = random.choice(['bulk', 'list', 'first-class'])
    
    # Headers de campagne ultra-détaillés
    headers['X-Campaign-Token'] = token
    headers['X-Campaign-ID'] = f"campaign_{hashlib.md5(f'{token}_{sender_domain}'.encode()).hexdigest()[:12]}"
    headers['X-Recipient-ID'] = hashlib.md5(recipient_email.encode()).hexdigest()[:12]
    headers['X-Mailing-List'] = f"list-{token}@{sender_domain}"
    
    # Headers de feedback ultra-détaillés
    feedback_providers = [
        f"{token}:bulk:{sender_domain}:mailsender:v1.0",
        f"{hashlib.md5(token.encode()).hexdigest()[:12]}:campaign:{sender_domain}:system:v2.1",
        f"c{random.randint(1000, 9999)}:{token}:{sender_domain}:sender:v1.5"
    ]
    headers['X-Feedback-ID'] = random.choice(feedback_providers)
    
    # Headers de serveur mail ultra-réalistes
    if random.choice([True, False]):  # 50% de chance
        mta = random.choice(MTA_VERSIONS)
        headers['X-MTA-Version'] = mta
        if 'Postfix' in mta:
            headers['X-Postfix-Queue-ID'] = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        elif 'Exim' in mta:
            headers['X-Exim-ID'] = f"1{''.join(random.choices(string.ascii_letters + string.digits, k=6))}-{''.join(random.choices(string.ascii_letters + string.digits, k=6))}-{random.randint(10, 99)}"
    
    # Headers de performance et monitoring
    if random.choice([True, False]):  # 50% de chance
        headers['X-Source-IP'] = sender_ip
        headers['X-Source-Dir'] = random.choice(['in', 'out', 'relay', 'internal'])
        headers['X-Source-Sender'] = sender_email
        headers['X-Source-Auth'] = random.choice(['pass', 'none', 'local'])
    
    # Headers de conformité
    if random.choice([True, False]):  # 50% de chance
        headers['X-Complaints-To'] = f"abuse@{sender_domain}"
        headers['X-Report-Abuse-To'] = f"postmaster@{sender_domain}"
        headers['X-Abuse-Reports-To'] = f"security@{sender_domain}"
    
    # Headers de politique de messagerie
    if random.choice([True, False]):  # 50% de chance
        headers['X-Policy'] = f"Domain {sender_domain} Message Policy"
        headers['X-TM-AS-Product-Ver'] = f"SMEX-{random.randint(12, 15)}.{random.randint(0, 9)}.{random.randint(1000, 9999)}-{random.randint(10000, 99999)}.{random.randint(100, 999)}"
        headers['X-TM-AS-Result'] = "No-TM-AS-Result"
    
    # Headers de chiffrement et signature
    if random.choice([True, False]):  # 50% de chance
        headers['X-Envelope-To'] = recipient_email
        headers['X-Delivery-Agent'] = f"SMTP via {random.choice(MAIL_SERVERS_POOL)}"
        headers['X-Envelope-From'] = sender_email
    
    # Headers timezone et localisation
    if random.choice([True, False]):  # 50% de chance
        timezones = ['+0000', '+0100', '+0200', '-0500', '-0800', '+0900']
        headers['X-Original-Date'] = formatdate(localtime=False) + f" {random.choice(timezones)}"
        headers['X-Local-Date'] = formatdate(localtime=True)
    
    # Headers de version de protocol
    if random.choice([True, False]):  # 50% de chance
        headers['X-SMTP-Protocol'] = random.choice(['ESMTP', 'ESMTPS', 'SMTP'])
        headers['X-TLS-Version'] = random.choice(['TLSv1.2', 'TLSv1.3'])
        headers['X-Cipher-Suite'] = random.choice([
            'ECDHE-RSA-AES256-GCM-SHA384',
            'ECDHE-ECDSA-AES256-GCM-SHA384',
            'ECDHE-RSA-AES128-GCM-SHA256'
        ])
    
    return headers

def add_ultra_enhanced_anti_spam_headers(msg, sender_email, recipient_email, token):
    """Ajoute tous les headers ultra-renforcés pour éviter le spam"""
    # Générer tous les headers ultra-renforcés
    enhanced_headers = generate_ultra_enhanced_headers(sender_email, recipient_email, token)
    
    # Ajouter tous les headers ultra-renforcés
    for header_name, header_value in enhanced_headers.items():
        msg[header_name] = header_value
    
    # Debug: afficher les headers générés si activé
    if CONFIG.get('DEBUG_MODE', False):
        print_colored(f"[DEBUG] {len(enhanced_headers)} headers ultra-renforcés générés pour {recipient_email}:", Colors.MAGENTA)
        for name, value in list(enhanced_headers.items())[:8]:  # Afficher les 8 premiers
            print_colored(f"  {name}: {str(value)[:60]}{'...' if len(str(value)) > 60 else ''}", Colors.MAGENTA)
        print_colored(f"  ... et {len(enhanced_headers)-8} autres headers ultra-réalistes", Colors.MAGENTA)
    
    return msg

def get_next_smtp_account_sequential():
    """NOUVELLE VERSION: Retourne le prochain compte SMTP en mode séquentiel avec VRAIE ROTATION"""
    global current_smtp_index, smtp_rotation_counter
    
    with SMTP_ROTATION_LOCK:
        if not VALID_SMTP_ACCOUNTS:
            return None
        
        # CORRECTION: Assurer une vraie rotation séquentielle
        account = VALID_SMTP_ACCOUNTS[current_smtp_index]
        
        print_colored(f"[🔄] ROTATION SÉQUENTIELLE: Sélection du compte {current_smtp_index + 1}/{len(VALID_SMTP_ACCOUNTS)}: {account['email']}", Colors.YELLOW)
        
        # Passer au suivant pour la prochaine fois
        current_smtp_index = (current_smtp_index + 1) % len(VALID_SMTP_ACCOUNTS)
        smtp_rotation_counter += 1
        
        # Si on a fait un tour complet, l'indiquer
        if current_smtp_index == 0 and smtp_rotation_counter > 0:
            print_colored(f"[🔄] CYCLE COMPLET: Retour au premier compte après {len(VALID_SMTP_ACCOUNTS)} rotations", Colors.MAGENTA)
        
        return account

def get_smtp_accounts_simultaneous(num_accounts):
    """NOUVELLE VERSION: Retourne un groupe de comptes SMTP pour le mode simultané avec VRAIE ROTATION"""
    global current_smtp_index, smtp_rotation_counter
    
    with SMTP_ROTATION_LOCK:
        if not VALID_SMTP_ACCOUNTS:
            return []
        
        accounts = []
        num_to_get = min(num_accounts, len(VALID_SMTP_ACCOUNTS))
        
        print_colored(f"[⚡] ROTATION SIMULTANÉE: Sélection de {num_to_get} comptes différents", Colors.YELLOW)
        
        # Prendre les comptes suivants dans l'ordre
        for i in range(num_to_get):
            account_index = (current_smtp_index + i) % len(VALID_SMTP_ACCOUNTS)
            account = VALID_SMTP_ACCOUNTS[account_index]
            accounts.append(account)
            print_colored(f"    → Compte {i+1}: {account['email']} (position {account_index + 1}/{len(VALID_SMTP_ACCOUNTS)})", Colors.CYAN)
        
        # Avancer l'index pour la prochaine fois
        current_smtp_index = (current_smtp_index + num_to_get) % len(VALID_SMTP_ACCOUNTS)
        smtp_rotation_counter += num_to_get
        
        return accounts

def get_fresh_smtp_connection(account, force_new=False):
    """
    NOUVELLE VERSION: Récupère une connexion SMTP avec réutilisation intelligente
    force_new=True force la création d'une nouvelle connexion
    """
    email = account['email']
    
    with SMTP_LOCK:
        # En mode BCC, on peut forcer une nouvelle connexion plus fréquemment
        if CONFIG.get('USE_BCC_MODE', False) and force_new and email in SMTP_CONNECTIONS:
            print_colored(f"[🔄] Fermeture forcée de la connexion existante pour {email} (BCC mode)", Colors.YELLOW)
            try:
                SMTP_CONNECTIONS[email].quit()
            except:
                try:
                    SMTP_CONNECTIONS[email].close()
                except:
                    pass
            del SMTP_CONNECTIONS[email]
            if email in SMTP_CONNECTION_USAGE:
                del SMTP_CONNECTION_USAGE[email]
            CONNECTION_STATS['active_connections'] -= 1
            CONNECTION_STATS['connections_rotated'] += 1
        
        # Vérifier si une connexion existe et si elle n'a pas atteint la limite d'usage
        if email in SMTP_CONNECTIONS:
            usage_count = SMTP_CONNECTION_USAGE.get(email, 0)
            
            # En mode non-BCC, on réutilise beaucoup plus la connexion
            connection_limit = MAX_CONNECTION_REUSE if CONFIG.get('USE_BCC_MODE', False) else MAX_CONNECTION_REUSE * 5
            
            # Si la connexion a été trop utilisée, la fermer
            if usage_count >= connection_limit:
                print_colored(f"[🔄] Connexion {email} atteint sa limite ({usage_count}/{connection_limit}), fermeture forcée", Colors.YELLOW)
                try:
                    SMTP_CONNECTIONS[email].quit()
                except:
                    try:
                        SMTP_CONNECTIONS[email].close()
                    except:
                        pass
                del SMTP_CONNECTIONS[email]
                del SMTP_CONNECTION_USAGE[email]
                CONNECTION_STATS['active_connections'] -= 1
                CONNECTION_STATS['connections_rotated'] += 1
            else:
                # Tester si la connexion est toujours active
                server = SMTP_CONNECTIONS[email]
                try:
                    server.noop()
                    # Incrémenter le compteur d'usage
                    SMTP_CONNECTION_USAGE[email] = usage_count + 1
                    CONNECTION_STATS['connections_reused'] += 1
                    
                    # Affichage différent selon le mode
                    if not CONFIG.get('USE_BCC_MODE', False):
                        print_colored(f"[♻️] Réutilisation connexion persistante : {email} (usage: {SMTP_CONNECTION_USAGE[email]}/{connection_limit})", Colors.GREEN)
                    else:
                        print_colored(f"[🔄] Réutilisation connexion SMTP : {email} (usage: {SMTP_CONNECTION_USAGE[email]}/{connection_limit})", Colors.GREEN)
                    
                    return server
                except Exception as e:
                    print_colored(f"[⚠️] Connexion SMTP expirée pour {email}, recréation...", Colors.YELLOW)
                    # Supprimer la connexion expirée
                    del SMTP_CONNECTIONS[email]
                    if email in SMTP_CONNECTION_USAGE:
                        del SMTP_CONNECTION_USAGE[email]
                    CONNECTION_STATS['active_connections'] -= 1
    
    # Créer une nouvelle connexion
    server = create_smtp_connection_auth_new(account)
    if server:
        with SMTP_LOCK:
            SMTP_CONNECTIONS[email] = server
            SMTP_CONNECTION_USAGE[email] = 1
            CONNECTION_STATS['total_connections_created'] += 1
            CONNECTION_STATS['active_connections'] += 1
            
            # Calculer les connexions économisées
            CONNECTION_STATS['connections_saved'] = CONNECTION_STATS['connections_reused']
            
        print_colored(f"[📡] Nouvelle connexion SMTP créée : {email} [{account.get('smtp_server', 'auto-détecté')}]", Colors.CYAN)
        
        # Affichage différent selon le mode
        if not CONFIG.get('USE_BCC_MODE', False):
            print_colored(f"[💾] MODE PERSISTANT: Cette connexion sera réutilisée pour plusieurs emails", Colors.MAGENTA)
        
        print_colored(f"[📊] Pool: {CONNECTION_STATS['active_connections']} connexions actives, {CONNECTION_STATS['connections_rotated']} rotations forcées", Colors.MAGENTA)
    
    return server

def get_persistent_smtp_connection(account):
    """Wrapper pour compatibilité - utilise get_fresh_smtp_connection"""
    return get_fresh_smtp_connection(account, force_new=False)

def create_smtp_connection_auth_new(account):
    """Crée une nouvelle connexion SMTP authentifiée avec serveur spécifique"""
    email = account['email']
    password = account['password']
    smtp_server = account.get('smtp_server')
    
    try:
        # Utiliser le serveur SMTP spécifié dans le compte
        if smtp_server:
            print_colored(f"[📡] Utilisation du serveur SMTP spécifique : {smtp_server}", Colors.CYAN)
            
            # Déterminer le port par défaut selon le serveur
            if 'gmail' in smtp_server.lower():
                smtp_port = 587
            elif 'outlook' in smtp_server.lower() or 'office365' in smtp_server.lower():
                smtp_port = 587
            elif 'yahoo' in smtp_server.lower():
                smtp_port = 587
            elif 'alwaysdata' in smtp_server.lower():
                smtp_port = 587
            elif smtp_server.lower().startswith('smtp.') or smtp_server.lower().startswith('smtp-'):
                smtp_port = 587  # Port standard pour SMTP avec TLS
            else:
                smtp_port = CONFIG.get('AUTH_SMTP_PORT', 587)
        else:
            # Fallback vers l'ancienne méthode d'auto-détection
            print_colored(f"[⚠️] Aucun serveur SMTP spécifié pour {email}, utilisation de l'auto-détection", Colors.YELLOW)
            
            if CONFIG.get('AUTH_SMTP_SERVER') == 'AUTO':
                domain = email.split('@')[1].lower()
                if 'outlook' in domain or 'hotmail' in domain or 'live' in domain:
                    smtp_server = 'smtp-mail.outlook.com'
                    smtp_port = 587
                elif 'gmail' in domain:
                    smtp_server = 'smtp.gmail.com'
                    smtp_port = 587
                elif 'yahoo' in domain:
                    smtp_server = 'smtp.mail.yahoo.com'
                    smtp_port = 587
                elif 'alwaysdata' in domain:
                    smtp_server = f"smtp-{email.split('@')[0]}.alwaysdata.net"
                    smtp_port = 587
                else:
                    smtp_server = CONFIG.get('AUTH_SMTP_SERVER', 'smtp-mail.outlook.com')
                    smtp_port = CONFIG.get('AUTH_SMTP_PORT', 587)
            else:
                smtp_server = CONFIG.get('AUTH_SMTP_SERVER', 'smtp-mail.outlook.com')
                smtp_port = CONFIG.get('AUTH_SMTP_PORT', 587)
        
        print_colored(f"[🔗] Connexion à {smtp_server}:{smtp_port} pour {email}", Colors.CYAN)
        
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=60)
        if CONFIG.get('DEBUG_MODE', False):
            server.set_debuglevel(1)
        server.starttls()
        server.login(email, password)
        
        print_colored(f"[✅] Connexion SMTP authentifiée réussie : {email} via {smtp_server}", Colors.GREEN)
        return server
        
    except Exception as e:
        print_colored(f"[-] Erreur création connexion SMTP {email} via {smtp_server}: {e}", Colors.RED)
        return None

def close_all_smtp_connections():
    """Ferme toutes les connexions SMTP persistantes à la fin"""
    print_colored(f"[🔄] Fermeture de toutes les connexions SMTP persistantes...", Colors.YELLOW)
    
    with SMTP_LOCK:
        closed_count = 0
        for email, server in SMTP_CONNECTIONS.items():
            try:
                server.quit()
                closed_count += 1
                print_colored(f"[✓] Connexion fermée : {email}", Colors.GREEN)
            except Exception as e:
                print_colored(f"[⚠️] Erreur fermeture connexion {email}: {e}", Colors.YELLOW)
                try:
                    server.close()
                    closed_count += 1
                except:
                    pass
        
        SMTP_CONNECTIONS.clear()
        SMTP_CONNECTION_USAGE.clear()
        CONNECTION_STATS['active_connections'] = 0
        
        print_colored(f"[✅] {closed_count} connexions SMTP fermées", Colors.GREEN)

def get_normal_mode_smtp_connection(mail_server, server_port):
    """Récupère ou crée une connexion SMTP persistante pour le mode normal"""
    global NORMAL_MODE_CONNECTION
    
    with NORMAL_MODE_CONNECTION_LOCK:
        # Si BCC est activé, ne pas utiliser de connexion persistante
        if CONFIG.get('USE_BCC_MODE', False):
            return create_smtp_connection(mail_server, server_port)
        
        # Vérifier si on a déjà une connexion active
        if NORMAL_MODE_CONNECTION:
            try:
                # Tester la connexion
                NORMAL_MODE_CONNECTION.noop()
                print_colored(f"[♻️] Réutilisation connexion persistante normale : {mail_server}:{server_port}", Colors.GREEN)
                return NORMAL_MODE_CONNECTION
            except Exception as e:
                print_colored(f"[⚠️] Connexion normale expirée, recréation...", Colors.YELLOW)
                try:
                    NORMAL_MODE_CONNECTION.quit()
                except:
                    pass
                NORMAL_MODE_CONNECTION = None
        
        # Créer une nouvelle connexion
        print_colored(f"[📡] Création nouvelle connexion persistante : {mail_server}:{server_port}", Colors.CYAN)
        NORMAL_MODE_CONNECTION = create_smtp_connection(mail_server, server_port)
        
        if NORMAL_MODE_CONNECTION:
            print_colored(f"[💾] MODE PERSISTANT: Cette connexion sera réutilisée pour tous les emails", Colors.MAGENTA)
        
        return NORMAL_MODE_CONNECTION

def close_normal_mode_connection():
    """Ferme la connexion SMTP du mode normal"""
    global NORMAL_MODE_CONNECTION
    
    with NORMAL_MODE_CONNECTION_LOCK:
        if NORMAL_MODE_CONNECTION:
            try:
                NORMAL_MODE_CONNECTION.quit()
                print_colored(f"[✓] Connexion normale fermée", Colors.GREEN)
            except Exception as e:
                print_colored(f"[⚠️] Erreur fermeture connexion normale: {e}", Colors.YELLOW)
                try:
                    NORMAL_MODE_CONNECTION.close()
                except:
                    pass
            finally:
                NORMAL_MODE_CONNECTION = None

def initialize_ip_pools():
    """Initialise les pools d'IPs et autres données pour la rotation (wrapper pour compatibilité)"""
    initialize_enhanced_ip_pools()

def generate_characters_from_hashtags(text):
    """
    Génère des caractères aléatoires basés sur les hashtags dans le texte
    # = 1 caractère, ## = 2 caractères, ### = 3 caractères, etc.
    """
    if not isinstance(text, str):
        return text
    
    result = ""
    i = 0
    
    while i < len(text):
        if text[i] == '#':
            # Compter les hashtags consécutifs
            hashtag_count = 0
            j = i
            while j < len(text) and text[j] == '#':
                hashtag_count += 1
                j += 1
            
            # Générer le nombre correspondant de caractères aléatoires
            random_chars = ''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(hashtag_count))
            result += random_chars
            i = j
        else:
            result += text[i]
            i += 1
    
    return result

def process_config_value(value):
    """Traite une valeur de configuration pour remplacer les hashtags par des caractères générés"""
    if isinstance(value, str) and '#' in value:
        processed_value = generate_characters_from_hashtags(value)
        return processed_value
    return value

def load_smtp_accounts():
    """Charge les comptes SMTP depuis le fichier spécifié avec format email:pass:smtp_server"""
    global SMTP_ACCOUNTS
    try:
        smtp_file = CONFIG.get('SMTP_ACCOUNTS_FILE', 'smtp.txt')
        if os.path.exists(smtp_file):
            with open(smtp_file, 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                for line_num, line in enumerate(lines, 1):
                    if ':' in line:
                        parts = line.split(':', 2)  # Limité à 3 parties maximum
                        
                        if len(parts) == 3:
                            # Format: email:password:smtp_server
                            email, password, smtp_server = parts
                            if '@' in email and password and smtp_server:
                                SMTP_ACCOUNTS.append({
                                    'email': email.strip(), 
                                    'password': password.strip(),
                                    'smtp_server': smtp_server.strip()
                                })
                                print_colored(f"[+] Ligne {line_num}: {email.strip()} via {smtp_server.strip()}", Colors.CYAN)
                            else:
                                print_colored(f"[!] Ligne {line_num} ignorée - format invalide: {line}", Colors.YELLOW)
                        
                        elif len(parts) == 2:
                            # Format: email:password (compatibilité)
                            email, password = parts
                            if '@' in email and password:
                                SMTP_ACCOUNTS.append({
                                    'email': email.strip(), 
                                    'password': password.strip(),
                                    'smtp_server': None
                                })
                                print_colored(f"[+] Ligne {line_num}: {email.strip()} (serveur auto-détecté)", Colors.CYAN)
                            else:
                                print_colored(f"[!] Ligne {line_num} ignorée - format invalide: {line}", Colors.YELLOW)
                        else:
                            print_colored(f"[!] Ligne {line_num} ignorée - format non supporté: {line}", Colors.YELLOW)
            
            print_colored(f"[+] {len(SMTP_ACCOUNTS)} comptes SMTP chargés depuis {smtp_file}", Colors.GREEN)
            print_colored("[+] Formats supportés:", Colors.CYAN)
            print_colored("    • email:password:smtp_server (recommandé)", Colors.CYAN)
            print_colored("    • email:password (compatibilité, auto-détection serveur)", Colors.CYAN)
            
            # Afficher un résumé des serveurs SMTP détectés
            servers_count = {}
            for account in SMTP_ACCOUNTS:
                server = account.get('smtp_server', 'Auto-détecté')
                servers_count[server] = servers_count.get(server, 0) + 1
            
            print_colored("[+] Répartition des serveurs SMTP:", Colors.MAGENTA)
            for server, count in servers_count.items():
                print_colored(f"    → {server}: {count} compte(s)", Colors.MAGENTA)
            
        else:
            print_colored(f"[!] Fichier {smtp_file} non trouvé pour le mode AUTH", Colors.YELLOW)
            print_colored("[+] Créez un fichier smtp.txt avec le format:", Colors.YELLOW)
            print_colored("    email1@gmail.com:password1:smtp.gmail.com", Colors.CYAN)
            print_colored("    email2@outlook.com:password2:smtp-mail.outlook.com", Colors.CYAN)
            print_colored("    email3@alwaysdata.net:password3:smtp-email3.alwaysdata.net", Colors.CYAN)
    except Exception as e:
        print_colored(f"[-] Erreur chargement comptes SMTP: {e}", Colors.RED)
        SMTP_ACCOUNTS = []

def validate_smtp_account(account):
    """Valide un compte SMTP en tentant une connexion avec le serveur spécifique"""
    email = account['email']
    password = account['password']
    smtp_server = account.get('smtp_server')
    
    try:
        # Utiliser le serveur SMTP spécifié dans le compte
        if smtp_server:
            # Déterminer le port par défaut selon le serveur
            if 'gmail' in smtp_server.lower():
                smtp_port = 587
            elif 'outlook' in smtp_server.lower() or 'office365' in smtp_server.lower():
                smtp_port = 587
            elif 'yahoo' in smtp_server.lower():
                smtp_port = 587
            elif 'alwaysdata' in smtp_server.lower():
                smtp_port = 587
            elif smtp_server.lower().startswith('smtp.') or smtp_server.lower().startswith('smtp-'):
                smtp_port = 587  # Port standard pour SMTP avec TLS
            else:
                smtp_port = CONFIG.get('AUTH_SMTP_PORT', 587)
        else:
            # Fallback vers l'ancienne méthode d'auto-détection
            if CONFIG.get('AUTH_SMTP_SERVER') == 'AUTO':
                domain = email.split('@')[1].lower()
                if 'outlook' in domain or 'hotmail' in domain or 'live' in domain:
                    smtp_server = 'smtp-mail.outlook.com'
                    smtp_port = 587
                elif 'gmail' in domain:
                    smtp_server = 'smtp.gmail.com'
                    smtp_port = 587
                elif 'yahoo' in domain:
                    smtp_server = 'smtp.mail.yahoo.com'
                    smtp_port = 587
                elif 'alwaysdata' in domain:
                    smtp_server = f"smtp-{email.split('@')[0]}.alwaysdata.net"
                    smtp_port = 587
                else:
                    smtp_server = CONFIG.get('AUTH_SMTP_SERVER', 'smtp-mail.outlook.com')
                    smtp_port = CONFIG.get('AUTH_SMTP_PORT', 587)
            else:
                smtp_server = CONFIG.get('AUTH_SMTP_SERVER', 'smtp-mail.outlook.com')
                smtp_port = CONFIG.get('AUTH_SMTP_PORT', 587)
        
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
        server.starttls()
        server.login(email, password)
        server.quit()
        
        print_colored(f"[✓] Compte SMTP validé : {email} via {smtp_server}", Colors.GREEN)
        return True
        
    except Exception as e:
        print_colored(f"[✗] Compte SMTP invalide : {email} via {smtp_server or 'auto-détecté'} - {e}", Colors.RED)
        return False

def validate_all_smtp_accounts():
    """Valide tous les comptes SMTP et garde seulement les valides"""
    global VALID_SMTP_ACCOUNTS
    
    if not SMTP_ACCOUNTS:
        return
    
    print_colored(f"[*] Validation de {len(SMTP_ACCOUNTS)} comptes SMTP...", Colors.YELLOW)
    
    # Utiliser ThreadPoolExecutor pour valider en parallèle
    max_validation_threads = min(5, len(SMTP_ACCOUNTS))
    with ThreadPoolExecutor(max_workers=max_validation_threads) as executor:
        future_to_account = {executor.submit(validate_smtp_account, account): account 
                           for account in SMTP_ACCOUNTS}
        
        for future in as_completed(future_to_account):
            account = future_to_account[future]
            try:
                is_valid = future.result()
                if is_valid:
                    VALID_SMTP_ACCOUNTS.append(account)
            except Exception as e:
                print_colored(f"[-] Erreur validation {account['email']}: {e}", Colors.RED)
    
    print_colored(f"[+] {len(VALID_SMTP_ACCOUNTS)} comptes SMTP validés sur {len(SMTP_ACCOUNTS)}", Colors.GREEN)
    
    # Supprimer les comptes invalides du fichier
    if len(VALID_SMTP_ACCOUNTS) != len(SMTP_ACCOUNTS):
        save_valid_smtp_accounts()

def save_valid_smtp_accounts():
    """Sauvegarde les comptes SMTP valides dans le fichier"""
    try:
        smtp_file = CONFIG.get('SMTP_ACCOUNTS_FILE', 'smtp.txt')
        backup_file = f"{smtp_file}.backup"
        
        # Faire une sauvegarde
        if os.path.exists(smtp_file):
            os.rename(smtp_file, backup_file)
            print_colored(f"[+] Sauvegarde créée : {backup_file}", Colors.CYAN)
        
        # Écrire les comptes valides avec le nouveau format
        with open(smtp_file, 'w', encoding='utf-8') as f:
            f.write("# Comptes SMTP valides (mis à jour automatiquement)\n")
            f.write("# Format: email:password:smtp_server\n")
            for account in VALID_SMTP_ACCOUNTS:
                smtp_server = account.get('smtp_server', '')
                if smtp_server:
                    f.write(f"{account['email']}:{account['password']}:{smtp_server}\n")
                else:
                    f.write(f"{account['email']}:{account['password']}\n")
        
        print_colored(f"[+] Fichier {smtp_file} mis à jour avec {len(VALID_SMTP_ACCOUNTS)} comptes valides", Colors.GREEN)
        
    except Exception as e:
        print_colored(f"[-] Erreur sauvegarde comptes SMTP: {e}", Colors.RED)

def create_smtp_connection_auth(account):
    """OBSOLÈTE - Remplacé par get_fresh_smtp_connection"""
    return get_fresh_smtp_connection(account)

def send_email_with_auth(account, recipient_email, subject, message, attachments=None):
    """NOUVELLE VERSION: Envoie un email avec authentification SMTP en utilisant les connexions persistantes"""
    global auth_email_counter, auth_success_counter, auth_error_counter
    
    sender_email = account['email']
    sender_name = CONFIG.get('SENDER_NAME', '')
    
    try:
        # Utiliser le système de connexion persistante (pas de fermeture automatique)
        server = get_fresh_smtp_connection(account, force_new=False)
        if not server:
            auth_error_counter += 1
            auth_email_counter += 1
            return False
        
        token = generate_token()
        processed_subject = process_config_value(subject)
        
        if CONFIG.get('ADD_TOKEN_TO_SUBJECT', True):
            final_subject = f"{processed_subject} - {token}"
        else:
            final_subject = processed_subject
        
        msg = MIMEMultipart('alternative')
        formatted_name = format_sender_name(sender_name, sender_email)
        msg['From'] = formataddr((formatted_name, sender_email))
        msg['To'] = recipient_email
        msg['Subject'] = final_subject
        msg['Date'] = formatdate(localtime=True)
        msg['Message-ID'] = generate_message_id_enhanced(sender_email.split('@')[1])
        
        # Appliquer les headers ultra-renforcés
        msg = add_ultra_enhanced_anti_spam_headers(msg, sender_email, recipient_email, token)
        
        plain_text = re.sub(r'<[^>]+>', '', message)
        msg.attach(MIMEText(plain_text, 'plain', 'utf-8'))
        msg.attach(MIMEText(message, 'html', 'utf-8'))
        
        if attachments:
            attach_files(msg, attachments)
        
        server.sendmail(sender_email, [recipient_email], msg.as_string())
        
        auth_success_counter += 1
        auth_email_counter += 1
        timestamp = datetime.now().strftime("%H:%M:%S")
        smtp_server_info = f" [{account.get('smtp_server', 'auto')}]" if account.get('smtp_server') else ""
        
        # Affichage différent selon le mode BCC
        if CONFIG.get('USE_BCC_MODE', False):
            print_colored(f"[{timestamp}] ✓ AUTH: {sender_email} → {recipient_email} [Ref-{token}]{smtp_server_info}", Colors.GREEN)
        else:
            print_colored(f"[{timestamp}] ✓ AUTH PERSISTANT: {sender_email} → {recipient_email} [Ref-{token}]{smtp_server_info}", Colors.GREEN)
        
        return True
        
    except Exception as e:
        auth_error_counter += 1
        auth_email_counter += 1
        timestamp = datetime.now().strftime("%H:%M:%S")
        smtp_server_info = f" [{account.get('smtp_server', 'auto')}]" if account.get('smtp_server') else ""
        print_colored(f"[{timestamp}] ✗ AUTH: {sender_email} → {recipient_email} - {e}{smtp_server_info}", Colors.RED)
        
        # En cas d'erreur, marquer la connexion comme défaillante pour forcer une reconnexion
        with SMTP_LOCK:
            if sender_email in SMTP_CONNECTIONS:
                try:
                    SMTP_CONNECTIONS[sender_email].quit()
                except:
                    try:
                        SMTP_CONNECTIONS[sender_email].close()
                    except:
                        pass
                del SMTP_CONNECTIONS[sender_email]
                if sender_email in SMTP_CONNECTION_USAGE:
                    del SMTP_CONNECTION_USAGE[sender_email]
                CONNECTION_STATS['active_connections'] -= 1
                CONNECTION_STATS['connections_rotated'] += 1
                print_colored(f"[⚠️] Connexion {sender_email} supprimée du pool après erreur", Colors.YELLOW)
        
        save_failed_email(recipient_email)
        return False

def send_bcc_email_with_auth(account, recipient_emails_batch, subject, message, attachments=None):
    """NOUVELLE VERSION: Envoie un email en BCC avec authentification SMTP"""
    global auth_email_counter, auth_success_counter, auth_error_counter
    
    sender_email = account['email']
    sender_name = CONFIG.get('SENDER_NAME', '')
    visible_to_email = CONFIG.get('BCC_TO_ADDRESS', 'keevcloud@gmail.com')
    visible_to_name = CONFIG.get('BCC_TO_NAME', 'Destinataire Principal')
    
    try:
        # En mode BCC, on peut utiliser des connexions plus fréquemment renouvelées
        server = get_fresh_smtp_connection(account, force_new=False)
        if not server:
            auth_error_counter += len(recipient_emails_batch)
            auth_email_counter += len(recipient_emails_batch)
            return False
        
        token = generate_token()
        processed_subject = process_config_value(subject)
        
        if CONFIG.get('ADD_TOKEN_TO_SUBJECT', True):
            final_subject = f"{processed_subject} - {token}"
        else:
            final_subject = processed_subject
        
        msg = MIMEMultipart('alternative')
        formatted_name = format_sender_name(sender_name, sender_email)
        msg['From'] = formataddr((formatted_name, sender_email))
        msg['To'] = formataddr((visible_to_name, visible_to_email))
        msg['Bcc'] = ', '.join(recipient_emails_batch)
        msg['Subject'] = final_subject
        msg['Date'] = formatdate(localtime=True)
        msg['Message-ID'] = generate_message_id_enhanced(sender_email.split('@')[1])
        
        # Appliquer les headers ultra-renforcés
        msg = add_ultra_enhanced_anti_spam_headers(msg, sender_email, recipient_emails_batch[0], token)
        msg['X-BCC-Recipients'] = str(len(recipient_emails_batch))
        
        plain_text = re.sub(r'<[^>]+>', '', message)
        msg.attach(MIMEText(plain_text, 'plain', 'utf-8'))
        msg.attach(MIMEText(message, 'html', 'utf-8'))
        
        if attachments:
            attach_files(msg, attachments)
        
        all_recipients = [visible_to_email] + recipient_emails_batch
        server.sendmail(sender_email, all_recipients, msg.as_string())
        
        auth_success_counter += len(recipient_emails_batch)
        auth_email_counter += len(recipient_emails_batch)
        timestamp = datetime.now().strftime("%H:%M:%S")
        bcc_list = ", ".join(recipient_emails_batch[:3]) + ("..." if len(recipient_emails_batch) > 3 else "")
        smtp_server_info = f" [{account.get('smtp_server', 'auto')}]" if account.get('smtp_server') else ""
        print_colored(f"[{timestamp}] ✓ AUTH BCC: {sender_email} → {visible_to_email} + {len(recipient_emails_batch)} BCC ({bcc_list}) [Ref-{token}]{smtp_server_info}", Colors.GREEN)
        return True
        
    except Exception as e:
        auth_error_counter += len(recipient_emails_batch)
        auth_email_counter += len(recipient_emails_batch)
        timestamp = datetime.now().strftime("%H:%M:%S")
        smtp_server_info = f" [{account.get('smtp_server', 'auto')}]" if account.get('smtp_server') else ""
        print_colored(f"[{timestamp}] ✗ AUTH BCC: {sender_email} → {len(recipient_emails_batch)} destinataires - {e}{smtp_server_info}", Colors.RED)
        
        # En cas d'erreur, marquer la connexion comme défaillante
        with SMTP_LOCK:
            if sender_email in SMTP_CONNECTIONS:
                try:
                    SMTP_CONNECTIONS[sender_email].quit()
                except:
                    try:
                        SMTP_CONNECTIONS[sender_email].close()
                    except:
                        pass
                del SMTP_CONNECTIONS[sender_email]
                if sender_email in SMTP_CONNECTION_USAGE:
                    del SMTP_CONNECTION_USAGE[sender_email]
                CONNECTION_STATS['active_connections'] -= 1
                CONNECTION_STATS['connections_rotated'] += 1
                print_colored(f"[⚠️] Connexion {sender_email} supprimée du pool après erreur", Colors.YELLOW)
        
        for email in recipient_emails_batch:
            save_failed_email(email)
        return False

def send_emails_with_auth_mode(recipient_emails, subject, message, attachments=None):
    """NOUVELLE VERSION: Envoie les emails en mode authentification avec connexions intelligentes"""
    global auth_email_counter, auth_success_counter, auth_error_counter, start_time
    global current_smtp_index, smtp_rotation_counter
    
    auth_email_counter = 0
    auth_success_counter = 0
    auth_error_counter = 0
    start_time = time.time()  # CORRECTION: Initialiser start_time
    
    if not VALID_SMTP_ACCOUNTS:
        print_colored("[-] Aucun compte SMTP valide disponible", Colors.RED)
        return
    
    # Configuration
    use_sequential_mode = CONFIG.get('USE_SEQUENTIAL_MODE', True)
    max_simultaneous_smtp = CONFIG.get('MAX_SIMULTANEOUS_SMTP', 3)
    use_bcc_mode = CONFIG.get('USE_BCC_MODE', False)
    
    # Initialisation des compteurs de rotation
    current_smtp_index = 0
    smtp_rotation_counter = 0
    
    print_colored(f"[+] 🚀 MODE AUTH V4.3 - CONNEXIONS INTELLIGENTES", Colors.GREEN)
    print_colored(f"[+] 🔄 Rotation des comptes SMTP avec réutilisation optimale", Colors.MAGENTA)
    
    if use_bcc_mode:
        print_colored(f"[+] 🚫 MODE BCC: Connexions avec rotation normale", Colors.YELLOW)
    else:
        print_colored(f"[+] 💾 MODE PERSISTANT: Connexions réutilisées au maximum", Colors.MAGENTA)
    
    print_colored(f"[+] 🛡️ PROTECTION ANTI-SPAM MAXIMALE avec headers ultra-réalistes", Colors.MAGENTA)
    print_colored(f"[+] 📧 FORMAT SMTP: email:password:smtp_server", Colors.MAGENTA)
    
    # Affichage du mode selon la configuration
    if use_sequential_mode:
        print_colored(f"[+] 🔄 MODE SÉQUENTIEL ACTIVÉ - Rotation intelligente", Colors.GREEN)
        print_colored(f"[+] {len(VALID_SMTP_ACCOUNTS)} comptes SMTP en rotation", Colors.CYAN)
        
        if use_bcc_mode:
            print_colored(f"[+] Mode BCC séquentiel: Un compte SMTP par batch", Colors.MAGENTA)
            send_emails_sequential_bcc_mode(recipient_emails, subject, message, attachments)
        else:
            print_colored(f"[+] Mode individuel persistant: Réutilisation maximale des connexions", Colors.MAGENTA)
            send_emails_sequential_individual_mode(recipient_emails, subject, message, attachments)
    else:
        print_colored(f"[+] ⚡ MODE SIMULTANÉ ACTIVÉ - {max_simultaneous_smtp} SMTP en parallèle", Colors.GREEN)
        print_colored(f"[+] {len(VALID_SMTP_ACCOUNTS)} comptes SMTP disponibles", Colors.CYAN)
        
        if use_bcc_mode:
            print_colored(f"[+] Mode BCC simultané: {max_simultaneous_smtp} comptes SMTP en parallèle", Colors.MAGENTA)
            send_emails_simultaneous_bcc_mode(recipient_emails, subject, message, attachments, max_simultaneous_smtp)
        else:
            print_colored(f"[+] Mode individuel simultané persistant: {max_simultaneous_smtp} comptes SMTP en parallèle", Colors.MAGENTA)
            send_emails_simultaneous_individual_mode(recipient_emails, subject, message, attachments, max_simultaneous_smtp)
    
    print_colored(f"[✅] Envoi terminé avec mode AUTH V4.3 + CONNEXIONS INTELLIGENTES", Colors.GREEN)

def send_emails_sequential_individual_mode(recipient_emails, subject, message, attachments=None):
    """NOUVELLE VERSION: Mode séquentiel individuel avec connexions persistantes"""
    print_colored(f"[💾] DÉMARRAGE MODE SÉQUENTIEL PERSISTANT", Colors.MAGENTA)
    print_colored(f"[*] {len(recipient_emails)} emails à envoyer avec connexions réutilisées", Colors.CYAN)
    
    for i, recipient_email in enumerate(recipient_emails, 1):
        # Obtenir le prochain compte SMTP en rotation
        account = get_next_smtp_account_sequential()
        if not account:
            print_colored(f"[-] Aucun compte SMTP disponible pour {recipient_email}", Colors.RED)
            continue
        
        smtp_server_display = account.get('smtp_server', 'auto-détecté')
        rotation_info = f"(rotation {smtp_rotation_counter}, cycle {(smtp_rotation_counter-1)//len(VALID_SMTP_ACCOUNTS)+1})"
        
        print_colored(f"[📧] {i}/{len(recipient_emails)}: {recipient_email} → {account['email']} via {smtp_server_display} {rotation_info}", Colors.CYAN)
        
        # Envoyer l'email avec ce compte (la connexion sera réutilisée)
        success = send_email_with_auth(account, recipient_email, subject, message, attachments)
        
        if success:
            print_colored(f"[✓] Email {i} envoyé avec succès (connexion persistante)", Colors.GREEN)
        else:
            print_colored(f"[✗] Échec envoi email {i}", Colors.RED)
        
        # Petite pause entre les emails (0.5 seconde en mode persistant)
        if i < len(recipient_emails):
            time.sleep(0.5)
        
        # Afficher les statistiques périodiquement
        if i % 50 == 0:
            print_statistics_auth()
    
    print_colored(f"[✅] MODE SÉQUENTIEL PERSISTANT TERMINÉ", Colors.GREEN)

def send_emails_sequential_bcc_mode(recipient_emails, subject, message, attachments=None):
    """NOUVELLE VERSION: Mode séquentiel BCC avec rotation normale"""
    print_colored(f"[🔄] DÉMARRAGE MODE SÉQUENTIEL BCC", Colors.MAGENTA)
    
    bcc_batch_size = CONFIG.get('BCC_BATCH_SIZE', 50)
    print_colored(f"[*] {len(recipient_emails)} emails divisés en batches de {bcc_batch_size}", Colors.CYAN)
    
    # Diviser les emails en batches BCC
    email_batches = []
    for i in range(0, len(recipient_emails), bcc_batch_size):
        batch = recipient_emails[i:i + bcc_batch_size]
        email_batches.append(batch)
    
    print_colored(f"[*] {len(email_batches)} batches BCC créés", Colors.CYAN)
    
    for batch_num, batch in enumerate(email_batches, 1):
        # Obtenir le prochain compte SMTP en rotation
        account = get_next_smtp_account_sequential()
        if not account:
            print_colored(f"[-] Aucun compte SMTP disponible pour le batch {batch_num}", Colors.RED)
            continue
        
        smtp_server_display = account.get('smtp_server', 'auto-détecté')
        rotation_info = f"(rotation {smtp_rotation_counter}, cycle {(smtp_rotation_counter-1)//len(VALID_SMTP_ACCOUNTS)+1})"
        
        print_colored(f"[📦] BATCH {batch_num}/{len(email_batches)}: {len(batch)} destinataires → {account['email']} via {smtp_server_display} {rotation_info}", Colors.CYAN)
        
        # Envoyer le batch BCC avec ce compte
        success = send_bcc_email_with_auth(account, batch, subject, message, attachments)
        
        if success:
            print_colored(f"[✓] Batch {batch_num} envoyé avec succès ({len(batch)} emails)", Colors.GREEN)
        else:
            print_colored(f"[✗] Échec envoi batch {batch_num}", Colors.RED)
        
        # Pause entre les batches (2 secondes)
        if batch_num < len(email_batches):
            time.sleep(2)
        
        # Pause automatique après plusieurs batches réussis
        if batch_num % BCC_BATCHES_BEFORE_PAUSE == 0:
            print_colored(f"[⏸️] {batch_num} lots BCC envoyés. PAUSE OBLIGATOIRE de {BCC_PAUSE_SECONDS} secondes...", Colors.YELLOW)
            print_statistics_auth()
            print_connection_pool_stats()
            
            for remaining in range(BCC_PAUSE_SECONDS, 0, -1):
                print_colored(f"[⏳] Pause en cours... {remaining} secondes restantes", Colors.YELLOW)
                time.sleep(1)
            
            print_colored(f"[▶️] FIN DE PAUSE - Reprise de l'envoi", Colors.GREEN)
    
    print_colored(f"[✅] MODE SÉQUENTIEL BCC TERMINÉ", Colors.GREEN)

def send_emails_simultaneous_individual_mode(recipient_emails, subject, message, attachments, max_simultaneous_smtp):
    """NOUVELLE VERSION: Mode simultané individuel avec connexions persistantes"""
    print_colored(f"[⚡] DÉMARRAGE MODE SIMULTANÉ PERSISTANT", Colors.MAGENTA)
    print_colored(f"[*] {len(recipient_emails)} emails à envoyer avec {max_simultaneous_smtp} SMTP en parallèle", Colors.CYAN)
    
    # Diviser les emails en groupes pour chaque série de comptes SMTP simultanés
    emails_processed = 0
    
    while emails_processed < len(recipient_emails):
        # Obtenir le prochain groupe de comptes SMTP simultanés
        smtp_accounts = get_smtp_accounts_simultaneous(max_simultaneous_smtp)
        if not smtp_accounts:
            print_colored(f"[-] Aucun compte SMTP disponible", Colors.RED)
            break
        
        # Calculer combien d'emails chaque compte va traiter
        remaining_emails = recipient_emails[emails_processed:]
        emails_per_account = len(remaining_emails) // len(smtp_accounts)
        remainder = len(remaining_emails) % len(smtp_accounts)
        
        # Répartir les emails entre les comptes
        account_email_groups = []
        start_idx = 0
        
        for i, account in enumerate(smtp_accounts):
            group_size = emails_per_account + (1 if i < remainder else 0)
            end_idx = start_idx + group_size
            account_emails = remaining_emails[start_idx:end_idx]
            if account_emails:  # Seulement si il y a des emails à traiter
                account_email_groups.append((account, account_emails))
            start_idx = end_idx
        
        if not account_email_groups:
            break
        
        cycle_info = f"(Cycle {(smtp_rotation_counter // max_simultaneous_smtp) + 1})"
        print_colored(f"[⚡] LANCEMENT SIMULTANÉ PERSISTANT {cycle_info}: {len(account_email_groups)} comptes SMTP en parallèle", Colors.MAGENTA)
        
        for account, emails in account_email_groups:
            smtp_server_display = account.get('smtp_server', 'auto-détecté')
            print_colored(f"    → {account['email']} via {smtp_server_display}: {len(emails)} emails assignés (connexion persistante)", Colors.CYAN)
        
        # Fonction pour envoyer les emails d'un compte en thread
        def send_account_emails_thread(account_data):
            account, emails = account_data
            thread_success = 0
            
            for email in emails:
                if send_email_with_auth(account, email, subject, message, attachments):
                    thread_success += 1
                time.sleep(0.5)  # Pause courte entre les emails
            
            return thread_success
        
        # Lancer les threads en parallèle
        with ThreadPoolExecutor(max_workers=len(account_email_groups)) as executor:
            futures = [executor.submit(send_account_emails_thread, account_data) for account_data in account_email_groups]
            
            total_processed = 0
            for future in as_completed(futures):
                try:
                    thread_result = future.result()
                    total_processed += thread_result
                except Exception as e:
                    print_colored(f"[-] Erreur thread simultané: {e}", Colors.RED)
        
        emails_processed += sum(len(emails) for _, emails in account_email_groups)
        print_colored(f"[📊] Traité {emails_processed}/{len(recipient_emails)} emails avec connexions persistantes", Colors.YELLOW)
        
        # Afficher les statistiques
        if emails_processed % 100 == 0:
            print_statistics_auth()
    
    print_colored(f"[✅] MODE SIMULTANÉ PERSISTANT TERMINÉ", Colors.GREEN)

def send_emails_simultaneous_bcc_mode(recipient_emails, subject, message, attachments, max_simultaneous_smtp):
    """NOUVELLE VERSION: Mode simultané BCC avec rotation"""
    print_colored(f"[⚡] DÉMARRAGE MODE SIMULTANÉ BCC", Colors.MAGENTA)
    
    bcc_batch_size = CONFIG.get('BCC_BATCH_SIZE', 50)
    print_colored(f"[*] {len(recipient_emails)} emails divisés en batches de {bcc_batch_size}", Colors.CYAN)
    print_colored(f"[*] {max_simultaneous_smtp} comptes SMTP traiteront les batches en parallèle", Colors.CYAN)
    
    # Diviser les emails en batches BCC
    email_batches = []
    for i in range(0, len(recipient_emails), bcc_batch_size):
        batch = recipient_emails[i:i + bcc_batch_size]
        email_batches.append(batch)
    
    print_colored(f"[*] {len(email_batches)} batches BCC créés pour traitement simultané", Colors.CYAN)
    
    # Traiter les batches par groupes simultanés
    batches_processed = 0
    
    while batches_processed < len(email_batches):
        # Obtenir le prochain groupe de comptes SMTP simultanés
        smtp_accounts = get_smtp_accounts_simultaneous(max_simultaneous_smtp)
        if not smtp_accounts:
            print_colored(f"[-] Aucun compte SMTP disponible", Colors.RED)
            break
        
        # Prendre autant de batches qu'il y a de comptes simultanés
        remaining_batches = email_batches[batches_processed:batches_processed + len(smtp_accounts)]
        
        if not remaining_batches:
            break
        
        # Associer chaque batch à un compte SMTP
        batch_account_pairs = list(zip(remaining_batches, smtp_accounts))
        
        cycle_info = f"(Cycle {(batches_processed // max_simultaneous_smtp) + 1})"
        print_colored(f"[⚡] LANCEMENT SIMULTANÉ BCC {cycle_info}: {len(batch_account_pairs)} batches", Colors.MAGENTA)
        
        for i, (batch, account) in enumerate(batch_account_pairs, batches_processed + 1):
            smtp_server_display = account.get('smtp_server', 'auto-détecté')
            print_colored(f"    → Batch {i}: {len(batch)} destinataires via {account['email']} [{smtp_server_display}]", Colors.CYAN)
        
        # Fonction pour envoyer un batch BCC en thread
        def send_bcc_batch_thread(batch_account_pair):
            batch, account = batch_account_pair
            return send_bcc_email_with_auth(account, batch, subject, message, attachments)
        
        # Lancer les threads BCC en parallèle
        with ThreadPoolExecutor(max_workers=len(batch_account_pairs)) as executor:
            futures = [executor.submit(send_bcc_batch_thread, pair) for pair in batch_account_pairs]
            
            successful_batches = 0
            for future in as_completed(futures):
                try:
                    if future.result():
                        successful_batches += 1
                except Exception as e:
                    print_colored(f"[-] Erreur thread BCC simultané: {e}", Colors.RED)
        
        batches_processed += len(batch_account_pairs)
        total_emails_processed = batches_processed * bcc_batch_size
        print_colored(f"[📊] Traité {batches_processed}/{len(email_batches)} batches (~{min(total_emails_processed, len(recipient_emails))} emails)", Colors.YELLOW)
        
        # Pause entre les groupes simultanés
        if batches_processed < len(email_batches):
            time.sleep(3)
        
        # Afficher les statistiques périodiquement
        if batches_processed % (BCC_BATCHES_BEFORE_PAUSE * max_simultaneous_smtp) == 0:
            print_colored(f"[⏸️] Pause après {batches_processed} batches. PAUSE de {BCC_PAUSE_SECONDS} secondes...", Colors.YELLOW)
            print_statistics_auth()
            print_connection_pool_stats()
            
            for remaining in range(BCC_PAUSE_SECONDS, 0, -1):
                print_colored(f"[⏳] Pause en cours... {remaining} secondes restantes", Colors.YELLOW)
                time.sleep(1)
            
            print_colored(f"[▶️] FIN DE PAUSE - Reprise du mode simultané", Colors.GREEN)
    
    print_colored(f"[✅] MODE SIMULTANÉ BCC TERMINÉ", Colors.GREEN)

def load_sender_domains():
    """Charge la liste des domaines d'expéditeur depuis le fichier spécifié"""
    global SENDER_DOMAINS
    try:
        domain_file = CONFIG.get('SENDER_DOMAIN_List', 'dom.txt')
        if os.path.exists(domain_file):
            with open(domain_file, 'r', encoding='utf-8') as f:
                SENDER_DOMAINS = [line.strip() for line in f if line.strip() and not line.startswith('#') and '.' in line]
            print_colored(f"[+] {len(SENDER_DOMAINS)} domaines d'expéditeur chargés depuis {domain_file}", Colors.GREEN)
            for i, domain in enumerate(SENDER_DOMAINS[:5]):
                print_colored(f"    → {domain}", Colors.CYAN)
            if len(SENDER_DOMAINS) > 5:
                print_colored(f"    ... et {len(SENDER_DOMAINS) - 5} autres domaines", Colors.CYAN)
        else:
            print_colored(f"[!] Fichier {domain_file} non trouvé, utilisation du domaine par défaut", Colors.YELLOW)
            default_domain = CONFIG.get('SENDER_DOMAIN', 'vialis.net')
            SENDER_DOMAINS = [default_domain]
    except Exception as e:
        print_colored(f"[-] Erreur chargement domaines d'expéditeur: {e}", Colors.RED)
        default_domain = CONFIG.get('SENDER_DOMAIN', 'vialis.net')
        SENDER_DOMAINS = [default_domain]

def get_current_sender_domain():
    """Retourne le domaine d'expéditeur actuel selon la rotation configurée"""
    global current_domain_index
    
    if not CONFIG.get('SENDER_DOMAIN_ROTATE', False) or not SENDER_DOMAINS:
        return CONFIG.get('SENDER_DOMAIN', 'vialis.net')
    
    domain = SENDER_DOMAINS[current_domain_index % len(SENDER_DOMAINS)]
    return domain

def rotate_to_next_domain():
    """Passe au domaine suivant et remet les compteurs à zéro"""
    global current_domain_index, domain_email_counter
    
    if not CONFIG.get('SENDER_DOMAIN_ROTATE', False) or len(SENDER_DOMAINS) <= 1:
        return get_current_sender_domain()
    
    old_domain = get_current_sender_domain()
    current_domain_index += 1
    new_domain = get_current_sender_domain()
    
    print_colored(f"[🔄] Rotation de domaine {old_domain} → {new_domain}", Colors.YELLOW)
    
    domain_email_counter = 0
    
    return new_domain

def increment_domain_counter():
    """Incrémente le compteur d'emails pour le domaine actuel"""
    global domain_email_counter
    
    if CONFIG.get('SENDER_DOMAIN_ROTATE', False):
        domain_email_counter += 1

def generate_token():
    """Génère un token de référence aléatoire avec gestion améliorée des hashtags"""
    token_format = CONFIG.get('TOKEN_FORMAT', 'Ref-####-########')
    token = generate_characters_from_hashtags(token_format)
    
    if CONFIG.get('DEBUG_MODE', False):
        print_colored(f"[DEBUG] Token généré: {token_format} → {token}", Colors.MAGENTA)
    
    return token

def generate_random_username():
    """Génère un nom d'utilisateur aléatoire avec support des hashtags"""
    username_format = CONFIG.get('USERNAME_FORMAT', '')
    
    if username_format and '#' in username_format:
        username = generate_characters_from_hashtags(username_format)
        if CONFIG.get('DEBUG_MODE', False):
            print_colored(f"[DEBUG] Username généré depuis format: {username_format} → {username}", Colors.MAGENTA)
        return username
    
    prefixes = ['info', 'contact', 'support', 'service', 'admin', 'team', 'sales', 'hello', 'welcome', 'news']
    suffixes = ['', '.pro', '.team', '.info', '.service', '.contact']
    numbers = [''] + [str(random.randint(1, 999)) for _ in range(10)]
    
    base_name = random.choice(prefixes)
    if random.choice([True, False]):
        base_name += random.choice(numbers)
    base_name += random.choice(suffixes)
    
    return base_name

def load_fixed_users():
    """Charge la liste des utilisateurs fixes depuis user_fixe.txt"""
    global FIXED_USERS
    try:
        if os.path.exists('user_fixe.txt'):
            with open('user_fixe.txt', 'r', encoding='utf-8') as f:
                FIXED_USERS = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            print_colored(f"[+] {len(FIXED_USERS)} utilisateurs fixes chargés", Colors.GREEN)
            for user in FIXED_USERS:
                print_colored(f"    → {user}", Colors.CYAN)
        else:
            print_colored("[*] Fichier user_fixe.txt non trouvé, mode utilisateur fixe simple utilisé", Colors.YELLOW)
    except Exception as e:
        print_colored(f"[-] Erreur chargement user_fixe.txt: {e}", Colors.RED)
        FIXED_USERS = []

def get_sender_email(recipient_email=None, domain_override=None):
    """Retourne l'email expéditeur selon le mode configuré avec support des hashtags"""
    username_mode = CONFIG.get('USERNAME_MODE', 'FIXED_SINGLE')
    
    if domain_override:
        domain = domain_override
    else:
        domain = get_current_sender_domain()
    
    if username_mode == 'RANDOM_GENERATED':
        username = generate_random_username()
        return f"{username}@{domain}"
    
    elif username_mode == 'FIXED_MULTIPLE' and FIXED_USERS:
        username = random.choice(FIXED_USERS)
        username = process_config_value(username)
        return f"{username}@{domain}"
    
    else:
        username = CONFIG.get('EMAIL_USERNAME', 'info')
        username = process_config_value(username)
        if '@' in username:
            local_part = username.split('@')[0]
            return f"{local_part}@{domain}"
        return f"{username}@{domain}"

def print_statistics_auth():
    """Affiche les statistiques du mode AUTH avec connexions intelligentes"""
    current_time = time.time()
    elapsed = current_time - start_time if start_time else 0
    rate = auth_email_counter / elapsed if elapsed > 0 else 0
    
    # Calculer le pourcentage d'optimisation
    if CONNECTION_STATS['total_connections_created'] > 0:
        optimization_percent = (CONNECTION_STATS['connections_saved'] / (CONNECTION_STATS['connections_saved'] + CONNECTION_STATS['total_connections_created'])) * 100
    else:
        optimization_percent = 0
    
    # Déterminer le mode actuel
    mode_info = "SÉQUENTIEL" if CONFIG.get('USE_SEQUENTIAL_MODE', True) else "SIMULTANÉ"
    if not CONFIG.get('USE_SEQUENTIAL_MODE', True):
        max_simultaneous = CONFIG.get('MAX_SIMULTANEOUS_SMTP', 3)
        mode_info += f" ({max_simultaneous}x)"
    
    # Déterminer si c'est du BCC ou persistant
    connection_mode = "BCC" if CONFIG.get('USE_BCC_MODE', False) else "PERSISTANT"
    
    stats = f"""
{Colors.BOLD}{Colors.BLUE}┌─ STATISTIQUES MODE AUTH V4.3 ({mode_info} + {connection_mode}) ────┐{Colors.RESET}
{Colors.GREEN}│ ✓ Emails envoyés avec succès : {auth_success_counter:>6}                    │{Colors.RESET}
{Colors.RED}│ ✗ Emails en erreur          : {auth_error_counter:>6}                    │{Colors.RESET}
{Colors.CYAN}│ ⚡ Total traité             : {auth_email_counter:>6}                    │{Colors.RESET}
{Colors.YELLOW}│ ⏱️  Temps écoulé             : {elapsed:>6.1f}s                   │{Colors.RESET}
{Colors.MAGENTA}│ 📊 Vitesse moyenne          : {rate:>6.1f} emails/s             │{Colors.RESET}
{Colors.CYAN}│ 📧 Comptes SMTP actifs       : {len(VALID_SMTP_ACCOUNTS):>6}                    │{Colors.RESET}
{Colors.CYAN}│ 🔄 Rotations SMTP effectuées : {smtp_rotation_counter:>6}                    │{Colors.RESET}
{Colors.RED}│ 🚫 Connexions avec rotation  : {CONNECTION_STATS['connections_rotated']:>6}                    │{Colors.RESET}
{Colors.GREEN}│ 🚀 Optimisation connexions   : {optimization_percent:>6.1f}%                   │{Colors.RESET}
{Colors.MAGENTA}│ 💾 Mode connexion            : {connection_mode:>10}               │{Colors.RESET}
{Colors.MAGENTA}│ 🛡️ Headers ultra-renforcés   : {Colors.BOLD}ACTIFS{Colors.RESET}{Colors.MAGENTA}                 │{Colors.RESET}
{Colors.BOLD}{Colors.BLUE}└──────────────────────────────────────────────────────────────┘{Colors.RESET}
    """
    print(stats)

def get_current_port():
    """Retourne le port actuel selon la rotation configurée"""
    global current_port_index, PORT_RANGE_START, PORT_RANGE_END
    
    if not CONFIG.get('PORT_ROTATE', False):
        return CONFIG.get('PROXY_PORT', 30000)
    
    port_range = PORT_RANGE_END - PORT_RANGE_START + 1
    current_port = PORT_RANGE_START + (current_port_index % port_range)
    return current_port

def init_port_counters():
    """Initialise correctement tous les compteurs de ports"""
    global port_email_counter, port_error_counter, consecutive_errors
    global current_port_index, PORT_RANGE_START, PORT_RANGE_END
    global EMAILS_PER_PORT_ROTATION, ERRORS_PER_PORT_ROTATION, max_consecutive_errors
    
    PORT_RANGE_START = CONFIG.get('PORT_RANGE_START', 30000)
    PORT_RANGE_END = CONFIG.get('PORT_RANGE_END', 30010)
    EMAILS_PER_PORT_ROTATION = CONFIG.get('EMAILS_PER_PORT_ROTATION', 50)
    ERRORS_PER_PORT_ROTATION = CONFIG.get('ERRORS_PER_PORT_ROTATION', 2)
    max_consecutive_errors = CONFIG.get('MAX_CONSECUTIVE_ERRORS', 2)
    
    current_port_index = 0
    port_email_counter = 0
    port_error_counter = 0
    consecutive_errors = 0

def should_rotate_port():
    """Vérifie si on doit changer de port"""
    global port_email_counter, port_error_counter, consecutive_errors
    
    if not CONFIG.get('PORT_ROTATE', False):
        return False
    
    emails_limit = CONFIG.get('EMAILS_PER_PORT_ROTATION', 50)
    errors_limit = CONFIG.get('ERRORS_PER_PORT_ROTATION', 2)
    
    should_rotate = (port_email_counter >= emails_limit) or \
                   (port_error_counter >= errors_limit) or \
                   (consecutive_errors >= max_consecutive_errors)
    
    if should_rotate and CONFIG.get('DEBUG_MODE', False):
        reason = ""
        if port_email_counter >= emails_limit:
            reason = f"emails_limit({port_email_counter}/{emails_limit})"
        elif port_error_counter >= errors_limit:
            reason = f"errors_limit({port_error_counter}/{errors_limit})"
        elif consecutive_errors >= max_consecutive_errors:
            reason = f"consecutive_errors({consecutive_errors}/{max_consecutive_errors})"
        
        print_colored(f"[DEBUG] Rotation nécessaire - Raison: {reason}", Colors.MAGENTA)
    
    return should_rotate

def rotate_to_next_port():
    """Passe au port suivant et remet les compteurs à zéro"""
    global current_port_index, port_email_counter, port_error_counter, consecutive_errors
    
    old_port = get_current_port()
    current_port_index += 1
    new_port = get_current_port()
    
    reason = ""
    if consecutive_errors >= max_consecutive_errors:
        reason = f"après {consecutive_errors} erreurs consécutives"
    elif port_email_counter >= CONFIG.get('EMAILS_PER_PORT_ROTATION', 50):
        reason = f"après {port_email_counter} emails envoyés"
    elif port_error_counter >= CONFIG.get('ERRORS_PER_PORT_ROTATION', 2):
        reason = f"après {port_error_counter} erreurs sur ce port"
    
    print_colored(f"[🔄] Rotation de port {old_port} → {new_port} ({reason})", Colors.YELLOW)
    
    port_email_counter = 0
    port_error_counter = 0
    consecutive_errors = 0
    
    return new_port

def increment_port_counters(success=True):
    """Incrémente les compteurs de port"""
    global port_email_counter, port_error_counter, consecutive_errors
    
    if not CONFIG.get('PORT_ROTATE', False):
        return
    
    if success:
        port_email_counter += 1
        consecutive_errors = 0
    else:
        port_error_counter += 1
        consecutive_errors += 1

def check_and_rotate_port_if_needed():
    """Vérifie et effectue la rotation des ports si nécessaire"""
    if CONFIG.get('PORT_ROTATE', False) and should_rotate_port():
        print_colored(f"[🔄] Rotation de port déclenchée automatiquement", Colors.YELLOW)
        return reconfigure_proxy_with_new_port()
    return False

def reconfigure_proxy_with_new_port():
    """Reconfigure le proxy avec le nouveau port après rotation"""
    if not CONFIG.get('USE_PROXY', False):
        return False
    
    try:
        new_port = rotate_to_next_port()
        proxy_host = CONFIG.get('PROXY_HOST', '127.0.0.1')
        print_colored(f"[🔄] Reconfiguration du proxy SOCKS5 sur {proxy_host}:{new_port}", Colors.CYAN)
        socks.set_default_proxy(socks.SOCKS5, proxy_host, new_port)
        socket.socket = socks.socksocket
        return True
    except Exception as e:
        print_colored(f"[-] Erreur reconfiguration proxy: {e}", Colors.RED)
        return False

def close_smtp_connection(server):
    """Ferme proprement une connexion SMTP"""
    if server:
        try:
            server.quit()
            print_colored(f"[📡] Connexion SMTP fermée", Colors.CYAN)
        except:
            try:
                server.close()
            except:
                pass

def create_smtp_connection(mail_server, server_port, max_attempts=100):
    """Crée une nouvelle connexion SMTP avec retry"""
    debug_mode = CONFIG.get('DEBUG_MODE', False)
    
    for attempt in range(1, max_attempts + 1):
        try:
            print_colored(f"[📡] Connexion SMTP vers {mail_server}:{server_port}...", Colors.YELLOW)
            server = smtplib.SMTP(mail_server, port=server_port, timeout=300)
            if debug_mode:
                server.set_debuglevel(1)
            server.ehlo(SERVER_RDNS)
            print_colored(f"[📡] ✓ Connexion SMTP établie vers {mail_server}:{server_port}", Colors.GREEN)
            return server
        except Exception as e:
            print_colored(f"[-] ✗ Échec connexion SMTP #{attempt} vers {mail_server}:{server_port}: {e}", Colors.RED)
            
            if CONFIG.get('USE_PROXY', False) and CONFIG.get('PORT_ROTATE', False):
                increment_port_counters(success=False)
                if should_rotate_port():
                    print_colored(f"[🔄] Rotation de port nécessaire après échec de connexion", Colors.YELLOW)
                    reconfigure_proxy_with_new_port()
            
            if attempt < max_attempts:
                retry_delay = min(1, attempt * 2)
                print_colored(f"[⏳] Nouvelle tentative dans {retry_delay} secondes...", Colors.YELLOW)
                time.sleep(retry_delay)
    
    print_colored(f"[-] Abandon après {max_attempts} tentatives de connexion", Colors.RED)
    return None

def print_statistics():
    """Affiche les statistiques en temps réel pour le mode normal"""
    if start_time is None:
        return
        
    current_time = time.time()
    elapsed = current_time - start_time
    rate = email_counter / elapsed if elapsed > 0 else 0
    
    port_info = ""
    if CONFIG.get('PORT_ROTATE', False) and CONFIG.get('USE_PROXY', False):
        current_port = get_current_port()
        port_info = f"{Colors.CYAN}│ 🔌 Port proxy actuel        : {current_port:>6}                    │{Colors.RESET}\n"
        port_info += f"{Colors.CYAN}│ 📧 Emails sur ce port       : {port_email_counter:>6}                    │{Colors.RESET}\n"
        port_info += f"{Colors.RED}│ ❌ Erreurs sur ce port      : {port_error_counter:>6}                    │{Colors.RESET}\n"
        port_info += f"{Colors.YELLOW}│ 🔢 Erreurs consécutives     : {consecutive_errors:>6}                    │{Colors.RESET}\n"
    
    domain_info = ""
    if CONFIG.get('SENDER_DOMAIN_ROTATE', False) and len(SENDER_DOMAINS) > 1:
        current_domain = get_current_sender_domain()
        domain_info = f"{Colors.MAGENTA}│ 🌐 Domaine expéditeur actuel: {current_domain:>25} │{Colors.RESET}\n"
        domain_info += f"{Colors.MAGENTA}│ 📨 Emails sur ce domaine    : {domain_email_counter:>6}                    │{Colors.RESET}\n"
    
    # Information sur le mode persistant
    connection_info = ""
    if not CONFIG.get('USE_BCC_MODE', False):
        connection_info = f"{Colors.MAGENTA}│ 💾 Mode connexion           : PERSISTANT            │{Colors.RESET}\n"
    
    stats = f"""
{Colors.BOLD}{Colors.BLUE}┌─ STATISTIQUES EN TEMPS RÉEL (MODE NORMAL) ───────────────────┐{Colors.RESET}
{Colors.GREEN}│ ✓ Emails envoyés avec succès : {success_counter:>6}                    │{Colors.RESET}
{Colors.RED}│ ✗ Emails en erreur          : {error_counter:>6}                    │{Colors.RESET}
{Colors.CYAN}│ ⚡ Total traité             : {email_counter:>6}                    │{Colors.RESET}
{Colors.YELLOW}│ ⏱️  Temps écoulé             : {elapsed:>6.1f}s                   │{Colors.RESET}
{Colors.MAGENTA}│ 📊 Vitesse moyenne          : {rate:>6.1f} emails/s             │{Colors.RESET}
{Colors.MAGENTA}│ 🛡️ Headers ultra-renforcés   : {Colors.BOLD}ACTIFS{Colors.RESET}{Colors.MAGENTA}                 │{Colors.RESET}
{connection_info}{port_info}{domain_info}{Colors.BOLD}{Colors.BLUE}└──────────────────────────────────────────────────────────────┘{Colors.RESET}
    """
    print(stats)

def save_failed_email(email):
    """Sauvegarde un email échoué dans fail.txt"""
    try:
        with open('fail.txt', 'a', encoding='utf-8') as f:
            f.write(f"{email}\n")
    except Exception as e:
        print_colored(f"[-] Erreur sauvegarde email échoué {email}: {e}", Colors.RED)

def clear_fail_file():
    """Vide le fichier fail.txt au début"""
    try:
        with open('fail.txt', 'w', encoding='utf-8') as f:
            f.write("")
        print_colored("[+] Fichier fail.txt initialisé", Colors.GREEN)
    except Exception as e:
        print_colored(f"[-] Erreur initialisation fail.txt: {e}", Colors.RED)

def parse_config_file(config_path):
    config = {}
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                parts = line.split('=', 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()

                    if value.lower() == 'true':
                        config[key] = True
                    elif value.lower() == 'false':
                        config[key] = False
                    elif value.isdigit():
                        config[key] = int(value)
                    else:
                        config[key] = value

        # Valeurs par défaut existantes
        config.setdefault('DEBUG_MODE', False)
        config.setdefault('SHOW_ERRORS_IN_PROGRESS', False)
        config.setdefault('MAX_RETRIES', 5)
        config.setdefault('RETRY_DELAY', 1)
        config.setdefault('USE_PROXY', False)
        config.setdefault('PROXY_HOST', '127.0.0.1')
        config.setdefault('PROXY_PORT', 30000)
        config.setdefault('SMTP_SERVER', 'smtp.vialis.net')
        config.setdefault('SMTP_PORT', 25)
        config.setdefault('USE_FIXED_SMTP', True)
        
        # Valeurs par défaut pour le mode AUTH
        config.setdefault('USE_AUTH_MODE', False)
        config.setdefault('SMTP_ACCOUNTS_FILE', 'smtp.txt')
        config.setdefault('MAX_ACTIVE_SMTP', 5)
        config.setdefault('AUTH_SMTP_SERVER', 'AUTO')
        config.setdefault('AUTH_SMTP_PORT', 587)
        
        # Valeurs par défaut pour les modes séquentiel/simultané
        config.setdefault('USE_SEQUENTIAL_MODE', True)
        config.setdefault('MAX_SIMULTANEOUS_SMTP', 3)
        
        # Valeurs par défaut pour les tokens et usernames
        config.setdefault('TOKEN_LENGTH', 12)
        config.setdefault('TOKEN_FORMAT', 'Ref-####-########')
        config.setdefault('USERNAME_MODE', 'FIXED_SINGLE')
        config.setdefault('USERNAME_FORMAT', '')
        config.setdefault('SENDER_DOMAIN', 'vialis.net')
        config.setdefault('ADD_TOKEN_TO_SUBJECT', True)
        
        # Configuration de la rotation des domaines d'expéditeur
        config.setdefault('SENDER_DOMAIN_ROTATE', False)
        config.setdefault('SENDER_DOMAIN_List', 'dom.txt')
        config.setdefault('EMAILS_PER_DOMAIN_ROTATION', 100)
        
        # Configuration de la rotation des ports
        config.setdefault('PORT_ROTATE', False)
        config.setdefault('EMAILS_PER_PORT_ROTATION', 50)
        config.setdefault('ERRORS_PER_PORT_ROTATION', 2)
        config.setdefault('PORT_RANGE_START', 30000)
        config.setdefault('PORT_RANGE_END', 30010)
        config.setdefault('MAX_CONSECUTIVE_ERRORS', 2)
        
        # Options pour le mode BCC
        config.setdefault('USE_BCC_MODE', False)
        config.setdefault('BCC_TO_ADDRESS', 'keevcloud@gmail.com')
        config.setdefault('BCC_TO_NAME', 'Keev Cloud')
        config.setdefault('BCC_BATCH_SIZE', 50)
        
        # Option pour inclure le domaine dans le sender name
        config.setdefault('INCLUDE_DOMAIN_IN_SENDER_NAME', False)

        # Afficher les informations sur le mode AUTH avec CONNEXIONS INTELLIGENTES
        if config.get('USE_AUTH_MODE', False):
            print_colored("[+] 🚀 MODE AUTHENTIFICATION SMTP V4.3 ACTIVÉ", Colors.GREEN)
            print_colored(f"    Fichier comptes SMTP: {config.get('SMTP_ACCOUNTS_FILE', 'smtp.txt')}", Colors.CYAN)
            print_colored(f"    📧 FORMAT: email:password:smtp_server", Colors.MAGENTA)
            print_colored("    ✅ POOL DE CONNEXIONS INTELLIGENTES ACTIVÉ", Colors.GREEN)
            print_colored("    🚀 PERFORMANCE OPTIMISÉE avec réutilisation maximale", Colors.MAGENTA)
            print_colored("    🛡️ HEADERS ULTRA-RENFORCÉS ACTIVÉS", Colors.MAGENTA)
            
            # Affichage du mode BCC ou persistant
            if config.get('USE_BCC_MODE', False):
                print_colored("    📮 MODE BCC ACTIVÉ - Connexions avec rotation normale", Colors.YELLOW)
                print_colored(f"    Batches de {config.get('BCC_BATCH_SIZE', 50)} destinataires BCC", Colors.CYAN)
            else:
                print_colored("    💾 MODE PERSISTANT ACTIVÉ - Réutilisation maximale des connexions", Colors.GREEN)
                print_colored("    Chaque compte SMTP gardera sa connexion ouverte", Colors.CYAN)
            
            # Affichage du mode séquentiel/simultané selon la configuration
            if config.get('USE_SEQUENTIAL_MODE', True):
                print_colored("    🔄 MODE SÉQUENTIEL ACTIVÉ", Colors.GREEN)
                print_colored("    Rotation intelligente entre les comptes SMTP", Colors.CYAN)
            else:
                max_simultaneous = config.get('MAX_SIMULTANEOUS_SMTP', 3)
                print_colored("    ⚡ MODE SIMULTANÉ ACTIVÉ", Colors.GREEN)
                print_colored(f"    {max_simultaneous} comptes SMTP en parallèle", Colors.CYAN)

        # Afficher les informations sur le domaine dans le sender name
        if config.get('INCLUDE_DOMAIN_IN_SENDER_NAME', False):
            print_colored("[+] DOMAINE INCLUS DANS LE SENDER NAME : ACTIVÉ", Colors.GREEN)
            print_colored("    Le domaine d'envoi sera ajouté au nom de l'expéditeur", Colors.CYAN)
            print_colored("    Format : 'Nom Expéditeur <domaine.com>'", Colors.CYAN)

        # Afficher les informations sur les headers ultra-renforcés
        print_colored("[+] 🛡️ SYSTÈME DE HEADERS ULTRA-RENFORCÉS ACTIVÉ", Colors.GREEN)
        print_colored("    ✓ Rotation automatique des IPs d'origine (CloudFlare, Google, AWS, Microsoft)", Colors.CYAN)
        print_colored("    ✓ Headers Authentication-Results ultra-détaillés", Colors.CYAN)
        print_colored("    ✓ Headers Received avec serveurs relais ultra-réalistes", Colors.CYAN)
        print_colored("    ✓ Headers anti-spam SpamAssassin ultra-détaillés", Colors.CYAN)
        print_colored("    ✓ Headers antivirus et sécurité multiples", Colors.CYAN)
        print_colored("    ✓ Headers d'entreprise (Exchange, Office365, Google Workspace)", Colors.CYAN)
        print_colored("    ✓ Message-ID ultra-réalistes avec formats variés", Colors.CYAN)
        print_colored("    ✓ User-Agents ultra-variés et crédibles", Colors.CYAN)

        # Afficher les informations sur les CONNEXIONS INTELLIGENTES
        if config.get('USE_AUTH_MODE', False):
            print_colored("\n[+] 💾 NOUVEAU SYSTÈME DE CONNEXIONS INTELLIGENTES V4.3:", Colors.YELLOW)
            if config.get('USE_BCC_MODE', False):
                print_colored(f"    📮 MODE BCC: Connexions avec rotation normale", Colors.CYAN)
                print_colored(f"    🔄 Limite de {MAX_CONNECTION_REUSE} utilisations par connexion", Colors.CYAN)
            else:
                print_colored(f"    💾 MODE PERSISTANT: Connexions réutilisées massivement", Colors.CYAN)
                print_colored(f"    🚫 Limite de {MAX_CONNECTION_REUSE * 5} utilisations par connexion", Colors.CYAN)
            
            print_colored("    📊 Statistiques de connexion en temps réel", Colors.CYAN)
            print_colored("    ⚡ Optimisation automatique des performances", Colors.CYAN)

        # Afficher les exemples d'utilisation des hashtags
        print_colored("\n[+] SYSTÈME DE GÉNÉRATION DE CARACTÈRES AVEC HASHTAGS:", Colors.CYAN)
        print_colored("    # = 1 caractère aléatoire (ex: A, 7, K)", Colors.CYAN)
        print_colored("    ## = 2 caractères aléatoires (ex: K4, B9, X2)", Colors.CYAN)
        print_colored("    ### = 3 caractères aléatoires (ex: A7F, M3K, R8N)", Colors.CYAN)
        
        if '#' in config.get('TOKEN_FORMAT', ''):
            print_colored(f"[+] Format de token détecté avec hashtags: {config['TOKEN_FORMAT']}", Colors.GREEN)
        
        if '#' in config.get('USERNAME_FORMAT', ''):
            print_colored(f"[+] Format d'username détecté avec hashtags: {config['USERNAME_FORMAT']}", Colors.GREEN)

        return config
    except Exception as e:
        print_colored(f"[-] Erreur lecture fichier de configuration: {e}", Colors.RED)
        sys.exit(1)

def verify_security_code(local_code):
    try:
        print_colored("[*] Vérification du code de sécurité...", Colors.YELLOW)
        response = requests.get("https://kevhillyas14.github.io/pass/post.txt", timeout=10)
        if response.status_code == 200:
            remote_code = response.text.strip()
            if local_code == remote_code:
                print_colored("[+] Vérification du code de sécurité : OK", Colors.GREEN)
                return True
            else:
                print_colored("[-] Code de sécurité invalide. Exécution interrompue.", Colors.RED)
                return False
        else:
            print_colored(f"[-] Impossible de vérifier le code de sécurité. Status code: {response.status_code}", Colors.RED)
            return False
    except Exception as e:
        print_colored(f"[-] Erreur lors de la vérification du code de sécurité : {e}", Colors.RED)
        return False

def setup_proxy(config):
    if config.get('USE_PROXY', False):
        try:
            proxy_host = config.get('PROXY_HOST', '127.0.0.1')
            proxy_port = get_current_port()

            print_colored(f"[+] Configuration du proxy SOCKS5 sur {proxy_host}:{proxy_port}", Colors.CYAN)
            socks.set_default_proxy(socks.SOCKS5, proxy_host, proxy_port)
            socket.socket = socks.socksocket
            return True
        except Exception as e:
            print_colored(f"[-] Erreur configuration proxy: {e}", Colors.RED)
            return False
    return False

def get_ip_and_rdns():
    global SERVER_RDNS
    try:
        print_colored("[*] Récupération de l'adresse IP publique...", Colors.YELLOW)
        ip = requests.get("https://api.ipify.org", timeout=10).text
        try:
            SERVER_RDNS = socket.gethostbyaddr(ip)[0]
        except socket.herror:
            SERVER_RDNS = f"mx{ip.replace('.', '-')}.mailserver.com"
        
        print_colored(f"[+] Adresse IP publique : {ip}", Colors.GREEN)
        print_colored(f"[+] rDNS : {SERVER_RDNS}", Colors.GREEN)
        return ip, SERVER_RDNS
    except Exception as e:
        SERVER_RDNS = "mailserver-proxy.local"
        print_colored(f"[-] Erreur lors de la récupération de l'IP/rDNS : {e}", Colors.RED)
        return None, SERVER_RDNS

def read_html_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as html_file:
            content = html_file.read()
            content = process_config_value(content)
            print_colored(f"[+] Fichier HTML chargé : {file_path}", Colors.GREEN)
            if '#' in CONFIG.get('MESSAGE_FILE', ''):
                print_colored("[+] Hashtags détectés et traités dans le contenu HTML", Colors.GREEN)
            return content
    except Exception as e:
        print_colored(f"[-] Erreur lecture fichier HTML : {e}", Colors.RED)
        return "<html><body>Erreur de chargement du contenu</body></html>"

def attach_files(msg, attachments):
    for filepath in attachments:
        if os.path.isfile(filepath):
            try:
                ctype, encoding = mimetypes.guess_type(filepath)
                if ctype is None or encoding is not None:
                    ctype = 'application/octet-stream'
                maintype, subtype = ctype.split('/', 1)

                with open(filepath, 'rb') as f:
                    file_data = f.read()

                part = MIMEBase(maintype, subtype)
                part.set_payload(file_data)
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="{os.path.basename(filepath)}"')
                msg.attach(part)
                print_colored(f"[+] Pièce jointe ajoutée : {filepath}", Colors.GREEN)
            except Exception as e:
                print_colored(f"[-] Erreur ajout pièce jointe {filepath} : {e}", Colors.RED)

def get_mx_record(domain):
    if domain in MX_CACHE:
        return MX_CACHE[domain]

    try:
        mx_records = dns.resolver.resolve(domain, 'MX')
        mx_record = sorted(mx_records, key=lambda rec: rec.preference)[0]
        mx_server = str(mx_record.exchange).rstrip('.')
        MX_CACHE[domain] = mx_server
        return mx_server
    except Exception as e:
        if CONFIG.get('SHOW_ERRORS_IN_PROGRESS', False):
            print_colored(f"[-] Erreur résolution MX pour {domain} : {e}", Colors.RED)
        return None

def format_sender_name(name, email):
    """Formate le nom de l'expéditeur avec option d'ajouter le domaine"""
    name = process_config_value(name)
    name = re.sub(r'[^\w\s.-]', '', name).strip()
    if not name:
        name = email.split('@')[0].capitalize()
    
    # Ajouter le domaine si configuré
    if CONFIG.get('INCLUDE_DOMAIN_IN_SENDER_NAME', False):
        domain = email.split('@')[1]
        name = f"{name} <{domain}>"
    
    return name

def send_email_normal_mode(recipient_email, subject, message, attachments=None):
    """NOUVELLE VERSION: Envoie un email en mode normal avec connexion persistante"""
    global email_counter, success_counter, error_counter
    
    max_retries = CONFIG.get('MAX_RETRIES', 5)
    retry_delay = CONFIG.get('RETRY_DELAY', 1)
    
    for retry in range(max_retries):
        server = None
        try:
            # Obtenir l'email expéditeur avec gestion de la rotation des domaines
            sender_email = get_sender_email(recipient_email)
            sender_name = CONFIG.get('SENDER_NAME', '')
            
            # Vérifier si on doit faire une rotation de domaine
            if CONFIG.get('SENDER_DOMAIN_ROTATE', False):
                emails_per_domain = CONFIG.get('EMAILS_PER_DOMAIN_ROTATION', 100)
                if domain_email_counter >= emails_per_domain:
                    rotate_to_next_domain()
            
            # Incrémenter le compteur de domaine
            increment_domain_counter()
            
            # Générer le token de référence
            token = generate_token()
            processed_subject = process_config_value(subject)
            
            # Ajouter le token au sujet si configuré
            if CONFIG.get('ADD_TOKEN_TO_SUBJECT', True):
                final_subject = f"{processed_subject} - {token}"
            else:
                final_subject = processed_subject
            
            # Déterminer le serveur SMTP à utiliser
            if CONFIG.get('USE_FIXED_SMTP', True):
                mail_server = CONFIG.get('SMTP_SERVER', 'smtp.vialis.net')
                server_port = CONFIG.get('SMTP_PORT', 25)
            else:
                # Résolution MX dynamique
                recipient_domain = recipient_email.split('@')[1]
                mail_server = get_mx_record(recipient_domain)
                if not mail_server:
                    raise Exception(f"Impossible de résoudre MX pour {recipient_domain}")
                server_port = 25
            
            # Obtenir ou créer la connexion SMTP (persistante si BCC désactivé)
            server = get_normal_mode_smtp_connection(mail_server, server_port)
            if not server:
                raise Exception("Impossible d'établir une connexion SMTP")
            
            # Créer le message
            msg = MIMEMultipart('alternative')
            formatted_name = format_sender_name(sender_name, sender_email)
            msg['From'] = formataddr((formatted_name, sender_email))
            msg['To'] = recipient_email
            msg['Subject'] = final_subject
            msg['Date'] = formatdate(localtime=True)
            msg['Message-ID'] = generate_message_id_enhanced(sender_email.split('@')[1])
            
            # Appliquer les headers ultra-renforcés
            msg = add_ultra_enhanced_anti_spam_headers(msg, sender_email, recipient_email, token)
            
            # Contenu du message
            plain_text = re.sub(r'<[^>]+>', '', message)
            msg.attach(MIMEText(plain_text, 'plain', 'utf-8'))
            msg.attach(MIMEText(message, 'html', 'utf-8'))
            
            # Ajouter les pièces jointes
            if attachments:
                attach_files(msg, attachments)
            
            # Envoyer l'email
            server.sendmail(sender_email, [recipient_email], msg.as_string())
            
            # Succès
            success_counter += 1
            email_counter += 1
            increment_port_counters(success=True)
            
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Affichage différent selon le mode BCC
            if CONFIG.get('USE_BCC_MODE', False):
                print_colored(f"[{timestamp}] ✓ {sender_email} → {recipient_email} [Ref-{token}] via {mail_server}", Colors.GREEN)
            else:
                print_colored(f"[{timestamp}] ✓ PERSISTANT: {sender_email} → {recipient_email} [Ref-{token}] via {mail_server}", Colors.GREEN)
            
            # Ne pas fermer la connexion si c'est en mode persistant (BCC désactivé)
            if CONFIG.get('USE_BCC_MODE', False):
                close_smtp_connection(server)
            
            return True
            
        except Exception as e:
            error_counter += 1
            email_counter += 1
            increment_port_counters(success=False)
            
            timestamp = datetime.now().strftime("%H:%M:%S")
            sender_email = get_sender_email(recipient_email) if 'sender_email' not in locals() else sender_email
            
            if retry < max_retries - 1:
                print_colored(f"[{timestamp}] ⚠️ Tentative {retry + 1}/{max_retries}: {sender_email} → {recipient_email} - {e}", Colors.YELLOW)
                
                # Vérifier et effectuer la rotation des ports si nécessaire
                check_and_rotate_port_if_needed()
                
                # En cas d'erreur, invalider la connexion persistante
                close_normal_mode_connection()
                
                # Pause avant retry
                time.sleep(retry_delay)
            else:
                print_colored(f"[{timestamp}] ✗ ÉCHEC FINAL: {sender_email} → {recipient_email} - {e}", Colors.RED)
                save_failed_email(recipient_email)
                
                # Fermer la connexion en cas d'échec final
                close_normal_mode_connection()
    
    return False

def send_emails_sequential(recipient_emails, subject, message, attachments=None):
    """Mode normal séquentiel avec connexions persistantes"""
    global email_counter, success_counter, error_counter, start_time
    
    # CORRECTION: Initialiser start_time
    start_time = time.time()
    email_counter = 0
    success_counter = 0
    error_counter = 0
    
    print_colored("[+] DÉMARRAGE EN MODE NORMAL SÉQUENTIEL + CONNEXIONS INTELLIGENTES", Colors.GREEN)
    print_colored(f"[+] {len(recipient_emails)} emails à envoyer", Colors.CYAN)
    print_colored("[+] 🛡️ Protection anti-spam maximale avec headers ultra-réalistes", Colors.MAGENTA)
    
    if CONFIG.get('USE_BCC_MODE', False):
        print_colored("[+] 📮 MODE BCC: Connexions avec rotation normale", Colors.YELLOW)
    else:
        print_colored("[+] 💾 MODE PERSISTANT: Une connexion réutilisée pour tous les emails", Colors.GREEN)
    
    if CONFIG.get('PORT_ROTATE', False):
        print_colored("[+] 🔄 ROTATION AUTOMATIQUE DES PORTS ACTIVÉE", Colors.GREEN)
    
    for i, recipient_email in enumerate(recipient_emails, 1):
        print_colored(f"\n[📧] Envoi {i}/{len(recipient_emails)}: {recipient_email}", Colors.CYAN)
        
        # Envoyer l'email (la connexion sera persistante si BCC désactivé)
        success = send_email_normal_mode(recipient_email, subject, message, attachments)
        
        # Afficher les statistiques périodiquement
        if i % 50 == 0 or i == len(recipient_emails):
            print_statistics()
        
        # Pause entre les emails
        if i < len(recipient_emails):
            # Vérifier si on doit faire une pause plus longue
            if email_counter % EMAILS_PER_DELAY == 0:
                print_colored(f"[⏸️] Pause automatique de {DELAY_SECONDS} seconde(s) après {EMAILS_PER_DELAY} emails...", Colors.YELLOW)
                time.sleep(DELAY_SECONDS)
            else:
                # Pause plus courte en mode persistant
                pause_time = 0.2 if not CONFIG.get('USE_BCC_MODE', False) else 0.5
                time.sleep(pause_time)
    
    # Fermer la connexion persistante à la fin
    close_normal_mode_connection()
    
    print_colored(f"\n[✅] ENVOI SÉQUENTIEL NORMAL TERMINÉ", Colors.GREEN)

def main():
    global CONFIG, start_time
    
    print_banner()
    
    # Initialiser les pools d'IPs et headers dynamiques ultra-renforcés
    initialize_enhanced_ip_pools()
    
    clear_fail_file()
    
    if len(sys.argv) != 2:
        print_colored("Usage: python send.py config_file.txt", Colors.RED)
        sys.exit(1)

    config_path = sys.argv[1]
    CONFIG = parse_config_file(config_path)
    
    init_port_counters()
    
    if not verify_security_code(CONFIG.get('SECURITY_CODE')):
        sys.exit(1)

    # Gestion du mode AUTH avec CONNEXIONS INTELLIGENTES V4.3
    if CONFIG.get('USE_AUTH_MODE', False):
        print_colored("[+] 🚀 INITIALISATION DU MODE AUTH V4.3 + CONNEXIONS INTELLIGENTES", Colors.GREEN)
        print_colored("[+] 💾 Système de connexions persistantes optimisé", Colors.MAGENTA)
        
        if CONFIG.get('USE_BCC_MODE', False):
            print_colored("[+] 📮 MODE BCC: Connexions avec rotation normale", Colors.YELLOW)
        else:
            print_colored("[+] 💾 MODE PERSISTANT: Réutilisation maximale des connexions", Colors.GREEN)
        
        print_colored("[+] 🛡️ Protection anti-spam maximale avec headers ultra-réalistes", Colors.MAGENTA)
        
        load_smtp_accounts()
        
        if SMTP_ACCOUNTS:
            validate_all_smtp_accounts()
            
            if not VALID_SMTP_ACCOUNTS:
                print_colored("[-] Aucun compte SMTP valide trouvé. Arrêt du programme.", Colors.RED)
                sys.exit(1)
        else:
            print_colored("[-] Aucun compte SMTP chargé. Vérifiez le fichier de configuration.", Colors.RED)
            sys.exit(1)
    else:
        # Mode normal avec connexions intelligentes
        if CONFIG.get('USERNAME_MODE') == 'FIXED_MULTIPLE':
            load_fixed_users()

        if CONFIG.get('SENDER_DOMAIN_ROTATE', False):
            load_sender_domains()
        else:
            SENDER_DOMAINS.append(CONFIG.get('SENDER_DOMAIN', 'vialis.net'))

        if CONFIG.get('USE_PROXY', False):
            setup_proxy(CONFIG)
            print_colored(f"[+] 🔄 ROTATION DES PORTS POUR LE MODE NORMAL : {'ACTIVÉE' if CONFIG.get('PORT_ROTATE', False) else 'DÉSACTIVÉE'}", Colors.GREEN)
        else:
            print_colored("[*] Proxy désactivé", Colors.CYAN)
            
        get_ip_and_rdns()

    if not CONFIG.get('USE_AUTH_MODE', False):
        if CONFIG.get('USE_FIXED_SMTP', True):
            smtp_server = CONFIG.get('SMTP_SERVER', 'smtp.vialis.net')
            smtp_port = CONFIG.get('SMTP_PORT', 25)
            print_colored(f"[+] Mode serveur SMTP fixe activé : {smtp_server}:{smtp_port}", Colors.CYAN)
            
            if CONFIG.get('USE_BCC_MODE', False):
                print_colored("[+] 📮 MODE BCC: Connexions avec rotation normale", Colors.YELLOW)
            else:
                print_colored("[+] 💾 MODE PERSISTANT: Une connexion sera réutilisée pour tous les emails", Colors.GREEN)
        else:
            print_colored("[+] Mode résolution MX dynamique activé", Colors.CYAN)

        username_mode = CONFIG.get('USERNAME_MODE', 'FIXED_SINGLE')
        if username_mode == 'RANDOM_GENERATED':
            print_colored("[+] Mode expéditeur : Génération aléatoire des usernames", Colors.CYAN)
            if CONFIG.get('USERNAME_FORMAT'):
                print_colored(f"[+] Format d'username : {CONFIG.get('USERNAME_FORMAT')}", Colors.CYAN)
        elif username_mode == 'FIXED_MULTIPLE':
            print_colored(f"[+] Mode expéditeur : Rotation entre {len(FIXED_USERS)} utilisateurs fixes", Colors.CYAN)
        else:
            print_colored("[+] Mode expéditeur : Utilisateur fixe unique", Colors.CYAN)

    subject = CONFIG.get('EMAIL_SUBJECT', '')
    if not subject:
        print_colored("[-] Configuration incomplète: sujet manquant", Colors.RED)
        sys.exit(1)

    print_colored(f"[+] Sujet de base : {subject}", Colors.CYAN)
    if '#' in subject:
        example_subject = process_config_value(subject)
        print_colored(f"[+] Exemple de sujet généré : {example_subject}", Colors.GREEN)
    
    if CONFIG.get('ADD_TOKEN_TO_SUBJECT', True):
        print_colored(f"[+] Format token : {CONFIG.get('TOKEN_FORMAT', 'Ref-####-########')}", Colors.CYAN)
        example_token = generate_token()
        print_colored(f"[+] Exemple de token généré : {example_token}", Colors.GREEN)

    message_file = CONFIG.get('MESSAGE_FILE', 'message.html')
    message = read_html_file(message_file)

    email_list_file = CONFIG.get('EMAIL_LIST_FILE', 'liste.txt')
    try:
        with open(email_list_file, "r") as file:
            recipient_emails = [line.strip() for line in file if '@' in line]
        print_colored(f"[+] {len(recipient_emails)} emails chargés depuis {email_list_file}", Colors.GREEN)

        if len(recipient_emails) == 0:
            print_colored("[-] Aucun email valide trouvé dans la liste", Colors.RED)
            sys.exit(1)
    except Exception as e:
        print_colored(f"[-] Erreur lecture liste emails: {e}", Colors.RED)
        sys.exit(1)

    attachment_dir = CONFIG.get('ATTACHMENT_DIR', 'attachments')
    attachments = []
    if os.path.exists(attachment_dir) and os.path.isdir(attachment_dir):
        attachments = [
            os.path.join(attachment_dir, f)
            for f in os.listdir(attachment_dir)
            if os.path.isfile(os.path.join(attachment_dir, f))
        ]

    if attachments:
        print_colored(f"[+] {len(attachments)} pièces jointes à envoyer", Colors.GREEN)
        for att in attachments:
            print_colored(f"    → {att}", Colors.CYAN)
    else:
        print_colored("[*] Aucune pièce jointe", Colors.YELLOW)

    print_colored("\n" + "="*70, Colors.BLUE)
    
    # Choix du mode d'envoi avec CONNEXIONS INTELLIGENTES V4.3
    if CONFIG.get('USE_AUTH_MODE', False):
        print_colored("[+] 🚀 DÉMARRAGE EN MODE AUTH V4.3 + CONNEXIONS INTELLIGENTES", Colors.GREEN)
        print_colored("[+] 💾 Optimisation automatique des connexions SMTP", Colors.MAGENTA)
        print_colored("[+] 🛡️ Protection anti-spam maximale avec headers ultra-réalistes", Colors.MAGENTA)
        
        # Affichage du mode choisi
        if CONFIG.get('USE_SEQUENTIAL_MODE', True):
            print_colored("[+] 🔄 MODE SÉQUENTIEL SÉLECTIONNÉ + CONNEXIONS INTELLIGENTES", Colors.CYAN)
        else:
            print_colored(f"[+] ⚡ MODE SIMULTANÉ SÉLECTIONNÉ ({CONFIG.get('MAX_SIMULTANEOUS_SMTP', 3)} SMTP) + CONNEXIONS INTELLIGENTES", Colors.CYAN)
        
        send_emails_with_auth_mode(recipient_emails, subject, message, attachments)
        
        # Fermer toutes les connexions persistantes à la fin
        close_all_smtp_connections()
        
        # Statistiques finales pour le mode AUTH optimisé V4.3
        print_colored("\n" + "="*70, Colors.BLUE)
        print_colored("🚀 RAPPORT FINAL - MODE AUTH V4.3 + CONNEXIONS INTELLIGENTES", Colors.BOLD)
        print_statistics_auth()
        print_connection_pool_stats()
        
        if start_time is not None:  # CORRECTION: Vérifier que start_time n'est pas None
            elapsed_time = time.time() - start_time
            print_colored(f"[+] Opération AUTH V4.3 terminée en {elapsed_time:.2f} secondes", Colors.GREEN)
            print_colored(f"[+] {len(VALID_SMTP_ACCOUNTS)} comptes SMTP avec connexions intelligentes utilisés", Colors.GREEN)
            print_colored(f"[+] 🔄 {CONNECTION_STATS['connections_rotated']} connexions avec rotation", Colors.GREEN)
            print_colored(f"[+] 🛡️ Headers ultra-renforcés appliqués à tous les emails", Colors.GREEN)
            
            # Affichage du mode utilisé
            mode_used = "SÉQUENTIEL" if CONFIG.get('USE_SEQUENTIAL_MODE', True) else f"SIMULTANÉ ({CONFIG.get('MAX_SIMULTANEOUS_SMTP', 3)}x)"
            connection_mode = "BCC" if CONFIG.get('USE_BCC_MODE', False) else "PERSISTANT"
            print_colored(f"[+] 🔄 Mode utilisé : {mode_used} + {connection_mode}", Colors.GREEN)
            
            # Calcul du gain de performance
            if CONNECTION_STATS['connections_saved'] > 0:
                performance_gain = (CONNECTION_STATS['connections_saved'] / (CONNECTION_STATS['total_connections_created'] + CONNECTION_STATS['connections_saved'])) * 100
                print_colored(f"[📊] Gain de performance estimé : {performance_gain:.1f}% grâce aux connexions réutilisées", Colors.MAGENTA)
        
    else:
        print_colored("[+] DÉMARRAGE EN MODE NORMAL + CONNEXIONS INTELLIGENTES", Colors.GREEN)
        print_colored("[+] 🛡️ Protection anti-spam maximale avec headers ultra-réalistes", Colors.MAGENTA)
        
        if CONFIG.get('USE_BCC_MODE', False):
            print_colored("[+] 📮 MODE BCC: Connexions avec rotation normale", Colors.YELLOW)
        else:
            print_colored("[+] 💾 MODE PERSISTANT: Une connexion réutilisée pour tous les emails", Colors.GREEN)
        
        if CONFIG.get('PORT_ROTATE', False):
            print_colored("[+] 🔄 ROTATION AUTOMATIQUE DES PORTS ACTIVÉE", Colors.GREEN)
        send_emails_sequential(recipient_emails, subject, message, attachments)
        
        # Statistiques finales pour le mode normal
        print_colored("\n" + "="*70, Colors.BLUE)
        print_colored("RAPPORT FINAL - MODE NORMAL + CONNEXIONS INTELLIGENTES", Colors.BOLD)
        print_statistics()
        
        if start_time is not None:  # CORRECTION: Vérifier que start_time n'est pas None
            elapsed_time = time.time() - start_time
            print_colored(f"[+] Opération terminée en {elapsed_time:.2f} secondes", Colors.GREEN)
            print_colored(f"[+] 🛡️ Headers ultra-renforcés appliqués à tous les emails", Colors.GREEN)
            
            connection_mode = "BCC" if CONFIG.get('USE_BCC_MODE', False) else "PERSISTANT"
            print_colored(f"[+] 💾 Mode connexion utilisé : {connection_mode}", Colors.GREEN)
            
            if CONFIG.get('PORT_ROTATE', False):
                print_colored(f"[+] 🔄 Rotation des ports effectuée automatiquement", Colors.GREEN)

if __name__ == "__main__":
    main()