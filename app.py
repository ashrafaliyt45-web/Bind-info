from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import urllib.parse
import hashlib
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
API_BASE = "https://100067.connect.garena.com"
USER_AGENT = "GarenaMSDK/4.0.30 (Android; Redmi Note 5)"

def make_request(endpoint, method="GET", params=None, data=None):
    """Make request to Garena API"""
    url = f"{API_BASE}{endpoint}"
    headers = {
        "User-Agent": USER_AGENT,
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "Connection": "Keep-Alive"
    }
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, params=params, headers=headers, timeout=15)
        else:
            response = requests.post(url, params=params, data=data, headers=headers, timeout=15)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": True, "status_code": response.status_code, "message": response.text[:200]}
    except Exception as e:
        return {"error": True, "message": str(e)}

def format_response(data):
    """Format response for frontend"""
    if data.get("error"):
        return {"success": False, "error": data.get("message", "Unknown error")}
    return {"success": True, "data": data}

# ==================== API ROUTES ====================

@app.route('/api/bind_info', methods=['POST'])
def bind_info():
    """Get bind information"""
    access_token = request.json.get('access_token')
    if not access_token:
        return jsonify({"success": False, "error": "Access token required"})
    
    params = {
        "app_id": "100067",
        "access_token": access_token
    }
    result = make_request("/game/account_security/bind:get_bind_info", "GET", params)
    return jsonify(format_response(result))

@app.route('/api/send_otp', methods=['POST'])
def send_otp():
    """Send OTP to email"""
    access_token = request.json.get('access_token')
    email = request.json.get('email')
    
    if not access_token or not email:
        return jsonify({"success": False, "error": "Access token and email required"})
    
    data = {
        "app_id": "100067",
        "access_token": access_token,
        "email": email,
        "locale": "en_PK",
        "region": "PK"
    }
    result = make_request("/game/account_security/bind:send_otp", "POST", data=data)
    return jsonify(format_response(result))

@app.route('/api/verify_otp', methods=['POST'])
def verify_otp():
    """Verify OTP"""
    access_token = request.json.get('access_token')
    email = request.json.get('email')
    code = request.json.get('code')
    
    if not all([access_token, email, code]):
        return jsonify({"success": False, "error": "Missing required fields"})
    
    data = {
        "app_id": "100067",
        "access_token": access_token,
        "email": email,
        "code": code,
        "otp": code,
        "type": "1"
    }
    result = make_request("/game/account_security/bind:verify_otp", "POST", data=data)
    return jsonify(format_response(result))

@app.route('/api/verify_identity', methods=['POST'])
def verify_identity():
    """Verify identity via OTP or security code"""
    access_token = request.json.get('access_token')
    email = request.json.get('email')
    otp = request.json.get('otp')
    secondary_password = request.json.get('secondary_password')
    
    if not access_token or not email:
        return jsonify({"success": False, "error": "Access token and email required"})
    
    data = {
        "app_id": "100067",
        "access_token": access_token,
        "email": email
    }
    
    if otp:
        data["otp"] = otp
    elif secondary_password:
        data["secondary_password"] = secondary_password
    else:
        return jsonify({"success": False, "error": "OTP or security code required"})
    
    result = make_request("/game/account_security/bind:verify_identity", "POST", data=data)
    return jsonify(format_response(result))

@app.route('/api/create_bind_request', methods=['POST'])
def create_bind_request():
    """Create email bind request"""
    access_token = request.json.get('access_token')
    email = request.json.get('email')
    verifier_token = request.json.get('verifier_token')
    secondary_password = request.json.get('secondary_password')
    
    if not all([access_token, email, verifier_token, secondary_password]):
        return jsonify({"success": False, "error": "Missing required fields"})
    
    data = {
        "app_id": "100067",
        "access_token": access_token,
        "email": email,
        "verifier_token": verifier_token,
        "secondary_password": secondary_password
    }
    result = make_request("/game/account_security/bind:create_bind_request", "POST", data=data)
    return jsonify(format_response(result))

@app.route('/api/create_unbind_request', methods=['POST'])
def create_unbind_request():
    """Create unbind request"""
    access_token = request.json.get('access_token')
    identity_token = request.json.get('identity_token')
    
    if not all([access_token, identity_token]):
        return jsonify({"success": False, "error": "Access token and identity token required"})
    
    data = {
        "app_id": "100067",
        "access_token": access_token,
        "identity_token": identity_token
    }
    result = make_request("/game/account_security/bind:create_unbind_request", "POST", data=data)
    return jsonify(format_response(result))

@app.route('/api/create_rebind_request', methods=['POST'])
def create_rebind_request():
    """Create rebind request (change email)"""
    access_token = request.json.get('access_token')
    identity_token = request.json.get('identity_token')
    email = request.json.get('email')
    verifier_token = request.json.get('verifier_token')
    
    if not all([access_token, identity_token, email, verifier_token]):
        return jsonify({"success": False, "error": "Missing required fields"})
    
    data = {
        "app_id": "100067",
        "access_token": access_token,
        "identity_token": identity_token,
        "email": email,
        "verifier_token": verifier_token
    }
    result = make_request("/game/account_security/bind:create_rebind_request", "POST", data=data)
    return jsonify(format_response(result))

@app.route('/api/cancel_request', methods=['POST'])
def cancel_request():
    """Cancel pending bind request"""
    access_token = request.json.get('access_token')
    
    if not access_token:
        return jsonify({"success": False, "error": "Access token required"})
    
    data = {
        "app_id": "100067",
        "access_token": access_token
    }
    result = make_request("/game/account_security/bind:cancel_request", "POST", data=data)
    return jsonify(format_response(result))

@app.route('/api/bound_accounts', methods=['POST'])
def bound_accounts():
    """Get bound platform accounts"""
    access_token = request.json.get('access_token')
    
    if not access_token:
        return jsonify({"success": False, "error": "Access token required"})
    
    params = {"access_token": access_token}
    result = make_request("/bind/app/platform/info/get", "GET", params)
    return jsonify(format_response(result))

@app.route('/api/eat_to_token', methods=['POST'])
def eat_to_token():
    """Convert EAT token to Access Token"""
    eat_token = request.json.get('eat_token')
    
    if not eat_token:
        return jsonify({"success": False, "error": "EAT token required"})
    
    url = f"https://api-otrss.garena.com/support/callback/?access_token={eat_token}"
    headers = {"User-Agent": USER_AGENT}
    
    try:
        response = requests.get(url, headers=headers, allow_redirects=True, timeout=15)
        parsed_url = urllib.parse.urlparse(response.url)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        
        access_token = query_params.get("access_token", [None])[0]
        account_id = query_params.get("account_id", [None])[0]
        nickname = query_params.get("nickname", [None])[0]
        region = query_params.get("region", [None])[0]
        
        if access_token:
            return jsonify({
                "success": True,
                "data": {
                    "access_token": access_token,
                    "account_id": account_id,
                    "nickname": urllib.parse.unquote(nickname) if nickname else None,
                    "region": region
                }
            })
        else:
            return jsonify({"success": False, "error": "Could not extract access token"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/revoke_token', methods=['POST'])
def revoke_token():
    """Revoke/Logout access token"""
    access_token = request.json.get('access_token')
    
    if not access_token:
        return jsonify({"success": False, "error": "Access token required"})
    
    refresh_token = "1380dcb63ab3a077dc05bdf0b25ba4497c403a5b4eae96d7203010eafa6c83a8"
    url = f"https://100067.connect.garena.com/oauth/logout?access_token={access_token}&refresh_token={refresh_token}"
    headers = {"User-Agent": USER_AGENT}
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        return jsonify({"success": True, "data": {"status": "revoked", "status_code": response.status_code}})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/player_info', methods=['POST'])
def player_info():
    """Get player info from access token"""
    access_token = request.json.get('access_token')
    
    if not access_token:
        return jsonify({"success": False, "error": "Access token required"})
    
    url = f"https://api-otrss.garena.com/support/callback/?access_token={access_token}"
    headers = {"User-Agent": USER_AGENT}
    
    try:
        response = requests.get(url, headers=headers, allow_redirects=True, timeout=15)
        parsed_url = urllib.parse.urlparse(response.url)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        
        return jsonify({
            "success": True,
            "data": {
                "account_id": query_params.get("account_id", ["Unknown"])[0],
                "nickname": urllib.parse.unquote(query_params.get("nickname", ["Unknown"])[0]),
                "region": query_params.get("region", ["Unknown"])[0]
            }
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    print("=" * 50)
    print("ASHRAF ALI - BIND API SERVER")
    print("=" * 50)
    print("Server running on: http://localhost:5000")
    print("API Endpoints:")
    print("  POST /api/bind_info")
    print("  POST /api/send_otp")
    print("  POST /api/verify_otp")
    print("  POST /api/verify_identity")
    print("  POST /api/create_bind_request")
    print("  POST /api/create_unbind_request")
    print("  POST /api/create_rebind_request")
    print("  POST /api/cancel_request")
    print("  POST /api/bound_accounts")
    print("  POST /api/eat_to_token")
    print("  POST /api/revoke_token")
    print("  POST /api/player_info")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)