# src/github/auth.py
import os
import requests
from typing import Optional

class GitHubAuthenticator:
    def __init__(self):
        self.client_id = os.getenv('GITHUB_CLIENT_ID')
        self.client_secret = os.getenv('GITHUB_CLIENT_SECRET')
    
    def get_device_code(self):
        """Initiate device flow authentication"""
        response = requests.post(
            'https://github.com/login/device/code',
            data={'client_id': self.client_id, 'scope': 'repo'},
            headers={'Accept': 'application/json'}
        )
        return response.json()
    
    def get_access_token(self, device_code: str):
        """Exchange device code for access token"""
        response = requests.post(
            'https://github.com/login/oauth/access_token',
            data={
                'client_id': self.client_id,
                'device_code': device_code,
                'grant_type': 'urn:ietf:params:oauth:grant-type:device_code'
            },
            headers={'Accept': 'application/json'}
        )
        return response.json()