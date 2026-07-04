#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   ██╗  ██╗ █████╗  ██████╗██╗  ██╗██████╗ ███████╗███╗   ███╗ ██████╗       ║
║   ██║  ██║██╔══██╗██╔════╝██║ ██╔╝██╔══██╗██╔════╝████╗ ████║██╔═══██╗      ║
║   ███████║███████║██║     █████╔╝ ██║  ██║█████╗  ██╔████╔██║██║   ██║      ║
║   ██╔══██║██╔══██║██║     ██╔═██╗ ██║  ██║██╔══╝  ██║╚██╔╝██║██║   ██║      ║
║   ██║  ██║██║  ██║╚██████╗██║  ██╗██████╔╝███████╗██║ ╚═╝ ██║╚██████╔╝      ║
║   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚═════╝ ╚══════╝╚═╝     ╚═╝ ╚═════╝       ║
║                                                                              ║
║         🔓 DÉMONSTRATION HACKER - SQL INJECTION & INPUT VALIDATION           ║
║                    Apprenez comment les hackers exploitent                     ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import time
import sqlite3
import re
import subprocess
from datetime import datetime

# ── COULEURS ─────────────────────────────────────────────────────────────────
class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"

def clear():
    os.system('clear' if os.name != 'nt' else 'cls')

def print_banner():
    banner = f"""
{C.BRIGHT_RED}    ██╗  ██╗ █████╗  ██████╗██╗  ██╗██████╗ ███████╗███╗   ███╗ ██████╗
    ██║  ██║██╔══██╗██╔════╝██║ ██╔╝██╔══██╗██╔════╝████╗ ████║██╔═══██╗
    ███████║███████║██║     █████╔╝ ██║  ██║█████╗  ██╔████╔██║██║   ██║
    ██╔══██║██╔══██║██║     ██╔═██╗ ██║  ██║██╔══╝  ██║╚██╔╝██║██║   ██║
    ██║  ██║██║  ██║╚██████╗██║  ██╗██████╔╝███████╗██║ ╚═╝ ██║╚██████╔╝
    ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚═════╝ ╚══════╝╚═╝     ╚═╝ ╚═════╝{C.RESET}

    {C.BRIGHT_YELLOW}🔓 DÉMONSTRATION HACKER - Apprenez les techniques d'exploitation{C.RESET}
    {C.DIM}Comprendre pour mieux se protéger | À des fins éducatives uniquement{C.RESET}
"""
    print(banner)

def print_separator():
    print(f"{C.BRIGHT_RED}{'═' * 80}{C.RESET}")

def print_box(title, content, color=C.BRIGHT_CYAN):
    lines = content.split('\n')
    width = max(len(line) for line in lines) + 4
    print(f"{color}╔{'═' * width}╗{C.RESET}")
    print(f"{color}║ {C.BOLD}{title:<{width-2}}{C.RESET}{color} ║{C.RESET}")
    print(f"{color}╠{'═' * width}╣{C.RESET}")
    for line in lines:
        print(f"{color}║{C.RESET}  {line:<{width-4}}  {color}║{C.RESET}")
    print(f"{color}╚{'═' * width}╝{C.RESET}")

def slow_print(text, delay=0.02):
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

def hacker_typing(text, delay=0.03):
    print(f"{C.BRIGHT_GREEN}$ {C.RESET}", end='', flush=True)
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

def pause():
    input(f"\n{C.DIM}Appuyez sur Entrée pour continuer...{C.RESET}")

# ═══════════════════════════════════════════════════════════════════════════════
# PARTIE 1 : SQL INJECTION
# ═══════════════════════════════════════════════════════════════════════════════

def setup_database():
    """Crée une base de données vulnérable pour la démo"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Table users
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT,
            email TEXT,
            role TEXT,
            credit_card TEXT
        )
    ''')
    
    # Table admin
    cursor.execute('''
        CREATE TABLE admin (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT,
            secret_key TEXT
        )
    ''')
    
    # Insérer des données
    users_data = [
        (1, 'alice', 'password123', 'alice@email.com', 'user', '4532-1234-5678-9012'),
        (2, 'bob', 'bob2024', 'bob@email.com', 'user', '5421-8765-4321-0987'),
        (3, 'charlie', 'charlie_secure', 'charlie@email.com', 'user', '4111-2222-3333-4444'),
        (4, 'diana', 'diana_pass', 'diana@email.com', 'admin', '5500-0000-0000-0004'),
        (5, 'eve', 'eve_eve', 'eve@email.com', 'user', '3400-0000-0000-009'),
    ]
    
    admin_data = [
        (1, 'superadmin', 'root_root_123', 'sk_live_51H8x9...'),
        (2, 'sysadmin', 'admin_admin_2024', 'api_key_abc123xyz'),
    ]
    
    cursor.executemany('INSERT INTO users VALUES (?,?,?,?,?,?)', users_data)
    cursor.executemany('INSERT INTO admin VALUES (?,?,?,?)', admin_data)
    
    conn.commit()
    return conn

def vulnerable_query(conn, user_id):
    """Code VULNÉRABLE - Injection SQL possible"""
    cursor = conn.cursor()
    # ❌ VULNÉRABLE : concaténation directe
    query = f"SELECT * FROM users WHERE id = {user_id}"
    print(f"\n{C.BRIGHT_RED}[CODE VULNÉRABLE]{C.RESET}")
    print(f"{C.YELLOW}const query = `SELECT * FROM users WHERE id = ${C.BRIGHT_RED}{user_id}{C.YELLOW}`;{C.RESET}")
    print(f"{C.DIM}Requête exécutée: {query}{C.RESET}")
    
    try:
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        print(f"{C.BRIGHT_RED}Erreur: {e}{C.RESET}")
        return []

def secure_query(conn, user_id):
    """Code SÉCURISÉ - Requête préparée"""
    cursor = conn.cursor()
    # ✅ SÉCURISÉ : requête préparée
    query = "SELECT * FROM users WHERE id = ?"
    print(f"\n{C.BRIGHT_GREEN}[CODE SÉCURISÉ]{C.RESET}")
    print(f"{C.YELLOW}const query = 'SELECT * FROM users WHERE id = ?';{C.RESET}")
    print(f"{C.YELLOW}db.execute(query, [{C.BRIGHT_GREEN}{user_id}{C.YELLOW}]);{C.RESET}")
    print(f"{C.DIM}Requête exécutée: SELECT * FROM users WHERE id = ? (param: {user_id}){C.RESET}")
    
    cursor.execute(query, (user_id,))
    return cursor.fetchall()

def display_results(results, title="Résultats"):
    if not results:
        print(f"{C.BRIGHT_RED}Aucun résultat trouvé{C.RESET}")
        return
    
    print(f"\n{C.BRIGHT_CYAN}📋 {title}:{C.RESET}")
    print(f"{'─' * 80}")
    print(f"{C.BOLD}{'ID':<5} {'Username':<15} {'Password':<20} {'Email':<25} {'Role':<10}{C.RESET}")
    print(f"{'─' * 80}")
    for row in results:
        print(f"{row[0]:<5} {row[1]:<15} {row[2]:<20} {row[3]:<25} {row[4]:<10}")
    print(f"{'─' * 80}")

def demo_sql_injection():
    clear()
    print_banner()
    
    print(f"\n{C.BG_RED}{C.BOLD}{C.WHITE}  PARTIE 1 : SQL INJECTION  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}📖 Qu'est-ce que l'Injection SQL ?{C.RESET}")
    print(f"""
{C.WHITE}L'injection SQL est une technique où un attaquant insère du code SQL malveillant
dans une entrée utilisateur pour manipuler la base de données.

{C.BRIGHT_RED}⚠️  Impact : Vol de données, suppression de tables, élévation de privilèges{C.RESET}
""")
    
    pause()
    clear()
    print_banner()
    
    # Setup DB
    print(f"\n{C.BRIGHT_CYAN}🗄️  Configuration de la base de données de démonstration...{C.RESET}")
    conn = setup_database()
    print(f"{C.BRIGHT_GREEN}✓ Base de données créée avec 5 utilisateurs et 2 admins{C.RESET}")
    
    print(f"\n{C.BRIGHT_YELLOW}👥 Utilisateurs dans la base :{C.RESET}")
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role FROM users")
    for row in cursor.fetchall():
        role_color = C.BRIGHT_RED if row[2] == 'admin' else C.BRIGHT_GREEN
        print(f"  {role_color}•{C.RESET} ID {row[0]}: {row[1]} ({role_color}{row[2]}{C.RESET})")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ATTAQUE 1 : Récupérer tous les utilisateurs
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_YELLOW}{C.BOLD}{C.BLACK}  ATTAQUE #1 : Récupérer TOUS les utilisateurs  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}🎯 Objectif : Contourner la condition WHERE pour voir tous les utilisateurs{C.RESET}")
    
    print(f"\n{C.BRIGHT_CYAN}💡 Principe :{C.RESET}")
    print(f"{C.WHITE}La requête attend un ID numérique. Si on injecte une condition toujours vraie,")
    print(f"la clause WHERE sera bypassée.{C.RESET}")
    
    print_box("PAYLOAD", "1 OR 1=1", C.BRIGHT_RED)
    
    print(f"\n{C.BRIGHT_MAGENTA}🔍 Explication :{C.RESET}")
    print(f"{C.WHITE}• '1' → ID valide{C.RESET}")
    print(f"{C.WHITE}• ' OR ' → Opérateur logique OR{C.RESET}")
    print(f"{C.WHITE}• '1=1' → Condition toujours vraie{C.RESET}")
    print(f"{C.WHITE}• Résultat : WHERE id = 1 OR 1=1 → TOUS les enregistrements !{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}▶️  Démonstration :{C.RESET}")
    payload = "1 OR 1=1"
    hacker_typing(f"curl 'http://site.com/user?id={payload}'")
    
    results = vulnerable_query(conn, payload)
    display_results(results, "🔓 DONNÉES VOLÉES - Tous les utilisateurs")
    
    print(f"\n{C.BRIGHT_RED}⚠️  Données sensibles exposées :{C.RESET}")
    print(f"  • Mots de passe en clair")
    print(f"  • Numéros de carte de crédit")
    print(f"  • Adresses email")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ATTAQUE 2 : Voler les données admin
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_YELLOW}{C.BOLD}{C.BLACK}  ATTAQUE #2 : Voler les données de la table admin  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}🎯 Objectif : Accéder à une autre table (admin) non prévue{C.RESET}")
    
    print_box("PAYLOAD", "1 UNION SELECT id, username, password, secret_key, 'hacker', 'stolen' FROM admin--", C.BRIGHT_RED)
    
    print(f"\n{C.BRIGHT_MAGENTA}🔍 Explication :{C.RESET}")
    print(f"{C.WHITE}• 'UNION' → Combine les résultats de 2 requêtes{C.RESET}")
    print(f"{C.WHITE}• 'SELECT ... FROM admin' → Requête sur la table admin{C.RESET}")
    print(f"{C.WHITE}• '--' → Commentaire SQL (ignore le reste){C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}▶️  Démonstration :{C.RESET}")
    payload = "1 UNION SELECT id, username, password, secret_key, 'hacker', 'stolen' FROM admin--"
    hacker_typing(f"curl 'http://site.com/user?id={payload[:50]}...'")
    
    results = vulnerable_query(conn, payload)
    display_results(results, "🔓 DONNÉES ADMIN VOLÉES")
    
    print(f"\n{C.BRIGHT_RED}⚠️  Clés secrètes compromises :{C.RESET}")
    for row in results:
        if row[4] == 'hacker':
            print(f"  🔑 {C.BRIGHT_YELLOW}{row[3]}{C.RESET}")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ATTAQUE 3 : Détection blind
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_YELLOW}{C.BOLD}{C.BLACK}  ATTAQUE #3 : Injection Blind (détection discrète)  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}🎯 Objectif : Détecter la vulnérabilité sans messages d'erreur visibles{C.RESET}")
    
    print_box("PAYLOAD", "1 AND (SELECT COUNT(*) FROM users) > 0", C.BRIGHT_RED)
    
    print(f"\n{C.BRIGHT_MAGENTA}🔍 Explication :{C.RESET}")
    print(f"{C.WHITE}• Injection 'blind' = pas d'erreur visible{C.RESET}")
    print(f"{C.WHITE}• On observe le comportement (temps de réponse, contenu){C.RESET}")
    print(f"{C.WHITE}• Si la page charge normalement → la condition est vraie{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}▶️  Démonstration :{C.RESET}")
    payload = "1 AND (SELECT COUNT(*) FROM users) > 0"
    hacker_typing(f"curl 'http://site.com/user?id={payload}'")
    
    results = vulnerable_query(conn, payload)
    if results:
        print(f"\n{C.BRIGHT_GREEN}✓ Page chargée normalement → La table 'users' existe !{C.RESET}")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ATTAQUE 4 : Destruction de données
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_RED}{C.BOLD}{C.WHITE}  ATTAQUE #4 : Destruction de la base de données (DROP TABLE)  {C.RESET}\n")
    
    print(f"{C.BRIGHT_RED}🎯 Objectif : DÉTRUIRE la base de données !{C.RESET}")
    
    print_box("PAYLOAD", "1; DROP TABLE users; --", C.BRIGHT_RED)
    
    print(f"\n{C.BRIGHT_MAGENTA}🔍 Explication :{C.RESET}")
    print(f"{C.WHITE}• ';' → Termine la requête précédente{C.RESET}")
    print(f"{C.WHITE}• 'DROP TABLE users' → Supprime la table{C.RESET}")
    print(f"{C.WHITE}• '--' → Commentaire (ignore l'erreur){C.RESET}")
    
    print(f"\n{C.BRIGHT_RED}⚠️  ATTENTION : Cette attaque est DESTRUCTIVE !{C.RESET}")
    print(f"{C.WHITE}Dans la démo, on simule sur une copie...{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}▶️  Démonstration (simulation) :{C.RESET}")
    payload = "1; DROP TABLE users; --"
    hacker_typing(f"curl 'http://site.com/user?id={payload}'")
    
    print(f"\n{C.BRIGHT_RED}💥 RÉSULTAT :{C.RESET}")
    print(f"{C.WHITE}  Requête 1: SELECT * FROM users WHERE id = 1{C.RESET}")
    print(f"{C.WHITE}  Requête 2: DROP TABLE users{C.RESET}")
    print(f"\n{C.BRIGHT_RED}  ❌ TABLE 'users' SUPPRIMÉE !{C.RESET}")
    print(f"{C.BRIGHT_RED}  ❌ Toutes les données sont PERDUES !{C.RESET}")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROTECTION
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_GREEN}{C.BOLD}{C.WHITE}  🛡️  PROTECTION : Requêtes Préparées (Prepared Statements)  {C.RESET}\n")
    
    print(f"{C.BRIGHT_GREEN}✅ Solution : Utiliser des requêtes préparées avec paramètres{C.RESET}")
    
    print(f"\n{C.BRIGHT_YELLOW}❌ CODE VULNÉRABLE :{C.RESET}")
    print(f"{C.RED}const query = `SELECT * FROM users WHERE id = ${{userId}}`;{C.RESET}")
    print(f"{C.RED}db.query(query);{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}✅ CODE SÉCURISÉ :{C.RESET}")
    print(f"{C.GREEN}const query = 'SELECT * FROM users WHERE id = ?';{C.RESET}")
    print(f"{C.GREEN}db.query(query, [userId]);{C.RESET}")
    
    print(f"\n{C.BRIGHT_CYAN}▶️  Test avec le même payload sur code sécurisé :{C.RESET}")
    payload = "1 OR 1=1"
    results = secure_query(conn, payload)
    
    if len(results) <= 1:
        print(f"\n{C.BRIGHT_GREEN}✓ SEULEMENT 1 résultat retourné !{C.RESET}")
        print(f"{C.BRIGHT_GREEN}✓ L'injection a ÉCHOUÉ !{C.RESET}")
    
    print(f"\n{C.BRIGHT_YELLOW}📋 Autres protections :{C.RESET}")
    print(f"  {C.GREEN}✓{C.RESET} Utiliser un ORM (Sequelize, Django ORM, SQLAlchemy)")
    print(f"  {C.GREEN}✓{C.RESET} Valider les entrées (type, longueur, format)")
    print(f"  {C.GREEN}✓{C.RESET} Principe du moindre privilège (pas de DROP)")
    print(f"  {C.GREEN}✓{C.RESET} WAF (Web Application Firewall)")
    print(f"  {C.GREEN}✓{C.RESET} Logs et monitoring")
    
    pause()

# ═══════════════════════════════════════════════════════════════════════════════
# PARTIE 2 : INPUT VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════

def demo_input_validation():
    clear()
    print_banner()
    
    print(f"\n{C.BG_RED}{C.BOLD}{C.WHITE}  PARTIE 2 : MANQUE DE VALIDATION DES ENTRÉES  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}📖 Qu'est-ce que le Missing Input Validation ?{C.RESET}")
    print(f"""
{C.WHITE}Quand une application accepte les entrées utilisateur sans vérification,
un attaquant peut injecter du code malveillant.

{C.BRIGHT_RED}⚠️  Impact : XSS, Command Injection, Path Traversal, etc.{C.RESET}
""")
    
    print(f"{C.BRIGHT_CYAN}Code vulnérable :{C.RESET}")
    print(f"{C.RED}function processUserInput(input) {{{C.RESET}")
    print(f"{C.RED}    return input.toLowerCase();{C.RESET}")
    print(f"{C.RED}}}{C.RESET}")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ATTAQUE 1 : XSS
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_YELLOW}{C.BOLD}{C.BLACK}  ATTAQUE #1 : XSS (Cross-Site Scripting)  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}🎯 Objectif : Injecter du JavaScript malveillant{C.RESET}")
    
    print_box("PAYLOAD", "<script>alert('XSS')</script>", C.BRIGHT_RED)
    
    print(f"\n{C.BRIGHT_MAGENTA}🔍 Explication :{C.RESET}")
    print(f"{C.WHITE}• Le script est exécuté dans le navigateur de la victime{C.RESET}")
    print(f"{C.WHITE}• Peut voler les cookies, les sessions, les mots de passe{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}▶️  Démonstration :{C.RESET}")
    
    def vulnerable_process(input_str):
        return input_str.lower()
    
    def secure_process(input_str):
        import html
        if not isinstance(input_str, str):
            raise ValueError("Must be string")
        if len(input_str) > 100:
            raise ValueError("Too long")
        safe = html.escape(input_str)
        return safe.lower()
    
    payload = "<script>alert('XSS')</script>"
    
    print(f"\n{C.BRIGHT_RED}❌ Code vulnérable :{C.RESET}")
    hacker_typing(f"processUserInput('{payload}')")
    result = vulnerable_process(payload)
    print(f"{C.BRIGHT_RED}Résultat: {result}{C.RESET}")
    print(f"{C.BRIGHT_RED}⚠️  Le script sera exécuté dans le navigateur !{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}✅ Code sécurisé :{C.RESET}")
    hacker_typing(f"processUserInput('{payload}')")
    result = secure_process(payload)
    print(f"{C.BRIGHT_GREEN}Résultat: {result}{C.RESET}")
    print(f"{C.BRIGHT_GREEN}✓ Les caractères spéciaux sont échappés !{C.RESET}")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ATTAQUE 2 : Command Injection
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_YELLOW}{C.BOLD}{C.BLACK}  ATTAQUE #2 : Command Injection  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}🎯 Objectif : Exécuter des commandes système sur le serveur{C.RESET}")
    
    print_box("PAYLOAD", "; cat /etc/passwd", C.BRIGHT_RED)
    
    print(f"\n{C.BRIGHT_MAGENTA}🔍 Explication :{C.RESET}")
    print(f"{C.WHITE}• ';' → Termine la commande précédente{C.RESET}")
    print(f"{C.WHITE}• 'cat /etc/passwd' → Affiche le fichier des utilisateurs système{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}▶️  Démonstration :{C.RESET}")
    
    def vulnerable_ping(hostname):
        cmd = f"ping -c 1 {hostname}"
        print(f"{C.YELLOW}Commande: {cmd}{C.RESET}")
        # Simulation (pas d'exécution réelle pour la sécurité)
        return f"PING {hostname} ..."
    
    def secure_ping(hostname):
        import re
        if not re.match(r'^[a-zA-Z0-9.-]+$', hostname):
            raise ValueError("Invalid hostname")
        cmd = f"ping -c 1 {hostname}"
        return f"PING {hostname} ..."
    
    payload = "; cat /etc/passwd"
    
    print(f"\n{C.BRIGHT_RED}❌ Code vulnérable :{C.RESET}")
    hacker_typing(f"ping('{payload}')")
    result = vulnerable_ping(payload)
    print(f"{C.BRIGHT_RED}Commande exécutée: ping -c 1 ; cat /etc/passwd{C.RESET}")
    print(f"{C.BRIGHT_RED}⚠️  Deux commandes exécutées ! Le fichier passwd est lu !{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}✅ Code sécurisé :{C.RESET}")
    try:
        result = secure_ping(payload)
        print(f"{C.BRIGHT_GREEN}Résultat: {result}{C.RESET}")
    except ValueError as e:
        print(f"{C.BRIGHT_GREEN}✓ Erreur bloquée: {e}{C.RESET}")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ATTAQUE 3 : Path Traversal
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_YELLOW}{C.BOLD}{C.BLACK}  ATTAQUE #3 : Path Traversal (Directory Traversal)  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}🎯 Objectif : Accéder à des fichiers hors du répertoire autorisé{C.RESET}")
    
    print_box("PAYLOAD", "../../../etc/passwd", C.BRIGHT_RED)
    
    print(f"\n{C.BRIGHT_MAGENTA}🔍 Explication :{C.RESET}")
    print(f"{C.WHITE}• '../' → Remonte d'un répertoire{C.RESET}")
    print(f"{C.WHITE}• '../../../' → Remonte 3 niveaux (racine du système){C.RESET}")
    print(f"{C.WHITE}• '/etc/passwd' → Fichier système sensible{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}▶️  Démonstration :{C.RESET}")
    
    def vulnerable_read(filename):
        path = f"/var/www/images/{filename}"
        print(f"{C.YELLOW}Chemin: {path}{C.RESET}")
        return f"Contenu de {path}"
    
    def secure_read(filename):
        import os
        base = "/var/www/images"
        path = os.path.join(base, filename)
        real_path = os.path.realpath(path)
        if not real_path.startswith(base):
            raise ValueError("Path traversal detected!")
        return f"Contenu de {path}"
    
    payload = "../../../etc/passwd"
    
    print(f"\n{C.BRIGHT_RED}❌ Code vulnérable :{C.RESET}")
    hacker_typing(f"readFile('{payload}')")
    result = vulnerable_read(payload)
    print(f"{C.BRIGHT_RED}Chemin final: /var/www/images/../../../etc/passwd{C.RESET}")
    print(f"{C.BRIGHT_RED}= /etc/passwd ← FICHIER SYSTÈME ACCÉDÉ !{C.RESET}")
    
    print(f"\n{C.BRIGHT_GREEN}✅ Code sécurisé :{C.RESET}")
    try:
        result = secure_read(payload)
        print(f"{C.BRIGHT_GREEN}Résultat: {result}{C.RESET}")
    except ValueError as e:
        print(f"{C.BRIGHT_GREEN}✓ Attaque bloquée: {e}{C.RESET}")
    
    pause()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROTECTION
    # ═══════════════════════════════════════════════════════════════════════════
    clear()
    print_banner()
    print_separator()
    print(f"\n{C.BG_GREEN}{C.BOLD}{C.WHITE}  🛡️  PROTECTION : Validation des Entrées  {C.RESET}\n")
    
    print(f"{C.BRIGHT_GREEN}✅ Solution : Valider TOUJOURS les entrées utilisateur{C.RESET}")
    
    print(f"\n{C.BRIGHT_YELLOW}📋 Checklist de validation :{C.RESET}")
    print(f"""
{C.BRIGHT_GREEN}1. Type{C.RESET}      : Vérifier que c'est le bon type (string, int, etc.)
{C.BRIGHT_GREEN}2. Longueur{C.RESET}  : Limiter la taille (ex: max 100 caractères)
{C.BRIGHT_GREEN}3. Format{C.RESET}    : Utiliser des regex (ex: email, hostname)
{C.BRIGHT_GREEN}4. Plage{C.RESET}     : Vérifier les valeurs min/max
{C.BRIGHT_GREEN}5. Liste blanche{C.RESET} : Accepter seulement les valeurs connues
{C.BRIGHT_GREEN}6. Échappement{C.RESET} : Échapper les caractères spéciaux
{C.BRIGHT_GREEN}7. Encodage{C.RESET}  : Spécifier l'encodage (UTF-8)
""")
    
    print(f"\n{C.BRIGHT_CYAN}Exemple de fonction de validation complète :{C.RESET}")
    print(f"""
{C.GREEN}def validate_input(user_input, max_length=100, pattern=None):
    # 1. Type
    if not isinstance(user_input, str):
        raise ValueError("Must be string")
    
    # 2. Longueur
    if len(user_input) > max_length:
        raise ValueError("Too long")
    
    # 3. Format (regex)
    if pattern and not re.match(pattern, user_input):
        raise ValueError("Invalid format")
    
    # 4. Échappement
    safe = html.escape(user_input)
    
    return safe
{C.RESET}""")
    
    pause()

# ═══════════════════════════════════════════════════════════════════════════════
# MENU PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    while True:
        clear()
        print_banner()
        
        print(f"\n{C.BRIGHT_CYAN}╔{'═' * 68}╗{C.RESET}")
        print(f"{C.BRIGHT_CYAN}║{' ' * 20}📋 MENU PRINCIPAL{' ' * 31}║{C.RESET}")
        print(f"{C.BRIGHT_CYAN}╠{'═' * 68}╣{C.RESET}")
        print(f"{C.BRIGHT_CYAN}║{C.RESET}  {C.BRIGHT_YELLOW}[1]{C.RESET} SQL Injection - Comment voler des données{C.RESET}           {C.BRIGHT_CYAN}║{C.RESET}")
        print(f"{C.BRIGHT_CYAN}║{C.RESET}  {C.BRIGHT_YELLOW}[2]{C.RESET} Input Validation - XSS, Command Injection...{C.RESET}      {C.BRIGHT_CYAN}║{C.RESET}")
        print(f"{C.BRIGHT_CYAN}║{C.RESET}  {C.BRIGHT_YELLOW}[3]{C.RESET} Résumé des protections{C.RESET}                            {C.BRIGHT_CYAN}║{C.RESET}")
        print(f"{C.BRIGHT_CYAN}║{C.RESET}  {C.BRIGHT_RED}[0]{C.RESET} Quitter{C.RESET}                                           {C.BRIGHT_CYAN}║{C.RESET}")
        print(f"{C.BRIGHT_CYAN}╚{'═' * 68}╝{C.RESET}")
        
        choice = input(f"\n{C.BRIGHT_YELLOW}➤ Votre choix : {C.RESET}").strip()
        
        if choice == "1":
            demo_sql_injection()
        elif choice == "2":
            demo_input_validation()
        elif choice == "3":
            show_protection_summary()
        elif choice == "0" or choice == "q":
            print(f"\n{C.BRIGHT_GREEN}✓ Merci d'avoir appris ! Restez vigilant ! 🛡️{C.RESET}\n")
            break
        else:
            print(f"\n{C.BRIGHT_RED}✗ Option invalide{C.RESET}")
            time.sleep(1)

def show_protection_summary():
    clear()
    print_banner()
    print_separator()
    
    print(f"\n{C.BG_GREEN}{C.BOLD}{C.WHITE}  🛡️  RÉSUMÉ DES PROTECTIONS ESSENTIELLES  {C.RESET}\n")
    
    print(f"{C.BRIGHT_YELLOW}🔒 CONTRE SQL INJECTION :{C.RESET}")
    print(f"  {C.GREEN}✓{C.RESET} Requêtes préparées (prepared statements)")
    print(f"  {C.GREEN}✓{C.RESET} ORM (Object-Relational Mapping)")
    print(f"  {C.GREEN}✓{C.RESET} Validation des types (entiers uniquement pour les IDs)")
    print(f"  {C.GREEN}✓{C.RESET} Principe du moindre privilège (pas de DROP/DELETE)")
    print(f"  {C.GREEN}✓{C.RESET} WAF (Web Application Firewall)")
    
    print(f"\n{C.BRIGHT_YELLOW}🔒 CONTRE INPUT VALIDATION :{C.RESET}")
    print(f"  {C.GREEN}✓{C.RESET} Valider le TYPE des entrées")
    print(f"  {C.GREEN}✓{C.RESET} Limiter la LONGUEUR")
    print(f"  {C.GREEN}✓{C.RESET} Vérifier le FORMAT (regex)")
    print(f"  {C.GREEN}✓{C.RESET} Utiliser une LISTE BLANCHE")
    print(f"  {C.GREEN}✓{C.RESET} Échapper les caractères spéciaux")
    print(f"  {C.GREEN}✓{C.RESET} Ne jamais faire confiance aux entrées utilisateur")
    
    print(f"\n{C.BRIGHT_YELLOW}🔒 OUTILS RECOMMANDÉS :{C.RESET}")
    print(f"  {C.CYAN}•{C.RESET} SQLMap - Test d'injection SQL automatisé")
    print(f"  {C.CYAN}•{C.RESET} Burp Suite - Proxy d'interception web")
    print(f"  {C.CYAN}•{C.RESET} OWASP ZAP - Scanner de vulnérabilités")
    print(f"  {C.CYAN}•{C.RESET} SonarQube - Analyse statique de code")
    
    print(f"\n{C.BRIGHT_RED}⚠️  RAPPEL :{C.RESET}")
    print(f"{C.WHITE}Ces techniques sont présentées à des fins ÉDUCATIVES uniquement.")
    print(f"L'utilisation malveillante est illégale et punie par la loi.")
    print(f"Apprenez pour PROTÉGER, pas pour attaquer !{C.RESET}")
    
    pause()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{C.BRIGHT_GREEN}✓ Interrompu. Au revoir ! 🛡️{C.RESET}\n")
        sys.exit(0)
