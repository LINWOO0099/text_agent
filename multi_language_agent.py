#!/usr/bin/env python3
"""
Multi-Language Text Agent
Supports commands in 7 languages with auto-detection
"""

import datetime
import webbrowser
import re
import subprocess
import platform
from typing import List, Dict, Optional

class MultiLanguageAgent:
    """Multi-language voice agent with text I/O."""
    
    # Help texts (class-level to avoid init issues)
    HELP_TEXTS = {
        'en': """
╔═══════════════════════════════════════════════════╗
║              📋 SUPPORTED COMMANDS                 ║
╠═══════════════════════════════════════════════════╣
║ time              - Show current time              ║
║ date              - Show current date              ║
║ hello             - Greet the agent                ║
║ search <query>    - Search on Google               ║
║ open google       - Open Google website            ║
║ open youtube      - Open YouTube website           ║
║ open github       - Open GitHub website            ║
║ status            - Check agent health             ║
║ language <code>   - Change language (en/es/fr/de/  ║
║                     hi/pt/it)                      ║
║ exit              - Quit the agent                 ║
║                                                     ║
║ 💡 TIP: You can combine multiple commands!         ║
║ Example: "time and date" or "hello then search"    ║
╚═══════════════════════════════════════════════════╝
            """,
        'es': """
╔═══════════════════════════════════════════════════╗
║              📋 COMANDOS SOPORTADOS                ║
╠═══════════════════════════════════════════════════╣
║ hora              - Mostrar hora actual            ║
║ fecha             - Mostrar fecha actual           ║
║ hola              - Saludar al agente              ║
║ buscar <consulta> - Buscar en Google               ║
║ abrir google      - Abrir sitio Google             ║
║ abrir youtube     - Abrir sitio YouTube            ║
║ abrir github      - Abrir sitio GitHub             ║
║ estado            - Verificar estado del agente    ║
║ idioma <código>   - Cambiar idioma (en/es/fr/de/   ║
║                     hi/pt/it)                      ║
║ salir             - Salir del agente               ║
║                                                     ║
║ 💡 CONSEJO: ¡Puedes combinar múltiples comandos!   ║
╚═══════════════════════════════════════════════════╝
            """,
        'fr': """
╔═══════════════════════════════════════════════════╗
║              📋 COMMANDES PRISES EN CHARGE         ║
╠═══════════════════════════════════════════════════╣
║ heure             - Afficher l'heure actuelle      ║
║ date              - Afficher la date actuelle      ║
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
            """
    }

    def __init__(self):
        self.is_running = True
        self.language = 'en'  # Default language
        self.supported_languages = ['en', 'es', 'fr', 'de', 'hi', 'pt', 'it']
        
        # Command keywords per language
        self.commands = {
            'en': {
                'time': ['time', 'clock', 'what time'],
                'date': ['date', 'day', 'today'],
                'hello': ['hello', 'hi', 'hey', 'greetings'],
                'help': ['help', 'what can you do', 'commands'],
                'search': ['search', 'find', 'look for'],
                'open': ['open', 'launch', 'go to'],
                'google': ['google'],
                'youtube': ['youtube', 'yt'],
                'github': ['github', 'gh'],
                'status': ['status', 'health', 'check'],
                'exit': ['exit', 'quit', 'bye', 'goodbye', 'stop'],
                'language': ['language', 'lang', 'change language']
            },
            'es': {
                'time': ['hora', 'tiempo', 'qué hora'],
                'date': ['fecha', 'día', 'hoy'],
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
            }
        }
        
        # Response messages per language
        self.responses = {
            'en': {
                'welcome': "🤖 Multi-Language Agent Started! Type 'help' for commands.",
                'time': "The current time is {time}",
                'date': "Today is {date}",
                'opening': "Opening {website}",
                'searching': "Searching for '{query}'",
                'goodbye': "Goodbye! Have a great day!",
                'unknown': "I didn't understand. Type 'help' for available commands.",
                'language_changed': "Language changed to {lang}",
                'status': "✅ Agent is running healthy! Language: {lang}"
            },
            'es': {
                'welcome': "🤖 ¡Agente Multi-Idioma Iniciado! Escribe 'ayuda' para comandos.",
                'time': "La hora actual es {time}",
                'date': "Hoy es {date}",
                'opening': "Abriendo {website}",
                'searching': "Buscando '{query}'",
                'goodbye': "¡Adiós! ¡Que tengas un buen día!",
                'unknown': "No entendí. Escribe 'ayuda' para ver comandos.",
                'language_changed': "Idioma cambiado a {lang}",
                'status': "✅ ¡Agente funcionando bien! Idioma: {lang}"
            },
            'fr': {
                'welcome': "🤖 Agent Multi-Langue Démarré! Tapez 'aide' pour les commandes.",
                'time': "L'heure actuelle est {time}",
                'date': "Aujourd'hui c'est {date}",
                'opening': "Ouverture de {website}",
                'searching': "Recherche de '{query}'",
                'goodbye': "Au revoir! Bonne journée!",
                'unknown': "Je n'ai pas compris. Tapez 'aide' pour les commandes.",
                'language_changed': "Langue changée en {lang}",
                'status': "✅ Agent en bonne santé! Langue: {lang}"
            },
            'de': {
                'welcome': "🤖 Multi-Sprachen-Agent Gestartet! Tippe 'hilfe' für Befehle.",
                'time': "Die aktuelle Zeit ist {time}",
                'date': "Heute ist {date}",
                'opening': "Öffne {website}",
                'searching': "Suche nach '{query}'",
                'goodbye': "Auf Wiedersehen! Haben Sie einen schönen Tag!",
                'unknown': "Ich habe das nicht verstanden. Tippe 'hilfe' für Befehle.",
                'language_changed': "Sprache geändert zu {lang}",
                'status': "✅ Agent läuft gesund! Sprache: {lang}"
            },
            'hi': {
                'welcome': "🤖 मल्टी-लैंग्वेज एजेंट शुरू! 'मदद' टाइप करें कमांड के लिए।",
                'time': "वर्तमान समय है {time}",
                'date': "आज है {date}",
                'opening': "{website} खोल रहा हूँ",
                'searching': "'{query}' खोज रहा हूँ",
                'goodbye': "अलविदा! आपका दिन शुभ हो!",
                'unknown': "मैं समझ नहीं पाया। 'मदद' टाइप करें कमांड के लिए।",
                'language_changed': "भाषा बदल गई {lang}",
                'status': "✅ एजेंट स्वस्थ चल रहा है! भाषा: {lang}"
            },
            'pt': {
                'welcome': "🤖 Agente Multi-Idioma Iniciado! Digite 'ajuda' para comandos.",
                'time': "A hora atual é {time}",
                'date': "Hoje é {data}",
                'opening': "Abrindo {website}",
                'searching': "Pesquisando por '{query}'",
                'goodbye': "Tchau! Tenha um ótimo dia!",
                'unknown': "Não entendi. Digite 'ajuda' para comandos.",
                'language_changed': "Idioma mudado para {lang}",
                'status': "✅ Agente funcionando bem! Idioma: {lang}"
            },
            'it': {
                'welcome': "🤖 Agente Multi-Lingua Avviato! Digita 'aiuto' per comandi.",
                'time': "L'ora attuale è {time}",
                'date': "Oggi è {date}",
                'opening': "Apertura di {website}",
                'searching': "Cercando '{query}'",
                'goodbye': "Addio! Buona giornata!",
                'unknown': "Non ho capito. Digita 'aiuto' per comandi.",
                'language_changed': "Lingua cambiata in {lang}",
                'status': "✅ Agente funziona bene! Lingua: {lang}"
            }
        }
    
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
            'it': ['ora', 'data', 'ciao', 'aiuto', 'cerca', 'apri', 'esci', 'lingua']
        }
        
        for lang, keywords in lang_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return lang
        
        return 'en'  # Default to English
    
    def get_help_text(self, lang: str) -> str:
        """Get help text for a language"""
        return self.HELP_TEXTS.get(lang, self.HELP_TEXTS['en'])
    
    def parse_commands(self, text: str) -> List[Dict]:
        """Parse multiple commands from single input"""
        commands = []
        text_lower = text.lower()
        
        # Split by common separators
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
            
            command_dict = self._parse_single_command(part)
            if command_dict:
                commands.append(command_dict)
        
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
                        for site in ['google', 'youtube', 'github']:
                            if site in text:
                                return {'action': 'open', 'params': site}
                        return {'action': 'open', 'params': None}
                    elif action == 'language':
                        for lang_code in self.supported_languages:
                            if lang_code in text:
                                return {'action': 'language', 'params': lang_code}
                        return {'action': 'language', 'params': None}
                    else:
                        return {'action': action, 'params': None}
        
        return None
    
    def execute_command(self, command: Dict) -> bool:
        """Execute a single command"""
        action = command.get('action', 'unknown')
        params = command.get('params', '')
        resp = self.responses[self.language]
        
        if action == 'time':
            time_str = datetime.datetime.now().strftime("%I:%M %p")
            self.speak(resp['time'].format(time=time_str))
        
        elif action == 'date':
            date_str = datetime.datetime.now().strftime("%A, %B %d, %Y")
            self.speak(resp['date'].format(date=date_str))
        
        elif action == 'hello':
            hour = datetime.datetime.now().hour
            greetings = {
                'en': ('Good morning!', 'Good afternoon!', 'Good evening!'),
                'es': ('¡Buenos días!', '¡Buenas tardes!', '¡Buenas noches!'),
                'fr': ('Bonjour!', 'Bon après-midi!', 'Bonsoir!'),
                'de': ('Guten Morgen!', 'Guten Tag!', 'Guten Abend!'),
                'hi': ('सुप्रभात!', 'शुभ दोपहर!', 'शुभ संध्या!'),
                'pt': ('Bom dia!', 'Boa tarde!', 'Boa noite!'),
                'it': ('Buongiorno!', 'Buon pomeriggio!', 'Buonasera!')
            }
            idx = 0 if hour < 12 else 1 if hour < 18 else 2
            self.speak(greetings.get(self.language, greetings['en'])[idx])
        
        elif action == 'help':
            self.speak(self.get_help_text(self.language))
        
        elif action == 'search':
            if params:
                url = f"https://www.google.com/search?q={params}"
                webbrowser.open(url)
                self.speak(resp['searching'].format(query=params))
            else:
                self.speak(resp['unknown'])
        
        elif action == 'open':
            if params:
                urls = {
                    'google': 'https://www.google.com',
                    'youtube': 'https://www.youtube.com',
                    'github': 'https://www.github.com'
                }
                if params in urls:
                    webbrowser.open(urls[params])
                    self.speak(resp['opening'].format(website=params.capitalize()))
                else:
                    self.speak(resp['unknown'])
            else:
                self.speak(resp['unknown'])
        
        elif action == 'status':
            self.speak(resp['status'].format(lang=self.language.upper()))
        
        elif action == 'language':
            if params and params in self.supported_languages:
                self.language = params
                self.speak(resp['language_changed'].format(lang=params.upper()))
            else:
                self.speak(f"Supported languages: {', '.join(self.supported_languages)}")
        
        elif action == 'exit':
            self.speak(resp['goodbye'])
            self.is_running = False
            return False
        
        elif action == 'unknown':
            self.speak(resp['unknown'])
        
        return True
    
    def run(self):
        """Main execution loop"""
        print("=" * 60)
        print("🌍 MULTI-LANGUAGE TEXT AGENT")
        print("=" * 60)
        self.speak(self.responses[self.language]['welcome'])
        
        while self.is_running:
            user_input = self.listen()
            
            # Auto-detect language
            if self.language == 'en' and len(user_input) > 3:
                detected = self.detect_language(user_input)
                if detected != 'en':
                    self.language = detected
                    self.speak(f"Auto-detected language: {detected.upper()}")
            
            # Parse and execute commands
            commands = self.parse_commands(user_input)
            
            for cmd in commands:
                if not self.execute_command(cmd):
                    break
            
            if not self.is_running:
                break
        
        print("=" * 60)
        print("🌍 AGENT STOPPED")
        print("=" * 60)


if __name__ == "__main__":
    agent = MultiLanguageAgent()
    agent.run()
