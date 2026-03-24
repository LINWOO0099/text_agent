#!/usr/bin/env python3
"""
Text-Based Voice Agent - Combined Version
Multi-language support with text I/O
Works in any environment: local, SSH, Docker, servers
"""

import datetime
import json
import re
import sys
import logging
import webbrowser
import time
import uuid
import subprocess
import platform
from pathlib import Path
from typing import Optional, List, Dict, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import database
try:
    from database import AgentDatabase
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    logger.warning("Database module not available. History will not be saved.")


class TextVoiceAgent:
    """Combined text agent with multi-language support."""

    # Help texts per language
    HELP_TEXTS = {
        'en': """
╔═══════════════════════════════════════════════════╗
║              📋 SUPPORTED COMMANDS                 ║
╠═══════════════════════════════════════════════════╣
║ time              - Show current time              ║
║ date              - Show current date              ║
║ day               - Show current day               ║
║ hello             - Greet the agent                ║
║ search <query>    - Search on Google               ║
║ open google       - Open Google website            ║
║ open youtube      - Open YouTube website           ║
║ open github       - Open GitHub website            ║
║ open suggest      - Show platform suggestions      ║
║ open <region>     - Show platforms in region       ║
║ region <name>     - Set your region                ║
║ platform stats    - Show most opened platforms     ║
║ app <name>        - Open desktop application       ║
║ apps              - List available applications    ║
║ status            - Check agent health             ║
║ language <code>   - Change language (en/es/fr/de/  ║
║                     hi/pt/it/ja/ko/zh)             ║
║ history           - Show recent commands           ║
║ stats             - Show usage statistics          ║
║ clear history     - Clear command history          ║
║ exit              - Quit the agent                 ║
║                                                     ║
║ 💡 TIP: You can combine multiple commands!         ║
║ Example: "time and date" or "hello then search"    ║
║                                                     ║
║ 🌍 REGIONS: china, india, japan, korea, russia,    ║
║             brazil, germany, france, etc.          ║
║                                                     ║
║ 💻 DESKTOP APPS: calculator, notepad, paint,       ║
║                  snipping, explorer, cmd, etc.     ║
╚═══════════════════════════════════════════════════╝
            """,
        'es': """
╔═══════════════════════════════════════════════════╗
║              📋 COMANDOS SOPORTADOS                ║
╠═══════════════════════════════════════════════════╣
║ hora              - Mostrar hora actual            ║
║ fecha             - Mostrar fecha actual           ║
║ dia               - Mostrar día actual             ║
║ hola              - Saludar al agente              ║
║ buscar <consulta> - Buscar en Google               ║
║ abrir google      - Abrir sitio Google             ║
║ abrir youtube     - Abrir sitio YouTube            ║
║ abrir github      - Abrir sitio GitHub             ║
║ estado            - Verificar estado del agente    ║
║ idioma <código>   - Cambiar idioma (en/es/fr/de/   ║
║                     hi/pt/it)                      ║
║ salir             - Salir del agente               ║
╚═══════════════════════════════════════════════════╝
            """,
        'fr': """
╔═══════════════════════════════════════════════════╗
║              📋 COMMANDES PRISES EN CHARGE         ║
╠═══════════════════════════════════════════════════╣
║ heure             - Afficher l'heure actuelle      ║
║ date              - Afficher la date actuelle      ║
║ jour              - Afficher le jour               ║
║ bonjour           - Saluer l'agent                 ║
║ chercher <query>  - Rechercher sur Google          ║
║ ouvrir google     - Ouvrir le site Google          ║
║ ouvrir youtube    - Ouvrir le site YouTube         ║
║ ouvrir github     - Ouvrir le site GitHub          ║
║ statut            - Vérifier l'état de l'agent     ║
║ langue <code>     - Changer la langue (en/es/fr/   ║
║                     de/hi/pt/it)                   ║
║ quitter           - Quitter l'agent                ║
╚═══════════════════════════════════════════════════╝
            """,
        'de': """
╔═══════════════════════════════════════════════════╗
║              📋 UNTERSTÜTZTE BEFEHLE               ║
╠═══════════════════════════════════════════════════╣
║ uhrzeit           - Aktuelle Zeit anzeigen         ║
║ datum             - Aktuelles Datum anzeigen       ║
║ tag               - Aktuellen Tag anzeigen         ║
║ hallo             - Agent begrüßen                 ║
║ suchen <frage>    - Bei Google suchen              ║
║ öffnen google     - Google-Website öffnen          ║
║ öffnen youtube    - YouTube-Website öffnen         ║
║ öffnen github     - GitHub-Website öffnen          ║
║ status            - Agent-Status überprüfen        ║
║ sprache <code>    - Sprache ändern (en/es/fr/de/   ║
║                     hi/pt/it)                      ║
║ beenden           - Agent beenden                  ║
╚═══════════════════════════════════════════════════╝
            """,
        'hi': """
╔═══════════════════════════════════════════════════╗
║              📋 समर्थित कमांड                       ║
╠═══════════════════════════════════════════════════╣
║ समय              - वर्तमान समय दिखाएं               ║
║ तारीख             - वर्तमान तारीख दिखाएं            ║
║ दिन               - वर्तमान दिन दिखाएं              ║
║ नमस्ते            - एजेंट को अभिवादन करें           ║
║ खोजो <क्वेरी>     - Google पर खोजें                 ║
║ खोलो google       - Google वेबसाइट खोलें           ║
║ खोलो youtube      - YouTube वेबसाइट खोलें          ║
║ खोलो github       - GitHub वेबसाइट खोलें           ║
║ स्थिति            - एजेंट स्थिति जाँचें             ║
║ भाषा <कोड>        - भाषा बदलें (en/es/fr/de/       ║
║                     hi/pt/it)                      ║
║ बाहर              - एजेंट से बाहर निकलें            ║
╚═══════════════════════════════════════════════════╝
            """,
        'pt': """
╔═══════════════════════════════════════════════════╗
║              📋 COMANDOS SUPORTADOS                ║
╠═══════════════════════════════════════════════════╣
║ hora              - Mostrar hora atual             ║
║ data              - Mostrar data atual             ║
║ dia               - Mostrar dia atual              ║
║ olá               - Saudar o agente                ║
║ buscar <consulta> - Pesquisar no Google            ║
║ abrir google      - Abrir site do Google           ║
║ abrir youtube     - Abrir site do YouTube          ║
║ abrir github      - Abrir site do GitHub           ║
║ status            - Verificar status do agente     ║
║ idioma <código>   - Mudar idioma (en/es/fr/de/     ║
║                     hi/pt/it)                      ║
║ sair              - Sair do agente                 ║
╚═══════════════════════════════════════════════════╝
            """,
        'it': """
╔═══════════════════════════════════════════════════╗
║              📋 COMANDI SUPPORTATI                 ║
╠═══════════════════════════════════════════════════╣
║ ora               - Mostra ora attuale             ║
║ data              - Mostra data attuale            ║
║ giorno            - Mostra giorno attuale          ║
║ ciao              - Saluta l'agente                ║
║ cerca <query>     - Cerca su Google                ║
║ apri google       - Apri sito Google               ║
║ apri youtube      - Apri sito YouTube              ║
║ apri github       - Apri sito GitHub               ║
║ stato             - Controlla stato agente         ║
║ lingua <codice>   - Cambia lingua (en/es/fr/de/    ║
║                     hi/pt/it)                      ║
║ esci              - Esci dall'agente               ║
╚═══════════════════════════════════════════════════╝
            """,
        'ja': """
╔═══════════════════════════════════════════════════╗
║              📋 サポートされているコマンド            ║
╠═══════════════════════════════════════════════════╣
║ time              - 現在の時刻を表示               ║
║ date              - 現在の日付を表示               ║
║ day               - 現在の曜日を表示               ║
║ hello             - エージェントに挨拶             ║
║ search <query>    - Google で検索                  ║
║ open google       - Google ウェブサイトを開く      ║
║ open youtube      - YouTube ウェブサイトを開く     ║
║ open github       - GitHub ウェブサイトを開く      ║
║ status            - エージェントの状態を確認       ║
║ language <code>   - 言語を変更 (en/ja/ko/zh)       ║
║ history           - 最近のコマンドを表示           ║
║ stats             - 使用統計を表示                 ║
║ clear history     - コマンド履歴をクリア           ║
║ exit              - エージェントを終了             ║
╚═══════════════════════════════════════════════════╝
            """,
        'ko': """
╔═══════════════════════════════════════════════════╗
║              📋 지원되는 명령어                     ║
╠═══════════════════════════════════════════════════╣
║ time              - 현재 시간 표시                 ║
║ date              - 현재 날짜 표시                 ║
║ day               - 현재 요일 표시                 ║
║ hello             - 에이전트 인사하기              ║
║ search <query>    - Google 에서 검색               ║
║ open google       - Google 웹사이트 열기           ║
║ open youtube      - YouTube 웹사이트 열기          ║
║ open github       - GitHub 웹사이트 열기           ║
║ status            - 에이전트 상태 확인             ║
║ language <code>   - 언어 변경 (en/ja/ko/zh)        ║
║ history           - 최근 명령어 표시               ║
║ stats             - 사용 통계 표시                 ║
║ clear history     - 명령어 기록 지우기             ║
║ exit              - 에이전트 종료                  ║
╚═══════════════════════════════════════════════════╝
            """,
        'zh': """
╔═══════════════════════════════════════════════════╗
║              📋 支持的命令                           ║
╠═══════════════════════════════════════════════════╣
║ time              - 显示当前时间                   ║
║ date              - 显示当前日期                   ║
║ day               - 显示当前星期                   ║
║ hello             - 向代理问候                   ║
║ search <query>    - 在 Google 上搜索                ║
║ open google       - 打开 Google 网站                 ║
║ open youtube      - 打开 YouTube 网站                ║
║ open github       - 打开 GitHub 网站                 ║
║ status            - 检查代理状态                   ║
║ language <code>   - 更改语言 (en/ja/ko/zh)         ║
║ history           - 显示最近的命令                 ║
║ stats             - 显示使用统计                   ║
║ clear history     - 清除命令历史                   ║
║ exit              - 退出代理                       ║
╚═══════════════════════════════════════════════════╝
            """
    }

    def __init__(self, db_path: str = "kalai.db", platforms_config: str = "platforms.json"):
        self.running = True
        self.language = 'en'
        self.supported_languages = ['en', 'es', 'fr', 'de', 'hi', 'pt', 'it', 'ja', 'ko', 'zh']
        self.session_id = str(uuid.uuid4())[:8]
        self.user_region = 'global'  # Default region
        self.platform_analytics = {}  # Track platform opens
        self.desktop_apps = {}  # Track available desktop apps

        # Initialize database
        self.db = None
        if DB_AVAILABLE:
            try:
                self.db = AgentDatabase(db_path)
                logger.info(f"Database initialized (session: {self.session_id}, file: {db_path})")
            except Exception as e:
                logger.error(f"Failed to initialize database: {e}")
                self.db = None

        # Load platform configuration from JSON
        self.websites = {}
        self.regional_platforms = {}
        self.platform_categories = {}
        self._load_platforms_config(platforms_config)
        
        # Initialize desktop applications
        self._init_desktop_apps()

        # Command keywords per language
        self.commands = {
            'en': {
                'time': ['time', 'clock', 'what time'],
                'date': ['date', 'day', 'today'],
                'day': ['day', 'weekday'],
                'hello': ['hello', 'hi', 'hey', 'greetings'],
                'help': ['help', 'what can you do', 'commands'],
                'search': ['search', 'find', 'look for'],
                'open': ['open', 'launch', 'go to'],
                'google': ['google'],
                'youtube': ['youtube', 'yt'],
                'github': ['github', 'gh'],
                'status': ['status', 'health', 'check'],
                'exit': ['exit', 'quit', 'bye', 'goodbye', 'stop'],
                'language': ['language', 'lang', 'change language'],
                'region': ['region', 'set region', 'change region'],
                'suggest': ['suggest', 'suggestions', 'show platforms'],
                'app': ['app', 'application', 'desktop'],
                'apps': ['apps', 'applications', 'desktop apps']
            },
            'es': {
                'time': ['hora', 'tiempo', 'qué hora'],
                'date': ['fecha', 'día', 'hoy'],
                'day': ['dia', 'día', 'semana'],
                'hello': ['hola', 'buenos', 'saludos'],
                'help': ['ayuda', 'qué puedes', 'comandos'],
                'search': ['buscar', 'encuentra', 'busca'],
                'open': ['abrir', 'lanzar', 'ir a'],
                'google': ['google'],
                'youtube': ['youtube', 'yt'],
                'github': ['github', 'gh'],
                'status': ['estado', 'salud', 'verificar'],
                'exit': ['salir', 'quit', 'adiós', 'detener'],
                'language': ['idioma', 'lang', 'cambiar idioma']
            },
            'fr': {
                'time': ['heure', 'temps', 'quelle heure'],
                'date': ['date', 'jour', 'aujourd\'hui'],
                'day': ['jour', 'semaine'],
                'hello': ['bonjour', 'salut', 'bonsoir'],
                'help': ['aide', 'que peux', 'commandes'],
                'search': ['chercher', 'recherche', 'trouver'],
                'open': ['ouvrir', 'lancer', 'aller'],
                'google': ['google'],
                'youtube': ['youtube', 'yt'],
                'github': ['github', 'gh'],
                'status': ['statut', 'santé', 'vérifier'],
                'exit': ['quitter', 'sortir', 'au revoir', 'stop'],
                'language': ['langue', 'lang', 'changer langue']
            },
            'de': {
                'time': ['uhrzeit', 'zeit', 'wie spät'],
                'date': ['datum', 'tag', 'heute'],
                'day': ['tag', 'wochentag'],
                'hello': ['hallo', 'guten', 'grüße'],
                'help': ['hilfe', 'was kannst', 'befehle'],
                'search': ['suchen', 'finde', 'suche'],
                'open': ['öffnen', 'starten', 'geh zu'],
                'google': ['google'],
                'youtube': ['youtube', 'yt'],
                'github': ['github', 'gh'],
                'status': ['status', 'gesundheit', 'prüfen'],
                'exit': ['beenden', 'quit', 'auf wiedersehen', 'stopp'],
                'language': ['sprache', 'lang', 'sprache ändern']
            },
            'hi': {
                'time': ['समय', 'टाइम', 'क्या समय'],
                'date': ['तारीख', 'दिन', 'आज'],
                'day': ['दिन', 'वार'],
                'hello': ['नमस्ते', 'हेलो', 'हाय'],
                'help': ['मदद', 'क्या कर सकते', 'कमांड'],
                'search': ['खोजो', 'ढूंढो', 'सर्च'],
                'open': ['खोलो', 'चलाओ', 'जाओ'],
                'google': ['google', 'गूगल'],
                'youtube': ['youtube', 'यूट्यूब'],
                'github': ['github', 'गिटहब'],
                'status': ['स्थिति', 'हेल्थ', 'जाँच'],
                'exit': ['बाहर', 'छोड़ो', 'अलविदा', 'रुको'],
                'language': ['भाषा', 'lang', 'भाषा बदलो']
            },
            'pt': {
                'time': ['hora', 'tempo', 'que horas'],
                'date': ['data', 'dia', 'hoje'],
                'day': ['dia', 'semana'],
                'hello': ['olá', 'oi', 'cumprimentos'],
                'help': ['ajuda', 'o que pode', 'comandos'],
                'search': ['buscar', 'procurar', 'pesquisar'],
                'open': ['abrir', 'iniciar', 'ir para'],
                'google': ['google'],
                'youtube': ['youtube', 'yt'],
                'github': ['github', 'gh'],
                'status': ['status', 'saúde', 'verificar'],
                'exit': ['sair', 'quit', 'tchau', 'parar'],
                'language': ['idioma', 'lang', 'mudar idioma']
            },
            'it': {
                'time': ['ora', 'tempo', 'che ore'],
                'date': ['data', 'giorno', 'oggi'],
                'day': ['giorno', 'feriale'],
                'hello': ['ciao', 'salve', 'buongiorno'],
                'help': ['aiuto', 'cosa puoi', 'comandi'],
                'search': ['cerca', 'trova', 'ricerca'],
                'open': ['apri', 'avvia', 'vai a'],
                'google': ['google'],
                'youtube': ['youtube', 'yt'],
                'github': ['github', 'gh'],
                'status': ['stato', 'salute', 'verifica'],
                'exit': ['esci', 'quit', 'addio', 'ferma'],
                'language': ['lingua', 'lang', 'cambia lingua']
            },
            'ja': {
                'time': ['時間', '時刻', 'what time', 'time'],
                'date': ['日付', '今日', 'date'],
                'day': ['曜日', 'day'],
                'hello': ['こんにちは', 'hello', 'hi', 'hey'],
                'help': ['ヘルプ', 'help', 'コマンド'],
                'search': ['検索', 'search', 'find'],
                'open': ['開く', 'open'],
                'google': ['google', 'グーグル'],
                'youtube': ['youtube', 'youtube', 'ユーチューブ'],
                'github': ['github', 'ギットハブ'],
                'status': ['ステータス', 'status', 'health'],
                'exit': ['終了', 'exit', 'quit', 'bye'],
                'language': ['言語', 'language', 'lang']
            },
            'ko': {
                'time': ['시간', '시각', 'what time', 'time'],
                'date': ['날짜', '오늘', 'date'],
                'day': ['요일', 'day'],
                'hello': ['안녕하세요', 'hello', 'hi', '안녕'],
                'help': ['도움말', 'help', '명령어'],
                'search': ['검색', 'search', 'find'],
                'open': ['열기', 'open'],
                'google': ['google', '구글'],
                'youtube': ['youtube', '유튜브'],
                'github': ['github', '깃허브'],
                'status': ['상태', 'status', 'health'],
                'exit': ['종료', 'exit', 'quit', 'bye'],
                'language': ['언어', 'language', 'lang']
            },
            'zh': {
                'time': ['时间', '几点', 'what time', 'time'],
                'date': ['日期', '今天', 'date'],
                'day': ['星期', 'day'],
                'hello': ['你好', 'hello', 'hi', '您好'],
                'help': ['帮助', 'help', '命令'],
                'search': ['搜索', 'search', 'find'],
                'open': ['打开', 'open'],
                'google': ['google', '谷歌'],
                'youtube': ['youtube', '油管'],
                'github': ['github', '吉他猫'],
                'status': ['状态', 'status', 'health'],
                'exit': ['退出', 'exit', 'quit', 'bye'],
                'language': ['语言', 'language', 'lang']
            }
        }
        
        # Response messages per language
        self.responses = {
            'en': {
                'welcome': "🤖 Text Agent Started! Type 'help' for commands.",
                'time': "⏰ Current time: {time}",
                'date': "📅 Date: {date}",
                'day': "📆 Day: {day}",
                'opening': "🌐 Opening {website}",
                'searching': "🔍 Searching for '{query}'",
                'goodbye': "👋 Goodbye! Have a great day!",
                'unknown': "❓ I didn't understand. Type 'help' for commands.",
                'language_changed': "🌍 Language changed to {lang}",
                'status': "✅ Agent is running healthy! Language: {lang}"
            },
            'es': {
                'welcome': "🤖 ¡Agente Iniciado! Escribe 'ayuda' para comandos.",
                'time': "⏰ Hora actual: {time}",
                'date': "📅 Fecha: {date}",
                'day': "📆 Día: {day}",
                'opening': "🌐 Abriendo {website}",
                'searching': "🔍 Buscando '{query}'",
                'goodbye': "👋 ¡Adiós! ¡Que tengas un buen día!",
                'unknown': "❓ No entendí. Escribe 'ayuda' para comandos.",
                'language_changed': "🌍 Idioma cambiado a {lang}",
                'status': "✅ ¡Agente funcionando bien! Idioma: {lang}"
            },
            'fr': {
                'welcome': "🤖 Agent Démarré! Tapez 'aide' pour les commandes.",
                'time': "⏰ Heure actuelle: {time}",
                'date': "📅 Date: {date}",
                'day': "📆 Jour: {day}",
                'opening': "🌐 Ouverture de {website}",
                'searching': "🔍 Recherche de '{query}'",
                'goodbye': "👋 Au revoir! Bonne journée!",
                'unknown': "❓ Je n'ai pas compris. Tapez 'aide'.",
                'language_changed': "🌍 Langue changée en {lang}",
                'status': "✅ Agent en bonne santé! Langue: {lang}"
            },
            'de': {
                'welcome': "🤖 Agent Gestartet! Tippe 'hilfe' für Befehle.",
                'time': "⏰ Aktuelle Zeit: {time}",
                'date': "📅 Datum: {date}",
                'day': "📆 Tag: {day}",
                'opening': "🌐 Öffne {website}",
                'searching': "🔍 Suche nach '{query}'",
                'goodbye': "👋 Auf Wiedersehen! Schönen Tag!",
                'unknown': "❓ Nicht verstanden. Tippe 'hilfe'.",
                'language_changed': "🌍 Sprache geändert zu {lang}",
                'status': "✅ Agent läuft gesund! Sprache: {lang}"
            },
            'hi': {
                'welcome': "🤖 एजेंट शुरू! कमांड के लिए 'मदद' टाइप करें।",
                'time': "⏰ वर्तमान समय: {time}",
                'date': "📅 तारीख: {date}",
                'day': "📆 दिन: {day}",
                'opening': "🌐 {website} खोल रहा हूँ",
                'searching': "🔍 '{query}' खोज रहा हूँ",
                'goodbye': "👋 अलविदा! आपका दिन शुभ हो!",
                'unknown': "❓ मैं समझ नहीं पाया। 'मदद' टाइप करें।",
                'language_changed': "🌍 भाषा बदल गई {lang}",
                'status': "✅ एजेंट स्वस्थ चल रहा है! भाषा: {lang}"
            },
            'pt': {
                'welcome': "🤖 Agente Iniciado! Digite 'ajuda' para comandos.",
                'time': "⏰ Hora atual: {time}",
                'date': "📅 Data: {date}",
                'day': "📆 Dia: {day}",
                'opening': "🌐 Abrindo {website}",
                'searching': "🔍 Pesquisando por '{query}'",
                'goodbye': "👋 Tchau! Tenha um ótimo dia!",
                'unknown': "❓ Não entendi. Digite 'ajuda'.",
                'language_changed': "🌍 Idioma mudado para {lang}",
                'status': "✅ Agente funcionando bem! Idioma: {lang}"
            },
            'it': {
                'welcome': "🤖 Agente Avviato! Digita 'aiuto' per comandi.",
                'time': "⏰ Ora attuale: {time}",
                'date': "📅 Data: {date}",
                'day': "📆 Giorno: {day}",
                'opening': "🌐 Apertura di {website}",
                'searching': "🔍 Cercando '{query}'",
                'goodbye': "👋 Addio! Buona giornata!",
                'unknown': "❓ Non ho capito. Digita 'aiuto'.",
                'language_changed': "🌍 Lingua cambiata in {lang}",
                'status': "✅ Agente funziona bene! Lingua: {lang}"
            },
            'ja': {
                'welcome': "🤖 テキストエージェント開始！'help' と入力してコマンドを表示。",
                'time': "⏰ 現在の時刻：{time}",
                'date': "📅 現在の日付：{date}",
                'day': "📆 現在の曜日：{day}",
                'opening': "🌐 {website} を開いています",
                'searching': "🔍 '{query}' を検索中",
                'goodbye': "👋 さようなら！良い一日を！",
                'unknown': "❓ 理解できませんでした。'help' と入力してください。",
                'language_changed': "🌍 言語を {lang} に変更しました",
                'status': "✅ エージェントは正常に動作しています！言語：{lang}"
            },
            'ko': {
                'welcome': "🤖 텍스트 에이전트 시작! 'help' 입력하여 명령어 표시.",
                'time': "⏰ 현재 시간: {time}",
                'date': "📅 현재 날짜: {date}",
                'day': "📆 현재 요일: {day}",
                'opening': "🌐 {website} 을 (를) 엽니다",
                'searching': "🔍 '{query}' 검색 중",
                'goodbye': "👋 안녕히 가세요! 좋은 하루 되세요!",
                'unknown': "❓ 이해하지 못했습니다. 'help' 입력하세요.",
                'language_changed': "🌍 언어를 {lang} 로 변경했습니다",
                'status': "✅ 에이전트가 정상 작동 중입니다! 언어: {lang}"
            },
            'zh': {
                'welcome': "🤖 文本代理启动！输入 'help' 查看命令。",
                'time': "⏰ 当前时间：{time}",
                'date': "📅 当前日期：{date}",
                'day': "📆 当前星期：{day}",
                'opening': "🌐 正在打开 {website}",
                'searching': "🔍 正在搜索 '{query}'",
                'goodbye': "👋 再见！祝您有美好的一天！",
                'unknown': "❓ 我不明白。输入 'help' 查看命令。",
                'language_changed': "🌍 语言已更改为 {lang}",
                'status': "✅ 代理正常运行！语言：{lang}"
            }
        }
        
        # Website URLs - loaded from platforms.json
        # self.websites is populated by _load_platforms_config()
        self.websites = {}
        self.regional_platforms = {}
        self.platform_categories = {}
        self._load_platforms_config(platforms_config)

    def _load_platforms_config(self, config_path: str):
        """Load platform URLs from JSON config file."""
        config_file = Path(config_path)
        
        if not config_file.exists():
            logger.warning(f"Platform config not found at {config_path}, using defaults")
            self._load_default_platforms()
            return
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Load global platforms
            for name, data in config.get('global', {}).items():
                self.websites[name] = data['url']
                self.platform_categories[name] = data.get('category', 'general')
            
            # Load regional platforms
            self.regional_platforms = config.get('regional', {})
            
            # Load platform analytics from database if available
            self._load_platform_analytics()
            
            logger.info(f"Loaded {len(self.websites)} global platforms and {len(self.regional_platforms)} regions")
        except Exception as e:
            logger.error(f"Failed to load platform config: {e}")
            self._load_default_platforms()

    def _load_default_platforms(self):
        """Load default platforms if config file is not available."""
        defaults = {
            'google': 'https://google.com',
            'youtube': 'https://youtube.com',
            'github': 'https://github.com',
        }
        self.websites = defaults
        self.platform_categories = {k: 'general' for k in defaults.keys()}

    def _init_desktop_apps(self):
        """Initialize desktop applications based on operating system."""
        os_type = platform.system()
        
        if os_type == 'Windows':
            self.desktop_apps = {
                'notepad': 'notepad.exe',
                'calculator': 'calc.exe',
                'paint': 'mspaint.exe',
                'snipping': 'snippingtool.exe',
                'explorer': 'explorer.exe',
                'cmd': 'cmd.exe',
                'powershell': 'powershell.exe',
                'taskmanager': 'taskmgr.exe',
                'control panel': 'control.exe',
                'settings': 'start ms-settings:',
                'store': 'start ms-windows-store:',
                'photos': 'start ms-photos:',
                'calendar': 'start outlookcal:',
                'mail': 'start outlookmail:',
                'edge': 'start microsoft-edge:',
                'wordpad': 'wordpad.exe',
                'sound recorder': 'SoundRecorder.exe',
                'volume mixer': 'sndvol.exe',
                'character map': 'charmap.exe',
                'disk cleanup': 'cleanmgr.exe',
                'defragment': 'dfrgui.exe',
                'system info': 'msinfo32.exe',
                'device manager': 'devmgmt.msc',
                'event viewer': 'eventvwr.msc',
                'services': 'services.msc',
                'registry': 'regedit.exe',
                'task scheduler': 'taskschd.msc',
            }
        elif os_type == 'Darwin':  # macOS
            self.desktop_apps = {
                'textedit': '/Applications/TextEdit.app',
                'calculator': '/Applications/Calculator.app',
                'calendar': '/Applications/Calendar.app',
                'photos': '/Applications/Photos.app',
                'mail': '/Applications/Mail.app',
                'safari': '/Applications/Safari.app',
                'messages': '/Applications/Messages.app',
                'facetime': '/Applications/FaceTime.app',
                'maps': '/Applications/Maps.app',
                'music': '/Applications/Music.app',
                'tv': '/Applications/TV.app',
                'podcasts': '/Applications/Podcasts.app',
                'notes': '/Applications/Notes.app',
                'reminders': '/Applications/Reminders.app',
                'contacts': '/Applications/Contacts.app',
                'preview': '/Applications/Preview.app',
                'quicktime': '/Applications/QuickTime Player.app',
                'photo booth': '/Applications/Photo Booth.app',
                'dictionary': '/Applications/Dictionary.app',
                'chess': '/Applications/Chess.app',
                'terminal': '/Applications/Utilities/Terminal.app',
                'activity monitor': '/Applications/Utilities/Activity Monitor.app',
                'disk utility': '/Applications/Utilities/Disk Utility.app',
                'system preferences': '/Applications/System Preferences.app',
            }
        else:  # Linux
            self.desktop_apps = {
                'text editor': 'gedit',
                'calculator': 'gnome-calculator',
                'terminal': 'gnome-terminal',
                'file manager': 'nautilus',
                'settings': 'gnome-control-center',
                'system monitor': 'gnome-system-monitor',
                'disk usage': 'baobab',
                'image viewer': 'eog',
                'document viewer': 'evince',
                'web browser': 'firefox',
                'mail': 'thunderbird',
                'calendar': 'gnome-calendar',
                'contacts': 'gnome-contacts',
                'clock': 'gnome-clocks',
                'weather': 'gnome-weather',
                'maps': 'gnome-maps',
                'music': 'rhythmbox',
                'videos': 'totem',
                'sound recorder': 'gnome-sound-recorder',
                'screenshot': 'gnome-screenshot',
                'character map': 'gcharactermap',
                'dictionary': 'gnome-dictionary',
                'logs': 'gnome-logs',
                'usage': 'gnome-usage',
            }
        
        logger.info(f"Initialized {len(self.desktop_apps)} desktop apps for {os_type}")

    def open_desktop_app(self, app_name: str) -> Tuple[bool, str]:
        """
        Open a desktop application by name.
        Returns (success, message) tuple.
        """
        app_name_lower = app_name.lower().strip()
        
        # Check if app exists in our list
        if app_name_lower not in self.desktop_apps:
            # Try fuzzy matching
            for name in self.desktop_apps.keys():
                if app_name_lower in name or name in app_name_lower:
                    app_name_lower = name
                    break
            else:
                return False, f"Desktop app '{app_name}' not found. Type 'apps' to see available applications."
        
        app_command = self.desktop_apps[app_name_lower]
        
        try:
            os_type = platform.system()
            
            if os_type == 'Windows':
                if app_command.startswith('start '):
                    # Special Windows protocols
                    subprocess.Popen(f'start {app_command[6:]}', shell=True)
                else:
                    subprocess.Popen([app_command])
            elif os_type == 'Darwin':
                subprocess.Popen(['open', '-a', app_command])
            else:  # Linux
                subprocess.Popen([app_command], start_new_session=True)
            
            # Track for analytics
            self.track_platform_open(f'app:{app_name_lower}')
            
            return True, f"🖥️ Opening {app_name_lower.replace('_', ' ').title()}..."
            
        except Exception as e:
            logger.error(f"Failed to open app {app_name_lower}: {e}")
            return False, f"Failed to open {app_name_lower}: {str(e)}"

    def _list_desktop_apps(self):
        """Display all available desktop applications."""
        print("\n" + "=" * 60)
        print("🖥️  AVAILABLE DESKTOP APPLICATIONS")
        print("=" * 60)
        
        os_type = platform.system()
        print(f"\n  Operating System: {os_type}")
        print(f"  Total Apps: {len(self.desktop_apps)}")
        print("\n  Apps:")
        
        # Sort and display apps
        for i, app_name in enumerate(sorted(self.desktop_apps.keys()), 1):
            print(f"     • {app_name}")
            if i % 5 == 0:  # Add some spacing
                print()
        
        print("\n" + "=" * 60)
        print("💡 Tip: Type 'app <name>' to open a desktop application")
        print("=" * 60 + "\n")

    def _load_platform_analytics(self):
        """Load platform open counts from database."""
        if not self.db:
            return
        
        # Get platform usage from command history
        try:
            history = self.db.get_history(limit=1000)
            for record in history:
                cmd = record.get('command', '').lower()
                if cmd.startswith('open '):
                    platform = cmd.replace('open ', '').strip()
                    self.platform_analytics[platform] = self.platform_analytics.get(platform, 0) + 1
        except Exception as e:
            logger.warning(f"Could not load platform analytics: {e}")

    def get_platform_suggestions(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Auto-suggest platform names based on partial input.
        Returns list of matching platforms with scores.
        """
        if not query:
            return []
        
        query_lower = query.lower()
        suggestions = []
        
        # Search in global platforms
        for name, url in self.websites.items():
            score = self._calculate_match_score(name, query_lower)
            if score > 0:
                category = self.platform_categories.get(name, 'general')
                open_count = self.platform_analytics.get(name, 0)
                suggestions.append({
                    'name': name,
                    'url': url,
                    'score': score,
                    'category': category,
                    'open_count': open_count,
                    'region': 'global'
                })
        
        # Search in regional platforms
        for region, platforms in self.regional_platforms.items():
            for name, data in platforms.items():
                score = self._calculate_match_score(name, query_lower)
                # Also check aliases
                for alias in data.get('aliases', []):
                    alias_score = self._calculate_match_score(alias, query_lower)
                    if alias_score > score:
                        score = alias_score
                
                if score > 0:
                    suggestions.append({
                        'name': name,
                        'url': data['url'],
                        'score': score,
                        'category': data.get('category', 'general'),
                        'open_count': self.platform_analytics.get(name, 0),
                        'region': region
                    })
        
        # Sort by score (higher first), then by popularity
        suggestions.sort(key=lambda x: (x['score'], x['open_count']), reverse=True)
        
        return suggestions[:limit]

    def _calculate_match_score(self, name: str, query: str) -> int:
        """Calculate how well a platform name matches the query."""
        name_lower = name.lower()
        
        # Exact match
        if name_lower == query:
            return 100
        
        # Starts with query
        if name_lower.startswith(query):
            return 50 + (len(name) - len(query))  # Longer matches score higher
        
        # Contains query
        if query in name_lower:
            return 30
        
        # Fuzzy match - check if all query chars appear in order
        query_idx = 0
        for char in name_lower:
            if query_idx < len(query) and char == query[query_idx]:
                query_idx += 1
        
        if query_idx == len(query):
            return 20
        
        return 0

    def get_platform_by_region(self, region: str) -> Dict[str, str]:
        """Get all platforms for a specific region."""
        region_lower = region.lower()
        
        # Check if region exists
        for region_name, platforms in self.regional_platforms.items():
            if region_lower in region_name.lower() or region_name.lower() in region_lower:
                return {name: data['url'] for name, data in platforms.items()}
        
        return {}

    def set_user_region(self, region: str) -> bool:
        """Set user's preferred region for platform suggestions."""
        region_lower = region.lower()
        
        if region_lower == 'global':
            self.user_region = 'global'
            return True
        
        for region_name in self.regional_platforms.keys():
            if region_lower in region_name.lower() or region_name.lower() in region_lower:
                self.user_region = region_name
                return True
        
        return False

    def get_available_regions(self) -> List[str]:
        """Get list of available regions."""
        return ['global'] + list(self.regional_platforms.keys())

    def track_platform_open(self, platform_name: str):
        """Track when a platform is opened for analytics."""
        self.platform_analytics[platform_name] = self.platform_analytics.get(platform_name, 0) + 1
        
        # Save to database
        if self.db:
            try:
                self.db.add_command(
                    command=f"platform_open:{platform_name}",
                    response=f"Opened {platform_name}",
                    language='analytics',
                    success=True,
                    session_id=self.session_id,
                    execution_time_ms=0
                )
            except Exception as e:
                logger.warning(f"Failed to track platform open: {e}")

    def get_top_platforms(self, limit: int = 10) -> List[Tuple[str, int]]:
        """Get most opened platforms sorted by count."""
        sorted_platforms = sorted(
            self.platform_analytics.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_platforms[:limit]

    def _show_platform_suggestions(self, suggestions: List[Dict]):
        """Display platform suggestions to user."""
        if not suggestions:
            self.speak("No platforms found.")
            return
        
        print("\n" + "=" * 60)
        print("🌐 PLATFORM SUGGESTIONS")
        print("=" * 60)
        
        # Group by region
        by_region = {}
        for s in suggestions:
            region = s.get('region', 'global')
            if region not in by_region:
                by_region[region] = []
            by_region[region].append(s)
        
        for region, platforms in by_region.items():
            print(f"\n  📍 {region.upper()}:")
            for p in platforms:
                popular = f" 🔥({p['open_count']})" if p['open_count'] > 0 else ""
                print(f"     • {p['name']:20} - {p['category']}{popular}")
        
        print("\n" + "=" * 60)
        print("💡 Tip: Type 'open <name>' to open a platform")
        print("=" * 60 + "\n")

    def _show_all_platforms(self):
        """Display all available platforms."""
        print("\n" + "=" * 60)
        print("🌐 ALL AVAILABLE PLATFORMS")
        print("=" * 60)
        
        # Group global platforms by category
        by_category = {}
        for name, url in self.websites.items():
            cat = self.platform_categories.get(name, 'general')
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(name)
        
        for category, platforms in sorted(by_category.items()):
            print(f"\n  📁 {category.upper()}:")
            for p in sorted(platforms):
                popular = f" 🔥({self.platform_analytics.get(p, 0)})" if self.platform_analytics.get(p, 0) > 0 else ""
                print(f"     • {p}{popular}")
        
        print("\n" + "=" * 60 + "\n")

    def _show_available_regions(self):
        """Display available regions."""
        print("\n" + "=" * 60)
        print("🌍 AVAILABLE REGIONS")
        print("=" * 60)
        
        regions = self.get_available_regions()
        for i, region in enumerate(regions, 1):
            platform_count = len(self.regional_platforms.get(region, {}))
            count_text = f"({platform_count} platforms)" if platform_count > 0 else ""
            current = " ← CURRENT" if region == self.user_region else ""
            print(f"  {i}. {region:20} {count_text}{current}")
        
        print("\n" + "=" * 60)
        print("💡 Tip: Type 'region <name>' to switch region")
        print("=" * 60 + "\n")

    def _show_regional_platforms(self, region: str, platforms: Dict):
        """Display platforms for a specific region."""
        print("\n" + "=" * 60)
        print(f"🌏 PLATFORMS IN {region.upper()}")
        print("=" * 60)
        
        for name, data in sorted(platforms.items()):
            popular = f" 🔥({self.platform_analytics.get(name, 0)})" if self.platform_analytics.get(name, 0) > 0 else ""
            aliases = f" [{', '.join(data.get('aliases', []))}]" if data.get('aliases') else ""
            print(f"  • {name:20} - {data.get('category', 'general')}{aliases}{popular}")
        
        print("\n" + "=" * 60)
        print("💡 Tip: Type 'open <platform>' to open")
        print("=" * 60 + "\n")

    def speak(self, text: str):
        """Display output"""
        print(f"\n🤖 Agent: {text}\n")
    
    def listen(self) -> str:
        """Get input from user"""
        try:
            command = input("👤 You: ").strip()
            return command
        except (EOFError, KeyboardInterrupt):
            return "exit"
    
    def detect_language(self, text: str) -> str:
        """Detect language from input text"""
        text_lower = text.lower()

        lang_keywords = {
            'es': ['hora', 'fecha', 'hola', 'ayuda', 'buscar', 'abrir', 'salir', 'idioma'],
            'fr': ['heure', 'date', 'bonjour', 'aide', 'chercher', 'ouvrir', 'quitter', 'langue'],
            'de': ['uhrzeit', 'datum', 'hallo', 'hilfe', 'suchen', 'öffnen', 'beenden', 'sprache'],
            'hi': ['समय', 'तारीख', 'नमस्ते', 'मदद', 'खोजो', 'खोलो', 'बाहर', 'भाषा'],
            'pt': ['hora', 'data', 'olá', 'ajuda', 'buscar', 'abrir', 'sair', 'idioma'],
            'it': ['ora', 'data', 'ciao', 'aiuto', 'cerca', 'apri', 'esci', 'lingua'],
            'ja': ['時間', '日付', 'こんにちは', 'ヘルプ', '検索', '開く', '終了', '言語'],
            'ko': ['시간', '날짜', '안녕', '도움말', '검색', '열기', '종료', '언어'],
            'zh': ['时间', '日期', '你好', '帮助', '搜索', '打开', '退出', '语言']
        }
        
        for lang, keywords in lang_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return lang
        
        return 'en'
    
    def get_help_text(self, lang: str) -> str:
        """Get help text for a language"""
        return self.HELP_TEXTS.get(lang, self.HELP_TEXTS['en'])
    
    def parse_commands(self, text: str) -> List[Dict]:
        """Parse multiple commands from single input"""
        commands = []
        text_lower = text.lower()
        
        separators = [' and ', ' then ', ' & ', ' , ', ',']
        parts = [text_lower]
        
        for sep in separators:
            new_parts = []
            for part in parts:
                new_parts.extend(part.split(sep))
            parts = new_parts
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            cmd = self._parse_single_command(part)
            if cmd:
                commands.append(cmd)
        
        return commands if commands else [{'action': 'unknown', 'params': text}]
    
    def _parse_single_command(self, text: str) -> Optional[Dict]:
        """Parse a single command"""
        text = text.strip().lower()

        for action, keywords in self.commands[self.language].items():
            for keyword in keywords:
                if keyword in text:
                    if action == 'search':
                        query = text.replace(keyword, '').strip()
                        return {'action': 'search', 'params': query}
                    elif action == 'open':
                        for site in list(self.websites.keys()) + ['suggest', 'list', 'regions']:
                            if site in text:
                                return {'action': 'open', 'params': site}

                        # Check for partial match (auto-suggest)
                        words = text.split()
                        if len(words) > 1:
                            search_term = ' '.join(words[1:])
                            suggestions = self.get_platform_suggestions(search_term, limit=1)
                            if suggestions and suggestions[0]['score'] >= 50:
                                return {'action': 'open', 'params': suggestions[0]['name']}

                        return {'action': 'open', 'params': None}
                    elif action == 'language':
                        for lang_code in self.supported_languages:
                            if lang_code in text:
                                return {'action': 'language', 'params': lang_code}
                        return {'action': 'language', 'params': None}
                    elif action == 'region':
                        # Extract region name from text
                        words = text.split()
                        if len(words) > 1:
                            region_name = ' '.join(words[1:])
                            return {'action': 'region', 'params': region_name}
                        return {'action': 'region', 'params': None}
                    elif action == 'app':
                        # Extract app name from text
                        words = text.split()
                        if len(words) > 1:
                            app_name = ' '.join(words[1:])
                            return {'action': 'app', 'params': app_name}
                        return {'action': 'app', 'params': None}
                    elif action == 'apps':
                        return {'action': 'apps', 'params': None}
                    else:
                        return {'action': action, 'params': None}

        return None
    
    def execute_command(self, command: Dict, start_time: float = None) -> bool:
        """Execute a single command"""
        action = command.get('action', 'unknown')
        params = command.get('params', '')
        resp = self.responses[self.language]
        
        # Track execution time
        exec_time = 0
        if start_time:
            exec_time = int((time.time() - start_time) * 1000)

        result_response = ""
        success = True

        if action == 'time':
            time_str = datetime.datetime.now().strftime("%I:%M %p")
            result_response = resp['time'].format(time=time_str)
            self.speak(result_response)

        elif action == 'date':
            date_str = datetime.datetime.now().strftime("%B %d, %Y")
            result_response = resp['date'].format(date=date_str)
            self.speak(result_response)

        elif action == 'day':
            day_str = datetime.datetime.now().strftime("%A")
            result_response = resp['day'].format(day=day_str)
            self.speak(result_response)

        elif action == 'hello':
            hour = datetime.datetime.now().hour
            greetings = {
                'en': ('Good morning!', 'Good afternoon!', 'Good evening!'),
                'es': ('¡Buenos días!', '¡Buenas tardes!', '¡Buenas noches!'),
                'fr': ('Bonjour!', 'Bon après-midi!', 'Bonsoir!'),
                'de': ('Guten Morgen!', 'Guten Tag!', 'Guten Abend!'),
                'hi': ('सुप्रभात!', 'शुभ दोपहर!', 'शुभ संध्या!'),
                'pt': ('Bom dia!', 'Boa tarde!', 'Boa noite!'),
                'it': ('Buongiorno!', 'Buon pomeriggio!', 'Buonasera!'),
                'ja': ('おはようございます!', 'こんにちは!', 'こんばんは!'),
                'ko': ('좋은 아침입니다!', '좋은 오후입니다!', '좋은 저녁입니다!'),
                'zh': ('早上好!', '下午好!', '晚上好!')
            }
            idx = 0 if hour < 12 else 1 if hour < 18 else 2
            result_response = greetings.get(self.language, greetings['en'])[idx]
            self.speak(result_response)

        elif action == 'help':
            result_response = self.get_help_text(self.language)
            self.speak(result_response)

        elif action == 'search':
            if params:
                url = f"https://www.google.com/search?q={params}"
                webbrowser.open(url)
                result_response = resp['searching'].format(query=params)
                self.speak(result_response)
            else:
                result_response = resp['unknown']
                self.speak(result_response)

        elif action == 'open':
            if params:
                # Handle special platform commands
                if params == 'suggest':
                    suggestions = self.get_platform_suggestions('', limit=10)
                    self._show_platform_suggestions(suggestions)
                    return True
                elif params == 'list':
                    self._show_all_platforms()
                    return True
                elif params == 'regions':
                    self._show_available_regions()
                    return True
                
                # Check if it's a region name
                if params in self.regional_platforms:
                    region_platforms = self.regional_platforms[params]
                    self._show_regional_platforms(params, region_platforms)
                    return True
                
                # Try to open the platform
                if params in self.websites:
                    webbrowser.open(self.websites[params])
                    result_response = resp['opening'].format(website=params.capitalize())
                    self.track_platform_open(params)  # Track for analytics
                    self.speak(result_response)
                else:
                    # Try fuzzy match with auto-suggest
                    suggestions = self.get_platform_suggestions(params, limit=1)
                    if suggestions and suggestions[0]['score'] >= 50:
                        platform = suggestions[0]
                        webbrowser.open(platform['url'])
                        result_response = resp['opening'].format(website=platform['name'].capitalize())
                        self.track_platform_open(platform['name'])
                        self.speak(f"{result_response} (from {platform['region']})")
                    else:
                        available = ', '.join(list(self.websites.keys())[:10])
                        result_response = f"Unknown site. Try 'open suggest' for ideas. Available: {available}..."
                        self.speak(result_response)
                        success = False
            else:
                result_response = "Which site? Type 'open suggest' to see options."
                self.speak(result_response)
                success = False

        elif action == 'status':
            result_response = resp['status'].format(lang=self.language.upper())
            self.speak(result_response)

        elif action == 'app':
            if params:
                success, message = self.open_desktop_app(params)
                self.speak(message)
                if not success:
                    success = False
            else:
                self._list_desktop_apps()

        elif action == 'apps':
            self._list_desktop_apps()

        elif action == 'language':
            if params and params in self.supported_languages:
                self.language = params
                result_response = resp['language_changed'].format(lang=params.upper())
                self.speak(result_response)
            else:
                result_response = f"Supported languages: {', '.join(self.supported_languages)}"
                self.speak(result_response)

        elif action == 'region':
            if params:
                if self.set_user_region(params):
                    self.speak(f"🌍 Region set to {self.user_region.upper()}")
                    # Show platforms for new region
                    region_platforms = self.regional_platforms.get(self.user_region, {})
                    if region_platforms:
                        self._show_regional_platforms(self.user_region, region_platforms)
                else:
                    available = ', '.join(self.get_available_regions())
                    self.speak(f"Unknown region. Available: {available}")
            else:
                self._show_available_regions()

        elif action == 'exit':
            result_response = resp['goodbye']
            self.speak(result_response)
            self.running = False
            
            # Save to database before exiting
            if self.db and start_time:
                exec_time = int((time.time() - start_time) * 1000)
                self.db.add_command(
                    command=str(command),
                    response=result_response,
                    language=self.language,
                    success=True,
                    session_id=self.session_id,
                    execution_time_ms=exec_time
                )
            return False

        elif action == 'unknown':
            result_response = resp['unknown']
            self.speak(result_response)
            success = False

        # Save to database
        if self.db and result_response:
            self.db.add_command(
                command=f"{action} {params}".strip() if params else action,
                response=result_response[:500],  # Limit response length
                language=self.language,
                success=success,
                session_id=self.session_id,
                execution_time_ms=exec_time
            )

        return True
    
    def process_command(self, command: str) -> dict:
        """Process command (for API compatibility)"""
        commands = self.parse_commands(command)
        results = []
        
        for cmd in commands:
            self.execute_command(cmd)
            results.append(cmd)
        
        return {"success": True, "commands": results}
    
    def run_interactive(self):
        """Run agent in interactive mode."""
        print("=" * 60)
        print(" TEXT AGENT ")
        print("=" * 60)
        if self.db:
            print(f"💾 Database: Connected (Session: {self.session_id})")
        else:
            print("💾 Database: Not connected")
        print("=" * 60)
        self.speak(self.responses[self.language]['welcome'])

        while self.running:
            user_input = self.listen()
            start_time = time.time()

            # Special commands for database
            if user_input.lower() in ['history', 'recent', 'last commands']:
                self._show_history()
                continue
            elif user_input.lower().startswith('stats'):
                self._show_stats()
                continue
            elif user_input.lower().startswith('clear history'):
                self._clear_history()
                continue
            elif user_input.lower().startswith('platform stats') or user_input.lower().startswith('platform analytics'):
                self._show_platform_analytics()
                continue
            elif user_input.lower() in ['apps', 'desktop apps', 'applications']:
                self._list_desktop_apps()
                continue

            # Auto-detect language
            if self.language == 'en' and len(user_input) > 3:
                detected = self.detect_language(user_input)
                if detected != 'en':
                    self.language = detected
                    self.speak(f"Auto-detected language: {detected.upper()}")

            commands = self.parse_commands(user_input)

            for cmd in commands:
                if not self.execute_command(cmd, start_time):
                    break

            if not self.running:
                break

        # Close database connection
        if self.db:
            self.db.close()

        print("=" * 60)
        print("🌍 AGENT STOPPED")
        print("=" * 60)
        logger.info("Agent stopped.")

    def _show_history(self, limit: int = 10):
        """Show recent command history."""
        if not self.db:
            self.speak("Database not available.")
            return

        history = self.db.get_history(limit=limit)
        if not history:
            self.speak("No command history found.")
            return

        print("\n" + "=" * 50)
        print("📜 RECENT COMMAND HISTORY")
        print("=" * 50)
        for i, record in enumerate(reversed(history), 1):
            ts = record['timestamp'][:16].replace('T', ' ')
            cmd = record['command'][:40]
            print(f"  {i}. [{ts}] [{record['language']}] {cmd}")
        print("=" * 50 + "\n")

    def _show_stats(self):
        """Show usage statistics."""
        if not self.db:
            self.speak("Database not available.")
            return

        stats = self.db.get_statistics()
        lang_stats = self.db.get_language_stats()
        top_cmds = self.db.get_top_commands(5)

        print("\n" + "=" * 50)
        print("📊 USAGE STATISTICS")
        print("=" * 50)
        print(f"  Total Commands (7 days): {stats['total_commands']}")
        print(f"  Average per Day: {stats['avg_per_day']}")
        print(f"  Unique Commands: {stats['total_unique_commands']}")
        print(f"  Avg Execution Time: {stats['avg_execution_time_ms']}ms")

        if lang_stats:
            print("\n  🌍 Languages:")
            for lang, count in lang_stats.items():
                print(f"     {lang}: {count}")

        if top_cmds:
            print("\n  🔝 Top Commands:")
            for cmd in top_cmds:
                print(f"     {cmd['command']}: {cmd['usage_count']} times")

        print("=" * 50 + "\n")

    def _clear_history(self):
        """Clear command history."""
        if not self.db:
            self.speak("Database not available.")
            return

        deleted = self.db.clear_history()
        self.speak(f"Cleared {deleted} history records.")

    def _show_platform_analytics(self):
        """Show platform opening analytics."""
        print("\n" + "=" * 60)
        print("📈 PLATFORM ANALYTICS - MOST OPENED")
        print("=" * 60)
        
        top_platforms = self.get_top_platforms(15)
        
        if not top_platforms:
            self.speak("No platform usage data yet. Start opening platforms!")
            return
        
        print("\n  🔝 TOP PLATFORMS:")
        for i, (platform, count) in enumerate(top_platforms, 1):
            category = self.platform_categories.get(platform, 'general')
            bar = "█" * min(count, 20)
            print(f"  {i}. {platform:20} {bar} ({count})")
        
        print("\n" + "=" * 60)
        
        # Show regional platform usage
        regional_usage = {}
        for platform, count in self.platform_analytics.items():
            for region, platforms in self.regional_platforms.items():
                if platform in platforms:
                    if region not in regional_usage:
                        regional_usage[region] = 0
                    regional_usage[region] += count
        
        if regional_usage:
            print("\n  🌍 USAGE BY REGION:")
            for region, count in sorted(regional_usage.items(), key=lambda x: x[1], reverse=True):
                print(f"     {region:20} - {count} opens")
            print("\n" + "=" * 60)
        
        print()


def main():
    """Main entry point."""
    agent = TextVoiceAgent()

    if len(sys.argv) > 1:
        command = ' '.join(sys.argv[1:])
        agent.process_command(command)
    else:
        agent.run_interactive()


if __name__ == '__main__':
    main()
