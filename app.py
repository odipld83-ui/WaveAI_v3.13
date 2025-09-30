#!/usr/bin/env python3
"""
🌊 WaveAI v3 Ultimate - FIXED API KEYS VERSION
Application IA avec système de clés API corrigé
"""

from flask import Flask, render_template, request, jsonify, session
import os
import json
import requests
import time
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'waveai-ultra-secret-key-2024-super-secure')
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'

# Variables globales pour les clés API
CURRENT_API_KEYS = {
    'openai': None,
    'anthropic': None,
    'llama': None
}

def load_api_keys():
    """Charger les clés API depuis les variables d'environnement ou session"""
    global CURRENT_API_KEYS
    
    print("🔍 Loading API keys...")
    
    # Essayer les variables d'environnement d'abord
    env_openai = os.environ.get('OPENAI_API_KEY')
    env_anthropic = os.environ.get('ANTHROPIC_API_KEY')
    env_llama = os.environ.get('LLAMA_API_KEY')
    
    # Essayer la session (seulement si dans un contexte de requête)
    session_openai = None
    session_anthropic = None
    session_llama = None
    
    try:
        from flask import has_request_context
        if has_request_context():
            session_openai = session.get('openai_api_key')
            session_anthropic = session.get('anthropic_api_key')
            session_llama = session.get('llama_api_key')
    except:
        pass
    
    # Charger les clés avec priorité à l'environnement
    CURRENT_API_KEYS['openai'] = env_openai or session_openai
    CURRENT_API_KEYS['anthropic'] = env_anthropic or session_anthropic
    CURRENT_API_KEYS['llama'] = env_llama or session_llama
    
    print(f"🔑 OpenAI key loaded: {'✅' if CURRENT_API_KEYS['openai'] else '❌'}")
    print(f"🔑 Anthropic key loaded: {'✅' if CURRENT_API_KEYS['anthropic'] else '❌'}")
    print(f"🔑 Llama key loaded: {'✅' if CURRENT_API_KEYS['llama'] else '❌'}")
    
    return CURRENT_API_KEYS

def call_openai_api(message, agent_context=""):
    """Appel API OpenAI avec debug amélioré"""
    if not CURRENT_API_KEYS['openai']:
        return "❌ Clé API OpenAI non configurée. Ajoutez-la dans les paramètres."
    
    try:
        print(f"🤖 Calling OpenAI API with key: {CURRENT_API_KEYS['openai'][:10]}...")
        
        headers = {
            'Authorization': f'Bearer {CURRENT_API_KEYS["openai"]}',
            'Content-Type': 'application/json',
            'User-Agent': 'WaveAI/3.0'
        }
        
        system_prompt = f"""Tu es {agent_context}. 
Réponds de manière utile, précise et naturelle en français. 
Adapte ton style à ton rôle d'agent spécialisé.
Donne des réponses concrètes et actionables."""

        data = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': message}
            ],
            'max_tokens': 800,
            'temperature': 0.7,
            'top_p': 1,
            'frequency_penalty': 0,
            'presence_penalty': 0
        }
        
        response = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers=headers,
            json=data,
            timeout=45
        )
        
        print(f"🌐 OpenAI Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                answer = result['choices'][0]['message']['content'].strip()
                print(f"✅ OpenAI Success: {answer[:50]}...")
                return answer
            else:
                return "❌ Réponse OpenAI malformée"
        elif response.status_code == 401:
            return "❌ Clé API OpenAI invalide. Vérifiez votre clé dans les paramètres."
        elif response.status_code == 429:
            return "❌ Limite de taux OpenAI atteinte. Réessayez dans quelques minutes."
        elif response.status_code == 400:
            error_text = response.text
            print(f"❌ OpenAI 400 Error: {error_text}")
            return "❌ Requête OpenAI invalide. Vérifiez votre configuration."
        else:
            print(f"❌ OpenAI Error: {response.status_code} - {response.text}")
            return f"❌ Erreur API OpenAI: {response.status_code}"
            
    except requests.exceptions.Timeout:
        return "❌ Timeout OpenAI. Le service met trop de temps à répondre."
    except requests.exceptions.ConnectionError:
        return "❌ Erreur de connexion OpenAI. Vérifiez votre connexion internet."
    except Exception as e:
        print(f"❌ OpenAI Exception: {str(e)}")
        return f"❌ Erreur OpenAI inattendue: {str(e)}"

def call_anthropic_api(message, agent_context=""):
    """Appel API Anthropic avec debug"""
    if not CURRENT_API_KEYS['anthropic']:
        return "❌ Clé API Anthropic non configurée. Ajoutez-la dans les paramètres."
    
    try:
        print(f"🎭 Calling Anthropic API with key: {CURRENT_API_KEYS['anthropic'][:10]}...")
        
        headers = {
            'x-api-key': CURRENT_API_KEYS['anthropic'],
            'Content-Type': 'application/json',
            'anthropic-version': '2023-06-01'
        }
        
        system_prompt = f"""Tu es {agent_context}. 
Réponds de manière utile, précise et naturelle en français. 
Adapte ton style à ton rôle d'agent spécialisé.
Donne des réponses concrètes et actionables."""

        data = {
            'model': 'claude-3-sonnet-20240229',
            'max_tokens': 800,
            'system': system_prompt,
            'messages': [
                {'role': 'user', 'content': message}
            ]
        }
        
        response = requests.post(
            'https://api.anthropic.com/v1/messages',
            headers=headers,
            json=data,
            timeout=45
        )
        
        print(f"🌐 Anthropic Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'content' in result and len(result['content']) > 0:
                answer = result['content'][0]['text'].strip()
                print(f"✅ Anthropic Success: {answer[:50]}...")
                return answer
            else:
                return "❌ Réponse Anthropic malformée"
        elif response.status_code == 401:
            return "❌ Clé API Anthropic invalide. Vérifiez votre clé dans les paramètres."
        elif response.status_code == 429:
            return "❌ Limite de taux Anthropic atteinte. Réessayez dans quelques minutes."
        else:
            print(f"❌ Anthropic Error: {response.status_code} - {response.text}")
            return f"❌ Erreur API Anthropic: {response.status_code}"
            
    except requests.exceptions.Timeout:
        return "❌ Timeout Anthropic. Le service met trop de temps à répondre."
    except requests.exceptions.ConnectionError:
        return "❌ Erreur de connexion Anthropic. Vérifiez votre connexion internet."
    except Exception as e:
        print(f"❌ Anthropic Exception: {str(e)}")
        return f"❌ Erreur Anthropic inattendue: {str(e)}"

def call_llama_api(message, agent_context=""):
    """Appel API Llama via Hugging Face avec debug"""
    if not CURRENT_API_KEYS['llama']:
        return "❌ Token Hugging Face non configuré. Ajoutez-le dans les paramètres."
    
    try:
        print(f"🦙 Calling Llama API with token: {CURRENT_API_KEYS['llama'][:10]}...")
        
        headers = {
            'Authorization': f'Bearer {CURRENT_API_KEYS["llama"]}',
            'Content-Type': 'application/json'
        }
        
        full_prompt = f"""<s>[INST] Tu es {agent_context}. 
Réponds de manière utile, précise et naturelle en français. 
Adapte ton style à ton rôle d'agent spécialisé.

Question: {message} [/INST]"""

        data = {
            'inputs': full_prompt,
            'parameters': {
                'max_new_tokens': 800,
                'temperature': 0.7,
                'top_p': 0.9,
                'do_sample': True,
                'return_full_text': False
            }
        }
        
        response = requests.post(
            'https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf',
            headers=headers,
            json=data,
            timeout=60
        )
        
        print(f"🌐 Llama Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get('generated_text', '').strip()
                if generated_text:
                    print(f"✅ Llama Success: {generated_text[:50]}...")
                    return generated_text
                else:
                    return "❌ Réponse Llama vide"
            else:
                return "❌ Format de réponse Llama invalide"
        elif response.status_code == 401:
            return "❌ Token Hugging Face invalide. Vérifiez votre token dans les paramètres."
        elif response.status_code == 503:
            return "❌ Modèle Llama en cours de chargement. Réessayez dans 30 secondes."
        else:
            print(f"❌ Llama Error: {response.status_code} - {response.text}")
            return f"❌ Erreur API Llama: {response.status_code}"
            
    except requests.exceptions.Timeout:
        return "❌ Timeout Llama. Le modèle met trop de temps à répondre."
    except requests.exceptions.ConnectionError:
        return "❌ Erreur de connexion Llama. Vérifiez votre connexion internet."
    except Exception as e:
        print(f"❌ Llama Exception: {str(e)}")
        return f"❌ Erreur Llama inattendue: {str(e)}"

def get_agent_response(agent_id, message):
    """Obtenir une réponse d'agent IA avec fallback automatique"""
    # Les clés sont déjà chargées dans CURRENT_API_KEYS
    print(f"🔑 Current keys status: OpenAI={bool(CURRENT_API_KEYS['openai'])}, Anthropic={bool(CURRENT_API_KEYS['anthropic'])}, Llama={bool(CURRENT_API_KEYS['llama'])}")
    
    agents_config = {
        'alex': {
            'name': '🎯 Alex - Productivité',
            'context': 'Alex, un expert en productivité et organisation. Tu aides avec la gestion du temps, l\'organisation des tâches, l\'efficacité au travail, l\'optimisation des processus, et les méthodes de travail efficaces',
            'apis': ['openai', 'llama', 'anthropic']
        },
        'lina': {
            'name': '💼 Lina - LinkedIn',
            'context': 'Lina, une spécialiste LinkedIn et networking professionnel. Tu aides avec les profils LinkedIn, le networking, la recherche d\'emploi, le développement de carrière, et les stratégies professionnelles',
            'apis': ['anthropic', 'openai', 'llama']
        },
        'marco': {
            'name': '📱 Marco - Social Media',
            'context': 'Marco, un expert en médias sociaux et marketing digital. Tu aides avec les stratégies social media, la création de contenu, l\'engagement, l\'analyse des performances, et le marketing d\'influence',
            'apis': ['openai', 'llama', 'anthropic']
        },
        'sofia': {
            'name': '📅 Sofia - Planning',
            'context': 'Sofia, une experte en planification et gestion de calendrier. Tu aides avec l\'organisation d\'événements, la planification de projets, la gestion du temps, et l\'optimisation des horaires',
            'apis': ['anthropic', 'llama', 'openai']
        },
        'kai': {
            'name': '💬 Kai - Assistant',
            'context': 'Kai, un assistant IA polyvalent et conversationnel. Tu aides avec toutes sortes de questions générales, de conseils pratiques, de discussions naturelles, et de support général',
            'apis': ['openai', 'anthropic', 'llama']
        }
    }
    
    if agent_id not in agents_config:
        return "❌ Agent non reconnu."
    
    agent = agents_config[agent_id]
    print(f"🤖 Agent {agent_id} processing message: {message[:50]}...")
    
    # Essayer les APIs dans l'ordre de préférence avec fallback
    for api_name in agent['apis']:
        print(f"🔄 Trying API: {api_name}")
        
        if api_name == 'openai' and CURRENT_API_KEYS['openai']:
            response = call_openai_api(message, agent['context'])
            if not response.startswith('❌'):
                return response
            print(f"❌ OpenAI failed: {response}")
                
        elif api_name == 'anthropic' and CURRENT_API_KEYS['anthropic']:
            response = call_anthropic_api(message, agent['context'])
            if not response.startswith('❌'):
                return response
            print(f"❌ Anthropic failed: {response}")
                
        elif api_name == 'llama' and CURRENT_API_KEYS['llama']:
            response = call_llama_api(message, agent['context'])
            if not response.startswith('❌'):
                return response
            print(f"❌ Llama failed: {response}")
    
    # Si aucune API n'a fonctionné
    available_apis = []
    if CURRENT_API_KEYS['openai']: available_apis.append('OpenAI')
    if CURRENT_API_KEYS['anthropic']: available_apis.append('Anthropic') 
    if CURRENT_API_KEYS['llama']: available_apis.append('Llama')
    
    if not available_apis:
        return "❌ Aucune API configurée. Configurez au moins une clé API dans les paramètres."
    else:
        return f"❌ Toutes les APIs ont échoué: {', '.join(available_apis)}. Vérifiez vos clés API ou réessayez."

@app.route('/')
def index():
    """Page d'accueil"""
    return render_template('index.html')

@app.route('/chat')
def chat():
    """Interface de chat"""
    return render_template('chat.html')

@app.route('/settings')
def settings():
    """Page de configuration"""
    return render_template('settings.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """API de chat avec les agents"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        agent_id = data.get('agent', 'kai')
        
        if not message:
            return jsonify({
                'success': False,
                'response': '❌ Message vide.'
            })
        
        print(f"💬 Chat Request - Agent: {agent_id}, Message: {message[:50]}...")
        
        # Obtenir la réponse de l'agent
        response = get_agent_response(agent_id, message)
        
        print(f"📤 Chat Response: {response[:100]}...")
        
        return jsonify({
            'success': True,
            'response': response,
            'agent': agent_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"❌ Chat Error: {str(e)}")
        return jsonify({
            'success': False,
            'response': f'❌ Erreur serveur: {str(e)}'
        })

@app.route('/api/save_settings', methods=['POST'])
def save_settings():
    """Sauvegarder les paramètres API avec debug"""
    try:
        data = request.get_json()
        print(f"💾 Saving settings: {list(data.keys())}")
        
        # Sauvegarder directement dans les variables globales ET session
        if data.get('openai_key'):
            key = data['openai_key'].strip()
            session['openai_api_key'] = key
            CURRENT_API_KEYS['openai'] = key
            print(f"✅ OpenAI key saved: {key[:10]}...")
            
        if data.get('anthropic_key'):
            key = data['anthropic_key'].strip()
            session['anthropic_api_key'] = key
            CURRENT_API_KEYS['anthropic'] = key
            print(f"✅ Anthropic key saved: {key[:10]}...")
            
        if data.get('llama_key'):
            key = data['llama_key'].strip()
            session['llama_api_key'] = key
            CURRENT_API_KEYS['llama'] = key
            print(f"✅ Llama key saved: {key[:10]}...")
        
        # Forcer la sauvegarde de session
        session.permanent = True
        session.modified = True
        
        print("✅ Settings saved successfully!")
        
        return jsonify({
            'success': True,
            'message': '✅ Paramètres sauvegardés avec succès !'
        })
        
    except Exception as e:
        print(f"❌ Save Settings Error: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'❌ Erreur: {str(e)}'
        })

@app.route('/api/test_apis', methods=['POST'])
def test_apis():
    """Tester les APIs configurées - VERSION CORRIGÉE"""
    try:
        print('🧪 Starting API tests...')
        
        # Utiliser directement les clés depuis la session
        session_keys = {
            'openai': session.get('openai_api_key'),
            'anthropic': session.get('anthropic_api_key'),
            'llama': session.get('llama_api_key')
        }
        
        print(f'🔑 Session keys found: {[(k, bool(v)) for k, v in session_keys.items()]}')
        
        results = {}
        
        # Test OpenAI
        if session_keys['openai'] and len(session_keys['openai']) > 10:
            try:
                print(f'🤖 Testing OpenAI...')
                headers = {'Authorization': f'Bearer {session_keys["openai"]}', 'Content-Type': 'application/json'}
                test_data = {'model': 'gpt-3.5-turbo', 'messages': [{'role': 'user', 'content': 'Hi'}], 'max_tokens': 5}
                response = requests.post('https://api.openai.com/v1/chat/completions', headers=headers, json=test_data, timeout=15)
                
                if response.status_code == 200:
                    results['openai'] = {'success': True, 'message': '✅ OpenAI connecté'}
                elif response.status_code == 401:
                    results['openai'] = {'success': False, 'message': '❌ Clé OpenAI invalide'}
                else:
                    results['openai'] = {'success': False, 'message': f'❌ OpenAI erreur {response.status_code}'}
            except Exception as e:
                results['openai'] = {'success': False, 'message': f'❌ Erreur: {str(e)[:50]}'}
        else:
            results['openai'] = {'success': False, 'message': '❌ Clé OpenAI manquante'}
        
        # Test Llama
        if session_keys['llama'] and len(session_keys['llama']) > 5:
            try:
                print(f'🦙 Testing Llama...')
                headers = {'Authorization': f'Bearer {session_keys["llama"]}'}
                response = requests.get('https://huggingface.co/api/whoami', headers=headers, timeout=15)
                
                if response.status_code == 200:
                    user_info = response.json()
                    results['llama'] = {'success': True, 'message': f'✅ Llama connecté ({user_info.get("name", "user")})'}
                elif response.status_code == 401:
                    results['llama'] = {'success': False, 'message': '❌ Token Llama invalide'}
                else:
                    results['llama'] = {'success': False, 'message': f'❌ Llama erreur {response.status_code}'}
            except Exception as e:
                results['llama'] = {'success': False, 'message': f'❌ Erreur: {str(e)[:50]}'}
        else:
            results['llama'] = {'success': False, 'message': '❌ Token Llama manquant'}
        
        # Test Anthropic
        if session_keys['anthropic'] and len(session_keys['anthropic']) > 10:
            try:
                print(f'🎭 Testing Anthropic...')
                headers = {'x-api-key': session_keys['anthropic'], 'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
                test_data = {'model': 'claude-3-sonnet-20240229', 'max_tokens': 5, 'messages': [{'role': 'user', 'content': 'Hi'}]}
                response = requests.post('https://api.anthropic.com/v1/messages', headers=headers, json=test_data, timeout=15)
                
                if response.status_code == 200:
                    results['anthropic'] = {'success': True, 'message': '✅ Anthropic connecté'}
                elif response.status_code == 401:
                    results['anthropic'] = {'success': False, 'message': '❌ Clé Anthropic invalide'}
                else:
                    results['anthropic'] = {'success': False, 'message': f'❌ Anthropic erreur {response.status_code}'}
            except Exception as e:
                results['anthropic'] = {'success': False, 'message': f'❌ Erreur: {str(e)[:50]}'}
        else:
            results['anthropic'] = {'success': False, 'message': '❌ Clé Anthropic manquante'}
        
        print(f'🏁 Results: {results}')
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        print(f'❌ Global error: {str(e)}')
        return jsonify({
            'success': False,
            'message': f'❌ Erreur: {str(e)}'
        })
        
    except Exception as e:
        print(f"❌ Global test error: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'❌ Erreur: {str(e)}'
        })

@app.route('/api/debug_keys', methods=['GET'])
def debug_keys():
    """Endpoint de debug pour vérifier les clés"""
    load_api_keys()
    return jsonify({
        'session_keys': {
            'openai': bool(session.get('openai_api_key')),
            'anthropic': bool(session.get('anthropic_api_key')),
            'llama': bool(session.get('llama_api_key'))
        },
        'current_keys': {
            'openai': bool(CURRENT_API_KEYS['openai']),
            'anthropic': bool(CURRENT_API_KEYS['anthropic']),
            'llama': bool(CURRENT_API_KEYS['llama'])
        },
        'env_keys': {
            'openai': bool(os.environ.get('OPENAI_API_KEY')),
            'anthropic': bool(os.environ.get('ANTHROPIC_API_KEY')),
            'llama': bool(os.environ.get('LLAMA_API_KEY'))
        }
    })

@app.route('/health')
def health():
    """Health check pour Render"""
    return jsonify({
        'status': 'healthy',
        'service': 'WaveAI v3 Ultimate',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    print(f"🌊 WaveAI v3 Ultimate starting on port {port}")
    print("🔧 API Keys system fixed and debugged!")
    # Charger les clés au démarrage
    load_api_keys()
    app.run(host='0.0.0.0', port=port, debug=False)