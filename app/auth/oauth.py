import requests
from authlib.integrations.flask_client import OAuth
from flask import current_app

oauth = OAuth()

def init_oauth(app):
    """Initialize OAuth providers"""
    oauth.init_app(app)
    
    # Google OAuth
    if app.config['GOOGLE_CLIENT_ID'] and app.config['GOOGLE_CLIENT_SECRET']:
        oauth.register(
            name='google',
            client_id=app.config['GOOGLE_CLIENT_ID'],
            client_secret=app.config['GOOGLE_CLIENT_SECRET'],
            server_metadata_url=app.config['GOOGLE_DISCOVERY_URL'],
            client_kwargs={'scope': 'openid email profile'}
        )
    
    # GitHub OAuth
    if app.config['GITHUB_CLIENT_ID'] and app.config['GITHUB_CLIENT_SECRET']:
        oauth.register(
            name='github',
            client_id=app.config['GITHUB_CLIENT_ID'],
            client_secret=app.config['GITHUB_CLIENT_SECRET'],
            access_token_url='https://github.com/login/oauth/access_token',
            access_token_params=None,
            authorize_url='https://github.com/login/oauth/authorize',
            authorize_params=None,
            api_base_url='https://api.github.com/',
            client_kwargs={'scope': 'user:email'}
        )

def get_google_user_info(token):
    """Get user info from Google"""
    try:
        resp = requests.get(
            'https://www.googleapis.com/oauth2/v1/userinfo',
            headers={'Authorization': f'Bearer {token}'},
            timeout=10
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        current_app.logger.error(f'Error fetching Google user info: {str(e)}')
    return None

def get_github_user_info(token):
    """Get user info from GitHub"""
    try:
        # Get user profile
        resp = requests.get(
            'https://api.github.com/user',
            headers={
                'Authorization': f'token {token}',
                'Accept': 'application/vnd.github.v3+json'
            },
            timeout=10
        )
        
        if resp.status_code != 200:
            return None
        
        user_data = resp.json()
        
        # Get user emails
        email_resp = requests.get(
            'https://api.github.com/user/emails',
            headers={
                'Authorization': f'token {token}',
                'Accept': 'application/vnd.github.v3+json'
            },
            timeout=10
        )
        
        if email_resp.status_code == 200:
            emails = email_resp.json()
            primary_email = next((e['email'] for e in emails if e['primary']), None)
            if primary_email:
                user_data['email'] = primary_email
        
        return user_data
        
    except Exception as e:
        current_app.logger.error(f'Error fetching GitHub user info: {str(e)}')
    return None